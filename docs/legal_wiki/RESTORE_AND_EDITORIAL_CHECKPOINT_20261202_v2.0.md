# LAWYGO TOTAL — 2026-12-02 v2.0 checkpoint: P1 100/100 canonical review drafts completed

## Safe scope and source of truth
- Prior [v1.9 checkpoint](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261202_v1.9.md) preserved. Branch `feature/legal-wiki-lw05-09` in `skvive/lawygototal`, never modify default/production branch or legal publication flags in this research run.
- Neon project `red-dream-20992254`: development branch `br-winter-bonus-a1s7vvon`, isolated same-cluster restore branch `br-bitter-tooth-a1hgy4oj`, cloned schema `lawygo_restore_full_20261202`. Public `users` and other external dependencies are **not** independently restored.
- Existing Google Drive `ChatGPT_Library` backup 15 JSONL docs, previous 32 SQL mirrors retained. New [SQL backup manifest v1.7](https://docs.google.com/document/d/1xzdpkvFogjhUQh6cht2BFF8yUnmuzlcnuN0u4BCUbhI/edit) references three exact new GitHub originals and full-text-verified Drive Google Docs. **35 SQL mirrors total**, no duplicate source files.
- `editorial_quality_amendments` is the existing *canonical, versioned, non-published* table. Do not use `editorial_quality_remediation_versions` as a publication source; its 40 audit rows are retained unmodified.
- `editorial_quality_proposals` first pass of 392 proposals remains as-is, including 100 insufficient formulaic initial suggestions. All new P1 content is inserted only into versioned amendments with two original hashes; no updates/deletes.

## Newly completed P1 individual substantive rewrites
| GitHub migration, source of truth | Initial revision IDs | Inserts | Blob SHA | Full Google Drive text mirror |
|---|---|---:|---|---|
| [100](../../migrations/legal_wiki/100_p1_canonical_amendments_wave3_20261202.sql) | 2854–2873 | 20 | `ece86f39103fbf8ef14f978163467cfb249afe93` | [Drive](https://docs.google.com/document/d/1vKfsVbpAPwd_SJjgRxZt8pmv69Zbmk-YJIl5fc44xWc/edit) |
| [101](../../migrations/legal_wiki/101_p1_canonical_amendments_wave4_20261202.sql) | 2874–2893 | 20 | `ee3fdbab7104303589d59d539a5d768fdfd47a9c` | [Drive](https://docs.google.com/document/d/14YPMr1Hq944R76S1e9CVkB7izz6vXJZ_t6Dss6vOww4/edit) |
| [102](../../migrations/legal_wiki/102_p1_canonical_amendments_wave5_20261202.sql) | 2894–2913 | 20 | `0d88ec794a138b8b797feb8cc6c16dbb91458e87` | [Drive](https://docs.google.com/document/d/1YhXaZPOLyLHPutAxw-yXvIQL-tKUsbyLclSD2wTqNVE/edit) |

- Each candidate written against actual exact original `wiki_revisions.body_markdown` MD5 and earlier `editorial_quality_proposals.proposed_body` MD5; checks draft status, AI draft author, `demo` tenant, `pending_review`, and no prior amendment for the target; `ON CONFLICT DO NOTHING` idempotence.
- All 60 new documents individually cover the case-specific issue, reproducible evidence, counterargument and unresolved official legal/contract verification; no invented case citations and no claim of real primary-source verification.
- 20 existing version-1 + 20 pre-existing version-2 entries for 2814–2833, and earlier v1 wave2 entries 2834–2853, remain untouched. **P1 target 100/100** revision IDs **2814–2913** have canonical latest text.
- **Current canonical amendments: 120 physical rows, 100 unique revisions**, all source/prior-proposal MD5 matches 120/120, all `pending_review`. Latest-version-only 100/100 each have body length **at least 701 characters**, 100/100 have both MD5s and pending status. Some older superseded v1s are shorter; not all 120 versions meet the 650-character threshold, and length alone is not a legal quality certification.
- Initial unreviewed AI proposals 392 and public beta pages 770 **remain unchanged**. No attorney review, no verified-publication flag.

## Same-cluster isolated logical replay and tests
- Exact GitHub 100/101/102 source SQL replayed into development and, after replacing only `legal_wiki.` with `lawygo_restore_full_20261202.`, the isolated restore schema: 60/60 rows in each. Prior canonical versions not overwritten.
- Source-controlled [37-table normalized JSONB fingerprint QA](../../scripts/legal_wiki/restore_all_base_table_fingerprint_20261202.sql): **37/37 table row counts and hashes match**, each database 12,223 physical rows, with created_at excluded *only* for replay timing differences.
- [Tenant-aware search/review QA](../../scripts/legal_wiki/tenant_search_replay_parity_20261202.sql) matches development and restore: `app.tenant='demo'` set transaction-locally then `search_beta_topics('demo','상속',15)` gives **15** identical results; fingerprint `a7fb79d9be40b9a4bf7b5ace328986f2`. `review_digest` for 3,003 revisions `a35677f2cabfd6f76ddd37ed712c7a4d` unchanged.
- Underlying `wiki_revisions` original content fingerprint `f2936c3acea9a46767dd9590e55a64bc` unchanged; lawyer reviews 0, qualified verified revisions 0, actual case embeddings 0, original published beta 770.
- GitHub Actions from SQL 102 commit `a3709d6dc87fe048724af5445d7f6a40941fc48a`: **all five completed success** (legal wiki pilot, synthetic test only for E5, website visual regression, edge-first, newsletter, brand/PAN). This new v2.0 documentation commit will initiate its own CI; check it separately.

## Important remaining gates / queue
1. **P1 editorial preparation completed 100/100; P1 is not legally signed off.** Obtain primary-law and case sources with proper redistribution permission and human legal review before any publication.
2. **P2 22 packet reviews** need exact official legal texts, effective dates, revision-to-revision and before/after comparison; prior [Drive comparison packets](https://docs.google.com/document/d/1hbR2HC4t3Ply2LbAEGWkUQXCbHSegcObS-aSnP0Fk_E/edit) kept.
3. Additional short-source articles still lack independent editorial proposals: draft 1,754; beta 520, archived 3. Do not pad by length or publish unverified material.
4. **Not done**: independent standalone PostgreSQL `pg_dump/pg_restore` backup/recovery including roles, owners, privileges, `public.users`, `public.lawyer_verifications`, `vector`, `pg_stat_statements`, external role/extension parity. Matching isolated Neon cluster schema is *not* independent server restoration.
5. Official `kr-law-go` source continues `enabled=false`, `redistribution_allowed=false`; authorized OC/API credential and redistribution rights not established. Real precedent E5/embeddings remain zero. No lawyer signatures and no production promotion or unreviewed expert badge.
6. Next tasks: check v2.0 GitHub CI, preserve and update Drive handoff/queue, then research remaining short wiki articles or tackle independent restoration only in a legitimately permitted isolated environment.


## Addendum: reproducible P1 100-candidate read-only QA
- Added [source-controlled P1 canonical QA](../../scripts/legal_wiki/p1_100_canonical_latest_quality_qa_20261202.sql) (`cf3b132b777088c154e589c940027c0493f0ad4d`, blob `84fe41c599e3a58bcbf09924c28b0858b41384d5`); source-controlled `SELECT` only.
- Executed exact GitHub SQL against both dev `legal_wiki` and isolated `lawygo_restore_full_20261202` schemas: `passed_schema_data_guardrails=true` both, 100 distinct latest revisions, 100 original/old-proposal hashes verified, 100 pending, 100 lengths ≥700 chars (min 701), 100 correct latest version numbers, 120 preserved historical amendment rows, 40 sidecar audit rows.
- P1 latest revised text fingerprint `e87f69d9383150014ab0446918b66f75` identical on both sides. Original source fingerprint `f2936c3acea9a46767dd9590e55a64bc` unchanged; lawyer reviews/case embeddings remain zero.
- Direct [Drive verified source mirror](https://docs.google.com/document/d/1Kl75MVwHFELENi9oQSbYnXM-03kh9HnufMEATNKVU50/edit) and [v1.7 manifest addendum](https://docs.google.com/document/d/1xzdpkvFogjhUQh6cht2BFF8yUnmuzlcnuN0u4BCUbhI/edit). Total source-controlled SQL Google Docs mirrors **36**; source folders and earlier backups preserved.
- This quality/evidence structure QA is **not** verification of any cited legal proposition, source licensing, independent disaster recovery, or attorney signoff.


## Addendum: P2 22 comparison packet immutable provenance
- Existing 35,835-character [Drive P2 before/after review packet](https://docs.google.com/document/d/1hbR2HC4t3Ply2LbAEGWkUQXCbHSegcObS-aSnP0Fk_E/edit) was retrieved and parsed in full; **22/22** numbered sections have original text, proposed text, source/proposal hashes and an explicitly unfilled lawyer-review slot. Unique IDs: 66, 67, 90, 91, 150, 204, 205, 247, 1264, 1363, 1779, 1960, 877, 913, 919, 920, 922, 926, 930, 933, 937, 940. Run groups **12 deepening + 10 priority**.
- Extracted each exact document-listed original MD5, proposed MD5, run_key, status and revision_id and committed [P2 read-only provenance QA](../../scripts/legal_wiki/p2_22_review_packet_provenance_qa_20261202.sql), commit `d52f0b5ab4c242685f24954dc6456be2dc109d18`, blob `7f43f1fa12058ca11586967da5c7d3256d1ea599`. Checks source matches as historical data, not primary-law validity.
- Running exact GitHub QA on dev and same-cluster isolated restore returned identical `passed_document_database_provenance=true`, source hash 22/22, proposed hash 22/22, original status+tenant 22/22, pending review 22/22, full provenance fingerprint `728fb89604e712c63fa3de709d6a766e`; lawyer reviews remain 0.
- [Drive full-text mirror](https://docs.google.com/document/d/1kaOyyfsQW2DYMWaaJpJqie3yil3pXT_by8T5FluvjFg/edit) verified against the source GitHub SQL and the required `ChatGPT_Library` parent, [Drive v1.7 SQL manifest addendum](https://docs.google.com/document/d/1xzdpkvFogjhUQh6cht2BFF8yUnmuzlcnuN0u4BCUbhI/edit). **37 source-controlled SQL text mirrors now**, prior source documents retained.
- No official law.go.kr contents or cases were imported here, no current effective-date/exception checking was performed, no qualified lawyer signed. P2 still **not legally approved**, production change forbidden.
