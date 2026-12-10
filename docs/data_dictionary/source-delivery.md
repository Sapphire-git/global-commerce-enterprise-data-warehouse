# Source delivery contract

Each directory is a batch. `001-full` is emitted first, followed by
`002-incremental`. Each file is a UTF-8 JSON Lines stream named after its
entity. Each row represents an upsert from the simulated system identified by
the entity. No delete semantics are defined. A missing file signals no
delivery for that entity. The directory is an ingestion identifier and does
not determine the business date.

Every row has a positive integer `version` and UTC RFC 3339 `updated_at`.
Treat versions as monotonic per business key and retain dimension versions
with distinct effective starts. Exact repeated versions are transport
duplicates. The incremental batch intentionally includes a version that
updates an old order and a previously unavailable customer effective start.
The next ingestion phase will validate and quarantine failed rows.

| Entity | Key | Additional fields |
|---|---|---|
| geography | market | country, timezone (IANA) |
| currency | currency | name |
| sales_channel | channel | name |
| fx_rate | business_date, currency | usd_rate |
| customer | customer_id, effective_at | name, market, segment |
| product | product_id, effective_at | name, category |
| order_line | order_id, line_id | customer_id, product_id, market, channel, currency, event_at, business_date, quantity, unit_price, discount, status |
| payment | payment_id | order_id, currency, event_at, business_date, amount, status |
| return_line | return_id, line_id | order_id, order_line_id, currency, event_at, business_date, amount, status |

Identifiers and text are nonempty strings except line IDs, which are
positive integers. Dates use YYYY-MM-DD. Effective and event times use UTC
RFC 3339. Business dates come from the market's local calendar. Monetary
amounts are nonnegative decimal strings with two fractional digits and FX
rates are positive decimal strings with six fractional digits. Quantities
are positive integers. Orders support fulfilled and cancelled. Payments
support captured and failed. Returns support posted and pending.

The default seed is 42. The fixed scenario in the second batch includes an
exact replay (O001), a channel correction (O002), an old event delivered late
(O013), two invalid records, and an additive field on O014 for testing schema
evolution. C004 is delivered late and applies to O004 retroactively.
C1 and P1 undergo historical changes at 2026-01-02 00:00 UTC.
O013 and O014 represent newly delivered order lines without payment records.
