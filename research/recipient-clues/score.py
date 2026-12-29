"""Apply the rule to one half of the tablets whose recipient the catalogue knows, and score it against the catalogue.

python3 score.py COLLECTION dev|test

Writes dev.json and dev.csv, or test.json, test.csv and misses-sample.csv (30 misses drawn for reading).
"""
import csv, json, random, sys
sys.dont_write_bytecode = True
import clues as C

FIELDS = ["pin", "recipient", "catalogue_names", "predicted", "cue", "high", "paragraph", "word", "exact", "partial",
          "catalogue_name_called_later", "later_calls", "snippet", "link"]


def main(folder, half):
    rows, total = [], 0
    for t in C.tablets(folder, half):
        total += 1
        x = C.predict(t)
        if not x:
            continue
        later = [n for n in x["later"] if C.partial(n, t["names"]) and not C.partial(n, x["names"])]
        rows.append(dict(pin=t["pin"], recipient=t["row"]["Recipient"].strip(), catalogue_names=" ".join(t["names"]),
                         predicted=" ".join(x["names"]), cue=x["cue"], high=int(x["high"]), paragraph=x["para"], word=x["at"] + 1,
                         exact=int(C.exact(x["names"], t["names"])), partial=int(C.partial(x["names"], t["names"])),
                         catalogue_name_called_later=int(bool(later)),
                         later_calls=" | ".join(" ".join(n) for n in x["later"][:6]), snippet=C.snippet(t, x),
                         link=C.K.inventory.link(t["pin"], x["para"])))
    out = dict(half=half, rule=f"first call within the first {C.LIMIT} words", seed=C.SEED, shuffles=C.SHUFFLES,
               **C.summary(rows, total, C.SEED))
    out["by_cue"] = {c: dict(predictions=len(s := [r for r in rows if r["cue"] == c]), exact=sum(r["exact"] for r in s),
                             partial=sum(r["partial"] for r in s)) for c in ("one name", "two names", "code")}
    out["by_language"] = {}
    langs = {t["pin"]: t["row"]["Language"].strip() for t in C.tablets(folder, half)}
    for lang in sorted(set(langs.values())):
        s = [r for r in rows if langs[r["pin"]] == lang]
        out["by_language"][lang] = dict(tablets=sum(v == lang for v in langs.values()), predictions=len(s),
                                        exact=sum(r["exact"] for r in s), partial=sum(r["partial"] for r in s))
    out["by_language"] = {k: v for k, v in out["by_language"].items() if v}
    (C.HERE / f"{half}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with open(C.HERE / f"{half}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n"); w.writeheader(); w.writerows(rows)
    if half == "test":
        misses = [r for r in rows if not r["exact"]]
        pick = sorted(random.Random(C.SEED).sample(misses, min(30, len(misses))), key=lambda r: r["pin"])
        with open(C.HERE / "misses-sample.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, FIELDS, lineterminator="\n"); w.writeheader(); w.writerows(pick)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
