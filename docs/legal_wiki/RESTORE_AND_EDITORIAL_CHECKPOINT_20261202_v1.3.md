# LAWYGO TOTAL — 2026-12-02 v1.3 non-production continuation checkpoint

## Scope and immutable source
- Repo: `skvive/lawygototal`, branch `feature/legal-wiki-lw05-09`
- Neon project `red-dream-20992254`: development `br-winter-bonus-a1s7vvon`
- Isolated restore branch `br-bitter-tooth-a1hgy4oj`, target schema `lawygo_restore_full_20261202`
- Default/main branch, production release, signed source approvals, and live legal publications **unchanged**.
- Original Drive backup manifest: https://docs.google.com/document/d/1EhW71UCz4gkodeeFU0G0FgcudRynpO1lFuJccBwqWKA/edit
- 15 original JSONL backup Docs remain in original Drive folder, not duplicated or overwritten.

## Live DB facts (development branch)
| Measure | Observed |
|---|---:|
| Topics | 3,000 |
| Revisions | 3,003 |
| Unpublished drafts | 2,230 |
| Beta-published but unverified | 770 |
| Archived | 3 |
| Editorial proposals | **192** |
| Integration proposals | 13 |
| Actual licensed precedent vectors | 0 |
| Lawyer review records | 0 |
| Qualified verified pages | 0 |
| 35 physical base-table rows | **11,863** |

Source revision fingerprint: `f2936c3acea9a46767dd9590e55a64bc` (ordered ID + per-body MD5; checked stable during this session). From original 11,783-row backup, **80 editorial proposals were appended**; no source revisions or beta release state were edited.

## Source-hash-guarded editorial migrations (reapply in order)
- 081 — 10 dev draft proposals, commit `9521187134db47c6486c2f4fe2a23da0a98256a6`.
- 082 — 20 dev draft proposals, commit `bf6cc603bac82142ee19dbba11f558c88eeee84c`.
- 083 — 20 dev draft proposals, commit `88f12dd75376d46b9ab250dd1087c5ad9a181089`.
- 084 — 20 dev draft proposals, commit `e5ffbe8bd14520f32310b6e7c9c31969117ed4b7`.
- 085 — 10 priority beta review proposals, commit `b46bac902b5b7e6db322f54baa8b57f871057b88`.
- All proposals: append-only into `editorial_quality_proposals`, MD5 source guard and `pending_review`. No legal verification or publication implied.

## Isolated full-schema restore rehearsal
- Preexisting `lawygo_restore_test` is the JSONL-reconstituted 11,783-row set; original backup and former schema preserved.
- `scripts/legal_wiki/restore_schema_rehearsal_20261202.sql`: created new schema with 35 tables and copied all original rows, added 43 FKs, 6 views; committed and executed on isolated branch only.
- `scripts/legal_wiki/restore_functions_triggers_20261202.sql`: reconstituted 9 functions and 6 triggers.
- `scripts/legal_wiki/restore_identity_sequence_positions_20261202.sql`: copied exact `last_value` and `is_called` of all 19 sequences (including gaps and empty tables).
- `scripts/legal_wiki/publish_gate_rehearsal_20261202.sql`: isolated subtransaction test confirmed unauthorized `approved` blocked and beta queue triggered; all simulated mutations rolled back.
- Replayed 081–085 in isolated target by replacing the schema qualifier in each fetched, immutable GitHub SQL and checking source MD5; replay insert counts 10+20+20+20+10 = 80.
- **35/35 base tables equivalent** between live development DB and isolated restore, 11,863 rows vs 11,863 rows, 0 mismatches. Compared ordered JSON rows with volatile `created_at` excluded because replay timestamps are expected to change.
- DDL object-count parity in source/clone: tables 35, base columns 276, PK 35, FK 43, UNIQUE 16, CHECK 60, indexes 62, sequences 19, views 6, functions 9, triggers 6.
- Exact normalized definition parity: views 6/6, functions 9/9, triggers 6/6 (schema name substituted only).
- Restore digest test: 3,003/3,003 original content/approval digest equal. Beta search `search_beta_topics('demo','상속',15)` returned equal 15/15 rows.
- Publication rollback audit id 777 remained draft and no review_queue row remained after tests.
- **GAPS:** independent `pg_dump/pg_restore` CLI roundtrip not run; public-schema dependencies, extensions, object owners and external role grants not fully restored; isolated source additionally grants three permissions to role `legal_wiki_lw04_probe`, these were NOT copied for safety. Do not promote to production.

## Source permission/publication gates
- Vercel `lawygototal-rerand` currently displays 11 environment variable **names**, but none named `LAW_GO_OC` (no secret values retrieved).
- Neon legal source `kr-law-go`: enabled=false, redistribution_allowed=false, verified_at=null; queued references 488, raw payloads 0, precedent embeddings 0.
- Reference mapping plans: 450 candidate_lookup, 38 manual_review; no validated canonical primary source.
- Lawyer approvals 0; beta 770 are not qualified verified publications.

## Readiness and next actionable queue
1. Continue individually tailored, MD5-protected, separate pending review proposals for short drafts and priority short beta pages; do not pad text generically. Short drafts 2,028; unannotated count requires live recalculation. Beta short 638; some have proposals but still need actual expert review.
2. Independently run `pg_dump -Fc` on a source-like isolated DB, `pg_restore` into a *new* empty database and verify roles/grants, public dependencies, extensions, constraints, sequences, owners, data fingerprints, runtime functions and triggers. No production writes.
3. Obtain documented legal API OC credentials and rights/redistribution authorization *before* enabling collection. Official guide: https://open.law.go.kr/LSO/openApi/guideResult.do
4. After lawfully obtaining actual precedents, run E5 vector indexing and retrieval benchmarks; previous CI E5 inference was based on synthetic text.
5. Require documented lawyer verification/sign-off, pinpoint statutes, case-specific effective dates, and publication QA before any qualified release.

## CI
- Commit 084 five workflows, including E5 synthetic inference, pilot, visual, edge, brand, newsletter: complete success checked.
- Commit 085 all 5 GitHub Actions workflow runs completed successfully: wiki pilot + synthetic E5, website visual, edge-first routes, brand/PAN discovery, newsletter. Workflow IDs 46837458834 / 46837458934 / 46837458907 / 46837458967 / 46837458840.
