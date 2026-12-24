"""Draw the places to be read in the photographs of INBA 29.

usage: python3 select.py inba29.txt places.json
"""

import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "names-order"))
import check  # noqa: E402

SEED = 20261215
TEST_PAGES = (68, 178, 208, 352, 543)
REPLICATION_PAGES = (132, 170, 383, 535)
N_CONTROLS = 10


def pdf_page(manuscript_page):
    return (manuscript_page + 1) // 2 + 1


def anchor_pages(text):
    """Manuscript page of the first «انه كان» token after each opening, by opening line."""
    tokens, locations, _ = check.tokens_by_location(text)
    pages = {}
    for pos in range(len(tokens) - 1):
        if tokens[pos:pos + 2] == check.INVOCATION:
            line = locations[pos][0]
            for i in range(pos + 4, min(len(tokens) - 1, pos + 4 + check.BODY_WINDOW)):
                if tokens[i:i + 2] == check.ANCHOR:
                    pages.setdefault(line, (locations[i][1], locations[i][0]))
                    break
    return pages


def main():
    text = Path(sys.argv[1]).read_text(encoding="utf-8-sig")
    rows = list(check.observations(text))
    first = [r for r in rows if r["mode"] == 1 and r["predicted"]]
    discovery = first[0]["opening_line"]
    exact = sorted((r for r in first[1:] if r["exact"]), key=lambda r: r["opening_line"])
    rng = random.Random(SEED)
    controls = rng.sample(exact, N_CONTROLS)
    by_page = {r["preceding_manuscript_page"]: r for r in first if not r["exact"]}
    chosen = ([("test", by_page[p]) for p in TEST_PAGES]
              + [("replication", by_page[p]) for p in REPLICATION_PAGES]
              + [("control", r) for r in controls])
    rng.shuffle(chosen)
    anchors = anchor_pages(text)
    places = []
    for n, (kind, r) in enumerate(chosen, 1):
        apage, aline = anchors.get(r["opening_line"], (r["preceding_manuscript_page"], None))
        places.append({
            "place": n,
            "kind": kind,
            "opening_line": r["opening_line"],
            "opening_page": r["preceding_manuscript_page"],
            "anchor_line": aline,
            "anchor_page": apage,
            "pdf_pages": [pdf_page(apage), pdf_page(apage) + 1],
            "epithet": r["epithet_1"],
            "predicted": " ".join(r["predicted"]),
            "typed": " ".join(r["after_anna_kana"]),
        })
    out = {"seed": SEED, "discovery_line_excluded": discovery,
           "exact_pool": len(exact), "places": places}
    Path(sys.argv[2]).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for p in places:
        print(p["place"], p["kind"], p["opening_page"], p["anchor_page"], p["pdf_pages"], p["epithet"])


if __name__ == "__main__":
    main()
