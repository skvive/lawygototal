-- Isolated migration only; production requires approval.
CREATE TABLE IF NOT EXISTS ls_gateway_grants (
 token_hash TEXT PRIMARY KEY, tenant TEXT NOT NULL, booking_id TEXT NOT NULL REFERENCES ls_bookings(id),
 actor_id TEXT NOT NULL REFERENCES users(id), issued_at BIGINT NOT NULL, expires_at BIGINT NOT NULL,
 consumed_at BIGINT, CHECK(expires_at>issued_at), CHECK(consumed_at IS NULL OR consumed_at>=issued_at)
);
CREATE INDEX IF NOT EXISTS ls_gateway_grants_expiry ON ls_gateway_grants(expires_at);
