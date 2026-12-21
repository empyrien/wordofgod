"""Screen for the two grammatical halves, withholding the contents of new attribute rows."""

from collections import Counter, defaultdict
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata as U
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "when-four-hundred"))
import corpus as c  # noqa: E402

KEYBOARD = str.maketrans("یک", "يك")
FORMS = ("ب", "من")
TRAIN = "BB00038"


def words(text):
    buf = []
    for ch in U.normalize("NFKC", text).translate(KEYBOARD):
        if ch in "ـ\u200c\u200d" or U.category(ch).startswith("M"):
            continue
        buf.append(ch if ch.isalpha() and "ARABIC" in U.name(ch, "") else " ")
    return "".join(buf).split()


def records(base, update, books):
    table = json.loads((HERE.parent / "alignments/volumes.json").read_bytes())
    first = ["prayers-meditations", "days-remembrance"]
    for k in first + sorted(set(table) - set(first)):
        raw = (books / (k + ".xhtml")).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == table[k]["sha256"]
        root = ET.fromstring(raw)
        paras = [p for p in root.iter() if p.tag.split("}")[-1] == "p"]
        yield (
            "library",
            k,
            {n: words("".join(p.itertext())) for n, p in enumerate(paras, 1)},
        )
    _, _, new, excluded = c.manifest()
    old, a = c.catalogue(base, c.OLD)
    later, b = c.catalogue(update, c.NEW)
    seen = set()
    for folder, spec, ok, pick in (
        (update, c.NEW, later, new),
        (base, c.OLD, old, None),
    ):
        for name in spec["sha256"]:
            if not name.startswith("original-"):
                continue
            for leaf, e, tf in c.archive(folder, spec, name):
                k = leaf.removesuffix(".txt")
                if k not in ok or k in a or k in b or k in c.SPECIAL or k in seen:
                    continue
                if pick is not None and k not in pick:
                    continue
                seen.add(k)
                paras = c.inv.paragraphs(tf.extractfile(e).read())
                yield (
                    k[:2],
                    k,
                    {
                        n: words(t)
                        for n, t in enumerate(paras, 1)
                        if (k, n) not in excluded
                    },
                )
        assert new <= seen


def slots(seq, form):
    for i, t in enumerate(seq[:-1]):
        if not t.endswith("ك"):
            continue
        if form == "ب":
            if not (t.startswith("ب") and len(t) >= 4):
                continue
        elif not (i and seq[i - 1] == "من" and len(t) >= 3):
            continue
        post = seq[i + 1]
        if post in ("كله", "كلها"):
            yield (i, "B")
        elif re.fullmatch("ب.+ها?", post):
            yield (i, "A")


def blocks(data):
    result = []
    prev = -1
    for pos in range(len(data) - 1):
        a, x = data[pos]
        b, y = data[pos + 1]
        if (x, y) != ("A", "B") or b - a > 16:
            continue
        if not result or pos != prev + 2 or a - result[-1][-1][1] > 12:
            result.append([])
        result[-1].append((a, b))
        prev = pos
    return result


def span_parts(ps):
    part = []
    for n in sorted(ps):
        if part and part[-1][0] + 1 != n:
            yield part
            part = []
        part.append((n, ps[n]))
    if part:
        yield part


def scan(args):
    tallies = defaultdict(Counter)
    files = []
    links = []
    totals = {}
    training = []
    for group, k, ps in records(args.base, args.update, args.books):
        for part in span_parts(ps):
            coords = [(n, i + 1) for n, para in part for i in range(len(para))]
            seq = [w for _, para in part for w in para]
            for form in FORMS:
                events = list(slots(seq, form))
                paired = blocks(events)
                agg = tallies[group, form]
                by_kind = Counter(x for i, x in events)
                fields = dict(
                    A=by_kind["A"],
                    B=by_kind["B"],
                    rows=sum(map(len, paired)),
                    blocks=len(paired),
                )
                agg.update(fields)
                name = (group, k, form)
                if name not in totals:
                    totals[name] = Counter()
                    agg["records"] += 1
                counter = totals[name]
                counter.update(fields)
                counter["longest"] = max(
                    counter["longest"], max(map(len, paired), default=0)
                )
                for bl in paired:
                    a, b = bl[0][0], bl[-1][1]
                    links.append(
                        [
                            group,
                            k,
                            form,
                            len(bl),
                            "%s.%s" % coords[a],
                            "%s.%s" % coords[b],
                        ]
                    )
                    if len(bl) >= 16 or args.every:
                        attr = {v for row in bl for v in row}

                        def mask(j):
                            if j in attr or seq[j].endswith("ك"):
                                return "□"
                            return seq[j]

                        files.append(
                            dict(
                                record=k,
                                form=form,
                                rows=len(bl),
                                positions=[[coords[i], coords[j]] for i, j in bl],
                                frame=" ".join(mask(j) for j in range(a, b + 2)),
                            )
                        )
                    if k == TRAIN and coords[a][0] == 27 and form == "ب":
                        for i, j in bl:
                            m = next(
                                (
                                    t
                                    for t in range(i + 2, j - 1)
                                    if seq[t] in ("وكل", "كل")
                                ),
                                None,
                            )
                            training.append(
                                [
                                    coords[i][1],
                                    seq[i],
                                    seq[i + 1],
                                    seq[m + 1] if m is not None else "",
                                    seq[m + 2] if m is not None else "",
                                    coords[j][1],
                                    seq[j],
                                    seq[j + 1],
                                ]
                            )
        if not ps:
            for form in FORMS:
                tallies[group, form]["records"] += 1
                totals[group, k, form] = Counter()
    for (group, form), t in tallies.items():
        vals = [v for (g, k, f), v in totals.items() if g == group and f == form]
        t["files_with_B"] = sum(x["B"] > 0 for x in vals)
        t["files_with_19_B"] = sum(x["B"] >= 19 for x in vals)
        t["files_with_AB"] = sum(x["rows"] > 0 for x in vals)
        t["max_B"] = max(x["B"] for x in vals)
        t["longest"] = max(x["longest"] for x in vals)
        t["unpaired_A"] = t["A"] - t["rows"]
        t["unpaired_B"] = t["B"] - t["rows"]
        print(group, form, dict(t))
    out = args.output
    out.mkdir(exist_ok=True, parents=True)
    c.save(
        out / "tallies.json", {g + "-" + f: dict(t) for (g, f), t in tallies.items()}
    )
    c.save(out / "masked.json", files)
    c.write(
        out / "blocks.csv",
        [
            dict(zip(("collection", "id", "form", "pairs", "first_A", "last_B"), row))
            for row in sorted(links)
        ],
    )
    c.write(
        out / "counts.csv",
        [
            dict(
                collection=g,
                id=k,
                form=f,
                **{t: v[t] for t in ("A", "B", "rows", "blocks", "longest")},
            )
            for (g, k, f), v in sorted(totals.items())
            if g == "library" or v["A"] or v["B"]
        ],
    )
    c.write(
        out / "development.csv",
        [
            dict(
                zip(
                    (
                        "A_pos",
                        "first",
                        "modifier",
                        "middle",
                        "predicate",
                        "B_pos",
                        "last",
                        "all",
                    ),
                    r,
                )
            )
            for r in training
        ],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("base", "update", "books", "output"):
        parser.add_argument(arg, type=Path)
    parser.add_argument(
        "--every", action="store_true", help="emit masked frames for short blocks too"
    )
    scan(parser.parse_args())
