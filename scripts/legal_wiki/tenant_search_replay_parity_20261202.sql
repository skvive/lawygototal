-- LAWYGO TOTAL read-only tenant-aware search/digest parity QA, 2026-12-02.
-- One SQL statement; tenant GUC is transaction-local. NO DML and NO schema changes.
-- Execute on development legal_wiki, and on isolated clone after ONLY replacing
-- legal_wiki. with lawygo_restore_full_20261202. Never use against production for writes.
WITH tenant AS MATERIALIZED (
 SELECT set_config('app.tenant','demo',true) AS selected_tenant
),
hits AS MATERIALIZED (
 SELECT s.id,s.title,s.summary,s.category,s.score,s.review_notice
 FROM tenant
 CROSS JOIN LATERAL legal_wiki.search_beta_topics(tenant.selected_tenant,'상속',15) s
),
revision_digests AS MATERIALIZED (
 SELECT r.id, legal_wiki.review_digest(tenant.selected_tenant,r.id) AS digest
 FROM tenant JOIN legal_wiki.wiki_revisions r ON r.tenant=tenant.selected_tenant
),
source_info AS (
 SELECT count(*)::integer AS total_revisions,
 md5(string_agg(id::text||':'||md5(body_markdown),'|' ORDER BY id)) AS revision_md5
 FROM legal_wiki.wiki_revisions
)
SELECT
 (SELECT count(*)::int FROM hits) AS test_search_hits,
 (SELECT md5(string_agg(to_jsonb(hits)::text,'|' ORDER BY score DESC,id ASC)) FROM hits) AS search_result_fingerprint,
 (SELECT count(*)::int FROM revision_digests) AS review_digest_count,
 (SELECT md5(string_agg(id::text||':'||digest,'|' ORDER BY id)) FROM revision_digests) AS digest_fingerprint,
 (SELECT total_revisions FROM source_info) AS source_revisions,
 (SELECT revision_md5 FROM source_info) AS original_text_fingerprint,
 (SELECT count(*)::int FROM legal_wiki.editorial_quality_proposals) AS editorial_proposals,
 (SELECT count(*)::int FROM legal_wiki.beta_published_revisions) AS unverified_beta_revisions,
 (SELECT count(*)::int FROM legal_wiki.qualified_verified_revisions) AS qualified_verified_revisions,
 (SELECT count(*)::int FROM legal_wiki.lawyer_reviews) AS lawyer_reviews;
