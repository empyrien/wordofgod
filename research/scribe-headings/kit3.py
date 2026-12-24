"""Make the kit for the second blind reader of batch two: every silent place with a naming heading and as many places without one.

python3 kit3.py

Reads pilot-2.csv, places-2.csv, reading-kit-2.json, readings-2.json and key-2.json. Writes kit-3.json (for the reader) and kit-3-key.json
(not for the reader). Each place without a naming heading is drawn from the same volume as one with, silent if the volume has enough of them,
otherwise with a known recipient. So the volume does not give the answer away. The link goes to the scan where the place was found.
"""
import csv, json, random
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
NAMING, MOST, SEED = {"person", "letters", "group", "occasion"}, 40, 20261221


def main():
    load = lambda n: json.loads((HERE / n).read_text(encoding="utf-8"))
    places = {r["place"]: r for n in ("pilot-2.csv", "places-2.csv") for r in csv.DictReader(open(HERE / n, encoding="utf-8"))}
    openings, kind = {k["place"]: k["opening_words"] for k in load("reading-kit-2.json")}, {k["place"]: k["kind"] for k in load("key-2.json")}
    read = [r for r in load("readings-2.json")["readings"] if r["found"] == "yes"]
    rng = random.Random(SEED)
    named = [r for r in read if r["class"] in NAMING and kind[r["place"]] == "silent"]
    named = rng.sample(named, MOST) if len(named) > MOST else named
    others = []
    for volume, n in Counter(places[r["place"]]["volume"] for r in named).items():
        pool = {k: [r for r in read if r["class"] not in NAMING and places[r["place"]]["volume"] == volume and kind[r["place"]] == k] for k in ("silent", "control")}
        silent = rng.sample(pool["silent"], min(n, len(pool["silent"])))
        others += silent + rng.sample(pool["control"], n - len(silent))
    chosen = named + others
    rng.shuffle(chosen)
    kit = [dict(place=f"R{n:02d}", viewer=f"https://afnanlibrary.org/d/{places[r['place']]['volume']}/?page={r['scan']}", leaf=r["leaf"],
                opening_words=openings[r["place"]]) for n, r in enumerate(chosen, 1)]
    key = [dict(place=f"R{n:02d}", first_reading=r["place"], pin=places[r["place"]]["pin"], kind=kind[r["place"]]) for n, r in enumerate(chosen, 1)]
    for name, data in (("kit-3.json", kit), ("kit-3-key.json", key)):
        (HERE / name).write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(kit), "places")


if __name__ == "__main__":
    main()
