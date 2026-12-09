"""LAWYGO 2026 delivery acceptance — responsive media and safe empty states."""
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
PUBLIC = [
    "static/index.html","static/journal.html","static/wiki.html","static/note.html",
    "static/pan.html","static/pro.html","static/channel.html","static/pricing.html",
    "static/partnership.html","static/payment.html","static/strategy.html",
    "static/product.html",
]

def read(path):
    return (ROOT / path).read_text(encoding="utf-8")

def test_delivery_styles_and_images_exist_on_all_pages():
    for page in PUBLIC:
        html=read(page)
        assert '<main' in html,page
        assert '<meta name="viewport"' in html,page
        assert 'rel="canonical"' in html,page
        # Old and new editorial pages use different but versioned CSS bundles.
        css_refs=re.findall(r'<link[^>]+rel="stylesheet"[^>]+href="(/static/[^"?]+\.css(?:\?[^"]+)?)"',html,re.I)
        assert css_refs,page
        for ref in css_refs:
            assert "?v=" in ref, (page,ref)
            assert (ROOT/ref.split("?",1)[0].lstrip("/")).is_file(),(page,ref)
        for src in re.findall(r'<img\b[^>]*\bsrc=["\'](/static/[^"\']+)["\']',html,re.I):
            assert (ROOT/src.split("?",1)[0].lstrip("/")).is_file(),(page,src)
    css=read("static/lawygo-delivery-20261103.css")
    for required in ("height:152px!important","aspect-ratio:5/3!important",
                     "min-height:44px","@media(max-width:480px)",
                     "prefers-reduced-motion:reduce","lyd-feed-empty"):
        assert required in css


def test_home_has_real_editorial_hero_and_clickable_services():
    html=read("static/index.html")
    hero="/static/img/design/lawygo-journal-courthouse-hero-20261121.webp"
    assert hero in html
    assert (ROOT/hero.lstrip("/")).is_file()
    for path in ("/journal","/p/wiki","/p/pan","/p/note","/pro"):
        assert f'href="{path}"' in html or f'href="{path}?view=search"' in html
    assert "모든 기사의 법령·판례 적용 여부는 원문과 기준일" in html


def test_journal_empty_feed_is_truthful_and_rss_safe():
    js=read("static/journal-editorial-live.js")
    assert "journal-wire-kr" in js and "journal-wire-us" in js
    assert "function safeJournalUrl(" in js
    assert "protocol==='https:'" in js, "reject non-HTTPS source URLs"
    assert "root.replaceChildren()" in js
    assert "if(!items.length){root.hidden=true;return}" in js
    assert "document.createElement" in js and "textContent" in js
    assert "innerHTML" not in js, "untrusted news items must use DOM nodes"
    assert 'a.rel=' in js and "noopener noreferrer" in js
    assert "피드를 불러오지 못했습니다" in js


def test_wiki_no_results_are_visual_but_no_private_docs():
    js=read("static/wiki-page.js")
    assert "function wikiEmptyState(" in js
    assert "공개 승인된" in js
    assert '"/static/img/wiki.webp"' in js
    assert "privateCase" not in js

def test_pro_link_opens_external_system_separately():
    html=read("static/pro.html")
    assert "https://www.lawygo.com/" in html or "https://lawygo.com" in html
    assert 'target="_blank" rel="noopener noreferrer"' in html

def test_pan_discovery_not_fake_live_when_keys_missing():
    html=read("static/pan.html")
    js=read("static/pan-platform.js")
    assert "pan-more-posts" in html and "pan-published-v2-20261108.js" in html
    assert "실제 게시물" in js or "연결된" in js
    assert "showSourceEmpty" in js
