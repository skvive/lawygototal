from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
B=ROOT/'static/b2c'
def test_b2c_pages():
    pages=list((B/'topics').glob('*.html'))
    assert len(pages)==25
    for p in pages+[B/'tools.html']:
        h=p.read_text(encoding='utf-8')
        assert 'noindex,nofollow' in h
        for t in re.findall(r'(?:href|src)="(/static/b2c/[^"]+)"',h):
            assert (ROOT/t.lstrip('/')).is_file(),t
def test_existing_home_preserved():
    h=(ROOT/'static/index.html').read_text(encoding='utf-8')
    for k in ['newsletterSignup','newsletterEmail','newsletterConsent','lawygo-home-feed-v8.js','brand-home.js','brand-unified-v7.js','/journal','/p/wiki','/p/note','/p/pan','/pro','/dashboard','lg-customer']:
        assert k in h
def test_tools():
    assert (B/'tools.html').read_text(encoding='utf-8').count('data-calc="')==30
    assert 'fetch(' not in (B/'tools.js').read_text(encoding='utf-8')

    assert '<form' not in (B/'tools.html').read_text(encoding='utf-8')
    assert len(list((B/'images').glob('*.webp')))==6
