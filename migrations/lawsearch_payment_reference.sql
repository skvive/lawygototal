-- Reference ledger for synthetic QA only. Not a production payment migration.
CREATE TABLE IF NOT EXISTS ls_payment_reference_orders (
 tenant TEXT NOT NULL, payment_id TEXT NOT NULL, merchant_id TEXT NOT NULL,
 amount BIGINT NOT NULL CHECK(amount>0), currency TEXT NOT NULL CHECK(currency='KRW'),
 state TEXT NOT NULL CHECK(state IN ('pending','paid','refunded')),
 updated_at BIGINT NOT NULL, PRIMARY KEY(tenant,payment_id)
);
CREATE TABLE IF NOT EXISTS ls_payment_reference_events (
 tenant TEXT NOT NULL, merchant_id TEXT NOT NULL, event_id TEXT NOT NULL,
 payment_id TEXT NOT NULL, payload_hash TEXT NOT NULL, state TEXT NOT NULL CHECK(state IN ('paid','refunded')),
 received_at BIGINT NOT NULL, PRIMARY KEY(tenant,merchant_id,event_id),
 FOREIGN KEY(tenant,payment_id) REFERENCES ls_payment_reference_orders(tenant,payment_id)
);
