-- LAWYGO TOTAL P1 quality completion QA, 2026-12-02; READ ONLY. Expected: 100 canonical latest revisions, 120 historical version rows.
-- Requires source/restore schema replacement only for isolated rehearsal. All data checks are factual; they are NOT an attorney approval.
WITH latest AS MATERIALIZED (
 SELECT DISTINCT ON (a.revision_id)
   a.run_key,a.revision_id,a.amendment_version,a.source_hash,a.prior_proposal_hash,
   a.revised_proposed_body,a.review_state
 FROM legal_wiki.editorial_quality_amendments a
 WHERE a.revision_id BETWEEN 2814 AND 2913
 ORDER BY a.revision_id,a.amendment_version DESC
), checked AS MATERIALIZED (
 SELECT l.*,r.status AS original_status,r.tenant AS original_tenant,r.author_id AS original_author,
        md5(r.body_markdown) AS actual_source_hash,
        md5(p.proposed_body) AS actual_prior_hash,
        p.review_state AS prior_review_state,
        length(l.revised_proposed_body) AS candidate_chars
 FROM latest l JOIN legal_wiki.wiki_revisions r ON r.id=l.revision_id
 JOIN legal_wiki.editorial_quality_proposals p ON p.revision_id=l.revision_id AND p.run_key=l.run_key
), stats AS (
 SELECT count(*)::int AS latest_canonical_distinct,
        min(revision_id)::int AS first_revision,max(revision_id)::int AS last_revision,
        min(candidate_chars)::int AS smallest_latest_body_chars,
        count(*) FILTER(WHERE candidate_chars>=650)::int AS latest_substantive_length,
        count(*) FILTER(WHERE candidate_chars>=700)::int AS latest_700_chars,
        count(*) FILTER(WHERE actual_source_hash=source_hash AND actual_prior_hash=prior_proposal_hash)::int AS valid_two_source_hashes,
        count(*) FILTER(WHERE review_state='pending_review' AND prior_review_state='pending_review')::int AS pending_both,
        count(*) FILTER(WHERE original_tenant='demo' AND original_status='draft' AND original_author='lw06-ai-draft')::int AS draft_author_tenant_valid,
        count(*) FILTER(WHERE (revision_id BETWEEN 2814 AND 2833 AND amendment_version=2)
                       OR (revision_id BETWEEN 2834 AND 2913 AND amendment_version=1))::int AS expected_version_numbers,
        md5(coalesce(string_agg(revision_id::text||':'||md5(revised_proposed_body),'|' ORDER BY revision_id),'')) AS latest_text_fingerprint
 FROM checked
), global AS (
 SELECT
 (SELECT count(*)::int FROM legal_wiki.editorial_quality_amendments a WHERE a.revision_id BETWEEN 2814 AND 2913) AS version_history_rows,
 (SELECT count(*)::int FROM legal_wiki.editorial_quality_proposals p WHERE p.run_key='wiki-quality-20261202-v1' AND p.revision_id BETWEEN 2814 AND 2913) AS initial_p1_proposals,
 (SELECT count(*)::int FROM legal_wiki.editorial_quality_remediation_versions) AS audit_sidecar_rows,
 (SELECT count(*)::int FROM legal_wiki.wiki_revisions) AS source_revisions,
 (SELECT md5(string_agg(r.id::text||':'||md5(r.body_markdown),'|' ORDER BY r.id)) FROM legal_wiki.wiki_revisions r) AS original_text_fingerprint,
 (SELECT count(*)::int FROM legal_wiki.lawyer_reviews) AS lawyer_reviews,
 (SELECT count(*)::int FROM legal_wiki.precedent_embeddings) AS actual_case_embeddings,
 (SELECT count(*)::int FROM legal_wiki.beta_published_revisions) AS published_unverified_beta
)
SELECT s.*,g.*,
 (s.latest_canonical_distinct=100 AND s.first_revision=2814 AND s.last_revision=2913
  AND s.latest_substantive_length=100 AND s.latest_700_chars=100
  AND s.valid_two_source_hashes=100 AND s.pending_both=100 AND s.draft_author_tenant_valid=100
  AND s.expected_version_numbers=100 AND g.version_history_rows=120 AND g.initial_p1_proposals=100
  AND g.audit_sidecar_rows=40 AND g.source_revisions=3003
  AND g.original_text_fingerprint='f2936c3acea9a46767dd9590e55a64bc'
  AND g.lawyer_reviews=0 AND g.actual_case_embeddings=0 AND g.published_unverified_beta=770) AS passed_schema_data_guardrails
FROM stats s CROSS JOIN global g;