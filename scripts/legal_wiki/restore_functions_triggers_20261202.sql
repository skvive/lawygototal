-- LAWYGO TOTAL 2026-12-02: isolated function and trigger restore drill, NOT PRODUCTION.
-- Prerequisite: restore_schema_rehearsal_20261202.sql created target schema with all restored rows.
-- No source table writes. Grants/roles are intentionally NOT copied.
DO $lawygo_triggers$
DECLARE
  target_schema CONSTANT text := 'lawygo_restore_full_20261202';
  func record;
  trg record;
  definition text;
BEGIN
  IF to_regnamespace('lawygo_restore_test') IS NULL
     OR to_regnamespace(target_schema) IS NULL THEN
    RAISE EXCEPTION 'SAFETY: isolated restored target and JSONL restore must exist';
  END IF;
  IF (SELECT count(*) FROM pg_class c WHERE c.relnamespace=to_regnamespace(target_schema) AND c.relkind='r')<>35
     OR (SELECT count(*) FROM pg_constraint c WHERE c.connamespace=to_regnamespace(target_schema) AND c.contype='f')<>43 THEN
    RAISE EXCEPTION 'SAFETY: prior schema restore not verified';
  END IF;
  IF EXISTS (SELECT 1 FROM pg_proc p WHERE p.pronamespace=to_regnamespace(target_schema)) THEN
    RAISE EXCEPTION 'SAFETY: target functions already present, never overwrite';
  END IF;
  IF EXISTS (
    SELECT 1 FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid
    WHERE c.relnamespace=to_regnamespace(target_schema) AND NOT t.tgisinternal
  ) THEN
    RAISE EXCEPTION 'SAFETY: target already has user triggers';
  END IF;

  FOR func IN
    SELECT pg_get_functiondef(p.oid) AS definition
    FROM pg_proc p WHERE p.pronamespace='legal_wiki'::regnamespace
    ORDER BY p.proname, p.oid::regprocedure::text
  LOOP
    definition := replace(func.definition,'legal_wiki.',target_schema||'.');
    EXECUTE definition;
  END LOOP;

  FOR trg IN
    SELECT pg_get_triggerdef(t.oid,true) AS definition
    FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid
    WHERE c.relnamespace='legal_wiki'::regnamespace AND NOT t.tgisinternal
    ORDER BY c.relname,t.tgname
  LOOP
    definition := replace(trg.definition,'ON legal_wiki.','ON '||target_schema||'.');
    definition := replace(definition,'FUNCTION legal_wiki.','FUNCTION '||target_schema||'.');
    EXECUTE definition;
  END LOOP;

  -- Rebind one view's digest calculation to the newly copied local function.
  SELECT pg_get_viewdef(c.oid,true) INTO definition
  FROM pg_class c
  WHERE c.relnamespace='legal_wiki'::regnamespace AND c.relkind='v'
    AND c.relname='qualified_verified_revisions';
  IF definition IS NULL THEN RAISE EXCEPTION 'missing qualified view'; END IF;
  definition := replace(definition,'legal_wiki.',target_schema||'.');
  EXECUTE format('CREATE OR REPLACE VIEW %I.qualified_verified_revisions AS %s',
                 target_schema,definition);
END
$lawygo_triggers$;
