# LAWYGO TOTAL — 2026-12-03 v2.1 continuation checkpoint

## Scope / don't invalidate earlier work
- Previous [v2.0 checkpoint](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261202_v2.0.md) remains source history. P1 100 latest high-detail editorial drafts and P2 22 preserved comparison packets retain existing pending-review status and references. No changes to original `wiki_revisions`, earlier proposals or original 770 unverified published beta pages.
- Source GitHub `skvive/lawygototal` branch `feature/legal-wiki-lw05-09`; development Neon project `red-dream-20992254`, dev branch `br-winter-bonus-a1s7vvon`; isolated Neon logical restore `br-bitter-tooth-a1hgy4oj` with `lawygo_restore_full_20261202`. Default/prod branch and default Neon DB untouched.
- Existing `ChatGPT_Library` prior 37 SQL mirror Docs and 15 JSONL original backups retained. [Google Drive SQL incremental manifest v1.8](https://docs.google.com/document/d/1brfch9Pr-u2JbZyI-ZW0odpjYWupaC_wHuQVvjPh52c/edit) includes three new unique exact-source SQL text mirrors; **40 SQL mirrors cumulative**, not independent binary DB backup.

## New individual editorial proposal sources, 20 beta + 20 draft
| Migration source | IDs | source SHA | exact Drive mirror |
|---|---|---|---|
| [103 beta short pending](../../migrations/legal_wiki/103_beta_short_editorial_proposals_20261203.sql) | 139–149,151–159 (20) | `ad3419ff038fa952ae15091007423433bc25d9f5` | [Google Doc](https://docs.google.com/document/d/1XGtndKoszaGwHYD4gHHmyDul_gUTtUNaAVWocolVtbQ/edit) |
| [104 draft short pending](../../migrations/legal_wiki/104_draft_short_editorial_proposals_20261203.sql) | 951–970 (20) | `98ee03a13b3d40a9024bb447425f4b1170f05d91` | [Google Doc](https://docs.google.com/document/d/1H1Test30tcnXNeVNXerUFDjoFcYGyFhRF4pETjg006M/edit) |
| [Reproducible read-only 103+104 QA](../../scripts/legal_wiki/proposals_103_104_quality_qa_20261203.sql) | both runs, 40 target revisions | `5d32796fc7b2d57308130d60073f8dd9898058de` | [Google Doc](https://docs.google.com/document/d/1V_f53Nzmvi0K9fz5oJJHq_M-bq9GWjsUpseXEeX7kwo/edit) |

- 103 original 20 beta revisions: individualized issue definition, source document/trace evidence, counterargument, and legislation/time-applicability checks. All are **additional** internal `pending_review` draft proposals: no publication.
- 104 initial version used a >=700-character result threshold, admitting 8, and was then corrected without adding filler to >=600 and replayed for the remaining 12. The **final** source blob above is canonical, inserts 20/20 in a fresh isolated replay; development already has all 20. All source/original MD5s match and no duplicate revision in these new runs. Minimum full proposed body length **668** chars, beta min **796** chars; length is not legal accuracy.
- Source-controlled QA reports `passed_guardrails=true` in **both dev and isolated restore**; 40 distinct, 20+20, 40 source MD5 matched, 40 `pending_review`, 40 original documents <500 chars, 40 proposed text >=600 chars. New proposal fingerprint `33f39201bb29a7b3bd4617c4a480823c` identical on both.

## Verified nonprod parity and unchanged originals
- Existing 37 base tables each total **12,263 physical rows** in development and same-Neon-cluster isolated logical restore. Reused source-controlled `restore_all_base_table_fingerprint_20261202.sql`: **37/37** table row count and normalized JSONB MD5 (excluding replay-generated `created_at`) identical; no mismatches.
- `wiki_revisions` total **3,003**; original text fingerprint `f2936c3acea9a46767dd9590e55a64bc` unchanged. `editorial_quality_proposals` **432** total, up from 392, all 40 new pending. P1 canonical amendments **120 rows, latest 100 distinct completed editorial drafts**, sidecar audit 40. Original published-beta pages **770**, verified legal revisions **0**, qualified lawyer reviews **0**, actual precedent embeddings **0**.
- Remaining source documents below 500 chars without a separate editorial proposal: **draft 1,734, published beta 500** (archived 3 untouched).
- Existing tenant/search QA: `app.tenant='demo'`, `search_beta_topics('demo','상속',15)` gives the same 15 results fingerprint `a7fb79d9be40b9a4bf7b5ace328986f2`; digest for 3,003 revisions same fingerprint `a35677f2cabfd6f76ddd37ed712c7a4d`. Two branch results equal.
- Existing P1 latest-100 QA: `passed_schema_data_guardrails=true`, latest text fingerprint `e87f69d9383150014ab0446918b66f75` equal both. Existing P2 22 packet QA: `passed_document_database_provenance=true`, packet fingerprint `728fb89604e712c63fa3de709d6a766e` equal both. Neither guarantees legal correctness.
- GitHub Actions for migration 104 final source commit `ff70a13a769ca22e6331571544a574ee4e710dba`: **all 5/5 successful** (website visual, edge, newsletter, brand/PAN, Legal wiki pilot/synthetic E5). QA script commit `8f358014a2bc805a8bbc82caf6e2f45b1a122170` had 3/5 success, 2 still running at checkpoint read; check later and separately check this documentation commit. CI E5 uses synthetic text, not real court precedents.

## Non-negotiable blockers
- The independent full `pg_dump/pg_restore` to a separately hosted PostgreSQL instance including owners, global roles/grants, `public.users`, `public.lawyer_verifications`, extension `vector` / `pg_stat_statements`, and CLI-level disaster recovery **has not been performed**. Same-cluster schema/row hashes ≠ independent DR.
- `kr-law-go` is still `enabled=false` and `redistribution_allowed=false`; no verified legal-content OC key or redistribution authorization. No real statutes/cases imported and no genuine precedent embeddings.
- No human lawyer sign-off, no official law/case effective-date review for P2, no approval labels or automated public legal publication. The new AI material is unverified review copy.

## Queue and next actions
1. Recheck most recent GitHub commit CI runs; do not infer success from earlier commits.
2. Keep individually meaningful, original-MD5 guarded and `pending_review` content on remaining 1,734 short draft and 500 short beta pages. No mechanical word padding; do not overwrite previous drafts.
3. P2 22 original/source legal effective-date checks and licensed/approved attorney review. Previous [P2 comparison packet](https://docs.google.com/document/d/1hbR2HC4t3Ply2LbAEGWkUQXCbHSegcObS-aSnP0Fk_E/edit) still exists.
4. Arrange authorized independent PostgreSQL server/CLI and run full restore, owner/ACL, public dependencies, and application test parity; don't claim completed until actual independent results.
5. Keep Drive manifest, handoff and task queue append-only, verify full readback and parent. No prod/deploy/approval.


## Supplemental isolated role/public dependency inventory, 2026-12-03
- Ran the already source-controlled READ-ONLY [dependency audit](../../scripts/legal_wiki/restore_external_dependency_audit_20261202.sql) on isolated Neon branch. PostgreSQL **18.7**.
- Role `legal_wiki_lw04_probe` present; source and clone have matching three explicit table grants (`wiki_revisions SELECT`, `wiki_topics SELECT,INSERT`), `extra_grants_not_recreated=0`.
- Installed cluster-local extensions: `vector 0.8.7`, `pg_stat_statements 1.12`, `plpgsql 1.0`. These versions were only inspected within the same Neon cluster, **not restored to a second independent cluster**.
- `qualified_verified_revisions` view still references `public.users`, `public.lawyer_verifications`; `approve_and_publish` uses `public`. An independent global/public schema, PostgreSQL roles/owners, extensions, grants, and genuine CLI `pg_dump/pg_restore` roundtrip remain unverified. **Do not change approval or production gates.**
