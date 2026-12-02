-- LAWYGO TOTAL 2026-12-02: read-only P1 versioned remediation integrity and parity QA.
-- Run as-is on dev; replace only "legal_wiki." with cloned schema for isolated restore.
-- The remediation sidecar never certifies statutes, precedents or lawyer review.
WITH audit AS MATERIALIZED (
 SELECT v.remediation_key,v.revision_id,v.legacy_run_key,v.source_hash,v.legacy_proposed_hash,
        v.review_state,v.candidate_body, r.tenant,r.status,r.author_id,
        r.body_markdown,p.proposed_body,
        md5(v.candidate_body) AS candidate_md5
 FROM legal_wiki.editorial_quality_remediation_versions v
 JOIN legal_wiki.wiki_revisions r ON r.id=v.revision_id
 JOIN legal_wiki.editorial_quality_proposals p ON p.run_key=v.legacy_run_key AND p.revision_id=v.revision_id
)
SELECT
 count(*)::int AS sidecar_rows,
 count(DISTINCT revision_id)::int AS sidecar_distinct_revisions,
 count(*) FILTER (WHERE remediation_key='wiki-quality-p1-substantive-v2-20261202')::int AS p1_v2_candidates,
 count(*) FILTER (WHERE revision_id BETWEEN 2814 AND 2833)::int AS wave_1_count,
 count(*) FILTER (WHERE revision_id BETWEEN 2834 AND 2853)::int AS wave_2_count,
 count(*) FILTER (WHERE source_hash=md5(body_markdown) AND legacy_proposed_hash=md5(proposed_body))::int AS original_and_legacy_hash_match,
 count(*) FILTER (WHERE review_state='pending_review' AND tenant='demo' AND status='draft' AND author_id='lw06-ai-draft')::int AS pending_and_isolated,
 count(*) FILTER (WHERE length(candidate_body)>=650 AND strpos(candidate_body,'공식')>0 AND strpos(candidate_body,'반론')>0 OR length(candidate_body)>=650 AND strpos(candidate_body,'반대')>0 AND strpos(candidate_body,'검수')>0)::int AS structural_review_cues,
 min(length(candidate_body))::int AS minimum_candidate_chars,
 max(length(candidate_body))::int AS maximum_candidate_chars,
 md5(string_agg(revision_id::text||':'||source_hash||':'||legacy_proposed_hash||':'||candidate_md5,'|' ORDER BY revision_id)) AS sidecar_data_fingerprint,
 (SELECT count(*)::int FROM legal_wiki.editorial_quality_proposals) AS original_proposal_count,
 (SELECT count(*)::int FROM legal_wiki.editorial_quality_proposals WHERE run_key='wiki-quality-20261202-v1') AS legacy_p1_count,
 (SELECT count(*)::int FROM legal_wiki.editorial_quality_proposals WHERE run_key='wiki-quality-20261202-v1' AND NOT EXISTS(SELECT 1 FROM legal_wiki.editorial_quality_remediation_versions vv WHERE vv.legacy_run_key='wiki-quality-20261202-v1' AND vv.revision_id=editorial_quality_proposals.revision_id)) AS p1_still_without_v2,
 (SELECT count(*)::int FROM legal_wiki.wiki_revisions) AS original_revisions,
 (SELECT count(*)::int FROM legal_wiki.lawyer_reviews) AS lawyer_reviews
FROM audit;