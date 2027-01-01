"""Public, tenant-scoped wiki table of contents. Drafts are never indexed."""
from html import escape
from urllib.parse import urlencode, quote
from fastapi import Query, HTTPException, Depends
from fastapi.responses import HTMLResponse, Response

# First matching title wins. More specific subjects precede general ones.
TOPICS = (
 ("procedure","소송·집행",(("civil","민사소송·집행",("민사소송","강제집행","가압류","가처분","소송","집행","재판","소멸시효")),("criminal","형사절차",("형사소송","수사","공소","구속","압수","고소","고발","재심")))),
 ("criminal","형사",(("offense","범죄·형벌",("범죄","형법","사기","횡령","배임","폭행","형벌","양형","절도","명예훼손")),)),
 ("labor","노동·고용",(("employment","근로관계",("근로","노동","해고","임금","산재","직장","노조","퇴직")),)),
 ("tax","조세·재정",(("tax","조세",("세금","조세","과세","세무","법인세","소득세","부가세","환급","관세")),)),
 ("property","부동산·임대차",(("realestate","부동산",("부동산","임대차","임차","임대","토지","건물","주택","전세","재건축","재개발","등기","주차")),)),
 ("ip","지식재산·정보",(("rights","지식재산·개인정보",("특허","상표","저작권","지식재산","개인정보","영업비밀","정보공개","데이터")),)),
 ("insolvency","도산·기업",(("business","기업·도산",("회생","파산","회사","기업","주주","상법","법인","채권자","도산")),)),
 ("admin","행정·헌법",(("public","공법",("행정","헌법","처분","인가","허가","공공","공적","공무원","국가배상")),)),
 ("civil","민사·계약",(("contract","계약·손해배상",("민법","계약","손해배상","채권","채무","불법행위","상속","가족","이혼","증여","보증")),)),
 ("other","기타 법률",(("other","기타",()),)),
)

def classify(title):
    for key, label, subs in TOPICS[:-1]:
        for sub, sublabel, words in subs:
            if any(word in (title or "") for word in words) and not (key=="procedure" and sub=="civil" and any(w in (title or "") for w in ("형사소송","형사재판"))):
                return key, sub
    return "other", "other"

def index_url(category=None, sub=None, page=1):
    params = {k:v for k,v in (("category",category),("sub",sub),("page",page if page != 1 else None)) if v is not None}
    return "/wiki/index" + ("?" + urlencode(params) if params else "")

def shell(title, description, body, canonical):
    e = lambda x: escape(str(x), quote=True)
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} | LAWYGO WIKI</title><meta name="description" content="{e(description)}">
<link rel="canonical" href="https://lawygo.lexid.site{e(canonical)}"><link rel="stylesheet" href="/static/legal-wiki-index.css"></head>
<body><header><a href="/p/wiki">LAWYGO WIKI</a><nav aria-label="주요 메뉴"><a href="/wiki/index">법률 목차</a> <a href="/staff/wiki/index">직원 검토 목차</a> <a href="/p/wiki?view=search">통합 검색</a></nav></header><main>{body}</main>
<footer>법령과 판례의 적용 시점은 공식 원문에서 확인하세요.</footer></body></html>"""

def register(app, database, tenant):
    # The public index is always bound to the configured public tenant.
    # No session-dependent visibility or unreviewed legal_wiki revisions enter it.
    def rows(db):
        return [dict(r) for r in db.execute("""SELECT id,title,summary
            FROM posts WHERE tenant=? AND product='wiki' AND status='published'
            AND visibility='public' AND deleted_at IS NULL ORDER BY title,id""",(tenant,)).fetchall()]
    def grouped(db):
        result = []
        for r in rows(db):
            cat, sub = classify(r["title"])
            result.append((cat,sub,r))
        return result
    @app.get("/wiki/index", response_class=HTMLResponse)
    def index(category: str|None=None, sub: str|None=None, page: int=Query(1,ge=1), db=Depends(database)):
        if category and category not in {t[0] for t in TOPICS}: raise HTTPException(404)
        if sub and not any(k==category and any(s[0]==sub for s in subs) for k,_,subs in TOPICS): raise HTTPException(404)
        data=grouped(db); e=lambda x: escape(str(x),quote=True)
        selected=[r for c,s,r in data if (not category or c==category) and (not sub or s==sub)]
        size=50; pages=max(1,(len(selected)+size-1)//size)
        if page>pages: raise HTTPException(404)
        nav=['<a href="/wiki/index">전체 분야</a>']
        for key,label,subs in TOPICS:
            count=sum(c==key for c,_,_ in data)
            current=' aria-current="page"' if category==key and not sub else ''
            nav.append(f'<a{current} href="{e(index_url(key))}">{e(label)} <small>{count}</small></a>')
        heading=next((label for k,label,_ in TOPICS if k==category),"법률 분야 전체")
        subnav=[]
        for k,_,subs in TOPICS:
            if k==category:
                for sk,sl,_ in subs:
                    n=sum(c==k and s==sk for c,s,_ in data)
                    subnav.append(f'<a href="{e(index_url(k,sk))}">{e(sl)} <small>{n}</small></a>')
                    if sk==sub: heading=sl
        links=[]
        for r in selected[(page-1)*size:page*size]:
            path="/wiki/index/articles/"+quote(str(r["id"]),safe="")
            links.append(f'<li><a href="{e(path)}">{e(r["title"])}</a><p>{e(r["summary"] or "")}</p></li>')
        pages_html=" ".join(f'<a href="{e(index_url(category,sub,n))}"'+(' aria-current="page"' if n==page else '')+f'>{n}</a>' for n in range(max(1,page-3),min(pages,page+3)+1))
        body=f'<p class="eyebrow">LAWYGO WIKI · 법률백과</p><h1>법률 목차</h1><p>공개 승인된 법률자료를 분야별로 탐색합니다.</p><div class="layout"><nav aria-label="법률 분야">{ "".join(nav) }</nav><section><h2>{e(heading)}</h2><nav class="sub" aria-label="세부 분야">{"".join(subnav)}</nav><p>공개 자료 {len(selected)}건</p><ol class="documents">{"".join(links) or "<li>공개된 자료가 없습니다.</li>"}</ol><nav aria-label="페이지">{pages_html}</nav></section></div><p><a href="/wiki/index/sitemap.xml">목차 사이트맵</a></p>'
        return shell("법률 목차","LAWYGO 법률백과 분야별 공개 자료 목차",body,index_url(category,sub,page))
    @app.get("/wiki/index/articles/{post_id}", response_class=HTMLResponse)
    def article(post_id:str, db=Depends(database)):
        r=db.execute("""SELECT id,title,summary,body,external_url FROM posts WHERE id=? AND tenant=?
            AND product='wiki' AND status='published' AND visibility='public' AND deleted_at IS NULL""",(post_id,tenant)).fetchone()
        if not r: raise HTTPException(404)
        r=dict(r); e=lambda x: escape(str(x or ""),quote=True)
        cat,sub=classify(r["title"]); label=next(t[1] for t in TOPICS if t[0]==cat)
        sections=[]; heading=None; lines=[]
        def flush():
            if heading is not None or lines:
                sections.append((heading,"\n".join(lines).strip()))
        for line in (r["body"] or "").splitlines():
            if line.startswith("#") and line.lstrip("#").startswith(" "):
                flush(); heading=line.lstrip("#").strip(); lines=[]
            else: lines.append(line)
        flush()
        toc=[]; content=[]
        for i,(h,body) in enumerate(sections,1):
            if h: toc.append(f'<a href="#section-{i}">{i}. {e(h)}</a>')
            content.append(f'<section id="section-{i}">'+(f'<h2>{e(h)}</h2>' if h else '')+f'<div class="body">{e(body)}</div></section>')
        source=""
        from urllib.parse import urlsplit
        url=r.get("external_url") or ""
        if urlsplit(url).scheme in ("https","http") and urlsplit(url).netloc:
            source=f'<p><a href="{e(url)}" rel="noopener noreferrer" target="_blank">자료 출처 ↗</a></p>'
        body=f'<nav aria-label="이동 경로"><a href="/wiki/index">법률 목차</a> / <a href="{e(index_url(cat))}">{e(label)}</a></nav><h1>{e(r["title"])}</h1><p>{e(r["summary"])}</p><div class="layout"><nav aria-label="이 글의 목차">{"".join(toc)}</nav><article>{"".join(content)}{source}</article></div>'
        return shell(r["title"],r["summary"],body,"/wiki/index/articles/"+quote(post_id,safe=""))
    @app.get("/wiki/index/sitemap.xml")
    def sitemap(db=Depends(database)):
        e=lambda x: escape(x,quote=True)
        ids=db.execute("""SELECT id FROM posts WHERE tenant=? AND product='wiki' AND status='published'
            AND visibility='public' AND deleted_at IS NULL ORDER BY id LIMIT 49990""",(tenant,)).fetchall()
        paths=["/wiki/index"]+[index_url(t[0]) for t in TOPICS]+["/wiki/index/articles/"+quote(str(r["id"]),safe="") for r in ids]
        xml='<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{e('https://lawygo.lexid.site'+p)}</loc></url>" for p in paths)+"</urlset>"
        return Response(xml,media_type="application/xml")
