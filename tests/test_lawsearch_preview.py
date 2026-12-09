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
    assert "'directory_enabled': False" in app
    assert "'wiki_publication_enabled': False" in app
    assert "'payment_enabled': False" in app
    assert app.index("def lawsearch_home")<app.index("def product_page")
    data=(ROOT/'static/lawsearch/booking.html').read_text(encoding='utf-8')
    assert 'disabled>예약·결제 미개통' in data
    assert '/p/lawsearch' not in (ROOT/'seo_discovery.py').read_text(encoding='utf-8')
