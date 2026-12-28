-- LAWYGO TOTAL 2026-12-02: READ-ONLY independent restore dependency inventory.
-- Run on the verified ISOLATED Neon restore branch. No DDL or DML.
-- This report does NOT replace external pg_dump/pg_restore or role ownership testing.
WITH settings AS (
 SELECT current_setting('server_version') AS postgresql_version,
        to_regnamespace('legal_wiki') IS NOT NULL AS source_schema_present,
        to_regnamespace('lawygo_restore_full_20261202') IS NOT NULL AS restored_schema_present
),
object_summary AS (
 SELECT ns.nspname AS schema_name,
   (SELECT count(*) FROM pg_class c WHERE c.relnamespace=ns.oid AND c.relkind='r')::int AS base_tables,
   (SELECT count(*) FROM pg_constraint c WHERE c.connamespace=ns.oid AND c.contype='p')::int AS pk,
   (SELECT count(*) FROM pg_constraint c WHERE c.connamespace=ns.oid AND c.contype='f')::int AS fk,
   (SELECT count(*) FROM pg_class c WHERE c.relnamespace=ns.oid AND c.relkind='S')::int AS sequences,
   (SELECT count(*) FROM pg_proc p WHERE p.pronamespace=ns.oid)::int AS functions,
   (SELECT count(*) FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid
    WHERE c.relnamespace=ns.oid AND NOT t.tgisinternal)::int AS custom_triggers,
   (SELECT count(*) FROM pg_class c WHERE c.relnamespace=ns.oid AND c.relkind='v')::int AS views
 FROM pg_namespace ns WHERE ns.nspname IN ('legal_wiki','lawygo_restore_full_20261202')
),
external_view_references AS (
 SELECT DISTINCT owning.relname AS view_name, extns.nspname AS dependency_schema,
    referenced.relname AS dependency_relation
 FROM pg_class owning JOIN pg_rewrite rw ON rw.ev_class=owning.oid
 JOIN pg_depend dp ON dp.objid=rw.oid AND dp.classid='pg_rewrite'::regclass
 JOIN pg_class referenced ON referenced.oid=dp.refobjid
 JOIN pg_namespace extns ON extns.oid=referenced.relnamespace
 WHERE owning.relnamespace='legal_wiki'::regnamespace
 AND owning.relkind='v' AND extns.nspname <> 'legal_wiki'
),
function_external_dependencies AS (
 SELECT proname AS function_name,
        pg_get_functiondef(oid) LIKE '%public.%' AS references_public_schema
 FROM pg_proc WHERE pronamespace='legal_wiki'::regnamespace
),
source_external_grants AS (
 SELECT grantee,table_name,privilege_type
 FROM information_schema.role_table_grants
 WHERE table_schema='legal_wiki' AND grantee <> 'neondb_owner'
),
clone_external_grants AS (
 SELECT grantee,table_name,privilege_type
 FROM information_schema.role_table_grants
 WHERE table_schema='lawygo_restore_full_20261202' AND grantee <> 'neondb_owner'
)
SELECT
 (SELECT to_jsonb(s) FROM settings s) AS source_metadata,
 (SELECT jsonb_agg(to_jsonb(x) ORDER BY schema_name) FROM object_summary x) AS object_counts,
 (SELECT coalesce(jsonb_agg(jsonb_build_object('name',e.extname,'version',e.extversion,'schema',n.nspname) ORDER BY e.extname),'[]'::jsonb)
  FROM pg_extension e JOIN pg_namespace n ON n.oid=e.extnamespace) AS installed_extensions,
 (SELECT coalesce(jsonb_agg(to_jsonb(v) ORDER BY view_name,dependency_relation),'[]'::jsonb)
  FROM external_view_references v) AS cross_schema_view_dependencies,
 (SELECT coalesce(jsonb_agg(function_name ORDER BY function_name),'[]'::jsonb)
  FROM function_external_dependencies WHERE references_public_schema) AS functions_using_public,
 (SELECT coalesce(jsonb_agg(to_jsonb(g) ORDER BY grantee,table_name,privilege_type),'[]'::jsonb)
  FROM source_external_grants g) AS source_extra_grants,
 (SELECT coalesce(jsonb_agg(to_jsonb(g) ORDER BY grantee,table_name,privilege_type),'[]'::jsonb)
  FROM clone_external_grants g) AS replica_extra_grants,
 (SELECT count(*) FROM source_external_grants)::int -
 (SELECT count(*) FROM clone_external_grants)::int AS extra_grants_not_recreated,
 (SELECT count(*) FROM pg_roles WHERE rolname='legal_wiki_lw04_probe')::int AS probe_role_present;
