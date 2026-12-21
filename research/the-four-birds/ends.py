"""Same six-word quotation test across the beginnings and ends of 299 editions."""

from collections import Counter, defaultdict
import hashlib
import json
import itertools
from pathlib import Path
import re
import sys
from xml.etree import ElementTree
import zipfile

HERE = Path(__file__).resolve().parent
SCHOOL = HERE.parent / "points-and-direction" / "school-sources.json"
sys.path.insert(0, str(HERE.parent / "every-mountain"))
from compare import c, documents, QSHA  # noqa: E402

N = 6


def earlier(folder):
    catalog = json.loads(SCHOOL.read_bytes())
    assert len(catalog) == 299
    for ident, meta in sorted(catalog.items()):
        name = folder / meta["url"].rsplit("/", 1)[1]
        with zipfile.ZipFile(name) as z:
            assert z.getinfo("word/document.xml").file_size < 80000000
            root = ElementTree.fromstring(z.read("word/document.xml"))
        ps = []
        for p, node in enumerate(root.iterfind(".//{*}p"), 1):
            if p <= 4:
                continue
            text = "".join(
                a.text or "" if a.tag.endswith("}t") else " "
                for a in node.iter()
                if a.tag.rsplit("}", 1)[-1] in {"t", "tab", "cr", "br"}
            )
            t = c.inv.normalize(text)
            if t:
                ps.append((p, t))
        assert (
            hashlib.sha256(" ".join(t for _, t in ps).encode()).hexdigest()
            == meta["text"]
        ), ident
        yield ident, ps


def later(base):
    for pin, raw in documents(base):
        yield (
            pin,
            [
                (p, s)
                for p, par in enumerate(c.inv.paragraphs(raw), 1)
                if (s := c.inv.normalize(par))
            ],
        )


def join(text):
    return tuple(sys.intern(w) for w in re.sub(r"(?<!\S)و (?=\S)", "و", text).split())


def runs(rows):
    pos = 0
    for p, t in rows:
        for j in range(len(t) - N + 1):
            yield pos + j + 1, p, j + 1, t[j : j + N]
        pos += len(t)


def index(school, qs):
    assert hashlib.sha256(qs.read_bytes()).hexdigest() == QSHA
    pool = {}
    meta = {}
    data = {}
    for k, ps in school.items():
        rows = [(p, join(s)) for p, s in ps]
        data[k] = rows
        count = sum(len(t) for p, t in rows)
        edge = min(800, count // 10)
        meta[k] = dict(source=k, words=count, span=edge)
        for pos, p, j, t in runs(rows):
            if pos + N - 1 <= edge or pos > count - edge:
                if sum(map(len, t)) >= 22:
                    pool[t] = (k, pos, p, j, "begin" if pos <= edge else "end")
    counts = Counter()
    for rows in data.values():
        counts.update(t for _, _, _, t in runs(rows) if t in pool)
    for surah in json.loads(qs.read_bytes()):
        for v in surah["verses"]:
            for _, _, _, t in runs([(0, join(c.inv.normalize(v["text"])))]):
                pool.pop(t, None)
    keep = {t: r for t, r in pool.items() if counts[t] == 1}
    freq = Counter((r[0], r[-1]) for r in keep.values())
    for k, rec in meta.items():
        rec.update(begin=freq[k, "begin"], end=freq[k, "end"])
    return keep, list(meta.values())


def inspect(base, terms):
    hits = []
    for k, ps in later(base):
        for pos, p, j, t in runs((p, join(s)) for p, s in ps):
            if t in terms:
                src, at, a, b, side = terms[t]
                hits.append(
                    dict(
                        pin=k,
                        word=pos,
                        p=p,
                        i=j,
                        source=src,
                        position=at,
                        paragraph=a,
                        start=b,
                        side=side,
                        phrase=" ".join(t),
                    )
                )
    return sorted(hits, key=lambda r: (r["pin"], r["word"]))


def compare(hits):
    groups = defaultdict(lambda: defaultdict(list))
    for h in hits:
        groups[h["pin"], h["source"]][h["side"]].append(h["word"])
    results = []
    for (pin, src), d in sorted(groups.items()):
        ds = [
            b - a for a, b in itertools.product(d["begin"], d["end"]) if abs(a - b) >= N
        ]

        def direction(w):
            f = any(0 < x <= w for x in ds)
            r = any(-w <= x < 0 for x in ds)
            return "both" if f and r else "forward" if f else "reversed" if r else ""

        results.append(
            dict(
                pin=pin,
                source=src,
                begin=len(d["begin"]),
                end=len(d["end"]),
                gap=min(map(abs, ds)) if ds else "",
                at250=direction(250),
                at500=direction(500),
                anywhere=direction(float("inf")),
            )
        )
    return results


def main(base, folder, qs, out):
    out.mkdir(parents=True, exist_ok=True)
    terms, data = index(dict(earlier(folder)), qs)
    c.write(out / "editions.csv", data)
    hits = inspect(base, terms)
    c.write(out / "literal.csv", hits)
    results = compare(hits)
    c.write(out / "orders.csv", results)
    print("Kept", len(terms), "strings.", Counter(r["pin"][:2] for r in hits))
    print([r for r in results if r["anywhere"]][:8])
    return data, hits, results


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
