import json
from decimal import Decimal

from src.generators.sources import generate


def payloads(directory):
    return {path.relative_to(directory): path.read_bytes() for path in directory.glob("*/*.jsonl")}


def read(directory, batch, entity):
    return [json.loads(line) for line in (directory / batch / f"{entity}.jsonl").read_text().splitlines()]


def test_seed_reproduction(tmp_path):
    first, second, third = (tmp_path / name for name in ("first", "second", "third"))
    generate(first, 42)
    generate(second, 42)
    generate(third, 43)
    assert len(payloads(first)) == 12
    assert payloads(first) == payloads(second)
    assert payloads(first) != payloads(third)


def test_baseline_cash_and_fx(tmp_path):
    generate(tmp_path, 42)
    batch = "001-full"
    orders = read(tmp_path, batch, "order_line")
    payments = read(tmp_path, batch, "payment")
    returns = read(tmp_path, batch, "return_line")
    fx_keys = {(row["business_date"], row["currency"]) for row in read(tmp_path, batch, "fx_rate")}
    assert len(orders) == 12
    assert len(payments) == 13
    assert len(returns) == 2
    assert orders[1]["business_date"] == "2026-01-02"
    for event in orders + payments + returns:
        assert (event["business_date"], event["currency"]) in fx_keys
    for order in orders:
        net = order["quantity"] * Decimal(order["unit_price"]) - Decimal(order["discount"])
        captured = sum(Decimal(p["amount"]) for p in payments
                       if p["order_id"] == order["order_id"] and p["status"] == "captured")
        assert captured == (net if order["status"] == "fulfilled" else 0)


def test_change_scenarios(tmp_path):
    generate(tmp_path, 42)
    baseline = read(tmp_path, "001-full", "order_line")
    changes = read(tmp_path, "002-incremental", "order_line")
    assert changes[0] == baseline[0]
    assert changes[1]["order_id"] == baseline[1]["order_id"]
    assert changes[1]["version"] > baseline[1]["version"]
    assert changes[1]["channel"] != baseline[1]["channel"]
    assert changes[2]["event_at"] < baseline[-1]["event_at"]
    assert changes[3]["quantity"] == 0
    assert changes[4]["currency"] is None
    assert changes[5]["sales_rep_id"] == "REP01"
    customers = read(tmp_path, "002-incremental", "customer")
    assert customers[1]["customer_id"] == baseline[3]["customer_id"]
    assert customers[1]["effective_at"] < baseline[3]["event_at"] < customers[1]["updated_at"]
