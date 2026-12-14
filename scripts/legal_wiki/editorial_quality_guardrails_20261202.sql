-- LAWYGO TOTAL read-only editorial proposal quality triage, 2026-12-02.
-- This audit deliberately flags weakly expanded early cohorts instead of falsely marking them as verified.
-- No DDL, DML, legal-source imports or publication. Re-run in isolated clone after replacing legal_wiki. qualifier only.
-- Measures structural review cues, NOT legal correctness or precedent authenticity.
WITH checked AS (
 SELECT e.run_key,e.revision_id,r.title,
        e.review_state,r.status AS source_status,
        (e.source_hash=md5(r.body_markdown)) AS source_md5_valid,
        (left(e.proposed_body,length(r.body_markdown))=r.body_markdown) AS source_prefix_preserved,
        length(e.proposed_body)::int AS proposed_chars,
        (length(e.proposed_body)-length(r.body_markdown))::int AS added_chars,
        (strpos(e.proposed_body,'판례')>0 OR strpos(e.proposed_body,'결정례')>0) AS mentions_case_review,
        (strpos(e.proposed_body,'증거')>0 OR strpos(e.proposed_body,'입증')>0) AS mentions_evidence_review,
        (e.proposed_body LIKE '%자료 1(%' AND e.proposed_body LIKE '%자료 2(%') AS mechanically_numbered_evidence
 FROM legal_wiki.editorial_quality_proposals e
 JOIN legal_wiki.wiki_revisions r ON r.id=e.revision_id
),
triage AS (
 SELECT *,
 CASE
 WHEN NOT source_md5_valid THEN 'P0_SOURCE_DIGEST_MISMATCH'
 WHEN review_state <> 'pending_review' THEN 'P0_UNEXPECTED_REVIEW_STATE'
 WHEN run_key='wiki-quality-20261202-v1' AND added_chars<100 AND NOT mentions_case_review
   THEN 'P1_EARLY_TEMPLATE_SUBSTANTIVE_REWRITE'
 WHEN NOT source_prefix_preserved THEN 'P2_FULL_REWRITE_MANUAL_DIFF'
 WHEN NOT mentions_case_review OR NOT mentions_evidence_review OR added_chars<200 THEN 'P2_INCOMPLETE_EDITORIAL_CUES'
 ELSE 'P3_UNVERIFIED_PENDING_SOURCE_AND_LAWYER'
 END AS next_action
 FROM checked
)
SELECT run_key,next_action,count(*)::int AS proposals,
       count(DISTINCT revision_id)::int AS distinct_source_revisions,
       count(*) FILTER(WHERE source_md5_valid)::int AS source_hash_ok,
       count(*) FILTER(WHERE review_state='pending_review')::int AS pending_review,
       count(*) FILTER(WHERE source_prefix_preserved)::int AS prefix_preserved,
       count(*) FILTER(WHERE mechanically_numbered_evidence)::int AS mechanical_numbered_evidence,
       min(added_chars)::int AS min_added_chars,
       max(added_chars)::int AS max_added_chars,
       md5(string_agg(revision_id::text||':'||next_action,'|' ORDER BY revision_id)) AS triage_digest
FROM triage
GROUP BY run_key,next_action
ORDER BY CASE next_action WHEN 'P0_SOURCE_DIGEST_MISMATCH' THEN 0
WHEN 'P0_UNEXPECTED_REVIEW_STATE' THEN 1
WHEN 'P1_EARLY_TEMPLATE_SUBSTANTIVE_REWRITE' THEN 2
WHEN 'P2_FULL_REWRITE_MANUAL_DIFF' THEN 3
WHEN 'P2_INCOMPLETE_EDITORIAL_CUES' THEN 4 ELSE 5 END,run_key;