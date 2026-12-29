"""Draw the sample for a later manuscript check: silent tablets with a prediction and an afnanlibrary.org viewer link.

python3 sample.py COLLECTION

Reads predictions.csv and the catalogue, writes manuscript-sample.csv: 30 tablets drawn with the fixed seed, or all if fewer.
No page is fetched.
"""
import csv, random, sys
sys.dont_write_bytecode = True
import clues as C


def main(folder):
    catalog = C.K.inventory.catalog(C.Path(folder))
    with open(C.HERE / "predictions.csv", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f)]
    able = sorted((r["pin"], r["predicted"], *v) for r in rows if (v := C.viewer(catalog[r["pin"]]["Manuscripts"])))
    pick = sorted(random.Random(C.SEED).sample(able, min(30, len(able))))
    with open(C.HERE / "manuscript-sample.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["pin", "predicted", "viewer_url", "shelfmark"])
        w.writerows(pick)
    print(f"{len(able)} silent tablets with a prediction and a viewer link; {len(pick)} drawn")


if __name__ == "__main__":
    main(sys.argv[1])
