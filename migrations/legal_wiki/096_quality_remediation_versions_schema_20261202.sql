-- LAWYGO TOTAL — 2026-12-02. Safe additive P1 editorial remediation sidecar.
-- NEVER mutate legacy editorial_quality_proposals or wiki_revisions.
-- This table is unpublished, review-only; it is not a replacement for an actual lawyer signoff.
CREATE TABLE IF NOT EXISTS legal_wiki.editorial_quality_remediation_versions (
  remediation_key text NOT NULL,
  legacy_run_key text NOT NULL,
  revision_id bigint NOT NULL,
  source_hash text NOT NULL,
  legacy_proposed_hash text NOT NULL,
  candidate_body text NOT NULL,
  review_state text NOT NULL DEFAULT 'pending_review',
  created_at timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT editorial_quality_remediation_versions_pkey
    PRIMARY KEY (remediation_key, revision_id),
  CONSTRAINT editorial_quality_remediation_versions_source_fkey
    FOREIGN KEY (revision_id) REFERENCES legal_wiki.wiki_revisions(id) ON DELETE RESTRICT,
  CONSTRAINT editorial_quality_remediation_versions_legacy_fkey
    FOREIGN KEY (legacy_run_key, revision_id)
    REFERENCES legal_wiki.editorial_quality_proposals(run_key, revision_id) ON DELETE RESTRICT,
  CONSTRAINT editorial_quality_remediation_versions_state_chk
    CHECK (review_state = 'pending_review'),
  CONSTRAINT editorial_quality_remediation_versions_candidate_size_chk
    CHECK (length(candidate_body) >= 650),
  CONSTRAINT editorial_quality_remediation_versions_md5_chk
    CHECK (source_hash ~ '^[0-9a-f]{32}$' AND legacy_proposed_hash ~ '^[0-9a-f]{32}$')
);