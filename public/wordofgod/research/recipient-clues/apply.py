"""Apply the frozen rule to Bahá'u'lláh's tablets whose Recipient field is empty. Run only after the held-out test.

python3 apply.py COLLECTION

Writes predictions.csv and silent.json. If companion-test.json says the companion test worked, three columns are added:
the nearest attributed tablet by people greeted, its Recipient, and the number of greeted names they share.
"""
import csv, json, sys
sys.dont_write_bytecode = True
import clues as C


def main(folder):
    works = json.loads((C.HERE / "companion-test.json").read_text(encoding="utf-8"))["works"]
    if works:
        import companion as M
        pool = M.pool_of(folder, ["dev", "test"])
    rows, total = [], 0
    for t in C.tablets(folder, "silent"):
        total += 1
        x = C.predict(t)
        if not x:
            continue
        r = dict(pin=t["pin"], predicted=" ".join(x["names"]), cue=x["cue"], high=int(x["high"]), paragraph=x["para"],
                 word=x["at"] + 1, snippet=C.snippet(t, x), word_count=t["row"]["Word count"].strip(),
                 language=t["row"]["Language"].strip(), manuscripts=C.shelfmarks(t["row"]["Manuscripts"]),
                 link=C.K.inventory.link(t["pin"], x["para"]))
        if works:
            u, n = M.nearest(t, M.greeted(t), pool)
            r.update(nearest=u["pin"] if u else "", nearest_recipient=u["recipient"] if u else "", shared_greeted=n)
        rows.append(r)
    test = json.loads((C.HERE / "test.json").read_text(encoding="utf-8"))
    out = dict(silent_tablets=total, predictions=len(rows), coverage=round(len(rows) / total, 4),
               high=sum(r["high"] for r in rows), high_coverage=round(sum(r["high"] for r in rows) / total, 4),
               held_out_coverage=test["all"]["coverage"], held_out_high_coverage=test["high"]["coverage"],
               by_cue={c: sum(r["cue"] == c for r in rows) for c in ("one name", "two names", "code")},
               companion_columns=works)
    out["with_afnan_viewer_link"] = sum("afnanlibrary.org" in r["manuscripts"] for r in rows)
    (C.HERE / "silent.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with open(C.HERE / "predictions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
