"""Compare the readings of the headings with the catalogue's recipients.

python3 score.py

Reads places.csv, readings.json, key.json, compared.json (the comparison by reading, made with the key open) and, for one count that was
not planned, the controls of ../recipient-clues. Writes results.csv and results.json. Follows plan.md: the share of naming headings among
silent tablets and controls, the names shared at controls against the same names dealt out at random, and the difference between
silent and control with the labels shuffled within each page.
"""
import csv, json, random, sys
sys.dont_write_bytecode = True
from collections import Counter, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "recipient-clues"))
import check, clues as C  # noqa: E402

SEED, ROUNDS = 20261221, 10000
NAMING = {"person", "letters", "group", "occasion"}


def main():
    load = lambda n: json.loads((HERE / n).read_text(encoding="utf-8"))
    read = {r["place"]: r for r in load("readings.json")["readings"]}
    key = {k["place"]: k for k in load("key.json")}
    rows = []
    with open(HERE / "places.csv", encoding="utf-8") as f:
        for p in csv.DictReader(f):
            r, k = read[p["place"]], key[p["place"]]
            words = check.tokens(r["heading"])
            who = C.K.recipient(k["recipient"]) if k["recipient"] else None
            rows.append(dict(place=p["place"], pin=p["pin"], kind=k["kind"], volume=p["volume"], linked_page=p["page"], shelfmark=p["shelfmark"],
                             found=r["found"], scan=r["scan"] or "", heading=r["heading"], **{"class": r["class"]}, certainty=r["certainty"],
                             naming=int(r["class"] in NAMING), catalogue_recipient=k["recipient"], catalogue_title=k["title"],
                             heading_names=" ".join(sorted(check.names(words))) if words else "",
                             catalogue_names=" ".join(sorted(C.K.norm(n) for n in who[0])) if who else "", note=r["note"]))
    with open(HERE / "results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader(); w.writerows(rows)
    out = {}
    for kind in ("silent", "control"):
        part = [r for r in rows if r["kind"] == kind]
        seen = [r for r in part if r["found"] == "yes"]
        out[kind] = dict(places=len(part), found=len(seen), not_found=sum(r["found"] == "not found" for r in part),
                         illegible=sum(r["found"] == "illegible" for r in part), classes=dict(sorted(Counter(r["class"] for r in seen).items())),
                         naming=sum(r["naming"] for r in seen))
    # names shared at controls
    comparable = [r for r in rows if r["kind"] == "control" and r["heading_names"] and r["catalogue_names"]]
    share = lambda names: sum(bool(set(r["heading_names"].split()) & set(n.split())) for r, n in zip(comparable, names))
    names = [r["catalogue_names"] for r in comparable]
    out["agreement_by_program"] = dict(comparable=len(comparable), sharing=share(names))
    if len(comparable) > 1:
        rng = random.Random(SEED)
        sims = [share(rng.sample(names, len(names))) for _ in range(ROUNDS)]
        out["agreement_by_program"].update(dealt_out_mean=sum(sims) / ROUNDS, p=(1 + sum(s >= share(names) for s in sims)) / (ROUNDS + 1))
    judged = load("compared.json")
    out["agreement_by_reading"] = dict(naming_controls=out["control"]["naming"], **Counter(v["verdict"] for v in judged["verdicts"]))
    # silent against control, labels shuffled within each page
    pages = defaultdict(list)
    for r in rows:
        if r["found"] == "yes":
            pages[r["linked_page"]].append((r["kind"] == "silent", r["naming"]))
    def gap(groups):
        s = [n for g in groups for k, n in g if k]; c = [n for g in groups for k, n in g if not k]
        return sum(s) / len(s) - sum(c) / len(c)
    groups, rng = [pages[p] for p in sorted(pages, key=int)], random.Random(SEED)
    seen_gap, far = gap(groups), 0
    for _ in range(ROUNDS):
        mixed = []
        for g in groups:
            labels = [k for k, _ in g]; rng.shuffle(labels)
            mixed.append(list(zip(labels, [n for _, n in g])))
        far += abs(gap(mixed)) >= abs(seen_gap) - 1e-12
    out["silent_minus_control"] = dict(difference=round(seen_gap, 4), p_two_sided=round((1 + far) / (ROUNDS + 1), 4), rounds=ROUNDS, seed=SEED)
    s, c = out["silent"], out["control"]
    with open(HERE.parent / "recipient-clues" / "manuscript-results.csv", encoding="utf-8") as f:
        early = [r for r in csv.DictReader(f) if r["kind"] == "control" and r["verdict"] != "not found"]
    out["not_planned"] = dict(
        controls_with_a_naming_heading_here=[c["naming"], c["found"]],
        controls_with_a_name_or_letters_in_other_volumes=[sum(r["verdict"] in ("hit", "miss", "name code") for r in early), len(early)],
        controls_whose_typed_copy_names_the_person_and_this_manuscript_does_not=len(judged["typed_copy_names_the_person_and_this_manuscript_does_not"]))
    out["predictions"] = {
        "1 fewer than one in four silent tablets has a naming heading": s["naming"] * 4 < s["found"],
        "2 at least half of the controls have one": c["naming"] * 2 >= c["found"],
        "3 at least four in five comparable controls share a name": "too few to judge" if len(comparable) < 5 else share(names) * 5 >= len(comparable) * 4}
    (HERE / "results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
