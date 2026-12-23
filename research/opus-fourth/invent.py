"""An invented collection in invented words, for the tests and the timing trial.

No word, record or order here comes from a real text. Words are random strings of letters
that no rule of the cutter touches. Each group has two sides. Words of one side stand near
each other in the background, so the counts can learn which member goes with which.
"""

from collections import namedtuple
from hashlib import sha256
import csv
import io
import json
from pathlib import Path
import tarfile

from shuffle import generator
from wording import AL, PART, PERSIAN, TAIL, WAW

INNER, LAST = "جدرزسشصضطظعغقحخثذ", "جدرزسشصضطظعغقحخثذفلبم"
SMALL = "في من على إلى عند بعد قبل مع".split()
Pattern = namedtuple("Pattern", "a b usual")  # members on either side, chance that a comes first


def invented_words(rng, n, taken=frozenset()):
    out, seen = [], set(taken) | PART | AL | WAW | TAIL | PERSIAN
    while len(out) < n:
        size = 3 + int(rng.random() * 3)
        word = "".join(INNER[int(rng.random() * len(INNER))] for _ in range(size - 1))
        word += LAST[int(rng.random() * len(LAST))]
        if word not in seen:
            seen.add(word)
            out.append(word)
    return out


class World:
    """Groups of related pairs, a background that teaches the sides, and passages."""

    def __init__(self, seed, groups=20, pairs=12, plain=400, noise=0.0, custom=(0.5, 0.65, 0.8), lean=0.5, skew=1):
        self.rng, self.skew = generator("invented", seed), skew
        rng = self.rng
        words = invented_words(rng, 2 * groups * pairs + plain)
        self.plain, self.noise = words[2 * groups * pairs :], noise
        self.groups = []
        for g in range(groups):
            mine = words[2 * g * pairs : 2 * (g + 1) * pairs]
            made = []
            for i in range(pairs):
                p = custom[int(rng.random() * len(custom))]
                made.append(Pattern(mine[2 * i], mine[2 * i + 1], p if rng.random() < lean else 1 - p))
            self.groups.append(made)

    def pick(self, items):
        return items[int(self.rng.random() * len(items))]

    def group(self):
        """With skew, a few groups fill most of the text, as common words do."""
        return self.groups[int(self.rng.random() ** self.skew * len(self.groups))]

    def some(self, items, n):
        items = list(items)
        for i in range(min(n, len(items))):
            j = i + int(self.rng.random() * (len(items) - i))
            items[i], items[j] = items[j], items[i]
        return items[:n]

    def filler(self, n):
        """Plain words with a particle now and then."""
        return [self.pick(SMALL) if self.rng.random() < 0.3 else self.pick(self.plain) for _ in range(n)]

    def background(self, group, words=4):
        """A few words from one side, or, with noise, from both but never both members of a pair."""
        side = int(self.rng.random() * 2)
        out = self.filler(1)
        for pattern in self.some(group, words):
            s = 1 - side if self.rng.random() < self.noise else side
            out += ["ال" + pattern[s]] + self.filler(1 + int(self.rng.random() * 3))
        return " ".join(out + self.filler(3))

    def passage(self, chosen, orders, gaps=(2, 5), joined=False):
        """Pairs with a few words between them. orders: 0 puts the a side first."""
        out = self.filler(2) + ["في"]
        for pattern, order in zip(chosen, orders):
            first, second = ("ال" + pattern[order], "ال" + pattern[1 - order])
            out += [first, "و" + second] if joined else [first, "و", second]
            out += [self.pick(SMALL)] + self.filler(gaps[0] - 1 + int(self.rng.random() * (gaps[1] - gaps[0] + 1)))
        return " ".join(out + self.filler(2))

    def phrase(self, group):
        """Two pairs folded into one, first members side by side and then second members.

        Grammar alone shows which word goes with which.
        """
        (a, b), side = self.some(group, 2), int(self.rng.random() * 2)
        words = [w if w == "و" else "ال" + w for w in (a[side], b[side], "و", a[1 - side], b[1 - side])]
        return " ".join([*self.filler(2), "في", *words, "من", *self.filler(2)])

    def by_custom(self, chosen):
        return [int(self.rng.random() >= p.usual) for p in chosen]

    def in_step(self, chosen):
        return [int(self.rng.random() * 2)] * len(chosen)

    def records(self, n, choose, taught=3, passages=2, size=(2, 5), phrases=0):
        """n records of one family each, of invented background, passages and folded phrases.

        choose(world, chosen, record number) gives the orders of one passage.
        """
        out = []
        for i in range(n):
            group, paragraphs = self.group(), []
            rest = [self.background(self.group()) for _ in range(taught)]
            for k in range(passages):  # the background stands between the passages and keeps them apart
                chosen = self.some(group, size[0] + int(self.rng.random() * (size[1] - size[0] + 1)))
                paragraphs += [self.passage(chosen, choose(self, chosen, i)), *rest[k * taught // passages : (k + 1) * taught // passages]]
            out.append(paragraphs + [self.phrase(self.group()) for _ in range(phrases)])
        return out


def pinned(texts, prefix="BH", start=1, share_bb=0.25):
    """Give invented records ids, authors and languages."""
    out = []
    for i, paragraphs in enumerate(texts, start):
        author = prefix if prefix == "AB" else "BB" if i % round(1 / share_bb) == 0 else "BH"
        out.append((f"{author}{i:05}", f"{author}{i:05}", author, "Ara", paragraphs))
    return out


def _tar(path, files):
    with tarfile.open(path, "w") as archive:
        for name, data in files:
            info = tarfile.TarInfo(name)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))


def write_collection(base, records, aside=(), broken=()):
    """Write invented records the way the pinned collection is stored, with their own tables.

    Records named in broken are bytes that cannot be decoded. Reading one stops the program.
    """
    base = Path(base)
    base.mkdir(parents=True)
    rows = io.StringIO()
    out = csv.DictWriter(rows, ["PIN", "Language", "Manuscripts", "Publications", "Title"])
    out.writeheader()
    for pin, _, _, language, _ in records:
        out.writerow({"PIN": pin, "Language": language, "Manuscripts": "invented", "Publications": "", "Title": ""})
    _tar(base / "metadata.tar", [("catalogue.csv", rows.getvalue().encode()), ("withheld-original-ids.json", b"[]")])
    files = [(f"{r[0]}.txt", b"\xff\xfe\xfd" if r[0] in broken else "\n\n".join(r[4]).encode()) for r in records]
    half = len(files) // 2
    _tar(base / "original-0.tar", files[:half])
    _tar(base / "original-1.tar", files[half:])
    names = "metadata.tar", "original-0.tar", "original-1.tar"
    tables = {
        "snapshot": {"sha256": {n: sha256((base / n).read_bytes()).hexdigest() for n in names}},
        "families": {pin: family for pin, family, author, _, _ in records if author != "AB"}, "aside": list(aside),
    }
    (base / "invented.json").write_text(json.dumps(tables), encoding="utf8")
    return base
