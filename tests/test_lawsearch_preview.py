from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
def test_lawsearch_pages():
    root=ROOT/'static/lawsearch'
    for name in ('index','lawyers','check','booking','archive','guides','partners'):
        data=(root/(name+'.html')).read_text(encoding='utf-8')
        assert 'noindex,nofollow' in data
        assert data.count('<h1>')==1
        for target in re.findall(r'(?:href|src)="(/static/[^"?]+)',data):
            assert (ROOT/target.lstrip('/')).is_file(),target
    assert (root/'images/consultation.webp').stat().st_size>1000
def test_no_unapproved_or_payment():
    app=(ROOT/'app.py').read_text(encoding='utf-8')
    assert "'directory_enabled': lawsearch_directory.enabled()" in app
    assert "'wiki_publication_enabled': False" in app
    assert "'payment_enabled': False" in app
    assert app.index("def lawsearch_home")<app.index("def product_page")
    data=(ROOT/'static/lawsearch/booking.html').read_text(encoding='utf-8')
    assert 'disabled>예약·결제 미개통' in data
    assert '/p/lawsearch' not in (ROOT/'seo_discovery.py').read_text(encoding='utf-8')

def test_directory_fail_closed_and_tenant_scope(monkeypatch):
    import sqlite3
    import lawsearch_directory as d
    monkeypatch.delenv("LAWYGO_LAWSEARCH_DIRECTORY_ENABLED", raising=False)
    assert not d.enabled()
    monkeypatch.setenv("LAWYGO_LAWSEARCH_DIRECTORY_ENABLED","true")
    assert not d.enabled()
    db=sqlite3.connect(":memory:")
    db.row_factory=sqlite3.Row
    db.executescript("""
    CREATE TABLE posts(id,tenant,board_id,product,kind,title,summary,author_id,status,visibility,deleted_at,updated_at);
    CREATE TABLE boards(id,tenant,product,deleted_at);
    CREATE TABLE users(id,tenant,display_name);
    CREATE TABLE lawyer_verifications(user_id,tenant,status,checked_at,checked_by);
    INSERT INTO boards VALUES('b','t','pan',NULL),('x','other','pan',NULL),('deleted','t','pan','y');
    INSERT INTO users VALUES('a','t','Test A'),('p','t','Test pending'),('o','other','Other'),('u','t','Unchecked');
    INSERT INTO lawyer_verifications VALUES('a','t','approved','2026-12-10','reviewer'),('p','t','pending',NULL,NULL),('o','other','approved','date','reviewer'),('u','t','approved',NULL,NULL);
    INSERT INTO posts VALUES
    ('visible','t','b','pan','profile','Title','Summary','a','published','public',NULL,'2026'),
    ('pending','t','b','pan','profile','No','No','p','published','public',NULL,'2026'),
    ('private','t','b','pan','profile','No','No','a','published','private',NULL,'2026'),
    ('draft','t','b','pan','profile','No','No','a','draft','public',NULL,'2026'),
    ('wrong_tenant','t','x','pan','profile','No','No','a','published','public',NULL,'2026'),
    ('deleted_board','t','deleted','pan','profile','No','No','a','published','public',NULL,'2026'),
    ('deleted_post','t','b','pan','profile','No','No','a','published','public','yes','2026'),
    ('unchecked','t','b','pan','profile','No','No','u','published','public',NULL,'2026'),
    ('wiki','t','b','wiki','profile','No','No','a','published','public',NULL,'2026'),
    ('other','other','x','pan','profile','No','No','o','published','public',NULL,'2026');
    """)
    rows=d.public_profiles(db,'t')
    assert [x['id'] for x in rows]==['visible']
    assert set(rows[0])=={'id','name','title','summary','lawygo_verified'}
    db.close()
