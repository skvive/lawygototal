-- Explicit opt-in; do not run on production without approval.
CREATE TABLE IF NOT EXISTS ls_review_release (
 booking_id TEXT PRIMARY KEY REFERENCES ls_reviews(booking_id), tenant TEXT NOT NULL,
 consent_at BIGINT NOT NULL, state TEXT NOT NULL CHECK(state IN ('pending','approved','rejected','withdrawn')),
 reviewer_id TEXT, reviewed_at BIGINT
);
CREATE TABLE IF NOT EXISTS ls_case_editorial (
 id TEXT PRIMARY KEY, tenant TEXT NOT NULL, author_id TEXT NOT NULL REFERENCES users(id),
 title TEXT NOT NULL, summary TEXT NOT NULL, source_url TEXT NOT NULL, evidence_ref TEXT NOT NULL,
 state TEXT NOT NULL CHECK(state IN ('pending','approved','rejected','withdrawn')),
 created_at BIGINT NOT NULL, reviewer_id TEXT, reviewed_at BIGINT
);
