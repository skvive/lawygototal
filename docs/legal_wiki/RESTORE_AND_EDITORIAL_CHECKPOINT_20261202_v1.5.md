# LAWYGO TOTAL — 2026-12-02 v1.5 checkpoint (development and isolation only)

## Prior work and persistent Drive state
- [v1.4 checkpoint](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261202_v1.4.md) is the prior baseline and must not be duplicated or overwritten.
- Source branch: `skvive/lawygototal` / `feature/legal-wiki-lw05-09`.
- Persistent session handoff (updated in place): https://docs.google.com/document/d/1cQlFlhfelvhvC-1l5m0pCbGdahThdPedakpGrOKZ2yA/edit
- Persistent queue (updated in place): https://docs.google.com/document/d/11IW1pgbz9RE-mw_1euO9wviRfONON2S-gnfvAjn8RSg/edit
- SQL backup inventory v1.2: https://docs.google.com/document/d/1vWXBjYgvkm1TZ4eJFJz2_L3OVZT5ao151r1XMVdpj0g/edit
- Previously backed-up original JSONL and 081–087 SQL remain at their original Drive links; no duplication.

## New source-controlled, independently tailored editorial proposals
- `migrations/legal_wiki/088_beta_short_editorial_proposals_20261202.sql`: +20 published-beta review proposals (revisions 55–65, 68–76), commit `7523892225209e1598d330267c7c421ac99791f4`.
- `migrations/legal_wiki/089_priority_short_draft_deepening_20261202.sql`: +20 draft review proposals (revisions 860–876, 878–880), commit `78305fec22bb3e7b03f6c6ea7bdd538953302be9`.
- Only `legal_wiki.editorial_quality_proposals` receives new rows. All 40 source MD5 hashes, distinct revision IDs, review state `pending_review` and minimum length checks pass; no existing `wiki_revisions` text or beta publishing state changed.
- **272** total unique pending quality proposals, made up of 232 prior + 40 new; 214 draft-linked and 58 unverified-beta-linked.
- Original wiki topics 3,000, revisions 3,003 (draft 2,230; beta published 770; archived 3).
- Original text fingerprint remains `f2936c3acea9a46767dd9590e55a64bc`.
- Short text without separate editorial proposal: draft **1,814 of 2,028**, beta **580 of 638**, archived 3.

## Data-only restore replay
- Development Neon `red-dream-20992254 / br-winter-bonus-a1s7vvon`.
- Isolated restore Neon `br-bitter-tooth-a1hgy4oj / lawygo_restore_full_20261202`.
- Exact 088+089 SQL read from GitHub and replayed (schema substitution solely for isolated schema). 20+20 insertions applied.
- 35/35 base-table normalized hashes/counts match development (the original `created_at` timestamps are intentionally omitted from this fingerprint).
- Both sides **11,943 rows** across 35 tables, original JSONL 11,783 + 160 proposed records from migrations 081–089.
- Original `wiki_revisions` fingerprint unchanged; the old schema, production deploy and law.go.kr source disabled state were left unchanged.

## Tenant-aware search/digest QA is required for correct results
- Script `scripts/legal_wiki/tenant_search_replay_parity_20261202.sql`, commit `efd38488cda0fb44831b462bfdc1c8aadbe43e1c`. Set `app.tenant='demo'` transaction-local via a MATERIALIZED CTE before calling `search_beta_topics`.
- Without that GUC, a blank search is expected due to application tenant isolation: **not** a search failure or security flaw.
- Both development and clone return 15 results for `상속`; search fingerprint `a7fb79d9be40b9a4bf7b5ace328986f2` both sides.
- `review_digest('demo',revision_id)` fingerprint across 3,003 revisions `a35677f2cabfd6f76ddd37ed712c7a4d` both sides.
- `qualified_verified_revisions` 0, lawyer reviews 0, beta published 770, unverified quality suggestions 272 both sides.

## Isolated restore probe ACL parity (newly closed gap)
- Previous read-only audit found 3 source-only table GRANTs plus source schema USAGE for role `legal_wiki_lw04_probe`.
- Script `scripts/legal_wiki/restore_isolated_probe_grants_20261202.sql`, commit `fbbb48c646afd0f6f268ac47359b4f31628b3c53` guards the role, schema, source privilege set and exact isolated dataset before mirroring only:
  - schema `lawygo_restore_full_20261202`: `USAGE`;
  - `wiki_revisions`: `SELECT`;
  - `wiki_topics`: `SELECT`, `INSERT`.
- Re-ran `restore_external_dependency_audit_20261202.sql` after changes: source/restored explicit 3/3 table privileges identical, probe schema usage identical, missing grants 0. Did not change original `legal_wiki` schema ACL or default Neon branch.

## Google Drive backup
- Uploaded four new *exact-text-checked* SQL mirror Google Docs to `ChatGPT_Library`: 088, 089, tenant-aware QA, probe-grants replay. Parent folder verified, 4/4 text matches source.
- Prior 12 SQL mirrors untouched. Latest SQL mirrors **16**.
- Manifest v1.2 above contains all four verified links and corresponding GitHub blob SHAs.
- Google Docs copies are text mirrors, not native downloadable `.sql` files; export their contents to SQL before CLI use.

## Unresolved authorization and disaster-recovery prerequisites
- **Independent** `pg_dump/pg_restore` into a separate PostgreSQL instance has **not** been executed; existing schema-plus-data rehearsal is not a full owner/role/public dependency restore.
- External `public.users` and `public.lawyer_verifications` view dependencies, `approve_and_publish` function's public-schema reference, Postgres 18, extensions `vector` 0.8.7 and `pg_stat_statements` 1.12, and independent role/ownership restore still require a separate-instance CLI roundtrip.
- OC/API authorization and permitted source redistribution remain unverified. `kr-law-go` must stay disabled/redistribution disallowed. No law.go.kr fulltext, real court precedent E5 vectors, or lawyer approvals exist.
- No publication promotions. Beta 770 ≠ verified 770.
- CI result for latest commit must be queried before claiming success. Earlier v1.4 commit had 5/5 workflows successful; last ACL script commit had jobs still in progress at the first check.

## Follow-up order
1. Check v1.5 CI; repair any failures only on the feature branch.
2. Independently test `pg_dump`/ `pg_restore` with an authorized empty isolated PostgreSQL instance, including `public`, roles, owner, ACL, extensions and real query parity.
3. Continue 1,814 draft and 580 beta short pages with subject-specific evidence/issue analysis in `pending_review`, never filler text or invented holdings.
4. Obtain lawful API authorization and verify case references; arrange qualified legal review before any verified publication.

## Reproducible 35-table fingerprint run
- Source-controlled read-only script: [restore_35_table_data_fingerprint_20261202.sql](../../scripts/legal_wiki/restore_35_table_data_fingerprint_20261202.sql), GitHub commit `3eb481aa27ab00232c67c9b865f364bc99fac1fe`, blob SHA `c895f34e929ed720dbc86b70d82462cde736c6e9`.
- Executed from the actual committed SQL source on development and isolated schema (only the schema qualifier substituted in the isolated execution): **35/35** table name, row count, normalized content checksum triples identical; each **11,943 rows** total.
- Exact Google Drive SQL mirror, complete readback verified: https://docs.google.com/document/d/1vnCEr9cEeW3_WniH8WrpsLe8yHWCYq0jKHa-vq1zxHM/edit
- This adds one more distinct SQL backup mirror to the v1.2 manifest, making **17 SQL backups total**; does not produce an independently restored PostgreSQL server.
