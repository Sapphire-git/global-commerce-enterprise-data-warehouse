"""Version 1 of the row-level bronze source contract."""

import re
from datetime import date, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

CONTRACT_VERSION = 1
ENTITY_FIELDS = {
    "geography": "market country timezone",
    "currency": "currency name",
    "sales_channel": "channel name",
    "fx_rate": "business_date currency usd_rate",
    "customer": "customer_id effective_at name market segment",
    "product": "product_id effective_at name category",
    "order_line": "order_id line_id customer_id product_id market channel currency event_at business_date quantity unit_price discount status",
    "payment": "payment_id order_id currency event_at business_date amount status",
    "return_line": "return_id line_id order_id order_line_id currency event_at business_date amount status",
}
STATUSES = {
    "order_line": ("fulfilled", "cancelled"),
    "payment": ("captured", "failed"),
    "return_line": ("posted", "pending"),
}


def valid_field(entity, field, value):
    if field in {"version", "line_id", "order_line_id", "quantity"}:
        return type(value) is int and 0 < value < 2**63
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        if field.endswith("_at"):
            return bool(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]{1,6})?Z", value)
                        and datetime.fromisoformat(value))
        if field == "business_date":
            return date.fromisoformat(value).isoformat() == value
        if field == "timezone":
            ZoneInfo(value)
        if field == "status":
            return value in STATUSES[entity]
        if field in {"amount", "unit_price", "discount"}:
            return bool(re.fullmatch(r"[0-9]{1,16}\.[0-9]{2}", value))
        if field == "usd_rate":
            return bool(re.fullmatch(r"[0-9]{1,12}\.[0-9]{6}", value)) and float(value) > 0
    except (ValueError, ZoneInfoNotFoundError):
        return False
    return True


def validation_errors(entity, record):
    if not isinstance(record, dict):
        return ["expected_object"]
    fields = ("version", "updated_at", *ENTITY_FIELDS[entity].split())
    return [f"invalid_{field}" for field in fields
            if not valid_field(entity, field, record.get(field))]
