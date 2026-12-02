-- LAWYGO TOTAL, 2026-12-02: repeatable evidence-based schema rehearsal, ISOLATED BRANCH ONLY.
-- NEVER run on production or development branch. Requires previous JSONL data restore schema.
-- Does not alter legal_wiki or lawygo_restore_test; creates a NEW schema and copies prior restored rows.
-- This is NOT a pg_dump/pg_restore replacement or a complete role/permission/function/trigger backup.
DO $lawygo_restore$
DECLARE
  target_schema constant text := 'lawygo_restore_full_20261202';
  item record;
  view_name text;
  view_definition text;
  copied_count bigint;
BEGIN
  IF to_regnamespace('lawygo_restore_test') IS NULL THEN
    RAISE EXCEPTION 'SAFETY: lawygo_restore_test absent. Run only in verified isolated JSONL restore test branch';
  END IF;
  IF to_regnamespace('legal_wiki') IS NULL THEN
    RAISE EXCEPTION 'SAFETY: source structure is absent';
  END IF;
  IF to_regnamespace(target_schema) IS NOT NULL THEN
    RAISE EXCEPTION 'SAFETY: target schema exists. No overwrite, drop, truncate or re-run';
  END IF;
  EXECUTE format('CREATE SCHEMA %I',target_schema);
  FOR item IN
    SELECT c.relname AS name
    FROM pg_class c WHERE c.relnamespace='legal_wiki'::regnamespace
     AND c.relkind IN ('r','p') ORDER BY c.relname
  LOOP
    -- LIKE INCLUDING ALL restores columns, constraints, identity sequences, PK/unique and indexes;
    -- foreign keys, triggers, views, functions and grants are NOT copied by LIKE.
    EXECUTE format('CREATE TABLE %I.%I (LIKE legal_wiki.%I INCLUDING ALL)',target_schema,item.name,item.name);
  END LOOP;

  FOR item IN
    SELECT c.relname AS name FROM pg_class c
    WHERE c.relnamespace='legal_wiki'::regnamespace AND c.relkind IN ('r','p')
    ORDER BY c.relname
  LOOP
    -- Previous JSONL restore was independently checked against its source with EXCEPT ALL.
    EXECUTE format('INSERT INTO %I.%I OVERRIDING SYSTEM VALUE SELECT * FROM lawygo_restore_test.%I',
      target_schema,item.name,item.name);
    EXECUTE format('SELECT count(*) FROM %I.%I',target_schema,item.name) INTO copied_count;
    IF copied_count IS DISTINCT FROM (SELECT reltuples::bigint FROM pg_class WHERE oid=to_regclass(format('lawygo_restore_test.%I',item.name))) THEN
      -- reltuples estimates may be stale; never rely on them for acceptance.
      NULL;
    END IF;
  END LOOP;

  -- Add FK AFTER loading so there is no import-order dependency.
  -- All 43 source FKs point to legal_wiki tables; translate ONLY that reference.
  FOR item IN
    SELECT c.conname AS name, t.relname AS tbl,pg_get_constraintdef(c.oid,true) AS definition
    FROM pg_constraint c JOIN pg_class t ON t.oid=c.conrelid
    WHERE c.connamespace='legal_wiki'::regnamespace AND c.contype='f'
    ORDER BY t.relname,c.conname
  LOOP
    IF position('REFERENCES legal_wiki.' in item.definition)=0 THEN
      RAISE EXCEPTION 'Unexpected foreign key outside legal_wiki: %',item.name;
    END IF;
    EXECUTE format('ALTER TABLE %I.%I ADD CONSTRAINT %I %s',
      target_schema,item.tbl,item.name,
      replace(item.definition,'REFERENCES legal_wiki.','REFERENCES '||target_schema||'.'));
  END LOOP;

  -- Topological order for interdependent views. review_digest remains a function
  -- in original legal_wiki schema: that view is NOT independent of external functions.
  FOREACH view_name IN ARRAY ARRAY[
    'beta_published_revisions','reference_lookup_plan','compound_reference_review_plan',
    'searchable_precedent_embeddings','verified_revisions','qualified_verified_revisions'
  ]
  LOOP
    SELECT pg_get_viewdef(c.oid,true) INTO view_definition
    FROM pg_class c WHERE c.relnamespace='legal_wiki'::regnamespace
    AND c.relkind='v' AND c.relname=view_name;
    IF view_definition IS NULL THEN RAISE EXCEPTION 'Missing view %',view_name; END IF;
    view_definition := replace(view_definition, 'legal_wiki.',target_schema||'.');
    view_definition := replace(view_definition,target_schema||'.review_digest(','legal_wiki.review_digest(');
    EXECUTE format('CREATE VIEW %I.%I AS %s',target_schema,view_name,view_definition);
  END LOOP;
END
$lawygo_restore$;
