"""Evaluate the fixed neighbourhoods of alif. Exact and numerical scores remain separate."""

from collections import Counter, defaultdict
from dots import first
from thousand import ON, BLANK, signals
from measure import total
from score import sign_tail

PRICE = (999, 1000, 1001, 1002, 111, 1111, 110, 601, 711)
ENDING = "شمس من عن انوار عليك به في الشمس".split()
WORDS = "ظهرت طلعت نزلت انزلت سبقت ذكرت اشرق اشرقت".split()


def value_of(tokens):
    s = [total(t) for t in tokens]
    return sum(s) if None not in s else None


def record(row, raw):
    w, i, js = raw
    parts = [w[j] if 0 <= j < len(w) else BLANK for j in js]
    x = " ".join(parts)
    span = row["test"].endswith("_span")
    words = parts if span else [x]
    amount = [total(t) for t in parts] if span else [value_of(parts)]
    val = value_of(row["guess"].split())
    hit = int(row["guess"] in words)
    sig = set(signals(w, i + 1)) if row["cue"] and hit else set()
    after = w[i + 2] if i + 2 < len(w) and row["cue"] and hit else ""
    return {k: row[k] for k in ("panel", "id", "test", "source", "at")} | dict(
        actual=x,
        hit=hit,
        price=val,
        numeric=int(val in amount),
        numbers=" ".join(("?" if n is None else str(n)) for n in amount),
        after=after,
        near_sun=int("sun" in sig),
        near_pair=int("pair" in sig),
        near_word=int("appearance" in sig),
    )


def measure(rs):
    out = {
        "n": len(rs),
        "right": sum(r["hit"] for r in rs),
        "numeric": sum(r["numeric"] for r in rs),
        "missing": sum(r["missing"] for r in rs),
        "contexts": len({r["masked"] for r in rs if r["hit"]}),
    }
    if not rs:
        return out
    choices = ENDING + ["bb"] if rs[0]["cue"] else WORDS
    price = Counter()
    by = defaultdict(Counter)
    width = len(rs[0]["guess"].split())
    for r in rs:
        nums = set(r["numbers"].split())
        for v in PRICE:
            if str(v) in nums:
                price[str(v)] += 1
        span = r["test"].endswith("_span")
        xs = r["actual"].split() if span else [r["actual"]]
        for t in choices:
            x = r["bb"] if t == "bb" else t + (" " + ON if width == 2 else "")
            by[t][r["hit"], int(x in xs)] += 1
    out["numbers"] = price
    out["comparisons"] = {}
    for t in choices:
        a = by[t]
        win, loss = a[1, 0], a[0, 1]
        out["comparisons"][t] = dict(
            n=a[0, 1] + a[1, 1], win=win, loss=loss, p=sign_tail(win, loss)
        )
    if rs[0]["cue"]:
        out["next"] = Counter(r["after"] or BLANK for r in rs if r["hit"])
        out["near"] = {
            k: sum(r[k] for r in rs) for k in ("near_sun", "near_pair", "near_word")
        }
    return out


def comparisons(group):
    buckets = defaultdict(list)
    for r in group:
        buckets[r["test"]].append(r)
    result = {
        label: dict(first=measure(list(first(rs))), all=measure(rs))
        for label, rs in buckets.items()
    }
    for t in ("sun", "light"):
        other = {r["id"]: r["hit"] for r in first(buckets[t + "_other"])}
        pairs = Counter(
            (r["hit"], other[r["id"]]) for r in first(buckets[t]) if r["id"] in other
        )
        a, b = pairs[1, 0], pairs[0, 1]
        result[t + "_matched"] = dict(
            n=sum(pairs.values()), n_same=pairs[1, 1], win=a, loss=b, p=sign_tail(a, b)
        )
    return result


def compare(tab, out, counts, examples):
    data = [record(r, t) for r, t in zip(tab, out, strict=True)]
    groups = defaultdict(list)
    for p, a in zip(tab, data, strict=True):
        r = p | a
        panel = r["panel"]
        if r["early"]:
            groups[panel + ".early"].append(r)
        else:
            groups[panel].append(r)
            if panel == "BH":
                groups[
                    r["group"] if r["group"] in ("added", "exposed") else "base"
                ].append(r)
                if r["strict"]:
                    groups["strict"].append(r)
                if not r["earlier"]:
                    groups["other"].append(r)
    tests = {k: comparisons(v) for k, v in groups.items()}
    vocab = []
    by_panel = defaultdict(Counter)
    for e in sorted(examples, key=lambda r: (r["panel"], r["word"])):
        s = e["word"]
        alpha = s.startswith("ا")
        seq = alpha and sorted(s[1:]) == sorted("شرقت")
        k = e["panel"]
        n = counts[k][s]
        vocab.append(e | dict(tokens=n, start=int(alpha), four=int(seq)))
        for kind, condition in (("all", True), ("alif", alpha), ("four", seq)):
            if condition:
                by_panel[k][kind + "_types"] += 1
                by_panel[k][kind + "_tokens"] += n
    return data, dict(tests=tests, spellings=by_panel), vocab
