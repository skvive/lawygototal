-- LAWYGO TOTAL 2026-12-10 read-only 129+130 source-hash and editorial review-state verification.
-- Source/article/approval remain immutable. No primary-law/case validation or lawyer review implied.
WITH targets AS MATERIALIZED (
 SELECT p.revision_id,p.run_key,p.source_hash,p.proposed_body,p.review_state,p.short_body,
        r.body_markdown,r.status,r.tenant,r.author_id
 FROM legal_wiki.editorial_quality_proposals p
 JOIN legal_wiki.wiki_revisions r ON r.id=p.revision_id
 WHERE p.run_key IN ('wiki-beta-review-20261210-v14','wiki-draft-review-20261210-v14')
), qa AS (
 SELECT count(*)::int new_rows, count(DISTINCT revision_id)::int distinct_revisions,
 count(*) FILTER(WHERE run_key='wiki-beta-review-20261210-v14' AND status='published')::int beta_rows,
 count(*) FILTER(WHERE run_key='wiki-draft-review-20261210-v14' AND status='draft' AND author_id='lw06-ai-draft')::int draft_rows,
 count(*) FILTER(WHERE source_hash=md5(body_markdown))::int matching_original_hash,
 count(*) FILTER(WHERE review_state='pending_review' AND tenant='demo' AND short_body=true)::int pending_demo,
 count(*) FILTER(WHERE length(body_markdown)<500)::int short_originals,
 count(*) FILTER(WHERE length(proposed_body)>=700)::int substantial_proposals,
 min(length(proposed_body))::int minimum_proposed_chars,
 md5(string_agg(revision_id::text||':'||source_hash||':'||md5(proposed_body),'|' ORDER BY revision_id)) AS new_proposal_fingerprint
 FROM targets
), global AS (
 SELECT (SELECT count(*)::int FROM legal_wiki.wiki_revisions) source_revision_count,
 (SELECT md5(string_agg(id::text||':'||md5(body_markdown),'|' ORDER BY id)) FROM legal_wiki.wiki_revisions) source_body_fingerprint,
 (SELECT count(*)::int FROM legal_wiki.editorial_quality_proposals) proposal_rows,
 (SELECT count(*)::int FROM legal_wiki.editorial_quality_amendments) canonical_amendment_versions,
 (SELECT count(*)::int FROM legal_wiki.editorial_quality_remediation_versions) p1_sidecar,
 (SELECT count(*)::int FROM legal_wiki.beta_published_revisions) original_unverified_beta,
 (SELECT count(*)::int FROM legal_wiki.lawyer_reviews) lawyer_reviews,
 (SELECT count(*)::int FROM legal_wiki.precedent_embeddings) real_precedent_embeddings,
 (SELECT count(*)::int FROM legal_wiki.wiki_revisions r WHERE r.tenant='demo' AND r.status='draft' AND length(r.body_markdown)<500
    AND NOT EXISTS(SELECT 1 FROM legal_wiki.editorial_quality_proposals p WHERE p.revision_id=r.id)) remaining_short_draft,
 (SELECT count(*)::int FROM legal_wiki.wiki_revisions r WHERE r.tenant='demo' AND r.status='published' AND length(r.body_markdown)<500
    AND NOT EXISTS(SELECT 1 FROM legal_wiki.editorial_quality_proposals p WHERE p.revision_id=r.id)) remaining_short_beta
)
SELECT qa.*,global.*,
 (qa.new_rows=80 AND qa.distinct_revisions=80 AND qa.beta_rows=40 AND qa.draft_rows=40
 AND qa.matching_original_hash=80 AND qa.pending_demo=80 AND qa.short_originals=80 AND qa.substantial_proposals=80
 AND global.source_revision_count=3003 AND global.source_body_fingerprint='f2936c3acea9a46767dd9590e55a64bc'
 AND global.proposal_rows=1152 AND global.canonical_amendment_versions=120 AND global.p1_sidecar=40
 AND global.original_unverified_beta=770 AND global.lawyer_reviews=0 AND global.real_precedent_embeddings=0
 AND global.remaining_short_draft=1374 AND global.remaining_short_beta=140) AS passed_guardrails
FROM qa CROSS JOIN global;