-- LAWYGO 2026-12-11 v2.14 consolidated 160 draft-only source-pinned QA, no content mutation.
WITH selected AS MATERIALIZED (
 SELECT p.revision_id,p.run_key,p.review_state,p.short_body,p.source_hash,p.proposed_body,r.body_markdown,r.tenant,r.status,r.author_id
 FROM legal_wiki.editorial_quality_proposals p JOIN legal_wiki.wiki_revisions r ON r.id=p.revision_id
 WHERE p.run_key IN ('wiki-draft-review-20261211-v19','wiki-draft-review-20261211-v20','wiki-draft-review-20261211-v21','wiki-draft-review-20261211-v22')
), aggregate AS (
 SELECT count(*)::int rows_added,count(DISTINCT revision_id)::int distinct_revisions,
 count(*) FILTER (WHERE status='draft' AND author_id='lw06-ai-draft')::int draft_rows,
 count(*) FILTER (WHERE status='published')::int beta_rows,
 count(*) FILTER (WHERE source_hash=md5(body_markdown))::int original_hash_matches,
 count(*) FILTER (WHERE tenant='demo' AND review_state='pending_review' AND short_body=true)::int pending_demo,
 count(*) FILTER (WHERE length(body_markdown)<500 AND length(proposed_body)>=700)::int old_short_new_substantial,
 min(length(proposed_body))::int min_proposed_length,
 count(DISTINCT run_key)::int distinct_run_keys,
 md5(string_agg(revision_id::text||':'||source_hash||':'||md5(proposed_body),'|' ORDER BY revision_id)) as combined_new_fingerprint
 FROM selected
), global AS (
 SELECT (SELECT count(*)::int FROM legal_wiki.wiki_revisions) source_count,
 (SELECT md5(string_agg(id::text||':'||md5(body_markdown),'|' ORDER BY id)) FROM legal_wiki.wiki_revisions) source_fingerprint,
 (SELECT count(*)::int FROM legal_wiki.editorial_quality_proposals) total_proposals,
 (SELECT count(*)::int FROM legal_wiki.lawyer_reviews) lawyer_reviews,
 (SELECT count(*)::int FROM legal_wiki.precedent_embeddings) precedent_embeddings,
 (SELECT count(*)::int FROM legal_wiki.beta_published_revisions) beta_unreviewed,
 (SELECT count(*)::int FROM legal_wiki.wiki_revisions r WHERE r.tenant='demo' AND r.status='draft' AND length(r.body_markdown)<500
    AND NOT EXISTS(SELECT 1 FROM legal_wiki.editorial_quality_proposals p WHERE p.revision_id=r.id)) remaining_draft,
 (SELECT count(*)::int FROM legal_wiki.wiki_revisions r WHERE r.tenant='demo' AND r.status='published' AND length(r.body_markdown)<500
    AND NOT EXISTS(SELECT 1 FROM legal_wiki.editorial_quality_proposals p WHERE p.revision_id=r.id)) remaining_beta
)
SELECT aggregate.*,global.*,
 (aggregate.rows_added=160 AND aggregate.distinct_revisions=160 AND aggregate.draft_rows=160 AND aggregate.beta_rows=0
 AND aggregate.original_hash_matches=160 AND aggregate.pending_demo=160 AND aggregate.old_short_new_substantial=160 AND aggregate.distinct_run_keys=4
 AND global.source_count=3003 AND global.source_fingerprint='f2936c3acea9a46767dd9590e55a64bc' AND global.total_proposals=1592
 AND global.lawyer_reviews=0 AND global.precedent_embeddings=0 AND global.beta_unreviewed=770
 AND global.remaining_draft=1074 AND global.remaining_beta=0) AS passed_consolidated_guardrails
FROM aggregate CROSS JOIN global;
