# LAWYGO TOTAL 2026-12-09 v2.6 — 40 more pending proposals, two-schema parity, source preservation

## Baseline and immutability
- Continue from [v2.5](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261204_v2.5.md) on `skvive/lawygototal`, branch `feature/legal-wiki-lw05-09`.
- Production branch `master`, production Neon `br-dark-bread-a1utk6yw`, published statuses, original `wiki_revisions` content, prior proposals and approvals **not modified**.
- These 40 additions are **editorial candidates, NOT lawyer-verified legal advice**. Do not publish or enable law redistribution / real embeddings without official rights and qualified review.
- Real primary-law effective-date checks, negative citation checks, lawyer review and independent external PostgreSQL disaster recovery remain outstanding.

## Source-controlled additions
| Category | Source file | Original IDs | Commit | QA |
|---|---|---|---|---|
| Unverified published beta | [111 SQL](../../migrations/legal_wiki/111_beta_short_editorial_proposals_20261209.sql) | 227–246, 20 | `ec99d2f25997bb985dd893a2287eca26b5b6979c` | 20/20 |
| Unverified AI drafts | [112 SQL](../../migrations/legal_wiki/112_draft_short_editorial_proposals_20261209.sql) | 1031–1050, 20 | `53ce6274d399033d31aef7695b1ba10ae7f4f496` | 20/20 |
| Read-only regression | [111+112 QA](../../scripts/legal_wiki/proposals_111_112_quality_qa_20261209.sql) | 40 distinct | `a15dda673ef04797ee67d458f79cb3e50195f865` | `passed_guardrails=true` |

Each original MD5 is pinned; only original tenant `demo`, expected author and expected publication/draft state, short source, no existing proposal, substantive body >=700, `ON CONFLICT DO NOTHING`. No original article UPDATE, approval, or publication SQL.

## Actual execution and two-schema validation
- Neon project `red-dream-20992254`; developer `br-winter-bonus-a1s7vvon` schema `legal_wiki`; same-Neon isolated rehearsal `br-bitter-tooth-a1hgy4oj` schema `lawygo_restore_full_20261202`.
- Ran the **identical source-controlled SQL** in both schemas (schema prefix substitution for isolated rehearsal). Inserts: 111=20, 112=20 in EACH schema. No preexisting v5 rows before insertion.
- Executed the **actual [111+112 QA](../../scripts/legal_wiki/proposals_111_112_quality_qa_20261209.sql)** in both schemas: `passed_guardrails=true` for each. New rows `40`; distinct `40`; beta `20`; draft `20`; source MD5 `40/40`; `pending_review` tenant `demo` `40/40`; short source `40/40`; substantive bodies >=650 `40/40`; minimum proposed body **756 characters**.
- Both schema proposal fingerprint: `9afe6ede17c486c44ba25ec468bddb19`.
- Unmodified source revisions `3,003`, original complete digest `f2936c3acea9a46767dd9590e55a64bc`. Total editorial proposals **552 → 592**. Historical canonical P1 amendments `120`, P1 remediation sidecar `40`, unverified original published beta `770`. Lawyer reviews `0`; actual legal precedent embeddings `0`.
- Remaining short (<500 characters) sources without candidate: `1,654` AI draft and `420` original published beta = **2,074**.
- This dual-schema equality is **not** proof of a separate independent physical `pg_dump/pg_restore` round-trip; external role/ACL/public object validation remains pending.

## Google Drive backups / cross-check
- Target: existing [ChatGPT_Library](https://drive.google.com/drive/folders/1uoHQA80zRWB89p0563VCuWIqbzX6c9vv), no originals overwritten/deleted.
- [SQL 111 full source](https://docs.google.com/document/d/1nAbwRYuzuQ6RfWw00fUG2nzmikpeuyU31HvjFJK8h3A/edit) → GitHub blob `19f2416f32f0b40d3027bf88c7ebc0dd0384473a`.
- [SQL 112 full source](https://docs.google.com/document/d/1f9XOKX3gCcwuJTeg6Xv6qU42Z8nztdnqYKziXs1i10M/edit) → GitHub blob `61b41284943079d72ae865ae7d79778dbee24d3f`.
- [SQL 111+112 QA full source](https://docs.google.com/document/d/1G5OOj1NQlLaRk1vCSyLZQBnp6q_qDdP2PuMWRxTOA30/edit) → GitHub blob `aa7a3a47965485f525f5aeede2bbe4ced26d8c1b`.
- Three new Google Docs physically stored in `ChatGPT_Library`; each has correct parent. Google Docs display/fetch introduces CRLF and duplicated separators for blank paragraphs. After normalized line endings, doubled empty-paragraph separators, and final newline, source content **3/3 matches GitHub**. Execute the GitHub files, not raw Google Docs display.
- [Drive SQL mirror manifest v2.2](https://docs.google.com/document/d/1I_j81z87ctd4btIC-FF_Z7AJXMCGNaYSyuC21lPM8CQ/edit) saved in same parent; three new unique Docs bring existing 49 SQL full-text mirrors to **52**. All earlier backups retained.

## CI, blockers, and next queue
- GitHub Actions for commit `a15dda673ef04797ee67d458f79cb3e50195f865`: Legal wiki pilot QA **success**, edge performance **success**, newsletter validation **success**, brand/PAN QA **success**, website visual regression **in_progress** when last checked. Recheck rather than mark visual CI as complete prematurely.
- Continue individualized source-pinned short source proposals beyond beta 246/draft 1050; do not make template-only repetitive expansions. Preserve lineage, own detailed opposing interpretations and evidence collection for each case.
- P2 law-review packet 22 mapped subjects remains source-review only (not attorney review); clarify original statutory effective dates and case ratio by official sources, review 247/1363 correction note.
- `kr-law-go.enabled=false` and `redistribution_allowed=false` stay unchanged until rights verified. Official legal sources/precedent redistribution and qualified legal review are required before release. No production release or legal approval requested/attempted.
