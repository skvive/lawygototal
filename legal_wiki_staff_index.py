"""Staff-only title projection of the unapproved legal wiki snapshot."""
import os
from pathlib import Path
from fastapi import Depends, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from legal_wiki_index import TOPICS, classify

SNAPSHOT = "20261228-v2.18"
HEADERS = {"Cache-Control": "private, no-store", "Vary": "Cookie", "X-Robots-Tag": "noindex, nofollow"}
ROOT = Path(__file__).resolve().parent

def fetch_titles(tenant):
    url = os.environ.get("LAWYGO_STAFF_INDEX_DATABASE_URL", "").strip()
    if not url:
        raise HTTPException(503, "내부 목차 연결 준비 중입니다.", headers=HEADERS)
    import psycopg
    from psycopg.rows import dict_row
    try:
        with psycopg.connect(url, connect_timeout=5, options="-c statement_timeout=5000", row_factory=dict_row) as conn:
            return conn.execute("""SELECT revision_id::text AS id,title,source_status,has_proposal
                FROM lawygo_staff_index.documents WHERE tenant=%s AND snapshot=%s
                ORDER BY revision_id""", (tenant, SNAPSHOT)).fetchall()
    except psycopg.Error:
        raise HTTPException(503, "내부 목차에 연결할 수 없습니다.", headers=HEADERS) from None

def register(app, current_user):
    @app.middleware("http")
    async def protect_staff_cache(request, call_next):
        response = await call_next(request)
        if request.url.path.startswith(("/api/staff/wiki-index", "/staff/wiki/index")):
            response.headers["Cache-Control"] = "private, no-store"
            response.headers["Vary"] = "Cookie"
            response.headers["X-Robots-Tag"] = "noindex, nofollow"
        return response

    def staff(user):
        if user["role"] not in ("admin", "editor"):
            raise HTTPException(403, "직원 검수 권한이 필요합니다.", headers=HEADERS)
        return user["tenant"]

    @app.get("/staff/wiki/index", include_in_schema=False)
    def page():
        # The shell contains no document data. The API requires a staff session.
        return FileResponse(ROOT / "static" / "staff-wiki-index.html", headers=HEADERS)

    @app.get("/api/staff/wiki-index", include_in_schema=False)
    def index(category: str | None = None, sub: str | None = None,
              q: str = Query("", max_length=100), page: int = Query(1, ge=1),
              user=Depends(current_user)):
        tenant = staff(user)
        if category and category not in {t[0] for t in TOPICS}:
            raise HTTPException(404, "분야를 찾을 수 없습니다.", headers=HEADERS)
        if sub and not any(k == category and any(s[0] == sub for s in subs) for k, _, subs in TOPICS):
            raise HTTPException(404, "세부 분야를 찾을 수 없습니다.", headers=HEADERS)
        all_rows = fetch_titles(tenant)
        counts = {}
        selected = []
        for row in all_rows:
            cat, subcat = classify(row["title"])
            counts[cat] = counts.get(cat, 0) + 1
            if category and cat != category or sub and subcat != sub:
                continue
            if q.strip().casefold() not in row["title"].casefold():
                continue
            selected.append({**row, "category": cat, "sub": subcat})
        size = 50
        pages = max(1, (len(selected) + size - 1) // size)
        if page > pages:
            raise HTTPException(404, "페이지를 찾을 수 없습니다.", headers=HEADERS)
        topics = [{"id": k, "label": label, "count": counts.get(k, 0),
                   "subs": [{"id": sk, "label": sl} for sk, sl, _ in subs]}
                  for k, label, subs in TOPICS]
        return JSONResponse({"snapshot": SNAPSHOT, "total": len(selected), "page": page,
            "pages": pages, "topics": topics, "items": selected[(page-1)*size:page*size]}, headers=HEADERS)

    @app.get("/api/staff/wiki-index/{revision_id}", include_in_schema=False)
    def detail(revision_id: int, user=Depends(current_user)):
        tenant = staff(user)
        row = next((r for r in fetch_titles(tenant) if r["id"] == str(revision_id)), None)
        if not row:
            raise HTTPException(404, "문서를 찾을 수 없습니다.", headers=HEADERS)
        return JSONResponse({**row, "snapshot": SNAPSHOT}, headers=HEADERS)
