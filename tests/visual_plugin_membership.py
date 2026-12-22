"""Responsive UI fixture with real repository artwork, synthetic API responses."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"qa-plugin-output"
OUT.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=["--no-sandbox"])
    for w in (1440,768,390,320):
        page=browser.new_page(viewport={"width":w,"height":950})
        state={"signed":False}
        def route(r):
            path=r.request.url.split("lawygo.lexid.site",1)[-1]
            if path=="/plugin-membership":r.fulfill(path=ROOT/"static/plugin-membership.html",content_type="text/html")
            elif path=="/static/plugin-membership.js":r.fulfill(path=ROOT/"static/plugin-membership.js",content_type="text/javascript")
            elif path.endswith(".webp"):r.fulfill(path=ROOT/"static/img/design/lawygo-payment-subscription-hero-20261111.webp",content_type="image/webp")
            elif path.endswith(".svg"):r.fulfill(path=ROOT/"static/logo.svg",content_type="image/svg+xml")
            elif path=="/api/plugin/access":
                r.fulfill(status=200 if state["signed"] else 401,json={"active":True,"source":"pilot","reason":"active","expires_at":1800000000,"account_id":"synthetic-account","is_admin":False,"mcp_enabled":False} if state["signed"] else {"detail":"로그인이 필요합니다."})
            else:r.abort()
        page.route("https://lawygo.lexid.site/**",route)
        page.goto("https://lawygo.lexid.site/plugin-membership")
        page.locator("#status").get_by_text("로그인 필요").wait_for()
        assert page.evaluate("document.body.scrollWidth <= innerWidth"),w
        assert page.locator(".hero img").evaluate("(img)=>img.complete && img.naturalWidth>0")
        page.screenshot(path=str(OUT/f"qa-{w}.png"),full_page=True)
        state["signed"]=True
        page.locator("#refresh").click()
        page.locator("#status").get_by_text("이용 가능").wait_for()
        assert page.locator("#expiry").is_visible() and page.locator("#account-id").is_visible()
        assert not page.locator("#admin").is_visible()
        print(f"PASS {w}px login / active, image, horizontal overflow")
        page.close()
    browser.close()
