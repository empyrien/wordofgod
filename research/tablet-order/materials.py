"""Shared inventory and position conventions. Normalized words never leave local staging wholesale."""

from collections import Counter
from pathlib import Path
from itertools import groupby
from hashlib import sha256
from dataclasses import dataclass
from typing import NamedTuple
import gzip
import json
import sys
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "order-clues"))
from crossing import HASHES, family, read, tokens, val as val  # noqa: E402
from inventory import catalog  # noqa: E402
from bridge import LEX, START  # noqa: E402

GROUPS = {
    "temple": "BH00007 BH00347 BH00259 BH01042 BH00662 BH00038".split(),
    "inba34": "BH00130 BH00260 BH00468 BH00414 BH00505 BH00621 BH00739 BH00793 BH00813 BH00875 BH01172 BH01343 BH01194 BH01494 BH01580 BH01545 BH01527 BH01536 BH01786".split(),
    "hair": "BH07147 BH06431 BH01730 BH11127 BH08601 BH11496 BH10832 BH11265 BH11483 BH10844 BH11210".split(),
}
HELD = {family(k) for group in GROUPS.values() for k in group}
BASE = (28, 58, 32, 40, 36, 48, 60, 72, 84, 96, 108)


def scale(r, c, start=6):
    return r * BASE[c - 1] + (
        0
        if start == 0
        else -4
        if c == 5 and r >= start
        else 20
        if c == 7 and r >= 7
        else 0
    )


def stable(s):
    return sha256(s.encode()).hexdigest()


def split(k):
    assert family(k) == k
    i = int(stable("tablet-order-18/" + k), 16) % 5
    return ["train", "explore", "explore", "reserve", "reserve"][i]


def save(path, data):
    path = Path(path)
    if path.suffix == ".gz":
        with path.open("wb") as raw:
            with gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as f:
                f.write(
                    json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
                )
    else:
        path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
        )


def load(path):
    p = Path(path)
    return json.loads(
        gzip.decompress(p.read_bytes()) if p.suffix == ".gz" else p.read_bytes()
    )


def holm(p):
    ans = {}
    prev = 0
    for i, (key, v) in enumerate(sorted(p.items(), key=lambda kv: (kv[1], kv[0]))):
        prev = max(prev, min(1, (len(p) - i) * v))
        ans[key] = prev
    return ans


def cache(path, absource=False):
    assert sha256(Path(path).read_bytes()).hexdigest() == HASHES[int(absource)]
    return read(path)


def split_tokens(t):
    # Map a joined token to a 1-based inclusive range in the normalized paragraph.
    w = t.split()
    merged = []
    j = 0
    while j < len(w):
        i = j
        while j + 1 < len(w) and w[j] == "و":
            j += 1
        merged.append(("".join(w[i : j + 1]), i + 1, j + 1))
        j += 1
    assert tuple(x[0] for x in merged) == tokens(t)
    return merged


class Run(NamedTuple):
    p: int
    a: int
    b: int
    pron: str
    titles: tuple


@dataclass
class Doc:
    k: str
    code: str
    part: str
    paragraphs: dict
    runs: list
    title: str
    refs: str
    length: int
    letters: int
    marked: bool

    def names(self):
        return [s for r in self.runs for s in r.titles]

    def word(self, p, i):
        # inclusive normalized positions, also give 1-based joined index
        w = self.paragraphs[p]
        if i < 0 or i >= len(w):
            return None
        s, left, right = w[i]
        return [self.k, p, i + 1, left, right, s]

    def at(self, j, offset=1):
        r = self.runs[j]
        assert offset != 0
        return self.word(r.p, r.b + offset - 1 if offset > 0 else r.a + offset)


def documents(path, folder, which=None):
    meta = catalog(Path(folder))
    res = {}
    for k, lines in groupby(cache(path), key=lambda r: r[0]):
        if not k.startswith("BH"):
            continue
        v = meta[k]
        marked = bool(v["Extract"].strip())
        if family(k) == k and k not in HELD and not marked:
            part = split(k)
        else:
            part = "outside"
        if which is not None and part not in which:
            continue
        paras = {i: split_tokens(t) for _, i, t in lines}
        runs = []
        for p, pw in paras.items():
            w = [x[0] for x in pw]
            for i, z in enumerate(w):
                if z not in START:
                    continue
                j = i + 1
                while j < len(w) and w[j] in LEX:
                    j += 1
                if j - i >= 3:
                    runs.append(Run(p, i, j, z, tuple(w[i + 1 : j])))
        refs = re.sub(
            r"<[^>]+>",
            "",
            v["Manuscripts"] + ", " + v["Publications"] + ", " + v["Translations"],
        )
        res[k] = Doc(
            k,
            v["Language"],
            part,
            paras,
            runs,
            v["Title"],
            refs,
            sum(map(len, paras.values())),
            sum(len(t[0]) for w in paras.values() for t in w),
            marked,
        )
    return res


def index(D):
    assert all(k in D for g in GROUPS.values() for k in g)
    assert [
        int(re.search("INBA34:([0-9]+)", D[k].refs)[1]) for k in GROUPS["temple"]
    ] == [1, 26, 33, 41, 44, 47]
    for i, k in enumerate(GROUPS["inba34"], 2):
        assert f"AQA1#{i:03}" in D[k].refs
    assert [
        re.search(r"LHKM3\.([0-9]+[abc]?)", D[k].refs)[1] for k in GROUPS["hair"]
    ] == "068 069 070 073 074 075a 075b 075c 076a 076b 076c".split()
    return dict(
        records=len(D),
        main=sum(k == family(k) for k in D),
        parts=Counter(d.part for d in D.values()),
        metadata=Counter(d.code for d in D.values()),
        marked=sum(d.marked for d in D.values()),
    )
