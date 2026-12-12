import sqlite3
from pathlib import Path
import pytest
from fastapi import HTTPException
import lawsearch_publication as p
ROOT=Path(__file__).resolve().parents[1]
def test_case_review_and_tenant():
    db=sqlite3.connect(':memory:');db.row_factory=sqlite3.Row
    db.executescript("CREATE TABLE users(id TEXT PRIMARY KEY);CREATE TABLE ls_reviews(booking_id TEXT PRIMARY KEY);")
    db.executescript((ROOT/'migrations/lawsearch_publication_review.sql').read_text())
    data=p.CaseIn(title='Synthetic case title',summary='Synthetic editorial test only, not real case.',source_url='https://www.law.go.kr/test',evidence_ref='qa-evidence',verified_public_source_and_deidentified=True)
    cid=p.submit_case(db,'t','author',data,1)['id']
    assert p.public_cases(db,'t')==[]
    with pytest.raises(HTTPException):p.decide_case(db,'t','author',cid,True,2)
    with pytest.raises(HTTPException):p.decide_case(db,'other','reviewer',cid,True,2)
    p.decide_case(db,'t','reviewer',cid,True,2)
    assert p.public_cases(db,'t')[0]['id']==cid
    assert 'evidence_ref' not in p.public_cases(db,'t')[0]
    assert p.public_cases(db,'other')==[]
    with pytest.raises(HTTPException):p.submit_case(db,'t','author',data.model_copy(update={'source_url':'https://law.go.kr.evil.invalid/test'}),1)
def test_review_consent_and_withdraw():
    db=sqlite3.connect(':memory:');db.row_factory=sqlite3.Row
    db.executescript("""CREATE TABLE users(id TEXT PRIMARY KEY);CREATE TABLE ls_reviews(booking_id TEXT PRIMARY KEY,tenant,client_id,rating);
    CREATE TABLE ls_bookings(id,tenant,client_id,lawyer_id,state);
    INSERT INTO ls_reviews VALUES('b','t','client',4);INSERT INTO ls_bookings VALUES('b','t','client','law','completed');""")
    db.executescript((ROOT/'migrations/lawsearch_publication_review.sql').read_text())
    with pytest.raises(HTTPException):p.consent(db,'t','other','b',True,1)
    assert p.consent(db,'t','client','b',True,1)['state']=='pending'
    with pytest.raises(HTTPException):p.decide_review(db,'t','law','b',True,2)
    assert p.decide_review(db,'t','staff','b',True,2)['state']=='approved'
    assert p.consent(db,'t','client','b',False,3)['state']=='withdrawn'
    with pytest.raises(HTTPException):p.decide_review(db,'t','staff','b',True,4)
