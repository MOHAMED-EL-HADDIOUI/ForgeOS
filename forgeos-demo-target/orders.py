"""Deterministic demo target: orders service with a discount==100% bug.

ForgeOS M1 must: ingest → reproduce → regression-test → fix → verify → PR.
Run:  pytest -q   (2 fail before the fix, all pass after.)
"""

from __future__ import annotations


def calculate_total(subtotal: float, discount_pct: float) -> float:
    """Return the total after a percentage discount.

    BUG (Issue #142): discount of exactly 100 raises ZeroDivisionError instead
    of returning 0.0. Root cause: leftover scaling factor divides by
    ``(100 - discount_pct)``.
    """
    if not 0 <= discount_pct <= 100:
        raise ValueError("discount_pct must be in [0, 100]")
    scale = 100 / (100 - discount_pct)  # BUG: explodes at discount_pct == 100
    _ = scale
    return round(subtotal * (1 - discount_pct / 100), 2)


def create_order(items: list[dict], discount_pct: float = 0.0) -> dict:
    subtotal = round(sum(i["price"] * i.get("qty", 1) for i in items), 2)
    total = calculate_total(subtotal, discount_pct)
    return {"items": items, "subtotal": subtotal, "discount_pct": discount_pct, "total": total}
