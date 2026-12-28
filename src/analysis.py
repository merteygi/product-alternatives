from datetime import date
from difflib import SequenceMatcher


def exclude(a, b):
    if b["item"] in a["related"].split("|"):
        return "existing relation"
    if (a["category"], a["group"]) != (b["category"], b["group"]):
        return "incompatible group"
    if b["club"] and b["club"] in a["incompatible"].split("|"):
        return "club restriction"
    return ""


def scores(a, b, c):
    days = abs((date.fromisoformat(a["launch"]) - date.fromisoformat(b["launch"])).days)
    features = dict(
        name=SequenceMatcher(None, a["name"].casefold(), b["name"].casefold()).ratio(),
        price=max(0, 1 - abs(float(b["price"]) / float(a["price"]) - 1)),
        launch=max(0, 1 - days / c["date_window"]),
        surface=bool(
            set(a["surface"].split("|")) & set(b["surface"].split("|")) - {""}
        ),
        fit=bool(a["fit"]) and a["fit"] == b["fit"],
    )

    def weighted(weights):
        return sum(features[k] * w for k, w in weights.items()) / sum(weights.values())

    share = c["specialist_share"] if a["category"] == "footwear" else 0
    return (1 - share) * weighted(c["general"]), share * weighted(c["footwear"])


def analyse(rows, c):
    result = []
    for a in rows:
        choices = []
        for b in rows:
            if a["item"] == b["item"]:
                continue
            reason = exclude(a, b)
            g, s = (0, 0) if reason else scores(a, b, c)
            choices.append((bool(reason), -(g + s), b["item"], reason, g, s))
        for rank, (_, negative, item, reason, g, s) in enumerate(sorted(choices), 1):
            result.append(
                dict(
                    source=a["item"],
                    candidate=item,
                    decision=reason
                    or ("recommend" if rank <= c["top_k"] else "below cutoff"),
                    rank="" if reason else rank,
                    general="" if reason else round(g, 4),
                    specialist="" if reason else round(s, 4),
                    score="" if reason else round(-negative, 4),
                )
            )
    return result
