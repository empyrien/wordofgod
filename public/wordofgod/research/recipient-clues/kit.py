"""Build the reader's kit for the manuscript check: the 22 silent tablets of manuscript-sample.csv and 12 controls.

python3 kit.py COLLECTION

Controls are held-out tablets with a prediction, a known recipient and an afnanlibrary.org viewer link, drawn with the fixed seed.
manuscript-kit.json is what a reader is given: a place number, the viewer link and the opening words of the typed text with
every word of the name table hidden. manuscript-key.json says which tablet each place is, what was predicted and, for a control,
the catalogue's names. No page is fetched.
"""
import csv, json, random, sys
sys.dont_write_bytecode = True
import clues as C

CONTROLS, OPENING = 12, 14
HIDE = C.NAMES | {"قبل", "بعد", C.NABIL}


def opening(raw_paras):
    words = [w for p in raw_paras for w in p.split()][:OPENING]
    return " ".join("▢" if any(x in HIDE for x in C.K.norm(w).split()) else w for w in words)


def main(folder):
    folder = C.Path(folder)
    catalog = C.K.inventory.catalog(folder)
    with open(C.HERE / "manuscript-sample.csv", encoding="utf-8") as f:
        places = [dict(pin=r["pin"], kind="silent", predicted=r["predicted"], catalogue="", url=r["viewer_url"], shelfmark=r["shelfmark"])
                  for r in csv.DictReader(f)]
    with open(C.HERE / "test.csv", encoding="utf-8") as f:
        able = sorted((r["pin"], r["predicted"], r["catalogue_names"], *v) for r in csv.DictReader(f)
                      if r["predicted"] and r["pin"] in catalog and (v := C.viewer(catalog[r["pin"]]["Manuscripts"])))
    rng = random.Random(C.SEED)
    places += [dict(pin=p, kind="control", predicted=pred, catalogue=cat, url=url, shelfmark=mark)
               for p, pred, cat, url, mark in sorted(rng.sample(able, CONTROLS))]
    text = {t["pin"]: t["raw"] for which in ("silent", "test") for t in C.tablets(folder, which) if t["pin"] in {x["pin"] for x in places}}
    rng.shuffle(places)
    kit, key = [], []
    for n, x in enumerate(places, 1):
        place = f"P{n:02d}"
        kit.append(dict(place=place, viewer=x["url"], opening_words=opening(text[x["pin"]])))
        key.append(dict(place=place, **x))
    for name, data in (("manuscript-kit.json", kit), ("manuscript-key.json", key)):
        (C.HERE / name).write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(able)} held-out tablets with a prediction and a viewer link; {CONTROLS} drawn as controls; {len(kit)} places")


if __name__ == "__main__":
    main(sys.argv[1])
