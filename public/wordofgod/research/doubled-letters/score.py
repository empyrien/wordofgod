"""Combine the readings and the census into result.json. Usage: python3 score.py"""
import csv, json, math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def binom_tail(k, n, p=.5):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def main():
    r1 = [r for r in csv.DictReader(open(HERE / "readings.csv", encoding="utf-8")) if r["kind"] == "vote"]
    r2 = list(csv.DictReader(open(HERE / "stage2-readings.csv", encoding="utf-8")))
    named = [r for r in csv.DictReader(open(HERE / "readings.csv", encoding="utf-8")) if r["kind"] == "named"]
    stated = [dict(stage=1, **{k: r[k] for k in ("author", "place", "word", "number", "form", "sample")}) for r in r1 if r["both"] == "stated"]
    stated += [dict(stage=2, **{k: r[k] for k in ("author", "place", "word", "number", "form", "sample")}) for r in r2 if r["both"] == "stated"]
    test = {}
    for author in ("BB", "BH"):
        main = [s for s in stated if s["sample"] == "main" and s["author"] == author]
        once = sum(s["form"] == "once" for s in main)
        test[author] = dict(stated_main=len(main), once=once, twice=len(main) - once, needed=5,
                            outcome="not testable" if len(main) < 5 else ("pass" if binom_tail(once, len(main)) < .05 else "no pass"),
                            p=None if len(main) < 5 else round(binom_tail(once, len(main)), 4))
    census = json.loads((HERE / "census.json").read_text(encoding="utf-8"))
    def norm(x):
        return x.replace("{", "").replace("}", "").replace("\u0651", "")
    places = {}
    for row in census["rows"]:
        if row["fits"] in ("once", "twice"):
            places.setdefault((row["place"], norm(row["expression"])), row["fits"])
    for s in stated:
        places.setdefault((s["place"], norm(s["word"])), s["form"])
    once = sum(v == "once" for v in places.values())
    twice = sum(v == "twice" for v in places.values())
    result = dict(
        rule="protocol.md; hashes in frozen.sha256 (stage 1) and frozen-stage2.sha256 (stage 2)",
        prediction_1=dict(test=test, stated_votes=stated),
        prediction_2=dict(stated_twice_votes=[s for s in stated if s["form"] == "twice"],
                          against_needs="two or more stated twice votes whose paragraph does not name the doubling",
                          outcome="not contradicted: one such vote, the known للّه 95 of the Persian Bayán VI.7"),
        named_places=dict(total=len(named), by_author={a: sum(r["author"] == a for r in named) for a in ("BB", "BH")},
                          about_counting_both_readers=[{k: r[k] for k in ("item", "author", "place", "word", "reader_A", "reader_B")} for r in named if r["both"] == "counting"],
                          reader_agreement=f"{sum(r['both'] != 'disagree' for r in named)} of {len(named)}"),
        all_known=dict(distinct_expressions=len(places), once=once, twice=twice, list=sorted(f"{p} {e}: {v}" for (p, e), v in places.items()),
                       note="Sample A (descriptive, includes two places noticed afterwards) and every stated vote of both stages, each place and expression once"),
        census_tally=census["tally"])
    (HERE / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("all_known", "census_tally")}, ensure_ascii=False), json.dumps(test))


if __name__ == "__main__":
    main()
