"""Private appointment notifications and signed gateway handoff. No external calls."""
import base64, hashlib, hmac, json, os, time, uuid
from urllib.parse import urlsplit
from fastapi import Depends, Response, Header
from pydantic import BaseModel, Field
import lawsearch_booking as b

def config():
    if os.getenv('LAWYGO_LS_GATEWAY_ENABLED')!='1':return None
    url=os.getenv('LAWYGO_LS_GATEWAY_URL','')
    key=os.getenv('LAWYGO_LS_GATEWAY_KEY','')
    try:u=urlsplit(url)
    except ValueError:return None
    if u.scheme!='https' or not u.hostname or u.username or u.password or u.query or u.fragment or u.path!='/lawsearch/join' or len(key)<32:return None
    return url,key.encode()

def notifications(db,tenant,uid,now):
    rows=db.execute("""SELECT b.id,b.state,b.updated_at,s.starts_at,s.duration,s.method
      FROM ls_bookings b JOIN ls_slots s ON s.id=b.slot_id AND s.tenant=b.tenant
      WHERE b.tenant=? AND (b.client_id=? OR b.lawyer_id=?)
      ORDER BY b.updated_at DESC LIMIT 100""",(tenant,uid,uid)).fetchall()
    out=[]
    for r in rows:
        event=r['state']
        if event=='reserved' and now<=r['starts_at']+r['duration']*60:
            if now>=r['starts_at']-600:event='join_window'
            elif now>=r['starts_at']-3600:event='upcoming'
        out.append({'booking_id':r['id'],'event':event,'starts_at':r['starts_at'],'method':r['method'],'updated_at':r['updated_at']})
    return out

def eligible(db,tenant,uid,bid,now):
    r=db.execute("""SELECT b.id,b.client_id,b.lawyer_id,s.starts_at,s.duration,s.method,e.profile_id
      FROM ls_bookings b JOIN ls_slots s ON s.id=b.slot_id AND s.tenant=b.tenant AND s.lawyer_id=b.lawyer_id
      JOIN ls_enrollments e ON e.tenant=b.tenant AND e.lawyer_id=b.lawyer_id
      WHERE b.tenant=? AND b.id=? AND b.state='reserved' AND (b.client_id=? OR b.lawyer_id=?)
      AND e.status='approved' AND e.reviewed_at IS NOT NULL AND e.reviewed_by IS NOT NULL""",(tenant,bid,uid,uid)).fetchone()
    if not r or not b.enrolled(db,tenant,r['profile_id']):b.fail(404,'연결 가능한 예약이 없습니다.')
    if r['method'] not in ('phone','video'):b.fail(409,'온라인 상담 예약이 아닙니다.')
    if not r['starts_at']-600<=now<r['starts_at']+r['duration']*60:b.fail(409,'상담 연결 가능 시간이 아닙니다.')
    return r

def signed_claims(key,tenant,uid,r,now):
    def enc(x):return base64.urlsafe_b64encode(x).rstrip(b'=').decode()
    def opaque(label,value):return hmac.new(key,(label+'|'+tenant+'|'+value).encode(),hashlib.sha256).hexdigest()
    end=r['starts_at']+r['duration']*60
    claims={'iss':'lawsearch','aud':'lawsearch-private-gateway','room':opaque('room',r['id']),
      'sub':opaque('user',uid),'role':'lawyer' if uid==r['lawyer_id'] else 'client',
      'mode':'audio' if r['method']=='phone' else 'video','iat':now,'exp':min(now+60,end),'session_end':end,'jti':uuid.uuid4().hex}
    payload=enc(json.dumps(claims,separators=(',',':')).encode())
    signature=enc(hmac.new(key,payload.encode(),hashlib.sha256).digest())
    return payload+'.'+signature

def gateway_secret(cfg):
    secret=os.getenv('LAWYGO_LS_GATEWAY_BACKEND_SECRET','').encode()
    return secret if cfg and len(secret)>=32 and not hmac.compare_digest(secret,cfg[1]) else None

def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()

def issue(db,key,tenant,uid,r,now):
    token=signed_claims(key,tenant,uid,r,now)
    expiry=min(now+60,r['starts_at']+r['duration']*60)
    db.execute("INSERT INTO ls_gateway_grants(token_hash,tenant,booking_id,actor_id,issued_at,expires_at) VALUES(?,?,?,?,?,?)",(token_hash(token),tenant,r['id'],uid,now,expiry))
    return token

def decode_claims(key,token):
    try:
        p,s=token.split('.')
        raw=base64.urlsafe_b64decode(s+'='*((-len(s))%4))
        if not hmac.compare_digest(raw,hmac.new(key,p.encode(),hashlib.sha256).digest()):raise ValueError()
        claims=json.loads(base64.urlsafe_b64decode(p+'='*((-len(p))%4)))
        if claims.get('iss')!='lawsearch' or claims.get('aud')!='lawsearch-private-gateway':raise ValueError()
        return claims
    except (ValueError,TypeError,AttributeError):
        b.fail(401,'유효하지 않은 상담 연결 요청입니다.')

def redeem(db,key,tenant,token,now,heartbeat=False):
    claims=decode_claims(key,token)
    digest=token_hash(token)
    row=db.execute("SELECT booking_id,actor_id,issued_at,expires_at,consumed_at FROM ls_gateway_grants WHERE token_hash=? AND tenant=?",(digest,tenant)).fetchone()
    if not row or claims.get('iat')!=row['issued_at'] or claims.get('exp')!=row['expires_at']:
        b.fail(401,'유효하지 않은 상담 연결 요청입니다.')
    if heartbeat:
        if row['consumed_at'] is None:b.fail(409,'아직 연결되지 않은 요청입니다.')
    elif row['consumed_at'] is not None or now>=row['expires_at'] or now<row['issued_at']:
        b.fail(409,'만료되었거나 사용된 연결 요청입니다.')
    r=eligible(db,tenant,row['actor_id'],row['booking_id'],now)
    end=r['starts_at']+r['duration']*60
    if claims.get('session_end')!=end or claims.get('mode')!=('audio' if r['method']=='phone' else 'video'):
        b.fail(409,'상담 일정이 변경되었습니다.')
    if not heartbeat:
        hit=db.execute("""UPDATE ls_gateway_grants SET consumed_at=?
          WHERE token_hash=? AND tenant=? AND consumed_at IS NULL AND expires_at>? AND issued_at<=?
          RETURNING token_hash""",(now,digest,tenant,now,now)).fetchone()
        if not hit:b.fail(409,'이미 사용된 연결 요청입니다.')
    return {'room':claims['room'],'sub':claims['sub'],'role':claims['role'],'mode':claims['mode'],
      'lease_until':min(now+15,end),'session_end':end}

class GatewayAssertion(BaseModel):
    assertion:str=Field(min_length=40,max_length=4096)

def register(app,g):
    db=g['database']; auth=g['current_user']; csrf=g['csrf']; tenant=g['DEFAULT_TENANT']
    def gate(response:Response):
        response.headers['Cache-Control']='private, no-store'
        if not b.enabled():b.fail(503,'무료 상담 파일럿 미개통')
    def actor(user):
        if user['tenant']!=tenant:b.fail(403,'허용되지 않은 계정입니다.')
        return user['id']
    @app.get('/api/lawsearch/pilot/notifications',dependencies=[Depends(gate)])
    def inbox(user=Depends(auth),con=Depends(db)):
        return {'items':notifications(con,tenant,actor(user),int(time.time())),'delivery':'in_app_only'}
    @app.post('/api/lawsearch/pilot/bookings/{bid}/handoff',dependencies=[Depends(gate)])
    def handoff(bid:str,user=Depends(csrf),con=Depends(db)):
        uid=actor(user);now=int(time.time())
        r=eligible(con,tenant,uid,bid,now)
        cfg=config()
        if not gateway_secret(cfg):b.fail(503,'검증된 상담 연결 공급자가 아직 개통되지 않았습니다.')
        url,key=cfg
        return {'gateway':url,'assertion':issue(con,key,tenant,uid,r,now),'mode':'audio' if r['method']=='phone' else 'video','expires_in':min(60,r['starts_at']+r['duration']*60-now)}

    def backend(authorization: str=Header(default='')):
        cfg=config();secret=gateway_secret(cfg)
        if not secret:b.fail(503,'상담 연결 공급자 미개통')
        if not hmac.compare_digest(authorization.encode(),b'Bearer '+secret):b.fail(401,'공급자 인증 실패')
        return cfg[1]
    @app.post('/api/lawsearch/gateway/redeem',dependencies=[Depends(gate)])
    def consume(body:GatewayAssertion,key=Depends(backend),con=Depends(db)):
        return redeem(con,key,tenant,body.assertion,int(time.time()))
    @app.post('/api/lawsearch/gateway/heartbeat',dependencies=[Depends(gate)])
    def heartbeat(body:GatewayAssertion,key=Depends(backend),con=Depends(db)):
        return redeem(con,key,tenant,body.assertion,int(time.time()),heartbeat=True)
