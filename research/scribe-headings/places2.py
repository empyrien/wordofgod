"""List the places to read in the second batch: the pilot of the other volumes, then the volumes chosen by the pilot.

python3 places2.py COLLECTION                   the pilot: pilot-2.csv, reading-kit-2.json, key-2.json
python3 places2.py COLLECTION deep VOLUME ...   the chosen volumes, in this order: places-2.csv and the same two files, longer

The kit gives the reader the place, the link, the shelfmark and the opening words with names hidden. key-2.json holds the catalogue's
Recipient and Title and which tablets are silent. Prints counts only. No page is fetched. Follows plan-2.md.
"""
import csv, json, random, sys
sys.dont_write_bytecode = True
from collections import defaultdict
from pathlib import Path
from places import C, HERE, K1, NUMBER, PAGE, dump

SEED, LEAST, TABLETS, EACH = 20261221, 15, 6, 2


def table(name, rows):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader(); w.writerows(rows)


def column(path, name):
    with open(path, encoding="utf-8") as f:
        return {r[name] for r in csv.DictReader(f)}


def load(folder):
    """Every linked place that was not read before: volume -> page -> [(shelfmark, pin, link)], one place per tablet and volume."""
    catalog = C.K.inventory.catalog(folder)
    done = column(HERE.parent / "recipient-clues" / "manuscript-results.csv", "pin") | column(HERE / "places.csv", "pin")
    first = {}
    for pin, row in catalog.items():
        if pin.startswith("BH") and pin not in done:
            for m in C.LINK.finditer(row["Manuscripts"]):
                p = PAGE.search(m[1])
                if p:
                    spot = (int(p[2]), m[2].strip(), pin, m[1].strip())
                    first[p[1], pin] = min(first.get((p[1], pin), spot), spot)
    volumes = defaultdict(lambda: defaultdict(list))
    for (volume, pin), (page, mark, _, url) in sorted(first.items(), key=lambda x: (x[0][0], x[1])):
        volumes[volume][page].append((mark, pin, url))
    silent = {pin for _, pin in first if not catalog[pin]["Recipient"].strip()}
    return catalog, volumes, silent


def excerpt(mark):
    return mark.split(".")[0].endswith("x")


def draw(volumes, silent):
    """For each volume: pages in the order drawn, each with the known tablets chosen on it."""
    size = {v: len({pin for page in pages.values() for _, pin, _ in page if pin in silent}) for v, pages in volumes.items()}
    order = sorted((v for v in volumes if size[v] >= LEAST), key=lambda v: (-size[v], v))
    out, used = [], set()
    for v in order:
        rng, taken = random.Random(f"{SEED} {v}"), 0
        def tier(page):
            known = [p for m, p, _ in volumes[v][page] if p not in silent and p not in used and not excerpt(m)]
            return 0 if not known else 1 if len(known) < EACH else 3 if any(p in silent for _, p, _ in volumes[v][page]) else 2
        pages = sorted(volumes[v]); rng.shuffle(pages)
        for page in sorted((p for p in pages if tier(p)), key=lambda p: -tier(p)):
            if taken >= TABLETS:
                break
            known = [x for x in volumes[v][page] if x[1] not in silent and x[1] not in used and not excerpt(x[0])]
            chosen = sorted(rng.sample(known, min(EACH, len(known), TABLETS - taken)))
            if chosen:
                taken += len(chosen); used |= {x[1] for x in chosen}
                out.append((v, page, chosen))
    return order, size, out


def main(folder, mode="pilot", *chosen):
    folder = Path(folder)
    catalog, volumes, silent = load(folder)
    order, size, pilot = draw(volumes, silent)
    want = {pin for v in volumes for page in volumes[v].values() for _, pin, _ in page}
    text = {pin: C.K.inventory.paragraphs(raw) for pin, _, raw in C.K.inventory.records(folder, "BH") if pin in want}
    kit, key, rows, count, seen = [], [], [], defaultdict(int), set()

    def add(v, page, mark, pin, url, part, in_pilot):
        count[part, v] += 1
        place = f"{part}{NUMBER.search(v)[1]}-{count[part, v]:03d}"
        seen.add(pin)
        rows.append(dict(place=place, pin=pin, volume=v, page=page, shelfmark=mark, viewer=url, pilot=int(in_pilot)))
        kit.append(dict(place=place, viewer=url, shelfmark=mark, opening_words=K1.opening(text[pin]) if pin in text else ""))
        key.append(dict(place=place, pin=pin, kind="silent" if pin in silent else "control",
                        recipient=catalog[pin]["Recipient"].strip(), title=catalog[pin]["Title"].strip()))

    full = set()
    drawn = {x[1] for _, _, some in pilot for x in some}
    for v, page, some in pilot:
        whole = any(p in silent for _, p, _ in volumes[v][page])
        if whole:
            full.add((v, page))
        for mark, pin, url in (volumes[v][page] if whole else some):
            if (mark, pin, url) in some or (pin not in seen and pin not in drawn):
                add(v, page, mark, pin, url, "p", (mark, pin, url) in some)
    if mode == "pilot":
        table("pilot-2.csv", rows)
    else:
        start = len(rows)
        with open(HERE / "readings-2.json", encoding="utf-8") as f:
            opened = {r["place"] for r in json.load(f)["readings"]}
        seen = {r["pin"] for r in rows if r["place"] in opened}  # pilot places that were never opened may come up again
        for v in chosen:
            for page in sorted(volumes[v]):
                here = [x for x in volumes[v][page] if x[1] not in seen]
                if any(pin in silent for _, pin, _ in here):
                    for mark, pin, url in here:
                        add(v, page, mark, pin, url, "d", False)
        table("places-2.csv", rows[start:])
    dump("reading-kit-2.json", kit); dump("key-2.json", key)
    kind = {k["place"]: k["kind"] for k in key}
    for v in (order if mode == "pilot" else chosen):
        here = [r for r in rows if r["volume"] == v and r["place"][0] == mode[0]]
        print(v, "silent tablets not yet read:", size[v], "| pages:", len({r["page"] for r in here}), "| places:", len(here),
              "| silent:", sum(kind[r["place"]] == "silent" for r in here), "| in the pilot:", sum(r["pilot"] for r in here),
              "| pages read in full:", len({p for w, p in full if w == v}) if mode == "pilot" else "all")
    print("in all:", len({(r["volume"], r["page"]) for r in rows}), "pages,", len(rows), "places")


if __name__ == "__main__":
    main(*sys.argv[1:])
