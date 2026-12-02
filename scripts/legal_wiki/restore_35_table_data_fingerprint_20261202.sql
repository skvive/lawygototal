-- LAWYGO TOTAL 2026-12-02: repeatable, read-only 35 physical table hashes.
-- Run this EXACT GitHub source separately on development. On isolated restore,
-- replace only 'legal_wiki.' with 'lawygo_restore_full_20261202.' in memory.
-- Compare all 35 table_name, row_count and row_fingerprint triples exactly.
-- EXCLUDES created_at to avoid false mismatch due to replay-generated timestamps.
-- This is a schema/data *rehearsal*, not a substitute for pg_dump/pg_restore.
WITH hashes AS (
SELECT 'article_versions'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.article_versions t
UNION ALL
SELECT 'canonical_imports'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.canonical_imports t
UNION ALL
SELECT 'categories'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.categories t
UNION ALL
SELECT 'citations'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.citations t
UNION ALL
SELECT 'document_templates'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.document_templates t
UNION ALL
SELECT 'duplicate_merge_proposals'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.duplicate_merge_proposals t
UNION ALL
SELECT 'duplicate_screen_candidates'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.duplicate_screen_candidates t
UNION ALL
SELECT 'duplicate_screen_editor_notes'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.duplicate_screen_editor_notes t
UNION ALL
SELECT 'duplicate_screen_runs'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.duplicate_screen_runs t
UNION ALL
SELECT 'editorial_quality_proposals'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.editorial_quality_proposals t
UNION ALL
SELECT 'evidence_guides'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.evidence_guides t
UNION ALL
SELECT 'ingestion_jobs'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.ingestion_jobs t
UNION ALL
SELECT 'lawyer_reviews'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.lawyer_reviews t
UNION ALL
SELECT 'legal_elements'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.legal_elements t
UNION ALL
SELECT 'legal_reference_candidates'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.legal_reference_candidates t
UNION ALL
SELECT 'legal_sources'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.legal_sources t
UNION ALL
SELECT 'normalized_payloads'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.normalized_payloads t
UNION ALL
SELECT 'precedent_embeddings'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.precedent_embeddings t
UNION ALL
SELECT 'precedent_relations'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.precedent_relations t
UNION ALL
SELECT 'precedents'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.precedents t
UNION ALL
SELECT 'procedure_guides'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.procedure_guides t
UNION ALL
SELECT 'public_source_observations'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.public_source_observations t
UNION ALL
SELECT 'raw_ingestion_payloads'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.raw_ingestion_payloads t
UNION ALL
SELECT 'reference_compound_components'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.reference_compound_components t
UNION ALL
SELECT 'reference_job_mappings'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.reference_job_mappings t
UNION ALL
SELECT 'reference_job_results'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.reference_job_results t
UNION ALL
SELECT 'reference_label_hints'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.reference_label_hints t
UNION ALL
SELECT 'reference_title_hints'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.reference_title_hints t
UNION ALL
SELECT 'retrieval_benchmark_results'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.retrieval_benchmark_results t
UNION ALL
SELECT 'review_queue'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.review_queue t
UNION ALL
SELECT 'source_text_reviews'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.source_text_reviews t
UNION ALL
SELECT 'statute_versions'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.statute_versions t
UNION ALL
SELECT 'statutes'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.statutes t
UNION ALL
SELECT 'wiki_revisions'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.wiki_revisions t
UNION ALL
SELECT 'wiki_topics'::text AS table_name,
       count(*)::integer AS row_count,
       coalesce(md5(string_agg((to_jsonb(t)-'created_at')::text,'|' ORDER BY (to_jsonb(t)-'created_at')::text)),'empty') AS row_fingerprint
  FROM legal_wiki.wiki_topics t
)
SELECT table_name,row_count,row_fingerprint FROM hashes ORDER BY table_name;
