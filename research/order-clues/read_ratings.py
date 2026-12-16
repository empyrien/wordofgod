"""Verify blinded sheets and summarize independent AI screening before interpretation."""

from pathlib import Path
from hashlib import sha256
from collections import Counter
import csv, json, sys
from number_lookup import write


def vote(path):
    out = {}
    with open(path, encoding="utf8") as f:
        for row in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            k, n, g, unc, rec = row
            assert k.upper() not in out and n in "0123" and len(n) == 1
            out[k.upper()] = dict(rating=int(n), gloss=g, unresolved=unc, recognized=rec)
    return out


def tally(data):
    totals = Counter((r["readings"][0]["rating"], r["readings"][1]["rating"]) for r in data)
    return dict(
        items=len(data),
        both_ge2=sum(c for (x, y), c in totals.items() if min(x, y) >= 2),
        either_ge2=sum(c for (x, y), c in totals.items() if max(x, y) >= 2),
        same_score=sum(c for (x, y), c in totals.items() if x == y),
        counts={str(x) + str(y): c for (x, y), c in sorted(totals.items())},
    )


def describe(data):
    keys = sorted({r["kind"] for r in data})
    return {k: tally([r for r in data if r["kind"] == k]) for k in keys}


def run(folder, packet):
    root = Path(folder)
    p = json.loads(Path(packet).read_text())
    data = json.loads((root / "key.json").read_text())
    checked = []
    for i, expected in enumerate(p["items"]):
        page = root / expected["file"]
        assert sha256(page.read_bytes()).hexdigest() == expected["sha256"]
        materials = {k: t for k, t in (row.split("\t") for row in page.read_text().splitlines())}
        readers = ("north1", "south1") if i == 0 else ("west2", "east2")
        forms = [vote(root / (n + ".tsv")) for n in readers]
        assert len(materials) == expected["n"] and all(set(materials) == set(m) for m in forms)
        for row in data:
            if row["batch"] != i:
                continue
            k = row["uid"]
            assert materials[k] == row["text"]
            assert sha256(row["text"].encode()).hexdigest() == row["sequence"]
            out = {a: b for a, b in row.items() if a != "text"}
            out["readings"] = [m[k] for m in forms]
            out["both_ge2"] = all(m[k]["rating"] >= 2 for m in forms)
            checked.append(out)
    assert len(checked) == p["n"] and len(set(r["uid"] for r in checked)) == p["n"]
    first = {}
    for row in checked:
        first.setdefault((row["kind"], row["sequence"]), row)
    return dict(
        mode=p["mode"],
        model="gpt-6.2-sol",
        readers=4,
        note="Two separate AI sessions per page. The two readers saw the same order, with no key. The raw assessments are observational data and include errors. Joint ratings of at least 2 screen for connected language. Check the proposed meaning and unresolved words separately. Sequence duplicates do not establish replication. Related selections are reused in the second trial.",
        summary=describe(checked),
        unique_by_kind=describe(list(first.values())),
        rows=checked,
    )


def recompute(data):
    assert data["summary"] == describe(data["rows"])
    for row in data["rows"]:
        assert row["both_ge2"] == all(r["rating"] >= 2 for r in row["readings"])


if __name__ == "__main__":
    if len(sys.argv) == 2:
        recompute(json.loads(Path(sys.argv[1]).read_text()))
    else:
        write(run(*sys.argv[1:3]), sys.argv[3])
