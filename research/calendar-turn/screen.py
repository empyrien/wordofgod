"""Find prior copies from the left context. Never show the continuations here."""

import json
import sys
import gzip
import hashlib
from pathlib import Path
from collections import Counter, defaultdict
from itertools import groupby

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
from inventory import normalize  # noqa: E402

OLD = "a5a8c78698d513b0c87e9c62cb5a4c7f9c98c7e74b22174a22c8d02812fb60e8"
SOURCES = json.loads((HERE / "sources.json").read_text())
FOLD = str.maketrans("ھہےۃ", "ههية")
FLEX = str.maketrans("ؤئأة", "ءءاه")
MAIN = {"الاجمل": "title", "جمال": "noun", "الجمال": "noun", "الاعظم": "control"}
OUT = HERE / "screen.json.gz"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def store(file, obj, write):
    raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode()
    if write:
        with gzip.GzipFile(filename=str(file), mode="wb", mtime=0) as f:
            f.write(raw)
    assert json.loads(raw) == json.loads(gzip.decompress(file.read_bytes()))


def lines(folder):
    for k, entry in SOURCES.items():
        f = Path(folder, entry["url"].split("/")[-1])
        assert sha(f.read_bytes()) == entry["sha256"]
        b = f.with_name(f.name + ".txt").read_bytes()
        assert sha(b) == entry["utf8"]
        for j, t in enumerate(b.decode("utf-8-sig").split("\n"), 1):
            line = normalize(t).translate(FOLD).split()
            if line:
                yield int(k), j, line


def earlier(path):
    assert sha(Path(path).read_bytes()) == OLD
    with open(path, encoding="utf8") as f:
        for line in f:
            k, n, t = line.split("\t", 2)
            yield k, int(n), t.translate(FOLD).split()


def clean(s):
    return s[1:] if s.startswith("وال") else s


def collapse(s):
    return clean(s).removeprefix("و").translate(FLEX)


def prior(path):
    for k, blocks in groupby(earlier(path), lambda row: row[0]):
        flat = [v for _, _, w in blocks for v in w if v != "و"]
        yield k, "".join(map(clean, flat)), "".join(map(collapse, flat))


def first_stage(folder):
    rows = []
    tally = Counter()
    for k, blocks in groupby(lines(folder), lambda row: row[0]):
        buf = []
        count = 0
        for _, n, words in blocks:
            ids = [(i, clean(w)) for i, w in enumerate(words, 1) if w != "و"]
            for p, (i, w) in enumerate(ids):
                buf.append(w)
                if w not in MAIN:
                    continue
                tally[MAIN[w]] += 1
                if p + 2 >= len(ids):
                    tally[MAIN[w] + "-line-end"] += 1
                    continue
                span = buf[-40:]
                flex = list(map(collapse, span))
                cs = "".join(flex)
                parts = [cs[j - 20 : j] for j in range(len(cs), 19, -20)]
                gaps = ["".join(flex[j - 10 : j]) for j in range(len(span), 9, -10)]
                rows.append(
                    (
                        (k, n, i, count + i, MAIN[w], len(span)),
                        "".join(span[-12:]),
                        "".join(flex[-12:]),
                        gaps,
                        parts,
                    )
                )
            count += len(words)
    return rows, tally


def match(parts, strings):
    # Index the first twenty characters of each left anchor. Check the whole anchor on a hit.
    keys = defaultdict(list)
    for s in parts:
        if len(s) >= 20:
            keys[s[:20]].append(s)
    short = {s for s in parts if len(s) < 20}
    result = {}
    for k, t in strings:
        for s in short:
            if s in t:
                result[s] = k
        short.difference_update(result.keys() & short)
        for j in range(len(t) - 19):
            head = t[j : j + 20]
            if head in keys:
                remain = []
                for s in keys[head]:
                    if t.startswith(s, j):
                        result[s] = k
                    else:
                        remain.append(s)
                if remain:
                    keys[head] = remain
                else:
                    del keys[head]
    return result


def selected(rows, panel, kind):
    seen = set()
    for e in rows:
        if e["place"][4] != kind or e["key"] in seen:
            continue
        if panel in ("12", "strict") and (e["place"][5] < 12 or e["hit"] or e["loose"]):
            continue
        if panel == "strict" and (
            e["place"][5] < 40
            or e["blocks"]
            or not e["total"]
            or e["chunks"] * 4 > e["total"]
        ):
            continue
        seen.add(e["key"])
        yield e


def run(folder, path):
    obs, tally = first_stage(folder)
    a = {s for _, s, *z in obs}
    b = {s for _, _, t, g, r in obs for s in [t, *g, *r]}
    x = match(a, ((k, s) for k, s, t in prior(path)))
    y = match(b, ((k, t) for k, s, t in prior(path)))
    rows = []
    for p, s, t, g, r in obs:
        rows.append(
            dict(
                place=p,
                key=sha(s.encode()),
                hit=x.get(s),
                loose=y.get(t),
                blocks=sum(j in y for j in g),
                chunks=sum(j in y for j in r),
                total=len(r),
            )
        )
    counts = {}
    for typ in ("title", "control", "noun"):
        counts[typ] = {}
        for panel in ("strict", "12", "all"):
            eligible = list(selected(rows, panel, typ))
            counts[typ][panel] = [len(eligible), [r["place"][:4] for r in eligible[:3]]]
    return dict(tally=tally, counts=counts, rows=rows)


if __name__ == "__main__":
    d = run(*sys.argv[1:3])
    store(OUT, d, "--save" in sys.argv)
    print(d["tally"], d["counts"])
