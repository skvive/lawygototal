"""Guard CDN-first routing and prevent regression to serialized public RSS.
No external requests or production database mutations.
"""
from __future__ import annotations

import asyncio
import json
from pathlib import Path

import journal_feed

ROOT=Path(__file__).resolve().parents[1]

PUBLIC={
  "/":"index.html","/journal":"journal.html","/channel":"channel.html",
  "/pro":"pro.html","/pricing":"pricing.html","/payment":"payment.html",
  "/partnership":"partnership.html","/strategy":"strategy.html",
  "/dashboard":"dashboard.html","/p/wiki":"wiki.html",
  "/p/pan":"pan.html","/p/note":"note.html","/p/channel":"product.html",
}

def test_static_public_routes_avoid_function_startup():
    cfg=json.loads((ROOT/"vercel.json").read_text(encoding="utf-8"))
    # Neon production lives in ap-southeast-1; keep API functions in sin1 to avoid cross-ocean DB roundtrips.
    assert cfg.get("regions")==["sin1"]
    assert "functions" not in cfg, "legacy builds cannot coexist with functions configuration"
    routes=cfg["routes"]
    resolved={r["src"]:r["dest"] for r in routes}
    for path,source in PUBLIC.items():
        assert resolved[path]=="/static/"+source
        assert (ROOT/"static"/source).exists()
    assert routes[0]["src"]==r"^/robots\.txt$"
    assert routes[0]["dest"]=="/static/robots.txt"
    assert routes[1]["src"]==r"^/sitemap\.xml$"
    assert routes[1]["dest"]=="/static/sitemap.xml"
    static_route=next((r for r in routes if r["src"]=="/static/(.*)"),None)
    assert static_route is not None and routes.index(static_route)==2
    assert routes[-2]=={"src":"/api/(.*)","dest":"app.py"}
    assert routes[-1]=={"src":"/(.*)","dest":"app.py"}
    assert all(r.get("headers",{}).get("Cache-Control","").startswith("private, no-store") for r in routes if r["src"] in PUBLIC)
    assert all("no-store" in r.get("headers",{}).get("Cache-Control","") for r in routes if r["src"] in PUBLIC)
    current_release=json.loads((ROOT/"static/design-release.json").read_text(encoding="utf-8"))["release"]
    assert all(r.get("headers",{}).get("X-Lawygo-Design-Release") == current_release for r in routes if r["src"] in PUBLIC)
    assert "s-maxage=0" in static_route["headers"]["Cache-Control"]

def test_journal_sources_are_bounded_and_parallel(monkeypatch):
    journal_feed._CACHE.update(at=0.0,items=[])
    concurrent=0
    peak=0
    calls=0
    async def stub(_client,meta):
        nonlocal concurrent,peak,calls
        calls+=1
        concurrent+=1
        peak=max(peak,concurrent)
        await asyncio.sleep(.035)
        concurrent-=1
        return [{"title":meta["source"]+meta["desk"],"region":meta["region"],"source":meta["source"]}]
    monkeypatch.setattr(journal_feed,"_fetch_one",stub)
    results=asyncio.run(journal_feed.load_wire_items())
    assert peak>=2,"RSS must load concurrently to avoid N × timeout"
    assert calls==len(journal_feed.FEEDS)
    assert len(results)==len(journal_feed.FEEDS)
    assert asyncio.run(journal_feed.load_wire_items())==results
    assert calls==len(journal_feed.FEEDS),"Warm cache should avoid all upstream calls"

def test_journal_empty_feed_is_cached_for_short_period(monkeypatch):
    journal_feed._CACHE.update(at=0.0,items=[])
    count=0
    async def empty(_client,meta):
        nonlocal count
        count+=1
        return []
    monkeypatch.setattr(journal_feed,"_fetch_one",empty)
    assert asyncio.run(journal_feed.load_wire_items())==[]
    assert asyncio.run(journal_feed.load_wire_items())==[]
    assert count==len(journal_feed.FEEDS)

def test_hero_preload_matches_final_background():
    import re
    home=(ROOT/"static/index.html").read_text(encoding="utf-8")
    css=(ROOT/"static/lawygo-editorial-portal-v8.css").read_text(encoding="utf-8")
    match=re.search(r'<link\s+rel="preload"\s+as="image"\s+href="(/static/[^"]+\.webp)"',home)
    assert match is not None, "current editorial hero must preload its real asset"
    hero=match.group(1)
    assert hero in css, "hero preload and rendered CSS background must match"
    asset=ROOT/hero.lstrip("/")
    assert asset.is_file(), "hero preload asset must exist"
    assert 1000 < asset.stat().st_size < 150*1024, "compressed hero budget must be respected"

def test_no_cdn_cache_for_authenticated_apis():
    cfg=json.loads((ROOT/"vercel.json").read_text(encoding="utf-8"))
    assert cfg["routes"][-2]["src"]=="/api/(.*)"
    for r in cfg["routes"]:
        if r["src"].startswith("/api/"):
            assert "s-maxage" not in r.get("headers",{}).get("Cache-Control","")
    import inspect,app
    src=inspect.getsource(app.journal_feed_api)
    assert 'response.headers["Cache-Control"]' in src
    assert "p.visibility='public'" in src
