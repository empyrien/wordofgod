"""Locate Days passages by letters alone before checking competing values."""

from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from difflib import SequenceMatcher
from itertools import combinations
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import re
import subprocess
import sys

from sentences import panels, normalize, vector, value, LETTER, save
from inventory import catalog
from materials import cache, stable

DIGEST = {
    "ahm": (
        "f4e323ccb793f698fe4330880ec252767da247794c14399cd95bf6fcbe5f572a",
        "953182778d589997a4c389fbc68e023c71e81679a3f9d50123dabfa7c6f2b515",
    ),
    "at": (
        "3d86bbf0a41179f0d21d01d16013ac3acd97c1934b72e73cdf52857a2139b178",
        "661f26e995d5a69195753290c4411b9dda16b2980cd53d7129f287500307077f",
    ),
}
LOCATE = str.maketrans("ئؤٴة", "ءءءه")
WIDTH = 14
SOURCE = ("pi", "at", "ahm")


def old(folder, k, fetch=False):
    zipfile = folder / (k + "-fa-doc.zip")
    if fetch and not zipfile.exists():
        data = subprocess.check_output(
            [
                "curl",
                "-fsSL",
                "--max-time",
                "60",
                "https://reference.bahai.org/download/" + zipfile.name,
            ]
        )
        assert sha256(data).hexdigest() == DIGEST[k][0]
        with zipfile.open("xb") as f:
            f.write(data)
    if zipfile.is_file():
        assert sha256(zipfile.read_bytes()).hexdigest() == DIGEST[k][0]
    path = folder / (k + ".txt")
    if not path.exists():
        with ZipFile(zipfile) as z:
            doc = z.read(z.namelist()[0])
        out = subprocess.check_output(
            ["textutil", "-stdin", "-format", "doc", "-convert", "txt", "-stdout"],
            input=doc,
        )
        assert sha256(out).hexdigest() == DIGEST[k][1]
        with path.open("xb") as f:
            f.write(out)
    assert sha256(path.read_bytes()).hexdigest() == DIGEST[k][1]
    t = path.read_text(encoding="utf8")
    a = re.split(r"(?:^|[\n\r\f])\s*ص\s*([۰-۹٠-٩0-9]+)", t)
    records = [(int(n), normalize(v)) for n, v in zip(a[1::2], a[2::2])]
    assert len(records) == (546 if k == "at" else 480)
    return records


@dataclass
class Witness:
    code: str
    letters: str
    starts: list
    numbers: list
    index: dict
    folded: str

    def locate(self, i):
        j = bisect_right(self.starts, i) - 1
        return [self.numbers[j], i - self.starts[j] + 1]


def build(name, rows):
    seq = []
    starts = []
    numbers = []
    j = 0
    for p, w in rows:
        s = w.replace(" ", "")
        if not s:
            continue
        starts.append(j)
        numbers.append(p)
        seq.append(s)
        j += len(s)
    text = "".join(seq)
    t = text.translate(LOCATE)
    table = defaultdict(list)
    for i in range(len(t) - WIDTH + 1):
        table[t[i : i + WIDTH]].append(i)
    return Witness(name, text, starts, numbers, table, t)


def candidates(q, source):
    if len(q) < WIDTH:
        return []
    votes = Counter()
    for i in range(len(q) - WIDTH + 1):
        for j in source.index.get(q[i : i + WIDTH], ()):
            votes[j - i] += 1
    regions = []
    pad = max(12, (len(q) + 4) // 5)
    found = set()
    n = len(q)
    for start, ct in sorted(votes.items(), key=lambda item: (-item[1], item[0])):
        if any(abs(start - x) <= pad for x in regions):
            continue
        regions.append(start)
        lo = max(0, start - pad)
        hi = min(len(source.letters), start + n + pad)
        a = source.folded
        if start >= 0 and a[start : start + n] == q:
            found.add((n, n, start, start + n))
        else:
            sm = SequenceMatcher(None, q, a[lo:hi], autojunk=False)
            blocks = sm.get_matching_blocks()[:-1]
            if (
                blocks
                and blocks[0].a == 0
                and blocks[0].size >= 6
                and blocks[-1].a + blocks[-1].size == n
                and blocks[-1].size >= 6
                and max(t.size for t in blocks) >= WIDTH
            ):
                x = lo + blocks[0].b
                y = lo + blocks[-1].b + blocks[-1].size
                match = sum(b.size for b in blocks)
                denom = max(n, y - x)
                if 10 * match >= 9 * denom:
                    found.add((match, denom, x, y))
        if len(regions) == 8:
            break
    if not found:
        return []
    best = max(a / b for a, b, _, _ in found)
    return sorted(r for r in found if r[0] / r[1] == best)


def compare(source, u):
    s = "".join(u.words)
    matches = candidates(s.translate(LOCATE), source)
    if not matches:
        return dict(status="short" if len(s) < WIDTH else "unresolved")
    readings = []
    for match, n, x, y in matches:
        t = source.letters[x:y]
        edits = []
        if s != t:
            for op, a, b, c, d in SequenceMatcher(
                None, s, t, autojunk=False
            ).get_opcodes():
                if op != "equal":
                    edits.append([a + 1, s[a:b], c + 1, t[c:d]])
        total = value(vector(t)) if all(c in LETTER for c in t) else None
        readings.append(
            dict(
                begin=source.locate(x),
                end=source.locate(y - 1),
                fraction=[match, n],
                total=total,
                hash=stable(t),
                changes=edits,
            )
        )
    hashes = {r["hash"] for r in readings}
    if len(hashes) > 1:
        status = "ambiguous"
    elif readings[0]["total"] is None:
        status = "unknown"
    else:
        status = "variant" if readings[0]["changes"] else "same"
    return dict(status=status, locations=readings)


def total(rec):
    if rec["status"] in ("same", "variant"):
        return rec["locations"][0]["total"]


def run(volumes, folder, path, legacy, fetch=False):
    cat = catalog(folder)
    ids = [
        (f"DR{int(z):02}", k)
        for k, r in cat.items()
        for z in re.findall(r"AMB#(\d+)", r["Publications"])
    ]
    works = dict(ids)
    assert len(works) == len(ids) == len(set(works.values())) == 45
    pi = defaultdict(list)
    names = set(works.values())
    for k, p, s in cache(path):
        if k in names:
            pi[k].append((p, s))
    assert len(pi) == 45
    sources = {k: build(k, rows) for k, rows in pi.items()}
    for k in SOURCE[1:]:
        sources[k] = build(k, old(legacy, k, fetch))
    a = [u for u in panels(volumes, "paragraph")[0]["A"] if not u.earlier]
    b = [u for u in panels(volumes)[0]["A"] if not u.earlier]
    classes = defaultdict(list)
    for u in b:
        classes[u.total].append(u)
    selected = [c for c in classes.values() if len({q.work for q in c}) >= 3]
    assert len(selected) == 1 and len(selected[0]) == 3
    data = {}
    checks = {}
    for kind, group in [("paragraph", a), ("sentence", selected[0])]:
        table = {}
        for u in group:
            rec = dict(
                id=works[u.work],
                reference=u.anchor,
                letters=sum(u.counts),
                total=u.total,
            )
            for label in SOURCE:
                rec[label] = compare(sources[rec["id"] if label == "pi" else label], u)
            table[u.label] = rec
        pairs = []
        for u, v in combinations(group, 2):
            if u.work == v.work or abs(u.total - v.total) > 5:
                continue
            row = dict(pair=[u.label, v.label], original=[u.total, v.total])
            for src in SOURCE:
                row[src] = [total(table[z.label][src]) for z in (u, v)]
            pairs.append(row)
        checks[kind] = pairs
        data[kind] = table
        print(kind, "units", len(group), "pairs", len(pairs), flush=True)
        for src in SOURCE:
            print(src, Counter(d[src]["status"] for d in table.values()), flush=True)
            for eq in [True, False]:
                values = [
                    d[src]
                    for d in pairs
                    if (d["original"][0] == d["original"][1]) == eq
                ]
                if not values:
                    continue
                print(
                    eq,
                    len(values),
                    sum(None not in v for v in values),
                    sum(None not in v and v[0] == v[1] for v in values),
                    flush=True,
                )
    return dict(study=data, checks=checks)


if __name__ == "__main__":
    save(
        Path(sys.argv[5]) / "witness.json.gz",
        run(*map(Path, sys.argv[1:5]), "--fetch" in sys.argv),
    )
