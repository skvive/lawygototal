-- LAWYGO TOTAL 2026-12-03: source-controlled READ-ONLY QA for migrations 103 and 104.
-- This verifies provenance and unapproved editorial staging, not accuracy of legal citations or lawyer signoff.
WITH proposals AS MATERIALIZED (
 SELECT p.run_key,p.revision_id,p.source_hash,p.proposed_body,p.review_state,p.short_body,
        r.status,r.tenant,r.body_markdown
 FROM legal_wiki.editorial_quality_proposals p
 JOIN legal_wiki.wiki_revisions r ON r.id=p.revision_id
 WHERE p.run_key IN ('wiki-beta-review-20261203-v1','wiki-draft-review-20261203-v1')
), counts AS (
 SELECT count(*)::int AS total_new_proposals,
 count(DISTINCT revision_id)::int AS distinct_target_revisions,
 count(*) FILTER(WHERE run_key='wiki-beta-review-20261203-v1' AND status='published')::int AS beta_targets,
 count(*) FILTER(WHERE run_key='wiki-draft-review-20261203-v1' AND status='draft')::int AS draft_targets,
 count(*) FILTER(WHERE source_hash=md5(body_markdown))::int AS source_md5_valid,
 count(*) FILTER(WHERE tenant='demo' AND review_state='pending_review' AND short_body=true)::int AS demo_pending_short,
 count(*) FILTER(WHERE length(body_markdown)<500)::int AS actually_short_originals,
 count(*) FILTER(WHERE length(proposed_body)>=600)::int AS at_least_600_chars,
 min(length(proposed_body))::int AS min_proposed_chars,
 md5(string_agg(revision_id::text||':'||source_hash||':'||md5(proposed_body),'|' ORDER BY revision_id)) AS new_proposal_data_fingerprint
 FROM proposals
), global AS (
 SELECT (SELECT count(*)::int FROM legal_wiki.wiki_revisions) AS original_revision_rows,
 (SELECT md5(string_agg(id::text||':'||md5(body_markdown),'|' ORDER BY id)) FROM legal_wiki.wiki_revisions) AS original_text_fingerprint,
 (SELECT count(*)::int FROM legal_wiki.editorial_quality_proposals) AS total_review_proposals,
 (SELECT count(*)::int FROM legal_wiki.editorial_quality_amendments) AS canonical_p1_version_rows,
 (SELECT count(*)::int FROM legal_wiki.beta_published_revisions) AS unverified_beta,
 (SELECT count(*)::int FROM legal_wiki.lawyer_reviews) AS lawyer_reviews,
 (SELECT count(*)::int FROM legal_wiki.precedent_embeddings) AS real_precedent_vectors
)
SELECT c.*,g.*,
 (c.total_new_proposals=40 AND c.distinct_target_revisions=40
  AND c.beta_targets=20 AND c.draft_targets=20
  AND c.source_md5_valid=40 AND c.demo_pending_short=40
  AND c.actually_short_originals=40 AND c.at_least_600_chars=40
  AND g.original_revision_rows=3003 AND g.original_text_fingerprint='f2936c3acea9a46767dd9590e55a64bc'
  AND g.total_review_proposals=432 AND g.canonical_p1_version_rows=120 AND g.unverified_beta=770
  AND g.lawyer_reviews=0 AND g.real_precedent_vectors=0) AS passed_guardrails
FROM counts c CROSS JOIN global g;