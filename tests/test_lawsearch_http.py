"""Real FastAPI routes + actual session/CSRF + synthetic local SQLite only."""
import time
from pathlib import Path
from fastapi.testclient import TestClient
import app as a
import db_engine
import lawsearch_booking as booking

ROOT=Path(__file__).resolve().parents[1]
PW='Synthetic-QA-only-2026!'

def test_pilot_authenticated_workflow(tmp_path,monkeypatch):
    assert not a.USE_POSTGRES and not db_engine.USE_POSTGRES, "never run on remote DB"
    monkeypatch.setattr(a,'DB_FILE',tmp_path/'pilot-http.db')
    monkeypatch.setattr(a,'FILES',tmp_path/'uploads')
    monkeypatch.delenv('LAWYGO_BOOTSTRAP_EMAIL',raising=False)
    monkeypatch.delenv('LAWYGO_BOOTSTRAP_PASSWORD',raising=False)
    monkeypatch.setenv('LAWYGO_SECURE_COOKIES','0')
    monkeypatch.setenv('LAWYGO_LAWSEARCH_DIRECTORY_ENABLED','1')
    monkeypatch.setenv('LAWYGO_LAWSEARCH_FREE_PILOT_ENABLED','0')
    t=a.DEFAULT_TENANT
    now=int(time.time())
    start=((now+7200)//1800)*1800
    with TestClient(a.app) as root:
        assert root.get('/api/lawsearch/pilot/status').json()['enabled'] is False
        assert root.get('/api/lawsearch/pilot/slots/qa-profile').status_code==503
        with a.connect() as db:
            for migration in ('lawsearch_free_pilot.sql','lawsearch_gateway_redemption.sql','lawsearch_publication_review.sql'):
                db.executescript((ROOT/'migrations'/migration).read_text())
            ph=a.PH.hash(PW)
            for uid,role,tenant in [('law','contributor',t),('staff','admin',t),('client','viewer',t),('other','viewer',t),('foreign','viewer',t+'-foreign')]:
                db.execute('INSERT INTO users(id,tenant,email,password_hash,display_name,role,created_at) VALUES(?,?,?,?,?,?,?)',(uid,tenant,uid+'@qa.invalid',ph,'Synthetic '+uid,role,a.now()))
            board=db.execute("SELECT id FROM boards WHERE tenant=? AND product='pan' LIMIT 1",(t,)).fetchone()['id']
            db.execute("""INSERT INTO posts(id,tenant,board_id,product,kind,title,body,summary,author_id,status,visibility,created_at,updated_at)
              VALUES(?,?,?,'pan','profile','Synthetic profile','QA only','QA only','law','published','public',?,?)""",('qa-profile',t,board,a.now(),a.now()))
        monkeypatch.setenv('LAWYGO_LAWSEARCH_FREE_PILOT_ENABLED','1')
        clients={}
        for uid in ('law','staff','client','other','foreign'):
            c=TestClient(a.app)
            tenant=t+'-foreign' if uid=='foreign' else t
            assert c.post('/api/auth/login',json={'email':uid+'@qa.invalid','password':PW,'tenant':tenant}).status_code==200
            clients[uid]=c
        def call(uid,method,path,body=None,csrf=True):
            c=clients[uid];headers={}
            if csrf:headers['X-CSRF-Token']=c.cookies.get(a.CSRF_COOKIE)
            return c.request(method,path,json=body,headers=headers)
        p='/api/lawsearch/pilot'
        assert root.get(p+'/bookings').status_code==401
        assert root.get(p+'/notifications').status_code==401
        assert call('foreign','GET',p+'/partner').status_code==403
        assert call('law','POST',p+'/enroll',{'profile_id':'qa-profile','consent':True}).status_code==403
        assert call('law','POST','/api/pan/verification',{'professional_number':'SYNTHETIC-QA'}).status_code==200
        assert call('staff','PATCH','/api/pan/verification/law',{'approved':True}).status_code==200
        assert call('law','GET',p+'/partner').json()['profiles'][0]['id']=='qa-profile'
        assert call('law','POST',p+'/enroll',{'profile_id':'qa-profile','consent':True},False).status_code==403
        assert call('law','POST',p+'/enroll',{'profile_id':'qa-profile','consent':True}).json()['status']=='pending'
        assert call('client','GET',p+'/admin/enrollments').status_code==403
        assert call('staff','GET',p+'/admin/enrollments').json()['items'][0]['profile_id']=='qa-profile'
        assert call('staff','PATCH',p+'/enroll/qa-profile',{'approved':True}).json()['status']=='approved'
        assert call('law','GET',p+'/partner').json()['enrollment']['status']=='approved'
        r=call('law','POST',p+'/slots',{'profile_id':'qa-profile','starts_at':start,'method':'visit'})
        assert r.status_code==200,r.text
        sid=r.json()['id']
        assert call('law','GET',p+'/partner/slots').json()['items'][0]['booking_state']=='available'
        data={'profile_id':'qa-profile','slot_id':sid,'request_id':'a'*32}
        r=call('client','POST',p+'/bookings',data);assert r.status_code==200,r.text
        bid=r.json()['id']
        assert call('client','POST',p+'/bookings',data).json()['id']==bid
        assert call('other','POST',p+'/bookings',{**data,'request_id':'b'*32}).status_code==409
        assert call('other','GET',p+'/bookings').json()['items']==[]
        assert call('other','GET',p+'/notifications').json()['items']==[]
        assert call('client','GET',p+'/notifications').json()['items'][0]['booking_id']==bid
        assert call('other','POST',p+'/bookings/'+bid+'/handoff',{}).status_code==404
        assert call('other','POST',p+'/bookings/'+bid+'/cancel',{}).status_code==409
        assert call('law','GET',p+'/partner/slots').json()['items'][0]['booking_state']=='reserved'
        assert call('law','POST',p+'/bookings/'+bid+'/complete',{}).status_code==409
        assert call('client','POST',p+'/bookings/'+bid+'/review',{'rating':5}).status_code==409
        assert call('client','POST',p+'/bookings/'+bid+'/cancel',{}).json()['state']=='cancelled'
        r=call('other','POST',p+'/bookings',{**data,'request_id':'b'*32});assert r.status_code==200,r.text
        bid2=r.json()['id']
        monkeypatch.setattr(booking.time,'time',lambda: start+1800)
        assert call('law','POST',p+'/bookings/'+bid2+'/complete',{}).json()['state']=='completed'
        assert call('other','POST',p+'/bookings/'+bid2+'/review',{'rating':4}).json()=={'status':'pending','public':False}
        assert call('other','POST',p+'/bookings/'+bid2+'/review',{'rating':4}).status_code==409
        assert call('law','GET',p+'/partner/slots').json()['items'][0]['booking_state']=='completed'
        assert root.get(p+'/status').json()['review_public'] is False
        assert root.get(p+'/status').json()['payment_enabled'] is False
        # Synthetic gateway, real HTTP authorization, no media transport.
        import lawsearch_handoff as handoff
        monkeypatch.setenv('LAWYGO_LS_GATEWAY_ENABLED','1')
        monkeypatch.setenv('LAWYGO_LS_GATEWAY_URL','https://gateway.example.invalid/lawsearch/join')
        monkeypatch.setenv('LAWYGO_LS_GATEWAY_KEY','x'*32)
        monkeypatch.setenv('LAWYGO_LS_GATEWAY_BACKEND_SECRET','y'*32)
        online=start+7200
        r=call('law','POST',p+'/slots',{'profile_id':'qa-profile','starts_at':online,'method':'video'})
        assert r.status_code==200,r.text
        r=call('client','POST',p+'/bookings',{'profile_id':'qa-profile','slot_id':r.json()['id'],'request_id':'c'*32})
        assert r.status_code==200,r.text
        bid3=r.json()['id']
        assert call('client','POST',p+'/bookings/'+bid3+'/handoff',{}).status_code==409
        monkeypatch.setattr(booking.time,'time',lambda: online-300)
        assert call('other','POST',p+'/bookings/'+bid3+'/handoff',{}).status_code==404
        assert call('client','POST',p+'/bookings/'+bid3+'/handoff',{},False).status_code==403
        r=call('client','POST',p+'/bookings/'+bid3+'/handoff',{})
        assert r.status_code==200,r.text
        assert r.headers['cache-control']=='private, no-store'
        assertion=r.json()['assertion']; body={'assertion':assertion}
        gw='/api/lawsearch/gateway'
        header={'Authorization':'Bearer '+'y'*32}
        assert root.post(gw+'/redeem',json=body).status_code==401
        assert root.post(gw+'/redeem',json=body,headers={'Authorization':'Bearer '+'x'*32}).status_code==401
        assert root.post(gw+'/heartbeat',json=body,headers=header).status_code==409
        r=root.post(gw+'/redeem',json=body,headers=header)
        assert r.status_code==200,r.text
        assert r.json()['lease_until']==online-285 and r.json()['role']=='client'
        assert root.post(gw+'/redeem',json=body,headers=header).status_code==409
        assert root.post(gw+'/heartbeat',json=body,headers=header).status_code==200
        assert call('client','POST',p+'/bookings/'+bid3+'/cancel',{}).status_code==200
        assert root.post(gw+'/heartbeat',json=body,headers=header).status_code==404
        # Completed review: consent, independent moderation, withdrawal.
        assert call('client','POST',p+'/bookings/'+bid2+'/review-consent',{'allow':True}).status_code==404
        assert call('other','POST',p+'/bookings/'+bid2+'/review-consent',{'allow':True}).json()['state']=='pending'
        assert call('client','GET',p+'/admin/publication').status_code==403
        assert call('staff','GET',p+'/admin/publication').json()['reviews'][0]['booking_id']==bid2
        assert call('staff','PATCH',p+'/admin/reviews/'+bid2,{'approved':True}).json()['state']=='approved'
        assert root.get('/api/lawsearch/archive').json()=={'enabled':False,'items':[]}
        assert call('other','POST',p+'/bookings/'+bid2+'/review-consent',{'allow':False}).json()['state']=='withdrawn'
        for c in clients.values():c.close()
