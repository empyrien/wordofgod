"""Score the manuscript check: compare two readers' copies of the scribal headings with the predictions.

python3 check.py

Reads manuscript-key.json, reader-1.json and reader-2.json. Writes manuscript-results.csv and manuscript-results.json.
A heading is named if both readers have the same name of the name table in it. A run of single letters that both readers
have is a name code and is reported apart. A named heading is a hit if it shares a name with the prediction.
"""
import csv, json, re, sys
sys.dont_write_bytecode = True
import clues as C

BLESSING = re.compile(r"علي(ه|هم|ها)? بها ?الله")
ASIDE = re.compile(r"\([^)]*\)|\[[^\]]*\]|—.*$")


def tokens(heading):
    text = ASIDE.sub(" ", heading or "")
    if text.strip().lower().startswith("none") or not text.strip(" ?؟"):
        return None
    flat = BLESSING.sub(" ", " ".join(C.K.norm(text).split()))
    return [w for w, _ in C.words_of(flat)]


def names(words):
    out = set()
    for w in words:
        if w in C.NAMES:
            out.add(w)
        else:
            out |= {x for i in range(2, len(w) - 1) for x in (w[:i], w[i:]) if w[:i] in C.NAMES and w[i:] in C.NAMES}
    return out


def code(words):
    runs = re.findall(r"(?:(?<= )\S(?= )){1}(?: \S(?= ))*", " " + " ".join(words) + " ")
    return {r for r in runs if len(r.split()) >= 2}


def main():
    load = lambda name: json.loads((C.HERE / name).read_text(encoding="utf-8"))
    key = load("manuscript-key.json")
    first = {x["place"]: x for x in load("reader-1.json")}
    second = {x["place"]: x for x in load("reader-2.json")}
    rows = []
    for k in key:
        a, b = first[k["place"]], second.get(k["place"])
        ta, tb = tokens(a.get("heading")), tokens(b.get("heading")) if b else None
        pred = set(k["predicted"].split())
        cat = set(k["catalogue"].split())
        row = dict(place=k["place"], pin=k["pin"], kind=k["kind"], predicted=k["predicted"], catalogue=k["catalogue"], shelfmark=k["shelfmark"],
                   found=int(bool(a.get("found"))), heading_1=a.get("heading", ""), heading_2=b.get("heading", "") if b else "",
                   names_both="", code_both="", verdict="", with_catalogue="")
        if not a.get("found"):
            row["verdict"] = "not found"
        elif ta is None:
            row["verdict"] = "no heading"
        elif tb is None:
            row["verdict"] = "heading seen by one reader only"
        else:
            both, codes = names(ta) & names(tb), code(ta) & code(tb)
            row["names_both"], row["code_both"] = " ".join(sorted(both)), " | ".join(sorted(codes))
            if both:
                row["verdict"] = "hit" if both & pred else "miss"
                if cat:
                    row["with_catalogue"] = "shares a name" if both & cat else "shares none"
            elif codes:
                row["verdict"] = "name code"
            else:
                row["verdict"] = "heading without a name"
        rows.append(row)
    with open(C.HERE / "manuscript-results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader(); w.writerows(rows)
    out = {}
    for kind in ("silent", "control"):
        part = [r for r in rows if r["kind"] == kind]
        tally = {}
        for r in part:
            tally[r["verdict"]] = tally.get(r["verdict"], 0) + 1
        out[kind] = dict(places=len(part), found=sum(r["found"] for r in part), verdicts=dict(sorted(tally.items())),
                         named=tally.get("hit", 0) + tally.get("miss", 0), hits=tally.get("hit", 0))
    out["control"]["named_sharing_a_name_with_catalogue"] = sum(r["with_catalogue"] == "shares a name" for r in rows)
    (C.HERE / "manuscript-results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
