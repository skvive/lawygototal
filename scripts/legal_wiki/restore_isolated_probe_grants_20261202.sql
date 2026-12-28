-- LAWYGO TOTAL 2026-12-02, ISOLATED RESTORE SCHEMA ONLY.
-- Replicate precisely the pre-existing probe role's explicit schema/table grants
-- from legal_wiki to lawygo_restore_full_20261202. NEVER execute on production.
-- PostgreSQL role ownership, external public.* dependencies and independent
-- pg_dump/pg_restore still need separate validation.
DO $rehearsal$
DECLARE
  matches integer;
  source_grants integer;
BEGIN
  IF to_regnamespace('lawygo_restore_full_20261202') IS NULL
     OR to_regnamespace('legal_wiki') IS NULL
     OR NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='legal_wiki_lw04_probe')
  THEN RAISE EXCEPTION 'Isolated restore schema, legal_wiki source, or probe role missing'; END IF;

  IF NOT has_schema_privilege('legal_wiki_lw04_probe','legal_wiki','USAGE')
  THEN RAISE EXCEPTION 'Original probe role does not have source schema USAGE'; END IF;

  SELECT count(*)::int INTO source_grants
    FROM information_schema.role_table_grants
   WHERE table_schema='legal_wiki' AND grantee='legal_wiki_lw04_probe';
  SELECT count(*)::int INTO matches
    FROM information_schema.role_table_grants
   WHERE table_schema='legal_wiki' AND grantee='legal_wiki_lw04_probe'
     AND ((table_name='wiki_revisions' AND privilege_type='SELECT')
       OR (table_name='wiki_topics' AND privilege_type IN ('SELECT','INSERT')));
  IF source_grants <> 3 OR matches <> 3 THEN
    RAISE EXCEPTION 'Source privileges drift: total %, expected3 %, refusing',source_grants,matches;
  END IF;

  IF (SELECT count(*) FROM lawygo_restore_full_20261202.wiki_revisions) <> 3003
  OR (SELECT count(*) FROM lawygo_restore_full_20261202.editorial_quality_proposals) <> 272
  THEN RAISE EXCEPTION 'Restore schema dataset mismatch; refuse privilege replay'; END IF;

  EXECUTE 'GRANT USAGE ON SCHEMA lawygo_restore_full_20261202 TO legal_wiki_lw04_probe';
  EXECUTE 'GRANT SELECT ON TABLE lawygo_restore_full_20261202.wiki_revisions TO legal_wiki_lw04_probe';
  EXECUTE 'GRANT SELECT, INSERT ON TABLE lawygo_restore_full_20261202.wiki_topics TO legal_wiki_lw04_probe';
END
$rehearsal$;