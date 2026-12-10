-- LAWYGO TOTAL 2026-12-02: reconcile P1 remediation with the EXISTING canonical editorial_quality_amendments versioned table.
-- A concurrent v1 amendment already covers 2814-2833. Never overwrite it.
-- Insert those 20 better-reviewed sidecar texts as amendment_version=2.
-- Insert the new non-overlapping 2834-2853 sidecar drafts as amendment_version=1.
-- Preserve ALL old proposals, original revisions, existing canonical amendments and sidecar provenance.
WITH guarded AS MATERIALIZED (
 SELECT v.legacy_run_key AS run_key,v.revision_id,
        CASE WHEN v.revision_id BETWEEN 2814 AND 2833 THEN 2 ELSE 1 END AS amendment_version,
        v.source_hash,v.legacy_proposed_hash AS prior_proposal_hash,v.candidate_body AS revised_proposed_body,
        CASE WHEN v.revision_id BETWEEN 2814 AND 2833 THEN
             'Prior v1 amendment preserved; independent extended facts/evidence/counterargument v2 pending lawyer review.'
        ELSE 'Substantive first amendment derived from source-guarded P1 remediation review draft; pending lawyer review.'
        END AS amendment_reason,
        'pending_review'::text AS review_state
 FROM legal_wiki.editorial_quality_remediation_versions v
 JOIN legal_wiki.wiki_revisions r ON r.id=v.revision_id
 JOIN legal_wiki.editorial_quality_proposals p ON p.run_key=v.legacy_run_key AND p.revision_id=v.revision_id
 WHERE v.remediation_key='wiki-quality-p1-substantive-v2-20261202'
   AND v.legacy_run_key='wiki-quality-20261202-v1'
   AND v.revision_id BETWEEN 2814 AND 2853
   AND v.review_state='pending_review'
   AND v.source_hash=md5(r.body_markdown)
   AND v.legacy_proposed_hash=md5(p.proposed_body)
   AND r.tenant='demo' AND r.status='draft' AND r.author_id='lw06-ai-draft'
   AND p.review_state='pending_review'
   AND length(v.candidate_body)>=650
   AND (
     (v.revision_id BETWEEN 2814 AND 2833 AND EXISTS (
        SELECT 1 FROM legal_wiki.editorial_quality_amendments a
        WHERE a.run_key=v.legacy_run_key AND a.revision_id=v.revision_id
          AND a.amendment_version=1 AND a.source_hash=v.source_hash
          AND a.prior_proposal_hash=v.legacy_proposed_hash))
     OR (v.revision_id BETWEEN 2834 AND 2853 AND NOT EXISTS (
        SELECT 1 FROM legal_wiki.editorial_quality_amendments a
        WHERE a.run_key=v.legacy_run_key AND a.revision_id=v.revision_id))
   )
)
INSERT INTO legal_wiki.editorial_quality_amendments
(run_key,revision_id,amendment_version,source_hash,prior_proposal_hash,revised_proposed_body,amendment_reason,review_state)
SELECT run_key,revision_id,amendment_version,source_hash,prior_proposal_hash,revised_proposed_body,amendment_reason,review_state FROM guarded
ON CONFLICT DO NOTHING RETURNING revision_id,amendment_version;