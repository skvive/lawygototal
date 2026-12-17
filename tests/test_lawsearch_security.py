import base64,json,hmac,hashlib,sqlite3
from pathlib import Path
import pytest
from fastapi import HTTPException
import lawsearch_handoff as h
import lawsearch_payment_guard as pay
ROOT=Path(__file__).resolve().parents[1]

def test_payment_signature_amount_and_replay():
    key=b'x'*32
    e=dict(event_id='test-event',payment_id='test-pay',merchant_id='test-merchant',amount=25000,currency='KRW',state='paid')
    raw=json.dumps(e).encode()
    sig=hmac.new(key,b'1000.'+raw,hashlib.sha256).hexdigest()
    assert pay.verify_event(raw,sig,1000,key,1000)==e
    assert pay.verify_event(raw+b' ',sig,1000,key,1000) is None
    assert pay.verify_event(raw,sig,1000,key,1301) is None
    order={**e,'state':'pending'}
    assert pay.reconcile(e,order,set())=='paid'
    assert pay.reconcile(e,order,{'test-event'})=='duplicate'
    assert pay.reconcile(e,{**order,'amount':1},set())=='reject'
    assert pay.reconcile(e,{**order,'state':'refunded'},set())=='reject'
    assert pay.reconcile({**e,'state':'refunded'}, {**order,'state':'paid'},set())=='refunded'

def test_gateway_fail_closed_and_signed_scope(monkeypatch):
    monkeypatch.delenv('LAWYGO_LS_GATEWAY_ENABLED',raising=False)
    assert h.config() is None
    monkeypatch.setenv('LAWYGO_LS_GATEWAY_ENABLED','1')
    monkeypatch.setenv('LAWYGO_LS_GATEWAY_KEY','x'*32)
    monkeypatch.setenv('LAWYGO_LS_GATEWAY_URL','http://example.invalid/lawsearch/join')
    assert h.config() is None
    monkeypatch.setenv('LAWYGO_LS_GATEWAY_URL','https://example.invalid/lawsearch/join')
    assert h.config()[0].startswith('https:')
    r={'id':'secret-booking','lawyer_id':'law','starts_at':1000,'duration':15,'method':'phone'}
    token=h.signed_claims(b'x'*32,'t','law',r,1850)
    p,s=token.split('.')
    assert hmac.compare_digest(base64.urlsafe_b64decode(s+'='*((-len(s))%4)),hmac.new(b'x'*32,p.encode(),hashlib.sha256).digest())
    x=json.loads(base64.urlsafe_b64decode(p+'='*((-len(p))%4)))
    assert x['exp']==1900 and x['role']=='lawyer' and x['mode']=='audio'
    assert 'secret-booking' not in json.dumps(x) and x['sub']!='law'

def test_notification_and_eligibility_tenant_scope():
    c=sqlite3.connect(':memory:');c.row_factory=sqlite3.Row
    c.executescript("""CREATE TABLE users(id TEXT PRIMARY KEY,tenant,display_name);
      CREATE TABLE boards(id TEXT PRIMARY KEY,tenant,product,deleted_at);
      CREATE TABLE posts(id TEXT PRIMARY KEY,tenant,board_id,author_id,product,kind,status,visibility,deleted_at);
      CREATE TABLE lawyer_verifications(user_id,tenant,status,checked_at,checked_by);
      INSERT INTO users VALUES('law','t','QA'),('client','t','QA');
      INSERT INTO boards VALUES('pan','t','pan',NULL);
      INSERT INTO posts VALUES('p','t','pan','law','pan','profile','published','public',NULL);
      INSERT INTO lawyer_verifications VALUES('law','t','approved','date','staff');""")
    c.executescript((ROOT/'migrations/lawsearch_free_pilot.sql').read_text())
    c.executescript("""INSERT INTO ls_enrollments VALUES('t','law','p','approved',1,'staff',1);
      INSERT INTO ls_slots VALUES('s','t','law',10000,'video',15,'open');
      INSERT INTO ls_bookings VALUES('b','t','s','client','law','r','reserved',1,1);""")
    assert h.notifications(c,'t','client',9500)[0]['event']=='join_window'
    assert h.notifications(c,'other','client',9500)==[]
    assert h.notifications(c,'t','outsider',9500)==[]
    assert h.eligible(c,'t','client','b',9500)['method']=='video'
    for tenant,user,now in [('other','client',9500),('t','outsider',9500),('t','client',9399),('t','client',10900)]:
        with pytest.raises(HTTPException):h.eligible(c,tenant,user,'b',now)
    c.execute("UPDATE ls_bookings SET state='cancelled'")
    with pytest.raises(HTTPException):h.eligible(c,'t','client','b',9500)

def test_gateway_redeem_replay_and_revocation():
    c=sqlite3.connect(':memory:');c.row_factory=sqlite3.Row
    c.executescript("""CREATE TABLE users(id TEXT PRIMARY KEY,tenant,display_name);
      CREATE TABLE boards(id TEXT PRIMARY KEY,tenant,product,deleted_at);
      CREATE TABLE posts(id TEXT PRIMARY KEY,tenant,board_id,author_id,product,kind,status,visibility,deleted_at);
      CREATE TABLE lawyer_verifications(user_id,tenant,status,checked_at,checked_by);
      INSERT INTO users VALUES('law','t','QA'),('client','t','QA');
      INSERT INTO boards VALUES('pan','t','pan',NULL);
      INSERT INTO posts VALUES('p','t','pan','law','pan','profile','published','public',NULL);
      INSERT INTO lawyer_verifications VALUES('law','t','approved','date','staff');""")
    for name in ('lawsearch_free_pilot.sql','lawsearch_gateway_redemption.sql'):
        c.executescript((ROOT/'migrations'/name).read_text())
    c.executescript("""INSERT INTO ls_enrollments VALUES('t','law','p','approved',1,'staff',1);
      INSERT INTO ls_slots VALUES('s','t','law',10000,'video',15,'open');
      INSERT INTO ls_bookings VALUES('b','t','s','client','law','r','reserved',1,1);""")
    key=b'x'*32;r=h.eligible(c,'t','client','b',9500)
    token=h.issue(c,key,'t','client',r,9500)
    with pytest.raises(HTTPException):h.redeem(c,key,'t',token,9500,True)
    with pytest.raises(HTTPException):h.redeem(c,key,'other',token,9500)
    with pytest.raises(HTTPException):h.redeem(c,key,'t',token+'a',9500)
    lease=h.redeem(c,key,'t',token,9500)
    assert lease['role']=='client' and lease['lease_until']==9515
    assert 'client'!=lease['sub'] and 'b'!=lease['room']
    with pytest.raises(HTTPException):h.redeem(c,key,'t',token,9501)
    assert h.redeem(c,key,'t',token,9601,True)['lease_until']==9616
    expired=h.issue(c,key,'t','client',r,9600)
    with pytest.raises(HTTPException):h.redeem(c,key,'t',expired,9660)
    c.execute("UPDATE ls_bookings SET state='cancelled'")
    with pytest.raises(HTTPException):h.redeem(c,key,'t',token,9602,True)
    c.close()
def test_gateway_backend_secret_distinct(monkeypatch):
    cfg=('https://example.invalid/lawsearch/join',b'x'*32)
    monkeypatch.setenv('LAWYGO_LS_GATEWAY_BACKEND_SECRET','x'*32)
    assert h.gateway_secret(cfg) is None
    monkeypatch.setenv('LAWYGO_LS_GATEWAY_BACKEND_SECRET','y'*32)
    assert h.gateway_secret(cfg)==b'y'*32

def test_reference_payment_persistence_and_rollback():
    c=sqlite3.connect(':memory:',isolation_level=None);c.row_factory=sqlite3.Row
    c.execute('PRAGMA foreign_keys=ON')
    c.executescript((ROOT/'migrations/lawsearch_payment_reference.sql').read_text())
    c.execute("INSERT INTO ls_payment_reference_orders VALUES('t','p','m',25000,'KRW','pending',1)")
    key=b'qa-only-secret-00000000000000000000'
    event=dict(event_id='e1',payment_id='p',merchant_id='m',amount=25000,currency='KRW',state='paid')
    def apply(e,tenant='t',sign=True):
        raw=json.dumps(e).encode()
        signature=hmac.new(key,b'1000.'+raw,hashlib.sha256).hexdigest() if sign else 'wrong'
        return pay.record_reference_event(c,tenant,raw,signature,1000,key,1000)
    assert apply(event,'other')=='reject'
    assert apply(event,sign=False)=='reject'
    assert apply({**event,'amount':25001})=='reject'
    assert apply({**event,'state':'refunded'})=='reject'
    assert c.execute('SELECT COUNT(*) FROM ls_payment_reference_events').fetchone()[0]==0
    assert apply(event)=='paid'
    assert apply(event)=='duplicate'
    assert apply({**event,'state':'refunded'})=='reject'
    assert apply({**event,'event_id':'e2'})=='reject'
    assert apply({**event,'event_id':'e3','state':'refunded'})=='refunded'
    assert c.execute('SELECT state FROM ls_payment_reference_orders').fetchone()[0]=='refunded'
    assert c.execute('SELECT COUNT(*) FROM ls_payment_reference_events').fetchone()[0]==2
    c.close()
