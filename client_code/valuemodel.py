"""The value lab's arithmetic, shared by the page and the server (server_code/Practice.py imports the same file).

    result(v)       hours, gross value, the part that becomes money, net per year, payback in months, 3-year NPV
    swings(v)       what the 3-year NPV loses when each figure is 20% worse, biggest first
    breakeven(v, k) the value of figure k at which the 3-year NPV is exactly zero, or None

v = {volume, minutes, rate, adoption (%), cash (%), oneoff, run}. A simplified model: one volume, one rate, the same
benefit every year, no tax, a 10% discount rate. The page says so.
"""
KEYS = ("volume", "minutes", "rate", "adoption", "cash", "oneoff", "run")
COSTS = ("oneoff", "run")
DISCOUNT = 0.10
YEARS = 3
FACTOR = sum(1 / (1 + DISCOUNT) ** y for y in range(1, YEARS + 1))


def clean(values):
    """Seven non-negative numbers, or None if one is missing. Percentages stop at 100."""
    out = {}
    for k in KEYS:
        try:
            x = float(values[k])
        except Exception:
            return None
        if x != x or x < 0 or x > 1e12:
            return None
        out[k] = min(x, 100.0) if k in ("adoption", "cash") else x
    return out


def result(v):
    hours = v["volume"] * v["minutes"] / 60.0 * v["adoption"] / 100.0
    gross = hours * v["rate"]
    gain = gross * v["cash"] / 100.0
    net = gain - v["run"]
    npv = net * FACTOR - v["oneoff"]
    return {"hours": hours, "gross": gross, "gain": gain, "net": net, "npv": npv,
            "payback": (v["oneoff"] / net * 12.0) if net > 0 else None}


def swings(v, by=0.2):
    base = result(v)["npv"]
    out = []
    for k in KEYS:
        w = dict(v)
        w[k] = v[k] * (1 + by if k in COSTS else 1 - by)
        out.append((k, base - result(w)["npv"]))
    return sorted(out, key=lambda p: -p[1])


def breakeven(v, key):
    """The NPV is a straight line in each single figure, so two points give the crossing."""
    a, b = dict(v), dict(v)
    a[key], b[key] = 0.0, 100.0
    y0, y1 = result(a)["npv"], result(b)["npv"]
    if y0 == y1:
        return None
    x = -y0 * 100.0 / (y1 - y0)
    if x < 0 or (key in ("adoption", "cash") and x > 100):
        return None
    return x
