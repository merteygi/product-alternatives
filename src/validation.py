from datetime import date
from math import isfinite


def validate(rows, c):
    ids = {r["item"] for r in rows}
    if not rows or len(ids) != len(rows) or "" in ids:
        raise ValueError("Expected unique item IDs")
    if not 0 <= c["specialist_share"] <= 1 or c["top_k"] < 1 or c["date_window"] <= 0:
        raise ValueError("Invalid ranking settings")
    for section in ("general", "footwear"):
        weights = c[section].values()
        if any(v < 0 or not isfinite(v) for v in weights) or not sum(weights):
            raise ValueError("Invalid weights")
    for r in rows:
        date.fromisoformat(r["launch"])
        if not 0 < float(r["price"]) < float("inf"):
            raise ValueError("Invalid price")
