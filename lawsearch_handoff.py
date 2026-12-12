"""Private appointment notifications and signed gateway handoff. No external calls."""
import base64, hashlib, hmac, json, os, time, uuid
from urllib.parse import urlsplit
from fastapi import Depends, Response
import lawsearch_booking as b

def config():
    if os.getenv('LAWYGO_LS_GATEWAY_ENABLED')!='1':return None
    url=os.getenv('LAWYGO_LS_GATEWAY_URL','')
    key=os.getenv('LAWYGO_LS_GATEWAY_KEY','')
    u=urlsplit(url)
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
        if not cfg:b.fail(503,'검증된 상담 연결 공급자가 아직 개통되지 않았습니다.')
        url,key=cfg
        return {'gateway':url,'assertion':signed_claims(key,tenant,uid,r,now),'mode':'audio' if r['method']=='phone' else 'video','expires_in':min(60,r['starts_at']+r['duration']*60-now)}
