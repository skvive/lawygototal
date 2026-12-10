-- LAWYGO P2 22-item packet read-only source hash / review-state QA 2026-12-10.
WITH targets AS MATERIALIZED (
 SELECT p.revision_id,p.run_key,p.source_hash,p.proposed_body,p.review_state,r.body_markdown,r.status
 FROM legal_wiki.editorial_quality_proposals p JOIN legal_wiki.wiki_revisions r ON r.id=p.revision_id
 WHERE p.run_key IN ('wiki-deepening-20261202-v1','wiki-priority-short-20261202-v1')
), qa AS (
 SELECT count(*)::int rows,count(DISTINCT revision_id)::int distinct_revisions,
 count(*) FILTER(WHERE review_state='pending_review')::int pending,
 count(*) FILTER(WHERE source_hash=md5(body_markdown))::int matching_original_hash,
 count(*) FILTER(WHERE length(proposed_body)<700)::int short_p2_candidates,
 min(length(proposed_body))::int min_proposed_chars,
 md5(string_agg(revision_id::text||':'||source_hash||':'||md5(proposed_body),'|' ORDER BY revision_id)) AS p2_fingerprint,
 string_agg(revision_id::text,',' ORDER BY revision_id) AS revision_ids
 FROM targets
), global AS (
 SELECT (SELECT count(*)::int FROM legal_wiki.wiki_revisions) original_count,
 (SELECT md5(string_agg(id::text||':'||md5(body_markdown),'|' ORDER BY id)) FROM legal_wiki.wiki_revisions) original_fingerprint,
 (SELECT count(*)::int FROM legal_wiki.lawyer_reviews) lawyer_reviews
)
SELECT qa.*,global.*,
 (qa.rows=22 AND qa.distinct_revisions=22 AND qa.pending=22 AND qa.matching_original_hash=22 AND qa.short_p2_candidates=14
 AND qa.revision_ids='66,67,90,91,150,204,205,247,877,913,919,920,922,926,930,933,937,940,1264,1363,1779,1960' AND global.original_count=3003
 AND global.original_fingerprint='f2936c3acea9a46767dd9590e55a64bc' AND global.lawyer_reviews=0) AS passed_readonly_guardrails
FROM qa CROSS JOIN global;
