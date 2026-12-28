# LAWYGO TOTAL — 2026-12-02 v1.4 continuation delta (development only)

## Previous authoritative checkpoint / no duplicate
- Prior v1.3 source: [RESTORE_AND_EDITORIAL_CHECKPOINT_20261202_v1.3.md](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261202_v1.3.md).
- Prior backup 15 JSONL Google Docs and 081–085 SQL backup records are reused, not overwritten or duplicated.
- Latest resumed Google Drive record (append-only update): https://docs.google.com/document/d/1cQlFlhfelvhvC-1l5m0pCbGdahThdPedakpGrOKZ2yA/edit
- Latest task queue (append-only update): https://docs.google.com/document/d/11IW1pgbz9RE-mw_1euO9wviRfONON2S-gnfvAjn8RSg/edit
- New incremental backup manifest: https://docs.google.com/document/d/1IBildB570Vd3uzdFYwLdq2M4dQIANxz8iHRPUCHjtbg/edit

## New source-guarded editorial changes
1. [086 beta review SQL](../../migrations/legal_wiki/086_beta_short_editorial_proposals_20261202.sql), commit `a1b580966eee2bc5476e954e334f07a6f8ddf76e`: 20 tailored `pending_review` proposals for published-beta revisions 35–54.
2. [087 draft deepening SQL](../../migrations/legal_wiki/087_priority_short_draft_deepening_20261202.sql), commit `096e6afedb91a912ea2b2eed67c3cd888aed7434`: 20 tailored `pending_review` proposals for unverified draft revisions 840–859.
3. Both scripts are INSERT-only into `legal_wiki.editorial_quality_proposals`, source MD5 guarded and `NOT EXISTS` deduplicated. Development branch `feature/legal-wiki-lw05-09`; no production publication.
4. QA: 40/40 proposals were inserted, match their unchanged source hashes, retain draft or beta status and `pending_review`, and meet the intended detail-length thresholds.
5. Development DB latest: topics 3,000; original revisions 3,003; draft 2,230; beta-published 770; editorial proposals **232**; qualified-lawyer reviews **0**; precedent vectors **0**.
6. Source revision content fingerprint unchanged: `f2936c3acea9a46767dd9590e55a64bc`.
7. Short texts under 500 characters: draft 2,028 (no editorial proposal **1,834**); beta 638 (no editorial proposal **600**); archived 3.

## Isolated database replay and source dependency audit
- Neon development: project `red-dream-20992254`, branch `br-winter-bonus-a1s7vvon`.
- Neon isolated restore: branch `br-bitter-tooth-a1hgy4oj`, schema `lawygo_restore_full_20261202`.
- Replayed the exact 086 and 087 GitHub SQL into the isolated restore schema after the existing 081–085 sequence.
- All **35/35** physical base tables have matching per-table normalized JSONB fingerprints (excluding recomputed `created_at`). Total **11,903 rows** on each side, 0 mismatches.
- [Read-only external dependency audit](../../scripts/legal_wiki/restore_external_dependency_audit_20261202.sql), commit `e20ad4a1e2b47a759e0ead6db4ec5d66f789b814`, executed successfully on isolated branch. Findings:
  - `public.users` and `public.lawyer_verifications` are referenced by `qualified_verified_revisions` view.
  - `approve_and_publish` function references `public` tables.
  - Installed extensions: `vector` 0.8.7, `pg_stat_statements` 1.12, `plpgsql` 1.0.
  - Source has three explicit privileges for role `legal_wiki_lw04_probe` (select wiki_revisions, select/insert wiki_topics); isolated replica intentionally did not copy them.
  - Required for complete independent restore: `public` schema, extension availability, role setup, grants, ownership and actual separate-instance `pg_dump/pg_restore` CLI roundtrip.
- This is a **schema-and-data rehearsal**, not proof of a complete independent PostgreSQL disaster recovery restoration.
- The 086, 087 and dependency audit SQL each have exact-text Google Docs backups in `ChatGPT_Library` (3/3 checked). Previous nine SQL backups unchanged; 12 total.

## Remaining task gates
- OC API credentials, lawful source usage and redistribution permission unverified. `kr-law-go` stays `enabled=false`, `redistribution_allowed=false`.
- No raw authorized precedent imports; no real-precedent E5 embedding or retrieval benchmark. Synthetic E5 workflow success is not validation against judicial primary sources.
- No lawyer signoff and no verified published pages. All 770 beta pages remain beta-unverified.
- Next priority: preserve production status; run an authorized isolated CLI dump/restore with roles and grants, while continuing *specific* legally cautious research proposals for 1,834 draft / 600 beta short pages.

## CI
- Audit commit `e20ad4a1e2b47a759e0ead6db4ec5d66f789b814`: five workflow suites succeeded—Legal wiki pilot with synthetic E5, visual, edge-first, brand/PAN, newsletter. This v1.4 docs commit triggers a further CI run.
