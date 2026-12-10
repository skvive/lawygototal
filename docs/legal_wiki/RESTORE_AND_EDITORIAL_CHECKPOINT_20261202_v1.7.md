# LAWYGO TOTAL — 2026-12-02 v1.7 continuation and editorial quality triage

## Existing state and nonproduction scope
- Baseline [v1.6](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261202_v1.6.md); no original files removed or overwritten.
- GitHub `skvive/lawygototal` branch `feature/legal-wiki-lw05-09`.
- Neon project `red-dream-20992254`, dev branch `br-winter-bonus-a1s7vvon`, isolated restore branch `br-bitter-tooth-a1hgy4oj` with schema `lawygo_restore_full_20261202`.
- Never change the default branch, production deploy, `wiki_revisions`, or `kr-law-go` source authorization flags.
- Backups/parent: Google Drive `ChatGPT_Library` incremental [v1.4 manifest](https://docs.google.com/document/d/1-LZ3AG7C4albX8ePOJCUPCbx-0uppegZTnByOCXOUHM/edit), 24 exact-text SQL mirrors + original 15 JSONL backup documents. Older manifest versions remain preserved.

## New additive editorial proposals (no automatic publication)
| Migration | Target | Revisions | Verified commit |
|---|---|---|---|
| [094](../../migrations/legal_wiki/094_beta_short_editorial_proposals_20261202.sql) | Unverified published beta | 119–138 (20) | `deadeae93da6848f9da29092f9777b410dbbd1c4` |
| [095](../../migrations/legal_wiki/095_priority_short_draft_deepening_20261202.sql) | Unpublished draft | 927–950 noncontiguous (20) | `48d63825594bec95f34dfe92aac8788c8734c038` |

- Insert-only into `legal_wiki.editorial_quality_proposals`, with tenant/status/source MD5/de-duplication checks. Added 20 + 20 distinct `pending_review` proposals in dev and replayed 20 + 20 in isolated cloned schema after confirming 352 previous records.
- **392 total distinct pending editorial proposals**: 274 draft-linked, 118 beta-linked; every source hash matches 392/392, no duplicate revision targets, all 392 `pending_review`.
- Original 3,003 `wiki_revisions` fingerprint `f2936c3acea9a46767dd9590e55a64bc` unchanged. Original beta count 770 and qualified lawyer approvals 0; real case embeddings 0.
- Short (less than 500 characters) originals with no proposal: draft 1,754/2,028; unverified published beta 520/638; archived 3.

## Isolated restore and regression
- Exact 094+095 GitHub SQL replayed with only `legal_wiki.` to `lawygo_restore_full_20261202.` replacement on cloned schema.
- **12,063 rows each across 35 physical tables** on development and isolated restore; re-executed [source-controlled hash QA](../../scripts/legal_wiki/restore_35_table_data_fingerprint_20261202.sql); 35/35 table row counts and normalized content hashes match. Replay-generated `created_at` is intentionally excluded from these hashes.
- Re-executed [tenant-aware search/review digest QA](../../scripts/legal_wiki/tenant_search_replay_parity_20261202.sql) on each: same 15 `상속` search results with fingerprint `a7fb79d9be40b9a4bf7b5ace328986f2`; 3,003 original revision digest fingerprint `a35677f2cabfd6f76ddd37ed712c7a4d`; verified/approved views remain empty.
- Previous isolated probe-role schema USAGE/table grants mirrored 3/3; not changed this round.

## **Important newly detected content-quality debt — not legal approval**
- New source-controlled, **read-only** [editorial quality guardrail audit](../../scripts/legal_wiki/editorial_quality_guardrails_20261202.sql), commit `acbddae849fae0733ff01bd88ef50e85f3d04c12`. Run on both dev and isolated restore with identical **17 grouped cohort result rows** and classification:
  - **P1: 100** early `wiki-quality-20261202-v1` proposals are formulaic (mechanically numbered evidence in 100/100), have a very small added-text margin (minimum +23 chars), and have no explicit case-law verification cue. **Flag for substantive subject-specific rewrite and professional source review**; do not treat as publication-ready.
  - **P2: 22** earlier full-rewrite proposals (12 `wiki-deepening-20261202-v1` + 10 `wiki-priority-short-20261202-v1`) preserve the source MD5 but are not verbatim-prefix appendices. This is not automatically defective: **require human before/after comparison**.
  - **P3: 270** later subject-specific appendices preserve source prefix and present evidence/case-law review cues; **still unverified**, not approved by a lawyer and not necessarily substantively correct.
- The audit checks structural signals only, **not** statute authenticity, case precedents, legal correctness or professional approval.
- Older 122 proposals remain untouched while we classify them; no destructive update of prior original review proposals. Separate remediation must preserve old versions and gain qualified review before merging.
- An earlier all-proposal aggregate check showed all 392 extended proposal body lengths and source digest validity; only 270/392 were verbatim-prefix appendices. This distinction must survive future summaries.

## Direct Google Drive backup verification
- 094 source SHA `4b364c893b823ac56282758d17f8c2c6b154afcf`, exact-text Google Doc: https://docs.google.com/document/d/1EnXwbuBzQL4SrKKXa6Hx7OkDAvLIWeJoaKkbtYUE4uc/edit
- 095 source SHA `f2bbd4c6767f8430afeb67a1a1cf97ed66991740`, exact-text Google Doc: https://docs.google.com/document/d/1ThZkrfnJTBmIpcDbS0Vppe4Tm5hPYa--mWtJCPhNoAo/edit
- Audit source SHA `92f8ba8717c89937e9dbd073a508bda2c67423ff`, exact-text Google Doc: https://docs.google.com/document/d/1M-ceGE6a9Aa3ODvADgaaCOrVC-e49r5fAemPXI7Y5nI/edit
- All 3 copies fully read back equal to GitHub body and located in the established `ChatGPT_Library` parent. Previous 21 SQL mirrors untouched → **24 total**. All are Google Docs text mirrors, not a native pg_dump archive.

## CI and remaining gates
- Prior v1.6 checkpoint GitHub commit `42b2d4129fd297fc1cfa60d885fa133f7d024b06`: **5/5 GitHub Actions completed successfully** (includes *synthetic* E5 QA, not real precedent retrieval).
- For current source/audit commits, check corresponding CI again after each follow-up; initial audit commit `acbddae849fae0733ff01bd88ef50e85f3d04c12` had 3 completed-success and 2 in-progress.
- This same Neon project schema-clone rehearsal is **not** independent `pg_dump/pg_restore` to a different PostgreSQL server. `pg_dump`, `psql`, `docker` commands were not present in current container; no separate permissioned target server/connection provided. `public.users`, `public.lawyer_verifications`, role ownership and independent extensions/grants must be tested in such a server before claiming disaster-recovery readiness.
- Official law.go.kr OC and authorized redistribution remain unverified. `kr-law-go.enabled=false`, `redistribution_allowed=false`; 0 official raw precedents, 0 real embeddings, 0 lawyer approvals. Original 770 published beta documents are **not legally verified**; do not auto-promote.

## Next tasks
1. **Fix quality debt before mass expansion**: inspect and rewrite 100 formulaic proposals in a versioned way that retains each original proposal as an audit trail; review 22 full replacements with controlled before/after diffs.
2. Continue subject-specific pending review proposals for short originals lacking coverage (draft 1,754; beta 520), with source hashes and duplication guards.
3. Independent PostgreSQL backup/restore CLI, including public schema, roles/ACL/owner/extension validation.
4. Obtain legitimate API and legal redistribution authorization, then actual primary source validation and precedent QA.
5. Qualified lawyer review/signoff, then deliberate—not automatic—publication promotion.
6. Confirm v1.7 commit CI; update Drive session handoff and queue; reuse backups.
