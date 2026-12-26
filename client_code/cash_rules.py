"""First-year cash plan (#cash): twelve months of money in and out, with the three slow months marked. Pure Python.

    run(n) -> {"rows": [{"m" 1..12, "month" 1..12, "slow", "sales", "goods", "fixed", "pay", "loan", "net", "bank"}], "low": lowest row,
               "even": sales a normal month needs to cover its costs or None, "short": extra money needed to never go below zero,
               "year": totals, "first_positive": first month whose net is >= 0 or None}
n: cash (money on day one), once (one-time costs, paid before opening), sales (a normal month, before taxes), goods (percent of sales),
   fixed (rent, insurance, phone ... each month), pay (what the owner takes), loan (payment each month), ramp (percent of normal sales in month 1),
   ramp_months (months to reach a normal month), slow (percent of normal sales in a slow month), slow_months (three month numbers), start (month number)
The arithmetic, line by line (shown on the page too):
   sales of month m = normal sales x start-up percent x slow percent (100 % outside the slow months)
   goods = sales x goods percent;  net = sales - goods - fixed - pay - loan;  bank = last month's bank + net;  day one = cash - one-time costs"""

DEFAULTS: dict = {"cash": 0, "once": 0, "sales": 0, "goods": 0, "fixed": 0, "pay": 0, "loan": 0, "ramp": 50, "ramp_months": 4, "slow": 60,
            "slow_months": [1, 2, 3], "start": 5}
# Invented numbers for a made-up coffee shop: an example of how the sheet works, never a price list.
EXAMPLE: dict = {"cash": 90000, "once": 55000, "sales": 24000, "goods": 32, "fixed": 9500, "pay": 3000, "loan": 600, "ramp": 45, "ramp_months": 5,
           "slow": 70, "slow_months": [1, 2, 3], "start": 5}
MONEY = ("cash", "once", "sales", "fixed", "pay", "loan")
SCENARIOS = [("plan", "My plan", 100, 0), ("low", "Sales 25% lower", 75, 0), ("late", "Opening 2 months late", 100, 2)]


def clean(n):
    out: dict = dict(DEFAULTS)
    for k in DEFAULTS:
        v = (n or {}).get(k)
        if k == "slow_months":
            months = []
            for x in v if isinstance(v, list) else DEFAULTS[k]:
                try:
                    x = int(x)
                except (TypeError, ValueError):
                    continue
                if 1 <= x <= 12 and x not in months:
                    months.append(x)
            out[k] = months[:3]
            continue
        try:
            v = float(v if v is not None else DEFAULTS[k])
        except (TypeError, ValueError):
            v = float(DEFAULTS[k])
        hi = 10000000 if k in MONEY else 12 if k in ("ramp_months", "start") else 100
        lo = 1 if k in ("ramp_months", "start") else 0
        v = max(lo, min(hi, v))
        out[k] = int(v) if k in ("ramp_months", "start") else round(v, 2)
    return out


def ramp_at(n, m):
    """Start-up percent in month m: a straight line from ramp in month 1 to 100 in month ramp_months."""
    if m >= n["ramp_months"]:
        return 100.0
    return n["ramp"] + (100.0 - n["ramp"]) * (m - 1) / (n["ramp_months"] - 1)


def run(numbers, sales_pct=100, late=0):
    """late = months of rent, pay and loan before the first sale (opening delayed)."""
    n = clean(numbers)
    bank = n["cash"] - n["once"]
    rows, year = [], {"sales": 0.0, "goods": 0.0, "fixed": 0.0, "pay": 0.0, "loan": 0.0, "net": 0.0}
    for m in range(1, 13):
        month = (n["start"] - 1 + m - 1) % 12 + 1
        slow = month in n["slow_months"]
        sales = 0.0 if m <= late else n["sales"] * sales_pct / 100.0 * ramp_at(n, m - late) / 100.0 * (n["slow"] / 100.0 if slow else 1.0)
        goods = sales * n["goods"] / 100.0
        net = sales - goods - n["fixed"] - n["pay"] - n["loan"]
        bank += net
        r = {"m": m, "month": month, "slow": slow, "sales": round(sales, 2), "goods": round(goods, 2), "fixed": n["fixed"], "pay": n["pay"], "loan": n["loan"],
             "net": round(net, 2), "bank": round(bank, 2)}
        rows.append(r)
        for k in year:
            year[k] += r[k]
    low = min(rows, key=lambda r: r["bank"])
    day_one = round(n["cash"] - n["once"], 2)
    margin = 1 - n["goods"] / 100.0
    lowest = min(low["bank"], day_one)
    good = [r["m"] for r in rows if r["net"] >= 0 and r["sales"] > 0]
    return {"n": n, "rows": rows, "day_one": day_one, "low": low, "short": round(-lowest, 2) if lowest < 0 else 0,
            "even": round((n["fixed"] + n["pay"] + n["loan"]) / margin, 2) if margin > 0 else None,
            "year": {k: round(v, 2) for k, v in year.items()}, "first_positive": good[0] if good else None}


def from_budget(costs):
    """Money lines of a launch plan's budget: one-time and monthly totals."""
    return {"once": round(sum(c.get("amount") or 0 for c in costs or [] if c.get("kind") != "monthly"), 2),
            "fixed": round(sum(c.get("amount") or 0 for c in costs or [] if c.get("kind") == "monthly"), 2)}
