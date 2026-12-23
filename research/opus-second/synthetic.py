"""An invented language and an invented collection for check.py. Nothing here comes from the texts.

The words are random letters in roughly the proportions of Arabic, and each word prefers a few others
after it. The collection has the archives, manifest, family index and language table that the loaders
expect, with its own checksums, so the programs run on it exactly as they will on the pinned one.
"""
from bisect import bisect
import csv
from hashlib import sha256
import io
from itertools import accumulate
import json
from pathlib import Path
import random
import tarfile

from rule import INNER, LAST, forms

SHARES = dict(zip("الينموهربتعدكسقفحشجصذخطزضثغظپگچژ",
                  (130, 110, 80, 65, 70, 60, 55, 50, 45, 45, 40, 35, 35, 30, 25, 25, 22, 15, 14, 12, 12, 11, 9, 8,
                   7, 7, 6, 4, 3, 3, 2, 1)))
UNDOTTED = "احدرسصطعكلمهو"
FORBIDDEN = "ظظظظظظ"                    # stands only in the reserve


def groups(table):
    return {x: g for g in table for x in g}


class Tongue:
    """`variants`: how many words with the same shapes are made on purpose beside each random one.
    `short`: how strongly the commonest words tend to be short."""

    def __init__(self, seed, size, liking=0.65, variants=(0, 0, 1, 2, 3), short=1.0):
        self.r = r = random.Random(f"tongue/{seed}")
        self.liking = liking
        letters, shares = zip(*SHARES.items())
        words, seen = [], set()
        while len(words) < size:
            w = "".join(r.choices(letters, shares, k=r.choices((2, 3, 4, 5, 6), (8, 30, 30, 20, 12))[0]))
            for w in [w] + [redot(w, r) for _ in range(r.choice(variants))]:
                if w not in seen and w != "و":
                    seen.add(w)
                    words.append(w)
        self.words = words[:size]
        self.words.sort(key=lambda w: (short * len(w) + 3 * r.random(), w))
        self.total = list(accumulate(1 / (i + 3) for i in range(size)))
        self.after = [[self.pick(r) for _ in range(6)] for _ in range(size)]
        self.number = {w: i for i, w in enumerate(self.words)}

    def pick(self, r):
        return min(bisect(self.total, r.random() * self.total[-1]), len(self.words) - 1)

    def walk(self, r, size):
        out, w = [], None
        for _ in range(size):
            w = r.choice(self.after[w]) if w is not None and r.random() < self.liking else self.pick(r)
            out.append(w)
        return out


def redot(word, r):
    """The same shapes with other dots, where the letters allow it."""
    inner, last = groups(INNER), groups(LAST)
    out = [r.choice(inner.get(c, c)) if r.random() < 0.6 else c for c in word[:-1]]
    return "".join(out) + (r.choice(last.get(word[-1], word[-1])) if r.random() < 0.6 else word[-1])


def typed(word, r):
    """One of several ways of typing the same normalized word."""
    out = []
    for i, c in enumerate(word):
        if c == "ا" and i == 0 and r.random() < 0.3:
            c = r.choice("أإآ")
        elif c == "ي" and r.random() < 0.3:
            c = "ی"
        elif c == "ك" and r.random() < 0.3:
            c = "ک"
        elif c == "ه" and i and i == len(word) - 1 and r.random() < 0.3:
            c = "ة"
        out.append(c)
        if r.random() < 0.05:
            out.append(r.choice("ًٌٍَُِّْ"))
        if r.random() < 0.01:
            out.append("ـ")
    return "".join(out)


def write_out(words, r, joined=True):
    """Typed text with separate and joined conjunctions, punctuation and numbers."""
    out = []
    for w in words:
        t, roll = typed(w, r), r.random()
        if roll < 0.04:
            out.append("و")
        elif roll < 0.10 and joined:
            t = "و" + t
        roll = r.random()
        if roll < 0.02:
            t += "،"
        elif roll < 0.03:
            t = f"({t})"
        elif roll < 0.035:
            t += " ۱۲"
        elif roll < 0.04 and out:
            out[-1] += "." + t           # two words without a space between them
            continue
        out.append(t)
    return " ".join(out)


def archive(path, files):
    with tarfile.open(path, "w") as out:
        for name, data in files:
            item = tarfile.TarInfo(name)
            item.size = len(data)
            out.addfile(item, io.BytesIO(data))
    return sha256(path.read_bytes()).hexdigest()


def third(label):
    return int(sha256(("opus-second/" + label).encode()).hexdigest(), 16) % 3


MIXED = (("alone", 24, 1, 12), ("set phrase", 14, 4, 0), ("repeated", 14, 2, 0), ("copy", 14, 1, 0))


def collection(folder, seed=1, families=260, vocabulary=1500, average=400, comparison=40, broken=True,
               plants=MIXED, variants=(0, 0, 1, 2, 3), short=1.0):
    """Write a collection and return what was hidden where.

    `plants` lists (name, words, families, words of ordinary text on each side). With `broken` no
    record of the reserve can be decoded.
    """
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    t = Tongue(seed, vocabulary, variants=variants, short=short)
    r = random.Random(f"collection/{seed}")
    records, label = {}, {}
    for f in range(families):
        author = "BB" if f % 4 == 0 else "BH"
        main = f"{author}{f + 1:05d}"
        for k in range(r.choices((1, 2, 3), (85, 10, 5))[0]):
            pin = main if not k else f"{author}{f + 1 + k * 20000:05d}"
            label[pin] = main
            size, paragraphs = max(12, int(r.expovariate(1 / average))), []
            if broken and third(main) == 2:
                size, paragraphs = 0, [["لايقرأ"] * size]
            while size > 0:
                n = min(size, r.randint(3, 70))
                paragraphs.append([t.words[w] for w in t.walk(r, n)])
                size -= n
            records[pin] = paragraphs
    searched = [p for p in records if third(label[p]) < 2]
    hidden, whole = {}, set()          # `whole` paragraphs are typed without joined conjunctions

    if plants:
        lexical = pairs_of_twins(t)

        def double(size):
            """Two texts with the same shapes and different words throughout."""
            pairs = r.sample(lexical, size)
            return [a for a, _ in pairs], [b for _, b in pairs]

        def support(second, places):
            """Put each pair of neighbours of the second text into several other records."""
            for x, y in zip(second, second[1:]):
                for pin in r.sample(places, 4):
                    row = r.choice(records[pin])
                    at = r.randrange(len(row) + 1)
                    row[at:at] = [x, y]

        def hide(name, first, pins, around):
            hidden[name] = dict(first=first, places=[], after=around)
            for pin in pins:
                row = [t.words[w] for w in t.walk(r, around)] + first + [t.words[w] for w in t.walk(r, around)]
                records[pin].append(row)
                whole.add((pin, len(records[pin])))
                hidden[name]["places"].append([pin, len(records[pin])])
        members = {}
        for p in records:
            members.setdefault(label[p], []).append(p)
        single = [p for p in searched if p[:2] == "BH" and len(members[label[p]]) == 1]
        r.shuffle(single)
        places = sum(count for _, _, count, _ in plants) + 1
        hosts, others = single[:places], single[places:]
        for name, size, count, around in plants:
            first, second = double(size)
            support(second, others)
            hide(name, first, [hosts.pop() for _ in range(count)], around)
            hidden[name]["second"] = second
            if name == "copy":                  # the other dots stand typed in another record
                pin = hosts.pop()
                records[pin].append([t.words[w] for w in t.walk(r, 5)] + second)
                whole.add((pin, len(records[pin])))

    # The dotless prayer: four words, 320 without a dotted letter, seven words of praise.
    bare = [w for w in t.words if set(w) <= set(UNDOTTED)] or ["ملك", "حمد"]
    bare += ["".join(r.choices(UNDOTTED, k=r.randint(2, 5))) for _ in range(60)]
    body = [r.choice(bare) for _ in range(320)]
    body[100:100] = ["و"]
    body = body[:320]
    if plants:                                  # a second text inside the prayer, from its words 201 to 216
        some = [p for p in lexical if set(p[0]) <= set(UNDOTTED)]
        some = r.sample(some, 16) if len(some) >= 16 else [r.choice(some) for _ in range(16)]
        body[200:216] = [a for a, _ in some]
        support([b for _, b in some], others)
        hidden["prayer"] = dict(first=body[200:216], second=[b for _, b in some],
                                places=[["BB00432", 3]], after=50)
    rows = [["بسم", "الله", "العلي", "الاعلي"], body[:150], body[150:320],
            "سبحانك عما يصفون الحمد لله رب العالمين".split()]
    records["BB00432"], label["BB00432"] = rows, "BB00432"

    files = {"original-0.tar": [], "original-1.tar": []}
    for n, pin in enumerate(sorted(records)):
        plain = pin == "BB00432"
        rows = records[pin]
        if third(label[pin]) == 2 and pin != "BB00432":
            if broken:
                data = b"\xff\xfe\xff not to be read"
            else:
                text = "\n\n".join([write_out(x, r) for x in rows] + [" ".join([FORBIDDEN] * 9)])
                data = text.encode("utf-8")
        else:
            data = "\n\n".join(" ".join(x) if plain else write_out(x, r, (pin, k) not in whole)
                               for k, x in enumerate(rows, 1)).encode("utf-8")
        files[f"original-{n % 2}.tar"].append((f"{pin}.txt", data))
    ab = [f"AB{k + 1:05d}" for k in range(comparison)]
    for pin in ab:
        text = "\n\n".join(write_out([t.words[w] for w in t.walk(r, r.randint(20, 60))], r)
                           for _ in range(max(1, int(r.expovariate(1 / 8)))))
        files["original-1.tar"].append((f"{pin}.txt", text.encode("utf-8")))
    table = io.StringIO()
    writer = csv.writer(table)
    writer.writerow(["PIN", "Manuscripts", "Publications"])
    writer.writerows([pin, "invented", ""] for pin in sorted(records) + ab)
    sums = {"metadata.tar": archive(folder / "metadata.tar", [
        ("withheld-original-ids.json", b"[]"), ("invented.csv", table.getvalue().encode("utf-8"))])}
    for name, some in files.items():
        sums[name] = archive(folder / name, some)
    (folder / "manifest.json").write_text(json.dumps(
        dict(repository="invented", commit="invented", sha256=sums)), encoding="utf-8")
    with (folder / "families.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["pin", "words", "distinct_sevens", "main", "strict", "symmetric"])
        writer.writerows([p, sum(map(len, records[p])), 0, label[p], label[p], label[p]] for p in sorted(records))
    with (folder / "languages.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["pin", "catalogue_language"])
        writer.writerows([p, r.choice(("Ara", "Ara", "Per", "mixed", ""))] for p in sorted(records))
    return hidden


def pairs_of_twins(t):
    """Lexical twins of the invented language, longer words only."""
    from rule import Shapes
    shapes = Shapes()
    stems, tails, _ = forms(t.words)
    by = {}
    for i, w in enumerate(t.words):
        if len(w) > 2 and w[0] != "و":
            by.setdefault(shapes.key(w), []).append(i)
    common = len(t.words) // 2
    return [(t.words[a], t.words[b]) for some in by.values() for a in some for b in some
            if a != b and stems[a] != stems[b] and tails[a] != tails[b] and a < common and b < common]
