"""Independent approval gate; never reads wiki, notes, case files or raw consultation records."""
import os,time,uuid,re
from urllib.parse import urlsplit
from typing import Literal
from fastapi import Depends,Response
from pydantic import BaseModel,Field
import lawsearch_booking as b

def public_enabled():
    return b.enabled() and os.getenv('LAWYGO_LS_PUBLICATION_ENABLED')=='1'

def consent(db,t,uid,bid,allow,now):
    r=db.execute("""SELECT r.booking_id FROM ls_reviews r JOIN ls_bookings b ON b.id=r.booking_id AND b.tenant=r.tenant
       WHERE r.tenant=? AND r.booking_id=? AND r.client_id=? AND b.client_id=? AND b.state='completed'""",(t,bid,uid,uid)).fetchone()
    if not r:b.fail(404,'완료된 본인 평가가 없습니다.')
    if not allow:
        db.execute("UPDATE ls_review_release SET state='withdrawn' WHERE tenant=? AND booking_id=?",(t,bid))
        return {'state':'withdrawn'}
    row=db.execute("""INSERT INTO ls_review_release(booking_id,tenant,consent_at,state)
        VALUES(?,?,?,'pending') ON CONFLICT(booking_id) DO NOTHING RETURNING booking_id""",(bid,t,now)).fetchone()
    if not row:b.fail(409,'기존 동의는 운영자에게 확인하세요.')
    return {'state':'pending'}

def decide_review(db,t,staff,bid,approved,now):
    row=db.execute("""UPDATE ls_review_release SET state=?,reviewer_id=?,reviewed_at=?
       WHERE tenant=? AND booking_id=? AND state='pending'
       AND EXISTS(SELECT 1 FROM ls_bookings b WHERE b.id=ls_review_release.booking_id AND b.tenant=ls_review_release.tenant AND b.state='completed' AND b.client_id<>? AND b.lawyer_id<>?)
       RETURNING booking_id""",('approved' if approved else 'rejected',staff,now,t,bid,staff,staff)).fetchone()
    if not row:b.fail(409,'별도 승인 가능한 평가가 없습니다.')
    return {'state':'approved' if approved else 'rejected'}

def aggregate(db,t,pid):
    p=b.enrolled(db,t,pid)
    if not p:return {'count':0,'rating':None}
    r=db.execute("""SELECT COUNT(DISTINCT r.client_id) AS n,AVG(r.rating) AS avg_rating
      FROM ls_reviews r JOIN ls_review_release a ON a.booking_id=r.booking_id AND a.tenant=r.tenant
      JOIN ls_bookings k ON k.id=r.booking_id AND k.tenant=r.tenant AND k.client_id=r.client_id
      WHERE r.tenant=? AND k.lawyer_id=? AND k.state='completed' AND a.state='approved' AND a.reviewed_at IS NOT NULL AND a.reviewer_id IS NOT NULL""",(t,p['lawyer_id'])).fetchone()
    n=int(r['n'])
    return {'count':n,'rating':round(float(r['avg_rating']),1)} if n>=5 else {'count':0,'rating':None}

def allowed_source(url):
    try:
        u=urlsplit(url)
        return u.scheme=='https' and u.hostname in ('www.law.go.kr','law.go.kr','www.scourt.go.kr','glaw.scourt.go.kr') and not u.username and not u.password
    except ValueError:return False

class ConsentIn(BaseModel):
    allow:bool
class DecisionIn(BaseModel):
    approved:bool
class CaseIn(BaseModel):
    title:str=Field(min_length=5,max_length=100)
    summary:str=Field(min_length=20,max_length=1000)
    source_url:str=Field(max_length=500)
    evidence_ref:str=Field(pattern=r'^[A-Za-z0-9_-]{8,80}$')
    verified_public_source_and_deidentified:Literal[True]

def submit_case(db,t,uid,data,now):
    if not allowed_source(data.source_url):b.fail(422,'공식 법령·법원 원문 주소가 필요합니다.')
    # Screening only, not a substitute for human review.
    if re.search(r'\b\d{6}-?\d{7}\b|\b01[016789][- ]?\d{3,4}[- ]?\d{4}\b|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',data.title+' '+data.summary):b.fail(422,'개인정보를 제거하세요.')
    cid=uuid.uuid4().hex
    db.execute("INSERT INTO ls_case_editorial(id,tenant,author_id,title,summary,source_url,evidence_ref,state,created_at) VALUES(?,?,?,?,?,?,?,'pending',?)",(cid,t,uid,data.title,data.summary,data.source_url,data.evidence_ref,now))
    return {'id':cid,'state':'pending'}
def decide_case(db,t,uid,cid,approved,now):
    row=db.execute("UPDATE ls_case_editorial SET state=?,reviewer_id=?,reviewed_at=? WHERE id=? AND tenant=? AND state='pending' AND author_id<>? RETURNING id",('approved' if approved else 'rejected',uid,now,cid,t,uid)).fetchone()
    if not row:b.fail(409,'별도 승인 가능한 사례가 없습니다.')
    return {'state':'approved' if approved else 'rejected'}
def public_cases(db,t):
    rows=db.execute("SELECT id,title,summary,source_url,reviewed_at FROM ls_case_editorial WHERE tenant=? AND state='approved' AND reviewed_at IS NOT NULL AND reviewer_id IS NOT NULL ORDER BY reviewed_at DESC LIMIT 50",(t,)).fetchall()
    return [dict(x) for x in rows if allowed_source(x['source_url'])]

def register(app,g):
    db=g['database'];auth=g['current_user'];csrf=g['csrf'];t=g['DEFAULT_TENANT']
    def gate(response:Response):
        response.headers['Cache-Control']='private, no-store'
        if not b.enabled():b.fail(503,'파일럿 미개통')
    def actor(u):
        if u['tenant']!=t:b.fail(403,'권한 없음')
        return u['id']
    def staff(u):
        uid=actor(u);g['require_admin'](u);return uid
    @app.post('/api/lawsearch/pilot/bookings/{bid}/review-consent',dependencies=[Depends(gate)])
    def review_consent(bid:str,body:ConsentIn,u=Depends(csrf),con=Depends(db)):
        return consent(con,t,actor(u),bid,body.allow,int(time.time()))
    @app.get('/api/lawsearch/pilot/admin/publication',dependencies=[Depends(gate)])
    def queue(u=Depends(auth),con=Depends(db)):
        staff(u)
        reviews=con.execute("SELECT a.booking_id,r.rating,a.consent_at FROM ls_review_release a JOIN ls_reviews r ON r.booking_id=a.booking_id AND r.tenant=a.tenant WHERE a.tenant=? AND a.state='pending' ORDER BY a.consent_at LIMIT 100",(t,)).fetchall()
        cases=con.execute("SELECT id,title,summary,source_url,evidence_ref FROM ls_case_editorial WHERE tenant=? AND state='pending' ORDER BY created_at LIMIT 100",(t,)).fetchall()
        return {'reviews':[dict(x) for x in reviews],'cases':[dict(x) for x in cases]}
    @app.patch('/api/lawsearch/pilot/admin/reviews/{bid}',dependencies=[Depends(gate)])
    def review_decision(bid:str,body:DecisionIn,u=Depends(csrf),con=Depends(db)):
        return decide_review(con,t,staff(u),bid,body.approved,int(time.time()))
    @app.post('/api/lawsearch/pilot/admin/cases',dependencies=[Depends(gate)])
    def case_submit(body:CaseIn,u=Depends(csrf),con=Depends(db)):
        return submit_case(con,t,staff(u),body,int(time.time()))
    @app.patch('/api/lawsearch/pilot/admin/cases/{cid}',dependencies=[Depends(gate)])
    def case_decision(cid:str,body:DecisionIn,u=Depends(csrf),con=Depends(db)):
        return decide_case(con,t,staff(u),cid,body.approved,int(time.time()))
    @app.get('/api/lawsearch/archive')
    def archive(response:Response,con=Depends(db)):
        response.headers['Cache-Control']='private, no-store'
        return {'enabled':public_enabled(),'items':public_cases(con,t) if public_enabled() else []}
    @app.get('/api/lawsearch/ratings/{pid}')
    def ratings(pid:str,response:Response,con=Depends(db)):
        response.headers['Cache-Control']='private, no-store'
        return aggregate(con,t,pid) if public_enabled() else {'count':0,'rating':None}
