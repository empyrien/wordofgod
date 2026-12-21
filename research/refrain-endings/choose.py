"""Freeze coordinates and sampling without showing any of the selected strings."""

from collections import defaultdict, Counter
from hashlib import sha256
import gzip
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
R = HERE.parent
previous_path = sys.path[:]
sys.path.insert(0, str(R / "when-four-hundred"))
import corpus as c  # noqa: E402

sys.path[:] = previous_path

SPLITS = ("first", "reserve")
LANGUAGES = ("Ara", "Per")


def digest(s):
    return sha256(s.encode("utf8")).hexdigest()


def manifest():
    lang = {
        x["pin"]: x["catalogue_language"]
        for x in c.read(R / "partial-inventory/coverage.csv")
    }
    family = {x["pin"]: x["main"] for x in c.read(R / "text-families/components.csv")}
    ledger = {}
    exclude = {"BH00181"} | {
        r["id"][:7] for r in c.read(R / "parallel-clause/screen.csv")
    }
    for split in SPLITS:
        q = R / "order-clues" / f"refrain-{split}.json.gz"
        raw = json.loads(gzip.decompress(q.read_bytes()))
        assert len(raw) == {"first": 633, "reserve": 572}[split]
        for r in raw:
            k = r["pin"]
            assert family[k] == k and k not in ledger
            assert int(digest("refrain-17/" + k), 16) % 2 == SPLITS.index(split)
            if "rank" in r:
                exclude.add(k)
            ledger[k] = dict(
                pin=k,
                split=split,
                lang=lang[k],
                length=r["length"],
                spans=[s[:2] for s in r["bodies"]],
            )
    return lang, family, ledger, {family.get(k, k) for k in exclude}


def select():
    lang, family, ledger, blocked = manifest()
    groups = defaultdict(list)
    for k, item in ledger.items():
        if k in blocked or lang[k] not in LANGUAGES or len(item["spans"]) < 8:
            continue
        groups[item["split"], lang[k]].append(k)
    rows = []
    for half in SPLITS:
        for language in LANGUAGES:
            pool = sorted(groups[half, language], key=lambda k: digest("end21/" + k))
            for rank, k in enumerate(pool, 1):
                item = ledger[k]
                rows.append(
                    dict(
                        pin=k,
                        split=half,
                        language=language,
                        retained=len(item["spans"]),
                        rank=rank,
                        selected=int(rank <= 8),
                    )
                )
    return rows


if __name__ == "__main__":
    data = select()
    c.write(HERE / "families.csv", data)
    for tag in [False, True]:
        print(
            "selected" if tag else "eligible",
            Counter(
                (r["split"], r["language"]) for r in data if r["selected"] or not tag
            ),
        )
