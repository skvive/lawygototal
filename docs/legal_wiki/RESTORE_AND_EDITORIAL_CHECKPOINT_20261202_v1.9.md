# LAWYGO TOTAL — 2026-12-02 v1.9 verified quality-debt remediation

## Starting point and nonproduction boundaries
- Baseline [v1.8](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261202_v1.8.md) fully preserved. `skvive/lawygototal`, branch `feature/legal-wiki-lw05-09`.
- Neon project `red-dream-20992254`: development `br-winter-bonus-a1s7vvon`, isolated restore `br-bitter-tooth-a1hgy4oj` with restored `lawygo_restore_full_20261202` schema.
- Do NOT change prod/default branches, original `wiki_revisions`, existing `editorial_quality_proposals` and approved-source flags; do NOT auto-approve AI outputs.
- [Drive SQL manifest v1.6](https://docs.google.com/document/d/14z7c1YczHsn6IBilG9z9nQr0GhVZKZwqtH6bGrMg6jw/edit) directly in `ChatGPT_Library`, full readback verified; 32 cumulative distinct source SQL text mirrors and original 15 JSONL documents retained. Prior [v1.5](https://docs.google.com/document/d/1j0YAKMRBCsdRcNQZcFMh71zE4jJQYJHmEvwKoPgwSoM/edit) unchanged.

## P1 corrections in place, with old versions retained
- Previous P1 audit: 100 formulaic, insufficient 23-character old-proposal expansions. Their original version remains unmodified.
- New [096 additive sidecar schema](../../migrations/legal_wiki/096_quality_remediation_versions_schema_20261202.sql) was created to keep full independent review drafts separate from old proposals; never visible on public publication path.
- New [097 source-guarded P1 wave 1](../../migrations/legal_wiki/097_quality_remediation_p1_wave1_20261202.sql) for draft revision 2814–2833, 20 substantive new candidates, hash-guarded on BOTH original revision and old proposal.
- New [098 wave 2](../../migrations/legal_wiki/098_quality_remediation_p1_wave2_20261202.sql) for revision 2834–2853, 20 more individual candidates with evidence/alternative/source-applicability review. `editorial_quality_remediation_versions` sidecar holds **40** unique source-guarded private drafts. [Sidecar read-only QA](../../scripts/legal_wiki/quality_remediation_sidecar_parity_20261202.sql) confirms 40/40 original+legacy hashes, 40/40 structural issues/evidence/contradictory positions, 40/40 pending; minimum 726 characters and fingerprint `cd0360e6999ffad0e0015b1eab1089a7` matches between branches.
- During this work we detected **an existing concurrent canonical versioned table**, `editorial_quality_amendments`, containing 20 protected v1 drafts (2814–2833) from v1.8. We preserved them. To reuse the pre-existing version system, [099 protected insert](../../migrations/legal_wiki/099_p1_remediation_amendments_from_sidecar_20261202.sql) inserted 20 wave 1 drafts as **amendment_version=2**, and 20 wave 2 drafts as **amendment_version=1**, with source+legacy hash/old-version guards. **No UPDATE/DELETE**, all `pending_review`.
- The **canonical** `editorial_quality_amendments` now has **60 version rows for 40 unique revisions**: 40 v1 + 20 v2, hashes 60/60, review status pending 60/60. Version 1 for first 20 was retained. Sidecar has overlapping copies for audit only, and **must not** be queried as approved final editorial output. For subsequent P1 work, reuse canonical versioned table rather than creating further staging tables.
- **P1 remaining 60 distinct weak proposals**; P2 [22 before/after review packets](https://docs.google.com/document/d/1hbR2HC4t3Ply2LbAEGWkUQXCbHSegcObS-aSnP0Fk_E/edit) still need human primary-source and lawyer judgment.

## More complete development/clone parity
- Prior [35-table hash audit](../../scripts/legal_wiki/restore_35_table_data_fingerprint_20261202.sql) still matches each original table and **12,063 legacy physical rows** on both branches.
- New source-controlled [ALL 37 base-table fingerprint QA](../../scripts/legal_wiki/restore_all_base_table_fingerprint_20261202.sql) includes 35 original tables, canonical amendments table, and additive sidecar. Both dev and clone have **37 physical tables, total 12,163 rows**, all 37 counts and normalized JSONB content MD5 hashes match; `created_at` excluded only to disregard replay timing.
- Underlying 3,003 `wiki_revisions` and body fingerprint `f2936c3acea9a46767dd9590e55a64bc` unchanged. Existing 392 unique `editorial_quality_proposals` unchanged, unverified published beta 770, verified case reviews 0, lawyer reviews 0, real precedent embeddings 0.
- Existing [tenant-aware search/digest QA](../../scripts/legal_wiki/tenant_search_replay_parity_20261202.sql): `search_beta_topics('demo','상속',15)` 15 matching documents fingerprint `a7fb79d9be40b9a4bf7b5ace328986f2`, `review_digest` 3,003 matching fingerprint `a35677f2cabfd6f76ddd37ed712c7a4d` across both.
- This is same-Neon-cluster isolated logical-replay matching, **NOT** a separately hosted PostgreSQL `pg_dump/pg_restore` disaster recovery check.

## Source files and directly verified Drive backups
- 096 [Drive](https://docs.google.com/document/d/1-85jFBTEzePGb_QpsXDgDZpsjfsFi8x-nmJOZsFCJE8/edit)
- 097 [Drive](https://docs.google.com/document/d/1gdBGTztVxL0xAzpa1b2xK1BJT4kMLZANb9h2VN9UBi4/edit)
- 098 [Drive](https://docs.google.com/document/d/1QEYOsAaJNPC4B3jj0rqzv9RClZhmXaumzDzQKChVCA0/edit)
- 099 [Drive](https://docs.google.com/document/d/1HeIL79g0OUDzdUXmwik9HmTvZEBS6wTvVpKltgxu5jk/edit)
- Sidecar QA [Drive](https://docs.google.com/document/d/1GFyTkWT5UFhkWOEYEs5dC0xUv3sbjrxW_oultLWAa3Y/edit)
- 37-table parity QA [Drive](https://docs.google.com/document/d/1IWRTwM6sovvPeFZZuxX9jVTk5NEIZWXY3s0ifHqHtsc/edit)
- All 6 saved under original `ChatGPT_Library` parent and readback-verified against corresponding GitHub UTF-8 sources, no local/internal Library uploads.

## Actual QA and gates
- Prior [v1.8](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261202_v1.8.md) CI successful. Inspect the **new v1.9 documentation commit independently**, not from earlier commit success.
- Existing 392 originals: new P1 versions are not approved; original text/beta publication unchanged. Existing P2 full rewrite comparison likewise not approved.
- Law.go.kr `kr-law-go.enabled=false` and `redistribution_allowed=false`, real OC and redistribution authorization absent; no licensed real precedent ingestion / genuine E5 vector regression.
- No qualified attorney reviews, verified publication, or operational release. Need independent approved PostgreSQL `pg_dump/pg_restore` plus role/owner/ACL/public/users/verifications/extensions `vector` and `pg_stat_statements` verification.
- Next priority: P1 60 further **canonical** versioned substantive reviews; P2 22 legal original-text comparisons with actual counsel; 1,754 short draft and 520 beta originals without separate editorial proposal; restore and legal-source approval gates.
