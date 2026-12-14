# LAWYGO TOTAL — 2026-12-02 v1.6 development continuation

## Source-of-truth, scope, backups
- Prior checkpoint: [v1.5](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261202_v1.5.md); original records unchanged.
- GitHub repo `skvive/lawygototal`, feature branch `feature/legal-wiki-lw05-09`.
- Development Neon project `red-dream-20992254`, branch `br-winter-bonus-a1s7vvon`. Isolated rehearsal branch `br-bitter-tooth-a1hgy4oj`, schema `lawygo_restore_full_20261202`. Never change default branch or production deployment.
- Google Drive `ChatGPT_Library` incremental SQL backup manifest [v1.3](https://docs.google.com/document/d/1ILloihz7avSNiXHs4e4GVtJDGS6Me6SMuNvNgu4ipxo/edit), 21 unique original-text SQL mirrors. No duplicates of the old 15 JSONL backup documents. The new four SQL files were read directly from GitHub and checked against the complete Drive Google Docs text, 4/4 equal; parent folder verified.

## New distinct legal article editorial proposal migrations
| Source | New | Target status | Commit |
|---|---:|---|---|
| [090](../../migrations/legal_wiki/090_beta_short_editorial_proposals_20261202.sql) | 20 | `published` beta; proposal only | `922996a1e04e6307dc4db3f381b3a58400f58ef6` |
| [091](../../migrations/legal_wiki/091_priority_short_draft_deepening_20261202.sql) | 20 | `draft`; proposal only | `0af2282e4d05e7ed661c17e57f1bef8d4d2a8aa7` |
| [092](../../migrations/legal_wiki/092_beta_short_editorial_proposals_20261202.sql) | 20 | `published` beta; proposal only | `df1551761d0bdf783585d35cc87516fd7279a55b` |
| [093](../../migrations/legal_wiki/093_priority_short_draft_deepening_20261202.sql) | 20 | `draft`; proposal only | `d860c06ff38d3d5935551f8e9d1bb7a5f0349983` |

- 80 individually tailored, legally cautious text/evidence/issue/official-source review outlines, with matched source MD5 and de-duplication guards. All remain `pending_review`; existing `wiki_revisions` text/status and `beta_published_revisions` untouched.
- Source `wiki_revisions` 3,003, wiki topics 3,000; existing 770 beta documents **not legally approved**.
- Editorial quality proposals **352** total, all 352 attached to distinct revisions, original MD5 hash matches 352/352, pending review 352/352.
- Short (<500 characters) original texts without a separate proposal: 1,774 draft, 540 beta; 3 archived.
- Original text fingerprint `f2936c3acea9a46767dd9590e55a64bc` remains unchanged.

## Verified isolated restore replay
- Replayed exact GitHub 090 and 091 SQL, then 092 and 093 SQL with only the isolated schema prefix changed: new +80 proposals cloned.
- Original JSONL 11,783 physical rows + 240 incremental review proposals (081–093) = **12,023 physical rows across 35 base tables** in BOTH development and isolated restore.
- Ran the existing source-controlled [35-table data fingerprint](../../scripts/legal_wiki/restore_35_table_data_fingerprint_20261202.sql) on BOTH. 35/35 count and normalized row hash matches; excludes replayed `created_at` as documented.
- Ran existing [tenant-aware search and review-digest QA](../../scripts/legal_wiki/tenant_search_replay_parity_20261202.sql) on BOTH: `search_beta_topics('demo','상속',15)` returns the same 15 results; search result fingerprint `a7fb79d9be40b9a4bf7b5ace328986f2`, `review_digest` fingerprint of 3,003 revisions `a35677f2cabfd6f76ddd37ed712c7a4d`; `qualified_verified_revisions=0`, `lawyer_reviews=0`.
- Important: tenant GUC `app.tenant='demo'` must be set transaction-locally for non-empty results. Tenant filter blocks cross-tenant requests.
- The probe-role schema/3 table GRANTs are already restored in isolated schema from prior [ACL rehearsal](../../scripts/legal_wiki/restore_isolated_probe_grants_20261202.sql), no production ACL changed.

## CI and remaining explicit gates
- GitHub Actions for committed 093 source `d860c06ff38d3d5935551f8e9d1bb7a5f0349983`: **all five** suites completed success—Legal wiki pilot QA (synthetic E5), website visual regression, edge-first performance, brand/PAN, newsletter.
- The v1.6 documentation commit triggers a *new* CI and must be checked independently; do not infer its outcome.
- `pg_dump`, `pg_restore`, `psql`, and Docker are not installed in this ChatGPT container. There is no separate approved restored PostgreSQL server in the current tool context. A fully independent restore with object owners, roles, grants, `public.users`, `public.lawyer_verifications`, extensions `vector` and `pg_stat_statements` remains **NOT RUN**. Existing schema/data parity is narrower than CLI disaster-recovery success.
- Source `kr-law-go`: `enabled=false`, `redistribution_allowed=false`. Verified OC credentials/redistribution license are missing; no authorized law.go.kr raw imports or real-case E5 embeddings.
- No lawyer review/signoff, no legally qualified publication, no new operational deploy.
- No invented case citations or factual legal outcomes. Every AI draft requires primary-source, applicability-date and lawyer verification before public publication.

## Queue / re-entry
1. Continue individually tailored, deduplicated pending proposals for 1,774 short draft and 540 short beta articles, not mechanical length padding.
2. Acquire permissioned isolated PostgreSQL/CLI environment; independently test `pg_dump/pg_restore`, roles, ACL, owners, extensions, `public` dependencies, and application query parity. Preserve originals.
3. Obtain real legal-source OC and applicable redistribution consent; **only then** fetch statute/case content and test E5 retrieval.
4. Obtain qualified lawyer review and signature; only then consider promotion.
5. Keep session handoff, queue and backup manifest updated without duplicate backups.
