# LAWYGO 법률문서 업무도구 이용권 v0.1.0

- 독립 웹페이지: /plugin-membership (noindex)
- 회원: 기존 세션 로그인으로 /api/plugin/access 조회. 유효한 NOTE/SUITE 구독 + 변호사 자격 승인 또는 동일 조직 관리자 파일럿 권한. 만료·취소·자격 철회 즉시 재검사.
- 관리자: CSRF 보호 /api/plugin/pilot, 타 조직 및 자신 발급 금지, 1~90일, 발급/회수 감사 이력. 실제 청구 없음.
- 원격 MCP: https://lawygo.lexid.site/api/plugin/mcp ; OAuth public client ID lawygo-chatgpt ; redirect=https://chatgpt.com/connector_platform_oauth_redirect ; scope=lawygo:access ; authorization endpoint /api/plugin/oauth/authorize ; token endpoint /api/plugin/oauth/token. RFC9207 issuer, PKCE S256, resource binding, hashed single-use codes and access tokens, revocation. No price or checkout tool.
- Advanced MCP disabled by default. Before setting LAWYGO_PLUGIN_MCP_ENABLED=true, verify live PostgreSQL schema, session/CSRF and OAuth redirect on the canonical host, token replay and revocation, official ChatGPT registered client, security review, professional licensing/privacy review. Only account entitlement and general drafting checklists are exposed; the existing LAWYGO drafting plugin's original skills remain unchanged. OAuth has no refresh token; reauthorize after expiry.
- Existing NOTE/SUITE entitlement records are re-used; no new charge/settlement is performed. Existing payment events require trusted provider integration, reconciliation and legal approval before activating live billing. The pilot grant is not a purchased subscription.
- Local QA: python -m unittest discover -s tests -p test_plugin_membership.py -v (synthetic SQLite, HTTP TestClient), node --check static/plugin-membership.js static/plugin-oauth.js.
- Do not include case documents, seals, private templates, payment data or credentials in public repo or MCP.

- Independent CI includes real FastAPI login with disposable SQLite and 4 viewport Playwright checks. The new public page uses the existing catch-all FastAPI route, preserving the production static route design contract.
