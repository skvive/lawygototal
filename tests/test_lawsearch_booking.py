from pathlib import Path
import sqlite3
import pytest
from fastapi import HTTPException
import lawsearch_booking as b

NOW=1800000000
START=((NOW+7200)//1800)*1800
ROOT=Path(__file__).resolve().parents[1]

@pytest.fixture
def db():
    c=sqlite3.connect(':memory:')
    c.row_factory=sqlite3.Row
    c.executescript("""
      CREATE TABLE users(id TEXT PRIMARY KEY,tenant TEXT,display_name TEXT);
      CREATE TABLE posts(id TEXT PRIMARY KEY,tenant TEXT,board_id TEXT,author_id TEXT,product TEXT,kind TEXT,status TEXT,visibility TEXT,deleted_at TEXT);
      CREATE TABLE boards(id TEXT PRIMARY KEY,tenant TEXT,product TEXT,deleted_at TEXT);
      CREATE TABLE lawyer_verifications(user_id TEXT,tenant TEXT,status TEXT,checked_at TEXT,checked_by TEXT);
      INSERT INTO users VALUES ('law','t','Law'),('client','t','Client'),('other','t','Other'),('staff','t','Staff');
      INSERT INTO boards VALUES ('pan','t','pan',NULL);
      INSERT INTO posts VALUES ('p','t','pan','law','pan','profile','published','public',NULL);
      INSERT INTO lawyer_verifications VALUES ('law','t','approved','date','staff');
    """)
    c.executescript((ROOT/'migrations/lawsearch_free_pilot.sql').read_text())
    yield c
    c.close()

def error(code,fn,*args):
    with pytest.raises(HTTPException) as exc:fn(*args)
    assert exc.value.status_code==code

def enroll(db):
    assert b.submit(db,'t','law','p',NOW)['status']=='pending'
    assert b.approve(db,'t','staff','p',True,NOW)['status']=='approved'

def slot(db):
    enroll(db)
    return b.add_slot(db,'t','law','p',START,'visit',NOW)['id']

def test_off_by_default(monkeypatch):
    monkeypatch.delenv('LAWYGO_LAWSEARCH_FREE_PILOT_ENABLED',raising=False)
    monkeypatch.setenv('LAWYGO_LAWSEARCH_DIRECTORY_ENABLED','1')
    assert not b.enabled()
    monkeypatch.setenv('LAWYGO_LAWSEARCH_FREE_PILOT_ENABLED','1')
    assert b.enabled()
    monkeypatch.setenv('LAWYGO_LAWSEARCH_DIRECTORY_ENABLED','0')
    assert not b.enabled()

def test_consent_and_approval(db):
    error(403,b.submit,db,'t','client','p',NOW)
    b.submit(db,'t','law','p',NOW)
    error(403,b.add_slot,db,'t','law','p',START,'phone',NOW)
    error(403,b.approve,db,'t','law','p',True,NOW)
    b.approve(db,'t','staff','p',True,NOW)
    error(409,b.submit,db,'t','law','p',NOW)

def test_slots_and_revoke(db):
    sid=slot(db)
    error(409,b.add_slot,db,'t','law','p',START,'phone',NOW)
    error(422,b.add_slot,db,'t','law','p',START+1,'phone',NOW)
    assert [r['id'] for r in b.slots(db,'t','p',NOW)]==[sid]
    assert b.slots(db,'other','p',NOW)==[]
    db.execute("UPDATE lawyer_verifications SET status='rejected'")
    assert b.slots(db,'t','p',NOW)==[]
    error(403,b.reserve,db,'t','client','p',sid,'a'*32,NOW)

def test_reserve_idempotency_and_cancel(db):
    sid=slot(db)
    r=b.reserve(db,'t','client','p',sid,'a'*32,NOW)
    assert b.reserve(db,'t','client','p',sid,'a'*32,NOW)==r
    error(409,b.reserve,db,'t','other','p',sid,'b'*32,NOW)
    error(403,b.reserve,db,'t','law','p',sid,'c'*32,NOW)
    error(409,b.transition,db,'other','client',r['id'],'cancelled',NOW)
    error(409,b.transition,db,'t','other',r['id'],'cancelled',NOW)
    assert b.slots(db,'t','p',NOW)==[]
    b.transition(db,'t','client',r['id'],'cancelled',NOW)
    assert b.reserve(db,'t','other','p',sid,'b'*32,NOW)['state']=='reserved'

def test_complete_and_review(db):
    sid=slot(db)
    r=b.reserve(db,'t','client','p',sid,'a'*32,NOW)
    bid=r['id']
    error(409,b.review,db,'t','client',bid,5,NOW)
    error(409,b.transition,db,'t','law',bid,'completed',START)
    error(409,b.transition,db,'t','client',bid,'completed',START+1800)
    b.transition(db,'t','law',bid,'completed',START+1800)
    error(409,b.review,db,'t','other',bid,5,START+1800)
    assert b.review(db,'t','client',bid,4,START+1800)=={'status':'pending','public':False}
    error(409,b.review,db,'t','client',bid,5,START+1801)
