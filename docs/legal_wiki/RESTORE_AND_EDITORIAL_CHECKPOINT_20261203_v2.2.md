# LAWYGO TOTAL 2026-12-03 v2.2 — 40 additional original-hash guarded editorial candidates

## Continuity and non-production scope
- Preserve [prior v2.1](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261203_v2.1.md) and earlier v1.x/v2.0 checkpoints. This is a new append-only continuation, no publication, no default GitHub branch changes.
- GitHub `skvive/lawygototal` feature branch `feature/legal-wiki-lw05-09`.
- Neon dev `red-dream-20992254/br-winter-bonus-a1s7vvon` schema `legal_wiki`; isolated same-cluster logical restore branch `br-bitter-tooth-a1hgy4oj`, schema `lawygo_restore_full_20261202`. This is **not independent physical backup**.
- Google Drive `ChatGPT_Library` required parent `1uoHQA80zRWB89p0563VCuWIqbzX6c9vv`. Prior 40 unique SQL mirror Docs, 15 initial JSONL docs retained. New [SQL incremental backup manifest v1.9](https://docs.google.com/document/d/1InETqcS1x0oIX_bJ-tHr688qaN1R-YziI7NYwQ8xpO8/edit) verified and raises cumulative GitHub SQL full text Drive mirrors to **43 unique**.

## Actual committed and executed migrations
| GitHub source file | Original IDs / adds | Exact Git blob SHA | Google Drive full-text mirror |
|---|---|---|---|
| [105 beta](../../migrations/legal_wiki/105_beta_short_editorial_proposals_20261203.sql) | published beta 162–181; 20 | `eaed613c7aaafdab780d506859960d036e75f2f6` | [Drive](https://docs.google.com/document/d/1migWzIZ6sfzyPH_Zzh81aO-zWE_tXmVvOuqSsLt0RWI/edit) |
| [106 draft](../../migrations/legal_wiki/106_draft_short_editorial_proposals_20261203.sql) | draft 971–990; 20 | `262578d7e579c36e23e269922ffc0aff850505bc` | [Drive](https://docs.google.com/document/d/1uGWzpyXYlFKfqMYFe0_CJ7S4YlT2vFhiy4Cu-b1ZsKs/edit) |
| [read-only 105+106 quality QA](../../scripts/legal_wiki/proposals_105_106_quality_qa_20261203.sql) | 40 source+proposal independent validation | `afa18305fc3936aabbefd4fdcf2599c0984824dc` | [Drive](https://docs.google.com/document/d/1fu9Wp4P3hcSULv55B-PY8OEc60wKUUrOImU0XkKW6As/edit) |

- 105 commit `805369c036ea958a87c0596ecc049a7306e5d2c3`; 106 commit `3176be85a9146164b94feeb363f6a87cb30d16a8`; QA commit `07438005b6dbf63c862fda461877332cfbace16d`. **Each** had five completed successful GitHub Actions, total 15/15 (newsletter, edge-first, visual, brand/PAN, Legal wiki pilot [synthetic E5]).
- Each proposed revision based on specific original `wiki_revisions.body_markdown` exact MD5, statuses `demo` tenant and draft AI author where applicable, no existing proposal allowed; `ON CONFLICT DO NOTHING`. Original wiki content not edited. 40/40 new rows inserted on development, then same exact SQL translated only from `legal_wiki.` to restore schema and replayed 40/40 after checking clone baseline 432. All proposals `pending_review` and internal only. Individually authored issues, requested records, competing explanations, unresolved legal-rule checks. **Not real lawyer/primary-source verified**.
- The reproducible source-controlled [105/106 QA](../../scripts/legal_wiki/proposals_105_106_quality_qa_20261203.sql) ran identically in dev and isolated restore: `passed_guardrails=true`, 40 unique source revisions, 20 beta + 20 draft, 40/40 original MD5 matching and pending, 40 original body lengths <500, 40 proposed bodies >=700 (shortest 752), new proposal fingerprint `abc264c2071c2fd342fbf6ac06352632`.

## Actual all-table and regression checks after both migrations
- Source-controlled `restore_all_base_table_fingerprint_20261202.sql` on both branches: **37/37 tables** exact counts and normalized JSONB per-row fingerprints (excluding replay-generated created_at only), each branch **12,303** physical rows.
- `wiki_revisions` **3,003**, original overall MD5 `f2936c3acea9a46767dd9590e55a64bc` preserved. `editorial_quality_proposals` **472** (432+40), all new 40 pending, no source revisions changed; canonical P1 `editorial_quality_amendments` **120 historical version rows covering 100 latest P1 revision IDs**, separate P1 audit sidecar 40 unchanged. Original unverified published beta **770**, real lawyer review **0**, qualified verified revision **0**, actual precedent embeddings **0**.
- Remaining short originals (<500 characters) without proposals: **draft 1,714**, **published beta 480**; archived 3 kept unchanged.
- `tenant_search_replay_parity_20261202.sql`: `app.tenant=demo` 15 beta search results for `상속`, fingerprint `a7fb79d9be40b9a4bf7b5ace328986f2`; 3,003-review digest fingerprint `a35677f2cabfd6f76ddd37ed712c7a4d` matches clone and previous baseline. User-independent administrative checks do not mean case legal validation.
- Existing P1 100 canonical latest QA: `passed_schema_data_guardrails=true`; latest text fingerprint `e87f69d9383150014ab0446918b66f75`, unchanged. Existing P2 22 packet source+proposal metadata QA: `passed_document_database_provenance=true` packet fingerprint `728fb89604e712c63fa3de709d6a766e`, unchanged.
- 3 new full SQL sources from GitHub mirrored into Google Docs directly in ChatGPT_Library; actual contents and parent IDs read back verified 3/3. Prior originals untouched.

## Dependencies / blocked gates
1. **Not an independent server DR.** Separate Neon branch remains in the same cluster. No external full `pg_dump/pg_restore`, owners/roles, `public.users`, `public.lawyer_verifications`, extensions, ACL restoration or standalone application test. Earlier read-only audit verifies three `legal_wiki_lw04_probe` grants match between schemas, but not global privilege restoration.
2. `kr-law-go` remains `enabled=false`, `redistribution_allowed=false` until authorized law.go.kr API access and content redistribution rights verified; no official statutes/court decisions imported, no real precedent embeddings.
3. **0 human attorney signoffs**. No unverified P1/P2/legal-article review proposals may be assigned legal expertise badges, marked verified, automatically published, or production-promoted.
4. Code CI for this new checkpoint commit itself must be checked separately; 15/15 CI success above refers specifically to 105,106,QA commits.

## Task queue
- Next: poll this v2.2 doc commit GitHub Actions; continue distinct original-source grounded draft and beta editorial proposals; preserve pending and originals; validate dev + isolated mirror + 37 table hashes; Drive direct backups.
- P2 comparison packets require genuine official law articles effective-date and court case verification and professional lawyer approval, not just hashing.
- Independent PostgreSQL server and authorized CLI / global roles and extensions needed before full disaster recovery claim. Do not invent credentials or circumvent licensing.
