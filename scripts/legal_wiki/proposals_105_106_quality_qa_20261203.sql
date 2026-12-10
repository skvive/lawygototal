-- LAWYGO TOTAL 2026-12-03 read-only QA for migration 105 and 106. No DDL/DML.
-- This is a mechanical/source-provenance and review-state check, NOT verification of law, cases or lawyer approval.
WITH items AS MATERIALIZED (
 SELECT p.run_key,p.revision_id,p.source_hash,p.proposed_body,p.review_state,p.short_body,
 r.tenant,r.status,r.author_id,r.body_markdown
 FROM legal_wiki.editorial_quality_proposals p
 JOIN legal_wiki.wiki_revisions r ON r.id=p.revision_id
 WHERE p.run_key IN ('wiki-beta-review-20261203-v2','wiki-draft-review-20261203-v2')
), counts AS (
 SELECT count(*)::int total_new,
 count(DISTINCT revision_id)::int unique_revisions,
 count(*) FILTER(WHERE run_key='wiki-beta-review-20261203-v2' AND status='published')::int beta_count,
 count(*) FILTER(WHERE run_key='wiki-draft-review-20261203-v2' AND status='draft' AND author_id='lw06-ai-draft')::int draft_count,
 count(*) FILTER(WHERE source_hash=md5(body_markdown))::int original_hash_valid,
 count(*) FILTER(WHERE tenant='demo' AND review_state='pending_review' AND short_body=true)::int demo_pending_short,
 count(*) FILTER(WHERE length(body_markdown)<500)::int short_original,
 count(*) FILTER(WHERE length(proposed_body)>=700)::int substantive_length,
 min(length(proposed_body))::int shortest_proposed_body,
 md5(string_agg(revision_id::text||':'||source_hash||':'||md5(proposed_body),'|' ORDER BY revision_id)) AS proposal_fingerprint
 FROM items
), global AS (
 SELECT (SELECT count(*)::int FROM legal_wiki.wiki_revisions) original_count,
 (SELECT md5(string_agg(id::text||':'||md5(body_markdown),'|' ORDER BY id)) FROM legal_wiki.wiki_revisions) original_fingerprint,
 (SELECT count(*)::int FROM legal_wiki.editorial_quality_proposals) total_proposals,
 (SELECT count(*)::int FROM legal_wiki.editorial_quality_amendments) p1_version_rows,
 (SELECT count(*)::int FROM legal_wiki.editorial_quality_remediation_versions) sidecar_rows,
 (SELECT count(*)::int FROM legal_wiki.beta_published_revisions) published_beta,
 (SELECT count(*)::int FROM legal_wiki.lawyer_reviews) lawyer_reviews,
 (SELECT count(*)::int FROM legal_wiki.precedent_embeddings) case_embeddings,
 (SELECT count(*)::int FROM legal_wiki.wiki_revisions r WHERE r.status='draft' AND r.tenant='demo' AND length(r.body_markdown)<500 AND NOT EXISTS(SELECT 1 FROM legal_wiki.editorial_quality_proposals p WHERE p.revision_id=r.id)) missing_short_drafts,
 (SELECT count(*)::int FROM legal_wiki.wiki_revisions r WHERE r.status='published' AND r.tenant='demo' AND length(r.body_markdown)<500 AND NOT EXISTS(SELECT 1 FROM legal_wiki.editorial_quality_proposals p WHERE p.revision_id=r.id)) missing_short_beta
)
SELECT c.*,g.*,(c.total_new=40 AND c.unique_revisions=40 AND c.beta_count=20 AND c.draft_count=20
 AND c.original_hash_valid=40 AND c.demo_pending_short=40 AND c.short_original=40 AND c.substantive_length=40
 AND g.original_count=3003 AND g.original_fingerprint='f2936c3acea9a46767dd9590e55a64bc'
 AND g.total_proposals=472 AND g.p1_version_rows=120 AND g.sidecar_rows=40 AND g.published_beta=770
 AND g.lawyer_reviews=0 AND g.case_embeddings=0 AND g.missing_short_drafts=1714 AND g.missing_short_beta=480) AS passed_guardrails
FROM counts c CROSS JOIN global g;