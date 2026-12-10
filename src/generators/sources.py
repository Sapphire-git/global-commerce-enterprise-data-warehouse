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
