"""Make the kit for a second blind reader: every place with a naming heading and as many others, shuffled, without any reading.

python3 kit2.py [OTHERS]      (default: as many others as there are naming headings)

Reads places.csv, kit.json and readings.json. Writes kit-2.json (for the reader) and kit-2-key.json (not for the reader).
The link goes to the scan the place was found on, which is not always the scan the catalogue links.
"""
import json, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
NAMING = {"person", "letters", "group", "occasion"}


def main(others=None):
    load = lambda n: json.loads((HERE / n).read_text(encoding="utf-8"))
    openings = {k["place"]: k["opening_words"] for k in load("kit.json")}
    read = [r for r in load("readings.json")["readings"] if r["found"] == "yes"]
    named = [r for r in read if r["class"] in NAMING]
    rng = random.Random(20261221)
    chosen = named + rng.sample([r for r in read if r["class"] not in NAMING], int(others or len(named)))
    rng.shuffle(chosen)
    link = "https://afnanlibrary.org/d/inba_v092-dark/?page={}"
    kit = [dict(place=f"Q{n:02d}", viewer=link.format(r["scan"]), leaf=r["leaf"], opening_words=openings[r["place"]]) for n, r in enumerate(chosen, 1)]
    key = [dict(place=f"Q{n:02d}", first_reading=r["place"]) for n, r in enumerate(chosen, 1)]
    for name, data in (("kit-2.json", kit), ("kit-2-key.json", key)):
        (HERE / name).write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(kit), "places,", len(named), "of them with a naming heading")


if __name__ == "__main__":
    main(*sys.argv[1:2])
