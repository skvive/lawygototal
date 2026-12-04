-- LAWYGO TOTAL — isolated sequence-state parity only; no production/actual-source writes.
-- Run ONLY on br-bitter-tooth-a1hgy4oj after full-restore tables/data are verified.
-- Replicate actual last_value and is_called (including ID gaps and empty-table sequences).
DO $restore_identity$
DECLARE
  item record;
  source_last bigint;
  replica_last bigint;
  max_restored bigint;
  source_called boolean;
  replica_called boolean;
  seen integer := 0;
  target_schema CONSTANT text := 'lawygo_restore_full_20261202';
BEGIN
  IF to_regnamespace('lawygo_restore_test') IS NULL OR
     to_regnamespace(target_schema) IS NULL THEN
    RAISE EXCEPTION 'SAFETY: original JSONL restore and isolated full schema required';
  END IF;
  IF (SELECT count(*) FROM pg_class WHERE relnamespace='legal_wiki'::regnamespace AND relkind='S')<>19
     OR (SELECT count(*) FROM pg_class WHERE relnamespace=to_regnamespace(target_schema) AND relkind='S')<>19 THEN
    RAISE EXCEPTION 'Expected exactly 19 sequences in each schema';
  END IF;
  FOR item IN
    SELECT seq.relname AS sequence_name, tbl.relname AS table_name,att.attname AS column_name
      FROM pg_class seq
      LEFT JOIN pg_depend dep ON dep.classid='pg_class'::regclass AND dep.objid=seq.oid
       AND dep.refclassid='pg_class'::regclass AND dep.deptype IN ('a','i')
      LEFT JOIN pg_class tbl ON tbl.oid=dep.refobjid
      LEFT JOIN pg_attribute att ON att.attrelid=dep.refobjid AND att.attnum=dep.refobjsubid
     WHERE seq.relnamespace='legal_wiki'::regnamespace AND seq.relkind='S'
     ORDER BY seq.relname
  LOOP
    seen := seen+1;
    IF item.table_name IS NULL OR item.column_name IS NULL
       OR to_regclass(format('%I.%I',target_schema,item.sequence_name)) IS NULL THEN
      RAISE EXCEPTION 'Unsafe or unowned sequence %',item.sequence_name;
    END IF;
    EXECUTE format('SELECT last_value,is_called FROM legal_wiki.%I',item.sequence_name)
      INTO source_last,source_called;
    EXECUTE format('SELECT last_value,is_called FROM %I.%I',target_schema,item.sequence_name)
      INTO replica_last,replica_called;
    EXECUTE format('SELECT max(%I) FROM %I.%I',item.column_name,target_schema,item.table_name)
      INTO max_restored;
    IF source_last < coalesce(max_restored,0) THEN
      RAISE EXCEPTION 'Source sequence % behind restored data: % < %',
       item.sequence_name,source_last,max_restored;
    END IF;
    IF replica_last > source_last THEN
      RAISE EXCEPTION 'Target sequence % already ahead of source (% > %), refuse rewind',
       item.sequence_name,replica_last,source_last;
    END IF;
    PERFORM pg_catalog.setval(
      (format('%I.%I',target_schema,item.sequence_name))::regclass,
      source_last,source_called);
  END LOOP;
  IF seen<>19 THEN RAISE EXCEPTION 'Sequence enumeration mismatch %',seen; END IF;
END
$restore_identity$;