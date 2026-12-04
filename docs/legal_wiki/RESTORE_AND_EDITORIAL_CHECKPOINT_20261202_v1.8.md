# LAWYGO TOTAL — v1.8 editorial quality remediation (2026-12-02)

## Source checkpoint
- Previous checkpoint [v1.7](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261202_v1.7.md). This v1.8 round prioritizes **quality debt** before mass increase of pending article proposals.
- Repository `skvive/lawygototal`, feature branch `feature/legal-wiki-lw05-09`. Neon project `red-dream-20992254`: development `br-winter-bonus-a1s7vvon`, isolated restoration `br-bitter-tooth-a1hgy4oj`, restored schema `lawygo_restore_full_20261202`.
- Production branch, public legal content, current `wiki_revisions`, existing `editorial_quality_proposals`, original legal-source permissions and original Google Drive backup documents were **not modified**.
- The v1.7 audit flagged 100 P1 formulaic editorial proposals. The existing 100 records are retained as a permanent audit trail; 20 new independent candidates below do not reclassify them as legally approved.

## New source-controlled, non-destructive remediation
1. [P1 first 20 full rewrites](../../migrations/legal_wiki/remediation/001_p1_formulaic_preserved_20261202.sql) — commit `21af5ee656eefa78e58be54633b36b47215ec021`, Git blob `8411b6e0cae018a9e60f022c8426498c9969d00f`.
   - Adds private `legal_wiki.editorial_quality_amendments` with composite FK to original `editorial_quality_proposals(run_key,revision_id)`, `amendment_version`, original `source_hash`, old proposal `prior_proposal_hash`, revised body, reason and `pending_review`; original proposals remain untouched. This table is not automatically integrated into a public publishing route.
   - Twenty individually rewritten drafts, revision ids **2814–2833**, each with original source MD5 + prior proposed-body MD5 guards; version 1, `pending_review`. The rewrites cover fact-specific issues, evidence comparisons, counterarguments and official-law/case-law review holds. They are **not expert-vetted legal opinions**.
2. [P1 read-only amendment parity QA](../../scripts/legal_wiki/editorial_p1_amendment_parity_20261202.sql) — commit `7f29ce9c556b5c74450695a50c1eb5874b414349`, Git blob `21193d5edfe15f0197bcf24fe7d6ca5b4ee0b7c2`. Verifies old and new versions, source/proposal hashes, reviewed sections, prohibited formulaic numbered-evidence construction, and stable aggregate hash.

Both source files were executed/replayed only on development and isolated restore, with exact GitHub SQL and clone schema prefix replacement. **20/20 candidates inserted** in each. A complete rerun of the QA script gave:
- `amended_candidates=20`, `unique_revisions=20`, `p1_v1=20`.
- `old_records_preserved=20`, `old_hashes_match=20`.
- `specific_review_sections=20`, `formulaic_substitution_removed=20`, `pending=20`.
- New table content fingerprint both databases `2a0c86f4f3f1edf9d593c25bc63ee310`; no mismatch.
- Existing `editorial_quality_proposals=392`, `wiki_revisions=3003`, old original-text fingerprint `f2936c3acea9a46767dd9590e55a64bc` unchanged. `beta_published_revisions=770`, lawyer reviews 0, qualified verified 0.

## Comparison and restoration QA
- Re-ran existing [35-table normalized row fingerprint](../../scripts/legal_wiki/restore_35_table_data_fingerprint_20261202.sql) on **both**: all 35 tables and **12,063 rows** each, hashes and row counts identical. Created-at replay timestamps are excluded intentionally.
- New 36th table checked independently with its own parity QA: 20 rows each. **36 physical tables / 12,083 physical rows each**, across old 35-table + new-table validation. No independent PostgreSQL server used.
- Existing [tenant-aware search and digest](../../scripts/legal_wiki/tenant_search_replay_parity_20261202.sql) on both: `search_beta_topics('demo','상속',15)` returns 15 results with fingerprint `a7fb79d9be40b9a4bf7b5ace328986f2`; `review_digest` 3,003 digest `a35677f2cabfd6f76ddd37ed712c7a4d`; verified publication 0.
- Commit `7f29ce9c556b5c74450695a50c1eb5874b414349` **5/5 GitHub Actions workflow suites completed success**. The E5 scenario uses synthetic data, not actual licensed court cases.

## P2: 22 full replacements in controlled comparison
- Former non-prefix rewrites: 12 `wiki-deepening-20261202-v1` and 10 `wiki-priority-short-20261202-v1`.
- Complete source/proposal before–after texts, source/proposal hashes, lengths, first differing character and review checklist were assembled **without editing either source** into Google Drive [22-item P2 comparison packet](https://docs.google.com/document/d/1hbR2HC4t3Ply2LbAEGWkUQXCbHSegcObS-aSnP0Fk_E/edit). The Google Doc full content was reread against the authored text.
- This is an **unreviewed human-assignment packet**, not qualified lawyer signoff; non-prefix modification by itself does not imply error.

## Persistent Google Drive storage (parent ChatGPT_Library)
- New [P1 migration full-source Google Docs mirror](https://docs.google.com/document/d/1h1KMv2kGVeM44818nNHSBKZBYm_A0-RRjKbhiQrzIlE/edit): complete original text 16,328 characters and parent folder verified; source blob hash above.
- New [P1 repeatable QA Google Docs mirror](https://docs.google.com/document/d/13S8i2H8PaFqUw6fStMgYA_TWsjLO7Cvn6tPIt1ZCDno/edit): complete 2,495-character original text and folder verified.
- Backup [manifest v1.5](https://docs.google.com/document/d/1j0YAKMRBCsdRcNQZcFMh71zE4jJQYJHmEvwKoPgwSoM/edit), re-read verified. Existing 24 source SQL mirrors **reused**, 2 added, **26 SQL mirrors total**, plus original 15 JSONL backup documents unchanged. P2 packet is not counted as a SQL mirror.
- Google Docs mirrors are searchable text, not tested `pg_dump` binary or executable native SQL files; use GitHub source for migrations.

## Explicit gates and queue
1. **P1 priority**: 80 remaining formulaic original proposals without separate rewritten candidates. Preserve every old proposal and add reviewed, source-guarded versions only.
2. **P2**: assign 22 full rewrite comparison packets to a qualified person for authentic law/case citation, omissions, dates, exceptions, and approval. Actual legal review 0.
3. **Coverage**: 1,754 short draft and 520 short beta originals still lack separate individual proposals (counts from v1.7, re-check for concurrent writes before insertion).
4. Independent **pg_dump/pg_restore** to a separately approved PostgreSQL instance remains **NOT RUN**; global roles/owners/ACL, `public.users`, `public.lawyer_verifications`, extensions (`vector`, `pg_stat_statements`) must be reproduced. This same-Neon isolated schema comparison is not a disaster-recovery claim.
5. Official law.go.kr source `kr-law-go` remains `enabled=false`, `redistribution_allowed=false` pending valid OC and licensed redistribution. Real precedent source/embeddings **0**, qualified lawyer reviews/approvals **0**, existing 770 unverified published-beta pages must **not** be labeled approved or automatically promoted.
6. Confirm new v1.8 checkpoint commit CI separately; preserve backups and update the Google Drive session queue/handoff.
