"""Read-only, opt-in public PAN profiles. Never exposes wiki, private notes or verification documents."""
import os

def enabled():
    return os.getenv("LAWYGO_LAWSEARCH_DIRECTORY_ENABLED", "").strip() == "1"

def public_profiles(db, tenant, limit=60):
    limit = max(1, min(int(limit), 60))
    rows = db.execute("""SELECT p.id, u.display_name AS name, p.title, p.summary
      FROM posts p JOIN boards b ON b.id=p.board_id AND b.tenant=p.tenant AND b.product='pan'
      JOIN users u ON u.id=p.author_id AND u.tenant=p.tenant
      WHERE p.tenant=? AND p.product='pan' AND p.kind='profile'
        AND p.status='published' AND p.visibility='public'
        AND p.deleted_at IS NULL AND b.deleted_at IS NULL
        AND EXISTS (SELECT 1 FROM lawyer_verifications v
          WHERE v.user_id=p.author_id AND v.tenant=p.tenant
            AND v.status='approved' AND v.checked_at IS NOT NULL
            AND v.checked_by IS NOT NULL)
      ORDER BY p.updated_at DESC,p.id LIMIT ?""", (tenant, limit)).fetchall()
    return [{"id": str(r["id"]), "name": str(r["name"])[:100],
             "title": str(r["title"])[:160], "summary": str(r["summary"] or "")[:240],
             "lawygo_verified": True} for r in rows if str(r["name"]).strip()]
