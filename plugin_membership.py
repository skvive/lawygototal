"""LAWYGO account entitlement and scoped remote MCP pilot; no payment initiation."""
from __future__ import annotations

import base64
import hashlib
import hmac
import html
import json
import os
import re
import secrets
import time
from datetime import datetime, timezone
from urllib.parse import urlencode

from fastapi import Depends, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from pydantic import BaseModel, Field

ISSUER = "https://lawygo.lexid.site"
RESOURCE = ISSUER + "/api/plugin/mcp"
METADATA = ISSUER + "/.well-known/oauth-protected-resource/api/plugin/mcp"
CLIENT = "lawygo-chatgpt"
CALLBACK = "https://chatgpt.com/connector_platform_oauth_redirect"
SCOPE = "lawygo:access"
PLANS = ("note", "suite")
CHALLENGE = re.compile(r"^[A-Za-z0-9_-]{43}$")
VERIFIER = re.compile(r"^[A-Za-z0-9_.~-]{43,128}$")

def digest(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()

def now() -> int:
    return int(time.time())

def expiry(raw):
    if not raw: return 0
    try:
        value = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
        return int(value.timestamp()) if value.tzinfo else 0
    except (ValueError, TypeError, OverflowError):
        return 0

def schema(db):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS plugin_pilot_grants (
      tenant TEXT NOT NULL, user_id TEXT NOT NULL REFERENCES users(id),
      expires_at INTEGER NOT NULL, revoked_at INTEGER, granted_by TEXT NOT NULL,
      updated_at INTEGER NOT NULL, PRIMARY KEY(tenant,user_id));
    CREATE TABLE IF NOT EXISTS plugin_oauth_codes (
      code_hash TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id),
      tenant TEXT NOT NULL, challenge TEXT NOT NULL, redirect_uri TEXT NOT NULL,
      expires_at INTEGER NOT NULL, used_at INTEGER);
    CREATE TABLE IF NOT EXISTS plugin_oauth_tokens (
      token_hash TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id),
      tenant TEXT NOT NULL, resource TEXT NOT NULL, scope TEXT NOT NULL,
      expires_at INTEGER NOT NULL, revoked_at INTEGER);
    """)

def qualified(db, user):
    row = db.execute("SELECT 1 FROM lawyer_verifications WHERE user_id=? AND tenant=? AND status='approved' AND checked_by IS NOT NULL", (user["id"], user["tenant"])).fetchone()
    return bool(row)

def access_status(db, user, clock=None):
    t = now() if clock is None else clock
    if not qualified(db, user):
        return {"active": False, "reason": "professional_verification_required", "source": None, "expires_at": None}
    rows = db.execute("SELECT plan,status,expires_at FROM growth_entitlements WHERE tenant=? AND user_id=? AND plan IN ('note','suite')", (user["tenant"], user["id"])).fetchall()
    # A paid entitlement is never inferred from an email, role, local storage, or a missing expiry.
    valid = [(expiry(r["expires_at"]), r["plan"]) for r in rows if r["status"] == "active" and expiry(r["expires_at"]) > t]
    if valid:
        until, plan = max(valid)
        return {"active": True, "reason": "active", "source": plan, "expires_at": until}
    row = db.execute("SELECT expires_at,revoked_at FROM plugin_pilot_grants WHERE tenant=? AND user_id=?", (user["tenant"], user["id"])).fetchone()
    if row and row["revoked_at"] is None and row["expires_at"] > t:
        return {"active": True, "reason": "active", "source": "pilot", "expires_at": row["expires_at"]}
    return {"active": False, "reason": "no_active_entitlement", "source": None, "expires_at": None}

def enabled():
    return os.getenv("LAWYGO_PLUGIN_MCP_ENABLED", "").lower() == "true"

def no_store(data, status_code=200, headers=None):
    return JSONResponse(data, status_code=status_code, headers={"Cache-Control":"no-store", **(headers or {})})

def challenge_response():
    return no_store({"error":"invalid_token"}, 401, {"WWW-Authenticate": 'Bearer resource_metadata="' + METADATA + '", scope="' + SCOPE + '"'})

def oauth_valid(d):
    return (d.get("client_id") == CLIENT and d.get("redirect_uri") == CALLBACK
        and d.get("response_type") == "code" and d.get("code_challenge_method") == "S256"
        and bool(CHALLENGE.fullmatch(d.get("code_challenge", "")))
        and d.get("resource") == RESOURCE and d.get("scope", SCOPE) == SCOPE
        and 8 <= len(d.get("state", "")) <= 1024)

class Grant(BaseModel):
    user_id: str = Field(min_length=1, max_length=128)
    days: int = Field(default=30, ge=1, le=90)
    revoke: bool = False

TOOLS = [
    {"name":"get_lawygo_access","description":"Check the signed-in LAWYGO account's current document-workspace entitlement. Does not purchase or change membership.","inputSchema":{"type":"object","properties":{},"additionalProperties":False},"annotations":{"readOnlyHint":True,"destructiveHint":False,"openWorldHint":False},"securitySchemes":[{"type":"oauth2","scopes":[SCOPE]}],"_meta":{"securitySchemes":[{"type":"oauth2","scopes":[SCOPE]}]}},
    {"name":"get_drafting_checklist","description":"Return a general document preparation checklist for an entitled and verified legal professional. No case-specific legal opinion or filing.","inputSchema":{"type":"object","properties":{"document_type":{"type":"string","enum":["소장","준비서면","고소장","검토의견서"]}},"required":["document_type"],"additionalProperties":False},"annotations":{"readOnlyHint":True,"destructiveHint":False,"openWorldHint":False},"securitySchemes":[{"type":"oauth2","scopes":[SCOPE]}],"_meta":{"securitySchemes":[{"type":"oauth2","scopes":[SCOPE]}]}}
]

CHECKLIST = ["당사자·관할·절차 기본사항 확인", "사용자가 확인한 사실 및 시간순 경과 정리", "증거 및 주장 대응표 작성", "공식 원문에서 적용 법령·판례와 인용 검증", "개인정보 최소화 및 최종 변호사 검토", "제출 여부와 방식은 담당 변호사가 결정"]

def register(app, ctx):
    dbdep, current, csrf, audit, transaction = (ctx[k] for k in ("database","current_user","csrf","audit","transaction"))
    root = ctx["ROOT"]

    @app.get("/plugin-membership")
    def page():
        return FileResponse(root/"static"/"plugin-membership.html", headers={"Cache-Control":"no-store","X-Robots-Tag":"noindex, nofollow"})

    @app.get("/api/plugin/access")
    def account(user=Depends(current), db=Depends(dbdep)):
        return no_store({**access_status(db,user),"mcp_enabled":enabled(),"account_id":user["id"],"is_admin":user["role"]=="admin"})

    @app.post("/api/plugin/pilot")
    def grant(data:Grant,user=Depends(csrf),db=Depends(dbdep)):
        if user["role"]!="admin": raise HTTPException(403,"관리자만 가능합니다.")
        target=db.execute("SELECT id,tenant FROM users WHERE id=? AND tenant=?", (data.user_id,user["tenant"])).fetchone()
        if not target: raise HTTPException(404,"같은 조직의 회원을 찾을 수 없습니다.")
        if target["id"]==user["id"]: raise HTTPException(403,"본인 이용권은 직접 발급할 수 없습니다.")
        t=now()
        with transaction(db):
            if data.revoke:
                db.execute("UPDATE plugin_pilot_grants SET revoked_at=?,updated_at=? WHERE tenant=? AND user_id=?", (t,t,user["tenant"],data.user_id))
            else:
                if not qualified(db,target): raise HTTPException(403,"변호사 자격 심사 승인이 필요합니다.")
                db.execute("""INSERT INTO plugin_pilot_grants(tenant,user_id,expires_at,revoked_at,granted_by,updated_at)
                  VALUES(?,?,?,NULL,?,?) ON CONFLICT(tenant,user_id) DO UPDATE SET expires_at=excluded.expires_at,
                  revoked_at=NULL,granted_by=excluded.granted_by,updated_at=excluded.updated_at""", (user["tenant"],data.user_id,t+data.days*86400,user["id"],t))
            audit(db,user,"plugin_pilot_revoke" if data.revoke else "plugin_pilot_grant","plugin_membership",data.user_id,{"days":data.days if not data.revoke else 0})
        return no_store(access_status(db,target))

    @app.get("/.well-known/oauth-protected-resource/api/plugin/mcp")
    @app.get("/.well-known/oauth-protected-resource")
    def resource_metadata():
        return no_store({"resource":RESOURCE,"authorization_servers":[ISSUER],"scopes_supported":[SCOPE],"bearer_methods_supported":["header"]})

    @app.get("/.well-known/oauth-authorization-server")
    def server_metadata():
        return no_store({"issuer":ISSUER,"authorization_endpoint":ISSUER+"/api/plugin/oauth/authorize","token_endpoint":ISSUER+"/api/plugin/oauth/token","revocation_endpoint":ISSUER+"/api/plugin/oauth/revoke","response_types_supported":["code"],"grant_types_supported":["authorization_code"],"code_challenge_methods_supported":["S256"],"scopes_supported":[SCOPE],"token_endpoint_auth_methods_supported":["none"],"authorization_response_iss_parameter_supported":True})

    @app.get("/api/plugin/oauth/authorize",response_class=HTMLResponse)
    def auth_page(request:Request,db=Depends(dbdep)):
        if not enabled(): raise HTTPException(503,"플러그인 연결 검증 중입니다.")
        d=dict(request.query_params)
        if not oauth_valid(d): raise HTTPException(400,"invalid OAuth request")
        try: current(request,db)
        except HTTPException:
            return HTMLResponse("""<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>LAWYGO 로그인</title><main style="font:18px system-ui;max-width:560px;margin:64px auto;padding:20px"><h1>LAWYGO 계정 연결</h1><p>새 탭에서 LAWYGO 계정으로 로그인한 후 이 화면을 새로고침해 주세요.</p><a href="/dashboard" target="_blank" rel="noopener">LAWYGO 로그인</a></main></html>""",headers={"Cache-Control":"no-store","Referrer-Policy":"no-referrer","X-Frame-Options":"DENY"})
        # Only allow exact known OAuth fields. Never reflect executable content.
        pairs={k:d[k] for k in ("client_id","redirect_uri","response_type","code_challenge_method","code_challenge","resource","state")}
        pairs["scope"]=SCOPE
        payload=html.escape(json.dumps(pairs,ensure_ascii=False),quote=True)
        return HTMLResponse(f"""<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>LAWYGO 연결 승인</title><main style="font:18px system-ui;max-width:560px;margin:64px auto;padding:20px"><h1>ChatGPT에 LAWYGO 연결</h1><p>현재 계정의 이용권 상태와 승인된 기본 문서 작업 도구에 접근하도록 허용합니다. 사건 정보나 결제정보 접근 권한은 제공하지 않습니다.</p><button id="approve" data-request="{payload}">연결 승인</button><p id="status" role="status"></p></main><script src="/static/plugin-oauth.js" defer></script></html>""",headers={"Cache-Control":"no-store","Referrer-Policy":"no-referrer","X-Frame-Options":"DENY"})

    @app.post("/api/plugin/oauth/authorize")
    async def authorize(request:Request,user=Depends(csrf),db=Depends(dbdep)):
        if not enabled(): raise HTTPException(503,"플러그인 연결 검증 중입니다.")
        d=await request.json()
        if not isinstance(d,dict) or not all(isinstance(x,str) for x in d.values()) or not oauth_valid(d): raise HTTPException(400,"invalid OAuth request")
        code=secrets.token_urlsafe(32)
        db.execute("INSERT INTO plugin_oauth_codes(code_hash,user_id,tenant,challenge,redirect_uri,expires_at,used_at) VALUES(?,?,?,?,?,?,NULL)",(digest(code),user["id"],user["tenant"],d["code_challenge"],CALLBACK,now()+120))
        db.commit()
        return no_store({"redirect":CALLBACK+"?"+urlencode({"code":code,"state":d["state"],"iss":ISSUER})})

    @app.post("/api/plugin/oauth/token")
    async def token(request:Request,db=Depends(dbdep)):
        if not enabled(): return no_store({"error":"temporarily_unavailable"},503)
        d=await request.form()
        if d.get("client_id")!=CLIENT or d.get("grant_type")!="authorization_code" or d.get("redirect_uri")!=CALLBACK or d.get("resource")!=RESOURCE:
            return no_store({"error":"invalid_request"},400)
        code, verifier = d.get("code",""),d.get("code_verifier","")
        if not isinstance(code,str) or not isinstance(verifier,str) or len(code)>128 or not VERIFIER.fullmatch(verifier): return no_store({"error":"invalid_grant"},400)
        calc=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
        row=db.execute("SELECT * FROM plugin_oauth_codes WHERE code_hash=? AND used_at IS NULL AND expires_at>?",(digest(code),now())).fetchone()
        if not row or not hmac.compare_digest(row["challenge"],calc): return no_store({"error":"invalid_grant"},400)
        with transaction(db):
            consumed=db.execute("UPDATE plugin_oauth_codes SET used_at=? WHERE code_hash=? AND used_at IS NULL AND expires_at>? RETURNING code_hash",(now(),digest(code),now())).fetchone()
            if not consumed: return no_store({"error":"invalid_grant"},400)
            raw=secrets.token_urlsafe(32)
            db.execute("INSERT INTO plugin_oauth_tokens(token_hash,user_id,tenant,resource,scope,expires_at,revoked_at) VALUES(?,?,?,?,?,?,NULL)",(digest(raw),row["user_id"],row["tenant"],RESOURCE,SCOPE,now()+3600))
        return no_store({"access_token":raw,"token_type":"Bearer","expires_in":3600,"scope":SCOPE})

    @app.post("/api/plugin/oauth/revoke")
    async def revoke(request:Request,db=Depends(dbdep)):
        d=await request.form()
        raw=d.get("token","")
        if d.get("client_id")==CLIENT and isinstance(raw,str) and 0<len(raw)<=128:
            db.execute("UPDATE plugin_oauth_tokens SET revoked_at=? WHERE token_hash=?",(now(),digest(raw)))
            db.commit()
        return Response(status_code=200,headers={"Cache-Control":"no-store"})

    @app.get("/api/plugin/mcp")
    def mcp_no_stream():
        return Response(status_code=405,headers={"Allow":"POST","Cache-Control":"no-store"})

    @app.post("/api/plugin/mcp")
    async def mcp(request:Request,db=Depends(dbdep)):
        if not enabled(): return no_store({"error":"service_unavailable"},503)
        if request.headers.get("origin") not in (None, "https://chatgpt.com"):
            return no_store({"error":"invalid_origin"},403)
        raw=await request.body()
        if len(raw)>16384: return no_store({"error":"payload_too_large"},413)
        try: msg=json.loads(raw)
        except ValueError: return no_store({"jsonrpc":"2.0","id":None,"error":{"code":-32700,"message":"Parse error"}},400)
        if not isinstance(msg,dict) or msg.get("jsonrpc")!="2.0": return no_store({"jsonrpc":"2.0","id":None,"error":{"code":-32600,"message":"Invalid Request"}},400)
        method=msg.get("method"); params=msg.get("params") or {}; rid=msg.get("id")
        if not isinstance(params,dict): return no_store({"jsonrpc":"2.0","id":rid,"error":{"code":-32602,"message":"Invalid params"}},400)
        def result(value): return no_store({"jsonrpc":"2.0","id":rid,"result":value})
        def failure(code,message): return no_store({"jsonrpc":"2.0","id":rid,"error":{"code":code,"message":message}})
        if method=="initialize":
            version=params.get("protocolVersion")
            supported=("2025-03-26","2025-06-18","2025-11-25")
            return result({"protocolVersion":version if version in supported else supported[-1],"capabilities":{"tools":{}},"serverInfo":{"name":"lawygo-membership","version":"0.1.0"}})
        if method=="notifications/initialized": return Response(status_code=202)
        if method=="ping": return result({})
        if method=="tools/list": return result({"tools":TOOLS})
        if method!="tools/call": return failure(-32601,"Method not found")
        auth=request.headers.get("Authorization","")
        if not auth.startswith("Bearer ") or len(auth)>256: return challenge_response()
        tok=db.execute("SELECT user_id,tenant FROM plugin_oauth_tokens WHERE token_hash=? AND resource=? AND scope=? AND expires_at>? AND revoked_at IS NULL",(digest(auth[7:]),RESOURCE,SCOPE,now())).fetchone()
        if not tok: return challenge_response()
        uid=db.execute("SELECT id,tenant FROM users WHERE id=? AND tenant=?",(tok["user_id"],tok["tenant"])).fetchone()
        if not uid: return challenge_response()
        access=access_status(db,uid)
        name=params.get("name");args=params.get("arguments",{})
        def content(value,error=False):
            return result({"content":[{"type":"text","text":json.dumps(value,ensure_ascii=False)}],"isError":error})
        if name=="get_lawygo_access" and args=={}:
            # No pricing, upsell or checkout links are returned to ChatGPT.
            return content(access)
        if name=="get_drafting_checklist":
            if not access["active"]: return content({"active":False,"reason":access["reason"],"message":"현재 계정에서 이 기능을 이용할 수 없습니다."},True)
            if not isinstance(args,dict) or set(args)!={"document_type"} or args["document_type"] not in ("소장","준비서면","고소장","검토의견서"): return failure(-32602,"Invalid arguments")
            return content({"document_type":args["document_type"],"checklist":CHECKLIST,"notice":"검토용 일반 작업 목록입니다. 법률판단·제출은 담당 변호사가 검토합니다."})
        return failure(-32602,"Invalid tool or arguments")
