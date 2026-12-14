-- Read-only verification of LAWYGO P1 amended candidates (with original proposal and source digest guards).
-- Run unchanged on dev legal_wiki, and with isolated schema prefix on restored copy.
WITH audit AS MATERIALIZED (
SELECT a.run_key,a.revision_id,a.amendment_version,a.source_hash,a.prior_proposal_hash,
  a.revised_proposed_body,a.amendment_reason,a.review_state,
  (p.revision_id IS NOT NULL) AS original_proposal_present,
  (r.id IS NOT NULL) AS original_revision_present,
  (a.source_hash=md5(r.body_markdown)) AS original_source_md5_ok,
  (a.prior_proposal_hash=md5(p.proposed_body)) AS unmodified_prior_proposal_md5_ok,
  (a.revised_proposed_body LIKE '%## 대조할 원본 자료와 검증 순서%') AS evidence_section_present,
  (a.revised_proposed_body LIKE '%## 예상 반론과 평가상 유의점%') AS objections_section_present,
  (a.revised_proposed_body LIKE '%## 최신 법령·판례 및 전문가 검수 보류%') AS legal_review_hold_present,
  (a.revised_proposed_body NOT LIKE '%자료 1(%') AS formulaic_substitution_absent
FROM legal_wiki.editorial_quality_amendments a
LEFT JOIN legal_wiki.editorial_quality_proposals p
  ON p.run_key=a.run_key AND p.revision_id=a.revision_id
LEFT JOIN legal_wiki.wiki_revisions r ON r.id=a.revision_id
)
SELECT count(*)::int AS amended_candidates,
       count(DISTINCT revision_id)::int AS unique_revisions,
       count(*) FILTER(WHERE run_key='wiki-quality-20261202-v1' AND amendment_version=1)::int AS p1_v1,
       count(*) FILTER(WHERE original_proposal_present AND original_revision_present)::int AS old_records_preserved,
       count(*) FILTER(WHERE original_source_md5_ok AND unmodified_prior_proposal_md5_ok)::int AS old_hashes_match,
       count(*) FILTER(WHERE evidence_section_present AND objections_section_present AND legal_review_hold_present)::int AS specific_review_sections,
       count(*) FILTER(WHERE formulaic_substitution_absent)::int AS formulaic_substitution_removed,
       count(*) FILTER(WHERE review_state='pending_review')::int AS pending,
       COALESCE(md5(string_agg(run_key||':'||revision_id::text||':'||amendment_version::text||':'||
          source_hash||':'||prior_proposal_hash||':'||md5(revised_proposed_body)||':'||
          md5(amendment_reason)||':'||review_state,'|' ORDER BY run_key,revision_id,amendment_version)),'') AS content_fingerprint,
       (SELECT count(*) FROM legal_wiki.editorial_quality_proposals)::int AS original_proposals_unchanged,
       (SELECT count(*) FROM legal_wiki.wiki_revisions)::int AS original_revisions_unchanged
FROM audit;
