-- LAWYGO TOTAL: rollback-only publication gate smoke test, ISOLATED RESTORE SCHEMA.
-- No permanent content or publication changes. Requires verified clone, not production.
DO $lawygo_gate$
DECLARE
  msg text;
  attempted_id bigint := 777;
BEGIN
  IF to_regnamespace('lawygo_restore_test') IS NULL
     OR to_regnamespace('lawygo_restore_full_20261202') IS NULL THEN
    RAISE EXCEPTION 'SAFETY: isolated schemas required';
  END IF;
  IF (SELECT count(*) FROM pg_trigger t JOIN pg_class c ON c.oid=t.tgrelid
      WHERE c.relnamespace='lawygo_restore_full_20261202'::regnamespace
      AND NOT t.tgisinternal)<>6 THEN
    RAISE EXCEPTION 'SAFETY: six restored triggers required';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM lawygo_restore_full_20261202.wiki_revisions
                 WHERE id=attempted_id AND status='draft') THEN
    RAISE EXCEPTION 'SAFETY: expected draft absent';
  END IF;

  -- Before-trigger must reject unintegrated 'approved' state.
  BEGIN
    UPDATE lawygo_restore_full_20261202.wiki_revisions
      SET status='approved' WHERE id=attempted_id;
    RAISE EXCEPTION 'QA_APPROVED_GATE_MISSING';
  EXCEPTION WHEN OTHERS THEN
    GET STACKED DIAGNOSTICS msg = MESSAGE_TEXT;
    IF msg <> 'Verified approval workflow is not integrated' THEN
      RAISE EXCEPTION 'Unexpected approved-state outcome: %',msg;
    END IF;
  END;

  -- Beta publication trigger must create review queue; roll back entire subtransaction.
  BEGIN
    UPDATE lawygo_restore_full_20261202.wiki_revisions
      SET status='published' WHERE id=attempted_id;
    IF NOT EXISTS (SELECT 1 FROM lawygo_restore_full_20261202.review_queue
       WHERE revision_id=attempted_id
         AND source_change_key LIKE 'beta-publication:%'
         AND status='queued') THEN
      RAISE EXCEPTION 'QA_BETA_QUEUE_MISSING';
    END IF;
    RAISE EXCEPTION 'QA_INTENTIONAL_ROLLBACK';
  EXCEPTION WHEN OTHERS THEN
    GET STACKED DIAGNOSTICS msg = MESSAGE_TEXT;
    IF msg <> 'QA_INTENTIONAL_ROLLBACK' THEN
      RAISE EXCEPTION 'Unexpected beta queue outcome: %',msg;
    END IF;
  END;

  IF NOT EXISTS (SELECT 1 FROM lawygo_restore_full_20261202.wiki_revisions
                 WHERE id=attempted_id AND status='draft') OR
     EXISTS (SELECT 1 FROM lawygo_restore_full_20261202.review_queue
             WHERE revision_id=attempted_id) THEN
    RAISE EXCEPTION 'Rollback did not preserve the original draft/queue state';
  END IF;
END
$lawygo_gate$;