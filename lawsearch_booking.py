"""LAWSEARCH free pilot scheduler. Default OFF; no payment, consultation text or public reviews."""
import os, time, uuid
from typing import Literal
from fastapi import Depends, HTTPException, Response
from pydantic import BaseModel, Field
import lawsearch_directory

def enabled():
    return lawsearch_directory.enabled() and os.getenv('LAWYGO_LAWSEARCH_FREE_PILOT_ENABLED','') == '1'

def fail(code, detail):
    raise HTTPException(code, detail)

PROFILE = """SELECT p.id,p.author_id FROM posts p
 JOIN boards b ON b.id=p.board_id AND b.tenant=p.tenant AND b.product='pan' AND b.deleted_at IS NULL
 JOIN users u ON u.id=p.author_id AND u.tenant=p.tenant
 JOIN lawyer_verifications v ON v.user_id=p.author_id AND v.tenant=p.tenant
 WHERE p.tenant=? AND p.id=? AND p.product='pan' AND p.kind='profile'
 AND p.status='published' AND p.visibility='public' AND p.deleted_at IS NULL
 AND v.status='approved' AND v.checked_at IS NOT NULL AND v.checked_by IS NOT NULL"""

def profile(db, tenant, pid):
    return db.execute(PROFILE,(tenant,pid)).fetchone()

def enrolled(db, tenant, pid):
    p=profile(db,tenant,pid)
    if not p:return None
    return db.execute("SELECT lawyer_id FROM ls_enrollments WHERE tenant=? AND profile_id=? AND lawyer_id=? AND status='approved' AND reviewed_at IS NOT NULL AND reviewed_by IS NOT NULL",(tenant,pid,p['author_id'])).fetchone()

def submit(db,tenant,user,pid,now):
    p=profile(db,tenant,pid)
    if not p or p['author_id']!=user:fail(403,'승인된 본인 공개 프로필이 필요합니다.')
    if db.execute("SELECT lawyer_id FROM ls_enrollments WHERE tenant=? AND lawyer_id=?",(tenant,user)).fetchone():
        fail(409,'기존 신청은 관리자에게 확인하세요.')
    row=db.execute("""INSERT INTO ls_enrollments(tenant,lawyer_id,profile_id,status,consent_at)
        VALUES(?,?,?,'pending',?) ON CONFLICT DO NOTHING RETURNING profile_id""",(tenant,user,pid,now)).fetchone()
    if not row:fail(409,'이미 신청된 프로필입니다.')
    return {'status':'pending'}

def approve(db,tenant,reviewer,pid,accepted,now):
    p=profile(db,tenant,pid)
    if not p or p['author_id']==reviewer:fail(403,'별도 관리자 검토가 필요합니다.')
    row=db.execute("""UPDATE ls_enrollments SET status=?,reviewed_by=?,reviewed_at=?
      WHERE tenant=? AND profile_id=? AND status='pending' RETURNING profile_id""",
      ('approved' if accepted else 'rejected',reviewer,now,tenant,pid)).fetchone()
    if not row:fail(404,'검토 대기 신청이 없습니다.')
    return {'status':'approved' if accepted else 'rejected'}

def add_slot(db,tenant,user,pid,start,method,now):
    p=enrolled(db,tenant,pid)
    if not p or p['lawyer_id']!=user:fail(403,'승인된 파트너만 등록할 수 있습니다.')
    if start % 1800 or start < now+3600 or start>now+90*86400:fail(422,'30분 단위, 1시간 이후부터 90일 이내 일정을 선택하세요.')
    if method not in ('phone','video','visit'):fail(422,'상담 방식이 올바르지 않습니다.')
    sid=uuid.uuid4().hex
    row=db.execute("""INSERT INTO ls_slots(id,tenant,lawyer_id,starts_at,method,duration,state)
      VALUES(?,?,?,?,?,?,'open') ON CONFLICT DO NOTHING RETURNING id""",
      (sid,tenant,user,start,method,30 if method=='visit' else 15)).fetchone()
    if not row:fail(409,'이미 등록된 시간입니다.')
    return {'id':sid}

def slots(db,tenant,pid,now):
    p=enrolled(db,tenant,pid)
    if not p:return []
    rows=db.execute("""SELECT s.id,s.starts_at,s.method,s.duration FROM ls_slots s
        WHERE s.tenant=? AND s.lawyer_id=? AND s.state='open' AND s.starts_at>=?
        AND NOT EXISTS(SELECT 1 FROM ls_bookings b WHERE b.slot_id=s.id AND b.state IN ('reserved','completed'))
        ORDER BY s.starts_at LIMIT 100""",(tenant,p['lawyer_id'],now+3600)).fetchall()
    return [dict(x) for x in rows]

def reserve(db,tenant,user,pid,sid,request_id,now):
    p=enrolled(db,tenant,pid)
    if not p or p['lawyer_id']==user:fail(403,'예약 가능한 파트너가 아닙니다.')
    old=db.execute("SELECT id,slot_id,state FROM ls_bookings WHERE tenant=? AND client_id=? AND request_id=?",(tenant,user,request_id)).fetchone()
    if old:
        if old['slot_id']!=sid:fail(409,'이미 사용한 요청 ID입니다.')
        return {'id':old['id'],'state':old['state']}
    bid=uuid.uuid4().hex
    row=db.execute("""INSERT INTO ls_bookings(id,tenant,slot_id,client_id,lawyer_id,request_id,state,created_at,updated_at)
        SELECT ?,s.tenant,s.id,?,s.lawyer_id,?,'reserved',?,? FROM ls_slots s
        WHERE s.id=? AND s.tenant=? AND s.lawyer_id=? AND s.state='open' AND s.starts_at>=?
        ON CONFLICT DO NOTHING RETURNING id""",(bid,user,request_id,now,now,sid,tenant,p['lawyer_id'],now+3600)).fetchone()
    if not row:
        old=db.execute("SELECT id,slot_id,state FROM ls_bookings WHERE tenant=? AND client_id=? AND request_id=?",(tenant,user,request_id)).fetchone()
        if old and old['slot_id']==sid:return {'id':old['id'],'state':old['state']}
        fail(409,'예약 가능한 시간이 아닙니다.')
    return {'id':bid,'state':'reserved'}

def transition(db,tenant,user,bid,state,now):
    if state=='cancelled':
        row=db.execute("""UPDATE ls_bookings SET state='cancelled',updated_at=? WHERE tenant=? AND id=?
          AND state='reserved' AND (client_id=? OR lawyer_id=?)
          AND EXISTS(SELECT 1 FROM ls_slots s WHERE s.id=slot_id AND s.starts_at>?)
          RETURNING id""",(now,tenant,bid,user,user,now)).fetchone()
    elif state=='completed':
        row=db.execute("""UPDATE ls_bookings SET state='completed',updated_at=? WHERE tenant=? AND id=?
          AND state='reserved' AND lawyer_id=?
          AND EXISTS(SELECT 1 FROM ls_slots s WHERE s.id=slot_id AND s.starts_at+s.duration*60<=?)
          RETURNING id""",(now,tenant,bid,user,now)).fetchone()
    else:fail(422,'지원하지 않는 변경입니다.')
    if not row:fail(409,'변경 가능한 예약이 아닙니다.')
    return {'id':bid,'state':state}

def review(db,tenant,user,bid,rating,now):
    if not 1<=rating<=5:fail(422,'별점 범위를 확인하세요.')
    row=db.execute("""INSERT INTO ls_reviews(booking_id,tenant,client_id,rating,created_at,status)
        SELECT id,tenant,client_id,?,?,'pending' FROM ls_bookings
        WHERE tenant=? AND id=? AND client_id=? AND state='completed'
        ON CONFLICT DO NOTHING RETURNING booking_id""",(rating,now,tenant,bid,user)).fetchone()
    if not row:fail(409,'완료된 본인 상담만 1회 평가할 수 있습니다.')
    return {'status':'pending','public':False}

class EnrollIn(BaseModel):
    profile_id: str=Field(min_length=1,max_length=80)
    consent: Literal[True]

class ApproveIn(BaseModel):
    approved: bool

class SlotIn(BaseModel):
    profile_id: str=Field(min_length=1,max_length=80)
    starts_at: int
    method: Literal['phone','video','visit']

class ReserveIn(BaseModel):
    profile_id: str=Field(min_length=1,max_length=80)
    slot_id: str=Field(pattern=r'^[0-9a-f]{32}$')
    request_id: str=Field(pattern=r'^[0-9a-f]{32}$')

class ReviewIn(BaseModel):
    rating: int=Field(ge=1,le=5)

def register(app,g):
    db_dep=g['database']; auth=g['current_user']; csrf=g['csrf']; tenant=g['DEFAULT_TENANT']
    def gate(response:Response):
        response.headers['Cache-Control']='private, no-store'
        if not enabled():fail(503,'무료 상담 파일럿 미개통')
    def actor(user):
        if user['tenant']!=tenant:fail(403,'허용되지 않은 서비스 계정입니다.')
        return user['id']
    def now():return int(time.time())
    @app.get('/api/lawsearch/pilot/status')
    def status(response:Response):
        response.headers['Cache-Control']='private, no-store'
        return {'enabled':enabled(),'payment_enabled':False,'review_public':False}
    @app.get('/api/lawsearch/pilot/partner',dependencies=[Depends(gate)])
    def partner_workspace(user=Depends(auth),db=Depends(db_dep)):
        uid=actor(user)
        rows=db.execute("""SELECT p.id,p.title FROM posts p
          JOIN boards b ON b.id=p.board_id AND b.tenant=p.tenant AND b.product='pan' AND b.deleted_at IS NULL
          JOIN lawyer_verifications v ON v.user_id=p.author_id AND v.tenant=p.tenant
          WHERE p.tenant=? AND p.author_id=? AND p.product='pan' AND p.kind='profile'
          AND p.status='published' AND p.visibility='public' AND p.deleted_at IS NULL
          AND v.status='approved' AND v.checked_at IS NOT NULL AND v.checked_by IS NOT NULL
          ORDER BY p.updated_at DESC LIMIT 60""",(tenant,uid)).fetchall()
        e=db.execute("SELECT profile_id,status FROM ls_enrollments WHERE tenant=? AND lawyer_id=?",(tenant,uid)).fetchone()
        return {'profiles':[dict(x) for x in rows],'enrollment':dict(e) if e else None,'is_admin':user['role']=='admin'}

    @app.get('/api/lawsearch/pilot/admin/enrollments',dependencies=[Depends(gate)])
    def pending_enrollments(user=Depends(auth),db=Depends(db_dep)):
        actor(user);g['require_admin'](user)
        rows=db.execute("""SELECT e.profile_id,e.status,e.consent_at,p.title
          FROM ls_enrollments e JOIN posts p ON p.id=e.profile_id AND p.tenant=e.tenant
          WHERE e.tenant=? AND e.status='pending' AND p.deleted_at IS NULL
          AND p.status='published' AND p.visibility='public'
          ORDER BY e.consent_at LIMIT 100""",(tenant,)).fetchall()
        return {'items':[dict(x) for x in rows]}

    @app.get('/api/lawsearch/pilot/partner/slots',dependencies=[Depends(gate)])
    def partner_slots(user=Depends(auth),db=Depends(db_dep)):
        uid=actor(user)
        rows=db.execute("""SELECT s.id,s.starts_at,s.method,s.duration,s.state,
          CASE WHEN EXISTS(SELECT 1 FROM ls_bookings b WHERE b.slot_id=s.id AND b.state='reserved') THEN 'reserved'
               WHEN EXISTS(SELECT 1 FROM ls_bookings b WHERE b.slot_id=s.id AND b.state='completed') THEN 'completed'
               ELSE 'available' END AS booking_state
          FROM ls_slots s WHERE s.tenant=? AND s.lawyer_id=? ORDER BY s.starts_at DESC LIMIT 100""",
          (tenant,uid)).fetchall()
        return {'items':[dict(x) for x in rows]}

    @app.post('/api/lawsearch/pilot/enroll',dependencies=[Depends(gate)])
    def enrollment(body:EnrollIn,user=Depends(csrf),db=Depends(db_dep)):
        return submit(db,tenant,actor(user),body.profile_id,now())
    @app.patch('/api/lawsearch/pilot/enroll/{pid}',dependencies=[Depends(gate)])
    def approval(pid:str,body:ApproveIn,user=Depends(csrf),db=Depends(db_dep)):
        uid=actor(user);g['require_admin'](user)
        return approve(db,tenant,uid,pid,body.approved,now())
    @app.post('/api/lawsearch/pilot/slots',dependencies=[Depends(gate)])
    def create_slot(body:SlotIn,user=Depends(csrf),db=Depends(db_dep)):
        return add_slot(db,tenant,actor(user),body.profile_id,body.starts_at,body.method,now())
    @app.get('/api/lawsearch/pilot/slots/{pid}',dependencies=[Depends(gate)])
    def list_slots(pid:str,db=Depends(db_dep)):
        return {'items':slots(db,tenant,pid,now())}
    @app.post('/api/lawsearch/pilot/bookings',dependencies=[Depends(gate)])
    def booking(body:ReserveIn,user=Depends(csrf),db=Depends(db_dep)):
        return reserve(db,tenant,actor(user),body.profile_id,body.slot_id,body.request_id,now())
    @app.get('/api/lawsearch/pilot/bookings',dependencies=[Depends(gate)])
    def my_bookings(user=Depends(auth),db=Depends(db_dep)):
        uid=actor(user)
        rows=db.execute("""SELECT b.id,b.state,s.starts_at,s.duration,s.method,
            CASE WHEN b.client_id=? THEN 'client' ELSE 'lawyer' END AS viewer_role
            FROM ls_bookings b JOIN ls_slots s ON s.id=b.slot_id AND s.tenant=b.tenant
            WHERE b.tenant=? AND (b.client_id=? OR b.lawyer_id=?) ORDER BY s.starts_at DESC LIMIT 100""",
            (uid,tenant,uid,uid)).fetchall()
        return {'items':[dict(x) for x in rows]}
    @app.post('/api/lawsearch/pilot/bookings/{bid}/cancel',dependencies=[Depends(gate)])
    def cancel(bid:str,user=Depends(csrf),db=Depends(db_dep)):
        return transition(db,tenant,actor(user),bid,'cancelled',now())
    @app.post('/api/lawsearch/pilot/bookings/{bid}/complete',dependencies=[Depends(gate)])
    def complete(bid:str,user=Depends(csrf),db=Depends(db_dep)):
        return transition(db,tenant,actor(user),bid,'completed',now())
    @app.post('/api/lawsearch/pilot/bookings/{bid}/review',dependencies=[Depends(gate)])
    def rating(bid:str,body:ReviewIn,user=Depends(csrf),db=Depends(db_dep)):
        return review(db,tenant,actor(user),bid,body.rating,now())
