"""Real LAWYGO FastAPI auth/session + disposable SQLite, no production DB."""
import os
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from fastapi.testclient import TestClient

class AppMembershipTest(unittest.TestCase):
    def test_real_login_and_entitlement(self):
        # CI environment is isolated before importing application.
        with tempfile.TemporaryDirectory() as d:
            os.environ.pop("DATABASE_URL",None)
            os.environ.pop("NEON_DATABASE_URL",None)
            os.environ["LAWYGO_DB_PATH"]=str(Path(d)/"test.db")
            os.environ["LAWYGO_UPLOAD_PATH"]=str(Path(d)/"uploads")
            os.environ["LAWYGO_SECURE_COOKIES"]="0"
            import app
            app.DB_FILE=Path(d)/"test.db"
            app.FILES=Path(d)/"uploads"
            import plugin_membership as p
            with TestClient(app.app) as c:
                with app.connect() as db:
                    for uid,role in (("qa-lawyer","viewer"),("qa-admin","admin")):
                        db.execute("INSERT INTO users(id,tenant,email,password_hash,display_name,role,created_at) VALUES(?,?,?,?,?,?,?)",(uid,"qa",uid+"@example.invalid",app.PH.hash("test-only-password-123"),uid,role,app.now()))
                    db.execute("INSERT INTO lawyer_verifications(user_id,tenant,professional_number,status,checked_by,checked_at,created_at) VALUES(?,?,?,?,?,?,?)",("qa-lawyer","qa","synthetic","approved","qa-admin",app.now(),app.now()))
                    db.execute("INSERT INTO growth_entitlements(user_id,tenant,plan,provider_subscription_id,expires_at,status,updated_at) VALUES(?,?,?,?,?,?,?)",("qa-lawyer","qa","note","synthetic-subscription",datetime.fromtimestamp(p.now()+3600,timezone.utc).isoformat(),"active",app.now()))
                assert c.get("/plugin-membership").status_code==200
                assert c.get("/api/plugin/access").status_code==401
                assert c.post("/api/auth/login",json={"email":"qa-lawyer@example.invalid","password":"test-only-password-123","tenant":"qa"}).status_code==200
                d=c.get("/api/plugin/access").json()
                assert d["active"] and d["source"]=="note" and d["account_id"]=="qa-lawyer"
                assert c.post("/api/plugin/pilot",json={"user_id":"qa-lawyer","days":1},headers={"X-CSRF-Token":c.cookies.get(app.CSRF_COOKIE)}).status_code==403
                assert c.post("/api/auth/logout",headers={"X-CSRF-Token":c.cookies.get(app.CSRF_COOKIE)}).status_code==200
                assert c.get("/api/plugin/access").status_code==401

if __name__=="__main__":unittest.main()
