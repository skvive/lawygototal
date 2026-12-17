-- Explicit opt-in pilot migration. DO NOT run on production before approval.
CREATE TABLE IF NOT EXISTS ls_enrollments (
 tenant TEXT NOT NULL, lawyer_id TEXT NOT NULL REFERENCES users(id), profile_id TEXT NOT NULL REFERENCES posts(id),
 status TEXT NOT NULL CHECK(status IN ('pending','approved','rejected')), consent_at BIGINT NOT NULL,
 reviewed_by TEXT, reviewed_at BIGINT, PRIMARY KEY(tenant,lawyer_id), UNIQUE(tenant,profile_id)
);
CREATE TABLE IF NOT EXISTS ls_slots (
 id TEXT PRIMARY KEY, tenant TEXT NOT NULL, lawyer_id TEXT NOT NULL REFERENCES users(id),
 starts_at BIGINT NOT NULL, method TEXT NOT NULL CHECK(method IN ('phone','video','visit')),
 duration INTEGER NOT NULL CHECK(duration IN (15,30)), state TEXT NOT NULL CHECK(state IN ('open','closed')),
 UNIQUE(tenant,lawyer_id,starts_at)
);
CREATE TABLE IF NOT EXISTS ls_bookings (
 id TEXT PRIMARY KEY, tenant TEXT NOT NULL, slot_id TEXT NOT NULL REFERENCES ls_slots(id),
 client_id TEXT NOT NULL REFERENCES users(id), lawyer_id TEXT NOT NULL REFERENCES users(id),
 request_id TEXT NOT NULL, state TEXT NOT NULL CHECK(state IN ('reserved','cancelled','completed')),
 created_at BIGINT NOT NULL, updated_at BIGINT NOT NULL,
 UNIQUE(tenant,client_id,request_id)
);
CREATE UNIQUE INDEX IF NOT EXISTS ls_one_active_booking ON ls_bookings(slot_id) WHERE state IN ('reserved','completed');
CREATE TABLE IF NOT EXISTS ls_reviews (
 booking_id TEXT PRIMARY KEY REFERENCES ls_bookings(id), tenant TEXT NOT NULL, client_id TEXT NOT NULL REFERENCES users(id),
 rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5), created_at BIGINT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('pending','approved','rejected'))
);
