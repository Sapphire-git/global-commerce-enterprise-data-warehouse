"""Generate deterministic operational deliveries for the local warehouse."""

import argparse
import json
import random
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

BASE_UPDATED = "2026-01-04T00:00:00Z"
CHANGE_UPDATED = "2026-01-06T00:00:00Z"
MARKETS = (
    ("US", "United States", "America/New_York", "USD", "US Dollar", "1.000000"),
    ("IN", "India", "Asia/Kolkata", "INR", "Indian Rupee", "0.012000"),
    ("DE", "Germany", "Europe/Berlin", "EUR", "Euro", "1.100000"),
)


def row(updated_at=BASE_UPDATED, version=1, **fields):
    return {"updated_at": updated_at, "version": version, **fields}


def references():
    return {
        "geography": [
            row(market=market, country=country, timezone=timezone)
            for market, country, timezone, _, _, _ in MARKETS
        ],
        "currency": [
            row(currency=currency, name=name) for _, _, _, currency, name, _ in MARKETS
        ],
        "sales_channel": [row(channel="WEB", name="Online"), row(channel="STORE", name="Store")],
        "fx_rate": [
            row(business_date=f"2026-01-{day:02}", currency=currency, usd_rate=rate)
            for day in range(1, 7)
            for _, _, _, currency, _, rate in MARKETS
        ],
    }


def catalogs():
    effective = "2025-12-01T00:00:00Z"
    return {
        "customer": [
            row(customer_id=f"C{index}", effective_at=effective, name=f"Customer {index}",
                market=market, segment="Standard")
            for index, (market, *_) in enumerate(MARKETS, start=1)
        ],
        "product": [
            row(product_id="P1", effective_at=effective, name="Daypack", category="Travel"),
            row(product_id="P2", effective_at=effective, name="Desk Lamp", category="Home"),
        ],
    }


def money(cents):
    return f"{cents // 100}.{cents % 100:02}"


def transactions(seed):
    rng = random.Random(seed)
    orders, payments, returns = [], [], []
    for index in range(1, 13):
        market_index = (index - 1) % len(MARKETS)
        market, _, timezone, currency, _, _ = MARKETS[market_index]
        event_at = f"2026-01-{1 + (index - 1) // 4:02}T22:30:00Z"
        business_date = datetime.fromisoformat(event_at).astimezone(ZoneInfo(timezone)).date()
        order_id = f"O{index:03}"
        status = "cancelled" if index == 12 else "fulfilled"
        quantity = rng.randint(2, 4)
        price = rng.randrange(1500, 9500, 50)
        total = quantity * price - 100
        common = dict(order_id=order_id, currency=currency, event_at=event_at,
                      business_date=business_date.isoformat())
        orders.append(row(
            **common, line_id=1, customer_id=f"C{market_index + 1}",
            product_id=f"P{1 + (index - 1) % 2}", market=market,
            channel="WEB" if index % 2 else "STORE", quantity=quantity,
            unit_price=money(price), discount="1.00", status=status,
        ))
        if index == 1:
            payments.append(row(**common, payment_id="PAY001-0", amount=money(total),
                                status="failed"))
        if status == "fulfilled":
            parts = (total // 2, total - total // 2) if index == 1 else (total,)
            for attempt, amount in enumerate(parts, 1):
                payments.append(row(**common, payment_id=f"PAY{index:03}-{attempt}",
                                    amount=money(amount), status="captured"))
        if index in (1, 2):
            refund_event = "2026-01-04T10:00:00Z"
            refund_date = datetime.fromisoformat(refund_event).astimezone(
                ZoneInfo(timezone)
            ).date().isoformat()
            returns.append(row(updated_at="2026-01-04T12:00:00Z", order_id=order_id,
                               currency=currency, event_at=refund_event,
                               business_date=refund_date, return_id=f"R{index:03}",
                               line_id=1, order_line_id=1, amount=money(price - 50),
                               status="posted"))
    # C004 is deliberately absent from the baseline catalog.
    orders[3]["customer_id"] = "C004"
    return {"order_line": orders, "payment": payments, "return_line": returns}


def changes(baseline):
    original = baseline["order_line"][0]
    updated = baseline["order_line"][1]
    change = {"version": 2, "updated_at": CHANGE_UPDATED}
    return {
        "customer": [
            {**baseline["customer"][0], **change, "effective_at": "2026-01-02T00:00:00Z",
             "segment": "Premium"},
            row(updated_at=CHANGE_UPDATED, customer_id="C004", effective_at="2025-12-31T00:00:00Z",
                name="Customer 4", market="US", segment="Standard"),
        ],
        "product": [
            {**baseline["product"][0], **change, "effective_at": "2026-01-02T00:00:00Z",
             "category": "Accessories"},
        ],
        "order_line": [
            original.copy(),
            {**updated, **change, "channel": "WEB"},
            {**original, "order_id": "O013", "updated_at": CHANGE_UPDATED},
            {**original, "order_id": "INVALID-QTY", "updated_at": CHANGE_UPDATED, "quantity": 0},
            {**original, "order_id": "INVALID-NO-CURRENCY", "updated_at": CHANGE_UPDATED,
             "currency": None},
            {**original, "order_id": "O014", "updated_at": CHANGE_UPDATED,
             "sales_rep_id": "REP01"},
        ],
    }


def generate(output, seed):
    baseline = references() | catalogs() | transactions(seed)
    for batch_id, entities in (("001-full", baseline), ("002-incremental", changes(baseline))):
        directory = output / batch_id
        directory.mkdir(parents=True, exist_ok=True)
        for entity, records in sorted(entities.items()):
            payload = "".join(json.dumps(record, sort_keys=True) + "\n" for record in records)
            (directory / f"{entity}.jsonl").write_bytes(payload.encode("utf-8"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("data/generated"))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    generate(args.output, args.seed)
