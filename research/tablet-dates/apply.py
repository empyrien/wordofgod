"""Outside checks and dates for the undated tablets: python3 apply.py COLLECTION

Fits on all plain-dated tablets, always leaving out shared families and volumes. Writes outside.json, stated.csv,
queried.csv, predictions.csv, withheld.csv and applied.json.
"""
import json, sys
from collections import Counter, defaultdict
from statistics import median

sys.dont_write_bytecode = True
import common as C, dating as T, stated as S  # noqa: E402


def main(folder):
    rows, sp = C.tablets(folder), T.split(); texts = T.Texts(rows)
    pins = sorted(sp); block = lambda p: sp[p]["block"]
    fit = T.Dater(rows, texts, pins, lambda p: rows[p]["t"], block).calibrate()
    r2 = lambda x: round(x, 2); raw = lambda p: rows[p]["raw"].decode("utf-8-sig")
    const = median(fit.y); ends = sorted((v, 1) for v in fit.y); clo, chi = T.quantile(ends, T.LOW), T.quantile(ends, T.HIGH)
    out = {}

    def compare(pins_, d, truth):
        n = len(pins_); e = [abs(d[p]["estimate"] - truth[p]) for p in pins_]; c = [abs(const - truth[p]) for p in pins_]
        return dict(tablets=n, inside=sum(d[p]["low"] <= truth[p] <= d[p]["high"] for p in pins_), coverage=round(sum(d[p]["low"] <= truth[p] <= d[p]["high"] for p in pins_) / n, 3),
                    median_error=r2(median(e)), within_2=round(sum(x <= 2 for x in e) / n, 3), median_width=r2(median(d[p]["high"] - d[p]["low"] for p in pins_)),
                    constant_error=r2(median(c)), constant_coverage=round(sum(clo <= truth[p] <= chi for p in pins_) / n, 3), constant_width=r2(chi - clo)) if n else dict(tablets=0)

    # 1. dates with a question mark
    q = [p for p in rows if rows[p]["kind"] == "query" and C.FIRST <= rows[p]["y"] <= C.LAST]; d = fit.date(q); t = {p: rows[p]["t"] for p in q}
    out["queried"] = dict(compare(q, d, t), by_year={y: compare([p for p in q if rows[p]["y"] == y], d, t) for y in range(C.FIRST, C.LAST + 1)})
    C.write(C.HERE / "queried.csv", [dict(pin=p, date=rows[p]["row"]["Date"].strip(), estimate=r2(d[p]["estimate"]), low=r2(d[p]["low"]), high=r2(d[p]["high"]),
            inside=int(d[p]["low"] <= t[p] <= d[p]["high"]), words=d[p]["words"]) for p in q])

    # 2. years stated in the text
    found = {p: S.years(raw(p)) for p in rows}
    agree = {}
    for half in ("dev", "test"):
        o = {p: S.own(found[p]) for p in sp if sp[p]["half"] == half}; o = {p: y for p, y in o.items() if y}
        agree[half] = dict(tablets=len(o), agree=sum(y == rows[p]["y"] for p, y in o.items()), disagree=[[p, sp[p]["date"], y] for p, y in o.items() if y != rows[p]["y"]])
    out["stated_rule_on_dated"] = agree
    rest = [p for p in rows if rows[p]["kind"] != "plain" and found[p]]
    d2 = fit.date(rest); lines = []
    for p in rest:
        for f in found[p]:
            n, para, span = S.original(raw(p), f["place"])
            assert n == f["of"], (p, n, f["of"])
            lines.append(dict(pin=p, catalogue_date=rows[p]["row"]["Date"].strip(), period=rows[p]["label"], stated_year=f["year"], **{"class": f["cls"]}, rule=f["rule"], form=f["form"],
                              supplied_by_editor=int(f["supplied"]), paragraph=para, word=f["place"], of=f["of"], original=span, low=r2(d2[p]["low"]), high=r2(d2[p]["high"]),
                              inside=int(d2[p]["low"] <= f["year"] + .5 <= d2[p]["high"]), link=C.I.link(p, para)))
    C.write(C.HERE / "stated.csv", lines)
    own = {p: S.own(found[p]) for p in rest}; own = {p: y for p, y in own.items() if y}
    inrange = [p for p in own if C.FIRST <= own[p] <= C.LAST]
    out["stated_elsewhere"] = dict(lines=Counter(f"{rows[l['pin']]['kind']} {l['class']}" for l in lines), own=len(own), in_range=compare(inrange, d2, {p: own[p] + .5 for p in inrange}))

    # 3. undated tablets
    early = T.early_group(rows, sp); g = T.gate(rows, texts, list(early), [p for p in pins if rows[p]["y"] >= 1291], sp)
    und = [p for p in rows if rows[p]["kind"] == "none"]; gs = {p: v[0] for p, v in g.score(und).items()}
    open_ = lambda p: rows[p]["label"] in ("G-'Akka", "G-'Akka2") or rows[p]["period"] == "Z"
    d3 = fit.date(und); published, withheld = [], []
    for p in und:
        o = S.own(found[p]); x = d3[p]; base = dict(pin=p, title=rows[p]["row"]["Title"].strip(), period=rows[p]["label"], arrangement=rows[p]["volume"].replace("Writings of Baha'u'llah", "").strip(" ,"), words=x["words"])
        if o:
            published.append(dict(base, evidence="stated in the text", estimate=o, low=o, high=o, width=0, confidence="stated", later_score=r2(gs[p]), link=C.I.link(p))); continue
        why = "Period before 1290 in the catalogue" if not open_(p) else T.verdict(x, gs[p], fit.familiar)
        if why: withheld.append(dict(base, reason=why, later_score=r2(gs[p])))
        else:
            w = x["high"] - x["low"]
            published.append(dict(base, evidence="estimated from wording", estimate=r2(x["estimate"]), low=r2(x["low"]), high=r2(x["high"]), width=r2(w),
                                  confidence="narrower" if w <= T.NARROW else "wide", later_score=r2(gs[p]), link=C.I.link(p)))
    C.write(C.HERE / "predictions.csv", published); C.write(C.HERE / "withheld.csv", withheld)
    group = lambda p: "unknown" if rows[p]["period"] == "Z" else "'Akká, no year" if open_(p) else {"E": "Baghdad", "F": "Adrianople"}.get(rows[p]["period"], "early 'Akká")
    tab = defaultdict(Counter)
    for p in und: tab[group(p)]["1291 or later" if gs[p] > T.GATE else "1290 or earlier" if gs[p] < -T.GATE else "undecided"] += 1
    est = [r["estimate"] for r in published if r["evidence"].startswith("est")]
    ap = dict(undated=len(und), published=Counter(f"{r['evidence']}, {r['confidence']}" for r in published), published_by_period=Counter(f"{group(r['pin'])}: {r['evidence']}" for r in published),
              withheld=Counter(r["reason"] for r in withheld), withheld_open=Counter(f"{group(r['pin'])}: {r['reason']}" for r in withheld if group(r["pin"]) in ("unknown", "'Akká, no year")),
              earlier_or_later=tab, estimates_by_year=dict(sorted(Counter(int(x) for x in est).items())), familiar=r2(fit.familiar), dated=fit.n)
    (C.HERE / "outside.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (C.HERE / "applied.json").write_text(json.dumps(ap, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1)); print(json.dumps(ap, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
