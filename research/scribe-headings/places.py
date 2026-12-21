"""List the places to read in a manuscript volume: every linked tablet on a page that has a tablet with no catalogued recipient.

python3 places.py COLLECTION [VOLUME ...]      (default: inba_v092-dark)

Writes places.csv (place, catalogue number, volume, page, shelfmark, link), kit.json (what the reader is given: place, link and the
opening words of the typed text with names hidden) and key.json (silent or control, the catalogue's Recipient and Title).
Prints counts only. No page is fetched. Places of the earlier study recipient-clues are left out by catalogue number.
"""
import csv, json, re, sys
sys.dont_write_bytecode = True
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "recipient-clues"))
import clues as C  # noqa: E402
import kit as K1   # noqa: E402  (opening: the first 14 words with names hidden)

PAGE = re.compile(r"/d/([^/]+)/\?page=(\d+)")
NUMBER = re.compile(r"v(\d+)")


def dump(name, data):
    (HERE / name).write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main(folder, volumes):
    folder = Path(folder)
    catalog = C.K.inventory.catalog(folder)
    with open(HERE.parent / "recipient-clues" / "manuscript-results.csv", encoding="utf-8") as f:
        done = {r["pin"] for r in csv.DictReader(f)}
    found = []
    for pin, row in catalog.items():
        if not pin.startswith("BH") or pin in done:
            continue
        for m in C.LINK.finditer(row["Manuscripts"]):
            p = PAGE.search(m[1])
            if p and p[1] in volumes:
                found.append((volumes.index(p[1]), int(p[2]), m[2].strip(), pin, m[1].strip()))
    found = sorted(set(found))
    silent = {pin for _, _, _, pin, _ in found if not catalog[pin]["Recipient"].strip()}
    pages = {(v, n) for v, n, _, pin, _ in found if pin in silent}
    found = [x for x in found if x[:2] in pages]
    want = {x[3] for x in found}
    text = {pin: C.K.inventory.paragraphs(raw) for pin, _, raw in C.K.inventory.records(folder, "BH") if pin in want}
    places, kit, key, count = [], [], [], {}
    for v, page, mark, pin, url in found:
        count[v] = count.get(v, 0) + 1
        place = f"{NUMBER.search(volumes[v])[1]}-{count[v]:03d}"
        places.append(dict(place=place, pin=pin, volume=volumes[v], page=page, shelfmark=mark, viewer=url))
        kit.append(dict(place=place, viewer=url, opening_words=K1.opening(text[pin]) if pin in text else ""))
        key.append(dict(place=place, pin=pin, kind="silent" if pin in silent else "control",
                        recipient=catalog[pin]["Recipient"].strip(), title=catalog[pin]["Title"].strip()))
    with open(HERE / "places.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(places[0]), lineterminator="\n")
        w.writeheader(); w.writerows(places)
    dump("kit.json", kit); dump("key.json", key)
    for v, name in enumerate(volumes):
        here = [k for k, p in zip(key, places) if p["volume"] == name]
        print(name, len({p["page"] for p in places if p["volume"] == name}), "pages,", len(here), "places,",
              sum(k["kind"] == "silent" for k in here), "silent,", sum(not x["opening_words"] for x in kit), "without a typed text")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:] or ["inba_v092-dark"])
