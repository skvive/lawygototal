import base64
import hashlib
import os
import sqlite3
import unittest
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.testclient import TestClient
import plugin_membership as p

class MembershipTest(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(":memory:",isolation_level=None,check_same_thread=False)
        self.db.row_factory=sqlite3.Row
        self.db.executescript("""
        CREATE TABLE users(id TEXT PRIMARY KEY,tenant TEXT,role TEXT);
        CREATE TABLE lawyer_verifications(user_id TEXT,tenant TEXT,status TEXT,checked_by TEXT);
        CREATE TABLE growth_entitlements(user_id TEXT,tenant TEXT,plan TEXT,status TEXT,expires_at TEXT);
        CREATE TABLE audit(actor TEXT,action TEXT,target TEXT);
        INSERT INTO users VALUES('lawyer','t1','viewer'),('admin','t1','admin'),('other','t2','viewer'),('ordinary','t1','viewer');
        INSERT INTO lawyer_verifications VALUES('lawyer','t1','approved','admin'),('other','t2','approved','admin');
        """)
        p.schema(self.db)
        def database(): yield self.db
        def current(req:Request,db=None):
            row=self.db.execute("SELECT * FROM users WHERE id=?",(req.cookies.get("test_user"),)).fetchone()
            if not row: raise HTTPException(401)
            return dict(row)
        def csrf(req:Request):
            if req.headers.get("X-CSRF-Token")!="test": raise HTTPException(403)
            return current(req)
        @contextmanager
        def trans(db):
            db.execute("BEGIN IMMEDIATE")
            try: yield; db.commit()
            except BaseException: db.rollback(); raise
        def audit(db,user,action,typ,target,details):
            db.execute("INSERT INTO audit VALUES(?,?,?)",(user["id"],action,target))
        app=FastAPI()
        p.register(app,dict(database=database,current_user=current,csrf=csrf,audit=audit,transaction=trans,ROOT=Path(__file__).resolve().parents[1]))
        self.client=TestClient(app)
        self.old=os.environ.get("LAWYGO_PLUGIN_MCP_ENABLED")
        os.environ["LAWYGO_PLUGIN_MCP_ENABLED"]="true"
    def tearDown(self):
        self.client.close();self.db.close()
        if self.old is None:os.environ.pop("LAWYGO_PLUGIN_MCP_ENABLED",None)
        else:os.environ["LAWYGO_PLUGIN_MCP_ENABLED"]=self.old
    def login(self,user):self.client.cookies.set("test_user",user)
    def grant(self,target="lawyer",revoke=False):
        return self.client.post("/api/plugin/pilot",json={"user_id":target,"days":2,"revoke":revoke},headers={"X-CSRF-Token":"test"})
    def expiry(self,days=1):
        return datetime.fromtimestamp(p.now()+days*86400,timezone.utc).isoformat()
    def mcp(self,name,args,token=None):
        hdr={"Authorization":"Bearer "+token} if token else {}
        return self.client.post("/api/plugin/mcp",headers=hdr,json={"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":name,"arguments":args}})
    def authorize(self):
        verifier="x"*50
        challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
        d={"client_id":p.CLIENT,"redirect_uri":p.CALLBACK,"response_type":"code","code_challenge_method":"S256","resource":p.RESOURCE,"scope":p.SCOPE,"state":"teststate123","code_challenge":challenge}
        bad=dict(d,redirect_uri="https://example.org")
        self.assertEqual(self.client.post("/api/plugin/oauth/authorize",json=bad,headers={"X-CSRF-Token":"test"}).status_code,400)
        self.assertEqual(self.client.post("/api/plugin/oauth/authorize",json=d).status_code,403)
        r=self.client.post("/api/plugin/oauth/authorize",json=d,headers={"X-CSRF-Token":"test"})
        self.assertEqual(r.status_code,200,r.text)
        from urllib.parse import urlparse,parse_qs
        q=parse_qs(urlparse(r.json()["redirect"]).query)
        self.assertEqual(q["iss"],[p.ISSUER])
        f={"client_id":p.CLIENT,"redirect_uri":p.CALLBACK,"grant_type":"authorization_code","resource":p.RESOURCE,"code":q["code"][0],"code_verifier":verifier}
        self.assertEqual(self.client.post("/api/plugin/oauth/token",data=dict(f,code_verifier="z"*50)).status_code,400)
        self.assertEqual(self.client.post("/api/plugin/oauth/token",data=dict(f,resource="https://example.org")).status_code,400)
        t=self.client.post("/api/plugin/oauth/token",data=f)
        self.assertEqual(t.status_code,200,t.text)
        self.assertEqual(self.client.post("/api/plugin/oauth/token",data=f).status_code,400)
        return t.json()["access_token"]
    def test_login_qualification_and_expiry(self):
        self.assertEqual(self.client.get("/api/plugin/access").status_code,401)
        self.login("ordinary")
        self.db.execute("INSERT INTO growth_entitlements VALUES(?,?,?,?,?)",("ordinary","t1","note","active",self.expiry()))
        self.assertEqual(self.client.get("/api/plugin/access").json()["reason"],"professional_verification_required")
        self.login("lawyer")
        self.assertFalse(self.client.get("/api/plugin/access").json()["active"])
        self.db.execute("INSERT INTO growth_entitlements VALUES(?,?,?,?,?)",("lawyer","t1","note","active",self.expiry(-1)))
        self.assertFalse(self.client.get("/api/plugin/access").json()["active"])
        self.db.execute("UPDATE growth_entitlements SET expires_at=? WHERE user_id='lawyer'",(self.expiry(),))
        self.assertTrue(self.client.get("/api/plugin/access").json()["active"])
        self.db.execute("UPDATE growth_entitlements SET status='canceled' WHERE user_id='lawyer'")
        self.assertFalse(self.client.get("/api/plugin/access").json()["active"])
    def test_grant_isolation_revoke(self):
        self.login("lawyer");self.assertEqual(self.grant().status_code,403)
        self.login("admin");self.assertEqual(self.grant("other").status_code,404)
        self.assertEqual(self.grant("admin").status_code,403)
        self.assertEqual(self.grant("ordinary").status_code,403)
        self.assertTrue(self.grant().json()["active"])
        self.assertFalse(self.grant(revoke=True).json()["active"])
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM audit").fetchone()[0],2)
    def test_oauth_and_mcp(self):
        self.login("lawyer")
        self.assertEqual(self.mcp("get_lawygo_access",{}).status_code,401)
        token=self.authorize()
        self.assertTrue(self.mcp("get_drafting_checklist",{"document_type":"소장"},token).json()["result"]["isError"])
        self.login("admin");self.assertTrue(self.grant().json()["active"])
        self.assertFalse(self.mcp("get_drafting_checklist",{"document_type":"소장"},token).json()["result"]["isError"])
        self.assertFalse(self.grant(revoke=True).json()["active"])
        self.assertTrue(self.mcp("get_drafting_checklist",{"document_type":"소장"},token).json()["result"]["isError"])
        self.client.post("/api/plugin/oauth/revoke",data={"client_id":p.CLIENT,"token":token})
        self.assertEqual(self.mcp("get_lawygo_access",{},token).status_code,401)
    def test_metadata_and_disabled(self):
        self.assertEqual(self.client.get("/.well-known/oauth-protected-resource/api/plugin/mcp").json()["resource"],p.RESOURCE)
        self.assertTrue(self.client.get("/.well-known/oauth-authorization-server").json()["authorization_response_iss_parameter_supported"])
        self.assertEqual(self.client.get("/plugin-membership").status_code,200)
        self.assertEqual(self.client.post("/api/plugin/mcp",headers={"Origin":"https://bad.example"},json={}).status_code,403)
        os.environ["LAWYGO_PLUGIN_MCP_ENABLED"]="false"
        self.assertEqual(self.mcp("get_lawygo_access",{}).status_code,503)

if __name__=="__main__":unittest.main()
