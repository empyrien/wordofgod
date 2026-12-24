"""Score the four planned tests. Usage: python3 tests.py COLLECTION [--power]"""
import contextlib, csv, io, json, sys
from math import comb
from names import names, Path
import score

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "asked-sentences"


def fisher(a, n, b, m):
    """Two-sided exact test for a of n against b of m."""
    k, total = a + b, comb(n + m, a + b)
    chance = lambda x: comb(n, x) * comb(m, k - x) / total
    return min(1, sum(chance(x) for x in range(max(0, k - m), min(n, k) + 1) if chance(x) <= chance(a) * (1 + 1e-9)))


def upper(k, n):
    """Exact one-sided 95% upper bound for a share."""
    lo, hi = k / n, 1.0
    for _ in range(60):
        p = (lo + hi) / 2
        lo, hi = (p, hi) if sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k + 1)) > .05 else (lo, p)
    return round(hi, 3)


def tally(folder):
    score.HERE = folder
    first, both, _ = score.load(1)
    out = {"cases": len(first), "unnamed": [], "unnamed letters": [], "named": [], "named letters": [], "letters by one reader only": []}
    for c in first:
        i, hows = c["id"], [b[c["id"]]["how"] for b in both]
        kind = "named" if any(names(b[i]["sentence"]) for b in both) else "unnamed"
        out[kind].append(i)
        if hows.count("letters") == 2:
            out[kind + " letters"].append(i)
        elif "letters" in hows:
            out["letters by one reader only"].append(i)
    return out


def main():
    bab, baha = tally(HERE), tally(OLD)
    if bab["cases"] < 20:
        return print("Fewer than 20 cases:", json.dumps(bab))
    score.HERE = HERE
    with contextlib.redirect_stdout(io.StringIO()):
        score.main()  # writes cases.csv and result.json, or power.json
    if "--power" in sys.argv:
        return print((HERE / "power.json").read_text())
    ids = [json.loads(l)["id"] for l in (HERE / "split-1.jsonl").read_text(encoding="utf-8").splitlines()]
    both = [{r["id"]: r for r in map(json.loads, (HERE / f"split-{k}.jsonl").read_text(encoding="utf-8").splitlines())} for k in (1, 2)]
    x, y = [[bool(b[i]["case"]) for i in ids] for b in both]
    agree = sum(p == q for p, q in zip(x, y)) / len(ids)
    expect = sum(x) * sum(y) / len(ids)**2 + (1 - sum(x) / len(ids)) * (1 - sum(y) / len(ids))
    a, n, b, m = [len(t[k]) for t in (bab, baha) for k in ("unnamed letters", "unnamed")]
    out = {"places": len(ids), "true for reader 1": sum(x), "true for reader 2": sum(y), "agreement": round(agree, 3), "kappa": round((agree - expect) / (1 - expect), 3),
           "the Báb": bab, "Bahá’u’lláh": baha, "upper bound for the Báb’s unnamed share": upper(a, n)}
    result = json.loads((HERE / "result.json").read_text(encoding="utf-8"))
    for reader in result.values():
        reader["authors"] = {"the Báb": f"{a} of {n}", "Bahá’u’lláh": f"{b} of {m}", "p": round(fisher(a, n, b, m), 4)}
        top = 0
        for i, k in enumerate(sorted(reader, key=lambda k: reader[k]["p"])):
            top = max(top, min(1, reader[k]["p"] * (4 - i))); reader[k]["adjusted"] = round(top, 4)
    out.update(result)
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
