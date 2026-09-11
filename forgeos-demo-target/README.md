# forgeos-demo-target

Deterministic bug repo for the ForgeOS M1 demo.

- `orders.py::calculate_total` divides by `(100 - discount_pct)` → `POST /api/orders`
  (see `create_order`) blows up with `ZeroDivisionError` when `discount == 100`.
- `test_orders.py` reproduces it: `pytest -q` shows 2 failures pre-fix.

Expected ForgeOS flow: ingest → reproduce → add regression test (already here as
the failing spec) → patch `calculate_total` to return `0.0` at 100% → all green
→ verification report → approve → PR.
