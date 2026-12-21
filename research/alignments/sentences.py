"""Extract printed sentence boundaries without silently reconstructing omissions."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import argparse
import json
import sys
import unicodedata as ud
import xml.etree.ElementTree as ET
import re
import csv
import subprocess

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tablet-order"))
from materials import tokens, stable, save  # noqa: E402
from partners import idx, ab, alpha  # noqa: E402
from predict import normalize, FOLD  # noqa: E402

WEIGHTS = tuple(ab[c] for c in alpha)
LETTER = {**idx, "ٴ": 0}
BOOKS = {
    "DR": ("days-remembrance", "A", 45, 522),
    "CB": ("call-divine-beloved", "B", 7, 197),
    "TU": ("tabernacle-unity", "B", 5, 121),
}
FILES = json.loads((HERE / "volumes.json").read_bytes())
MODES = ("written", "shadda", "seat", "paragraph")


def get(folder, name, fetch=False):
    dest = Path(folder, name + ".xhtml")
    ref = FILES[name]
    if not dest.is_file() and fetch:
        dest.parent.mkdir(exist_ok=True, parents=True)
        data = subprocess.check_output(
            ["curl", "-fsSL", "--max-time", "90", ref["url"]]
        )
        if sha256(data).hexdigest() != ref["sha256"]:
            raise ValueError(f"New edition of {name}, check changes first")
        with dest.open("xb") as out:
            out.write(data)
    data = dest.read_bytes()
    if sha256(data).hexdigest() != ref["sha256"]:
        raise ValueError(f"Unexpected input {dest}")
    return ET.fromstring(data)


def tag(e):
    return e.tag.split("}")[-1]


def clean(e):
    pieces = [e.text or ""]
    for child in e:
        if tag(child) not in ("sup", "a"):
            raise ValueError(ET.tostring(e, encoding="unicode")[:200])
        if tag(child) == "a" and child.get("class") not in ("sf", "td ff gf"):
            raise ValueError(child.attrib)
        pieces.append(child.tail or "")
    return "".join(pieces).strip()


def numbered(folder, code, fetch=False):
    name, part, works, expected = BOOKS[code]
    sections = get(folder, name, fetch)[1][0][-1][1:-1]
    count = number = before = 0
    gap = False
    for section in sections:
        for p in section.iter():
            if tag(p) != "p":
                continue
            marker = p.find("./{*}a[@class='td ff gf']")
            if marker is None:
                # Page counters do not interrupt prose. Unnumbered verse does.
                if normalize("".join(p.itertext())):
                    gap = True
                continue
            n = int(marker.text.strip())
            if n == 1:
                number += 1
                before = 0
                gap = True
            assert n == before + 1, (code, number, before, n)
            address = p.find("./{*}a[@class='sf']").get("id")
            assert len(address) == 9 and address.isdecimal()
            count += 1
            yield part, f"{code}{number:02d}", n, address, clean(p), gap
            before = n
            gap = False
    assert (number, count) == (works, expected), (code, number, count)


def exclude(text):
    if re.search(r"…|\. *\.", text):
        return "omission"
    if any(c.isdecimal() for c in text):
        return "numeral"
    if not text.endswith("."):
        return "unfinished"
    return ""


def as_letters(text, mode):
    if mode == "shadda":
        buf = []
        prev = None
        for c in ud.normalize("NFKC", text).translate(FOLD):
            if c == "ّ":
                if prev is None:
                    raise ValueError(text[:35])
                buf.append(prev)
            elif ud.category(c).startswith("M") or c in "ـ\u200c\u200d":
                continue
            elif c.isalpha() and "ARABIC" in ud.name(c, ""):
                prev = c
                buf.append(c)
            else:
                prev = None
        return "".join(buf)
    letters = normalize(text).replace(" ", "")
    return letters.translate(str.maketrans("ؤئ", "ءء")) if mode == "seat" else letters


def vector(letters):
    counts = [0] * 28
    for c in letters:
        counts[LETTER[c]] += 1
    return tuple(counts)


def value(v):
    return sum(n * w for n, w in zip(v, WEIGHTS))


@dataclass
class Unit:
    part: str
    work: str
    number: int
    piece: int
    anchor: str
    raw: str
    words: tuple
    counts: tuple
    earlier: str
    follow: bool

    @property
    def total(self):
        return value(self.counts)

    @property
    def label(self):
        return f"{self.work}.{self.number}.{self.piece}"

    def locus(self, j):
        return [self.label, self.anchor, j + 1, self.words[j]]


def panels(folder, mode="written", fetch=False):
    assert mode in MODES
    data = {"A": [], "B": []}
    counters = defaultdict(Counter)
    unknown = Counter()
    seen = {}
    addresses = set()
    for code in BOOKS:
        last = False
        stats = counters[code]
        for part, work, n, anchor, t, gap in numbered(folder, code, fetch):
            stats["numbered"] += 1
            assert anchor not in addresses
            addresses.add(anchor)
            ignored = exclude(t)
            if ignored:
                stats[ignored] += 1
                last = False
                continue
            last = last and not gap
            stats["eligible_paragraphs"] += 1
            pieces = t[:-1].split(".") if mode != "paragraph" else [t]
            for i, raw in enumerate(pieces, 1):
                text = raw.strip()
                s = normalize(text)
                if not s:
                    stats["empty"] += 1
                    last = False
                    continue
                words = tokens(s)
                letters = as_letters(text, mode)
                bad = [c for c in letters if c not in LETTER]
                if bad:
                    unknown.update(bad)
                    stats["unknown"] += 1
                    last = False
                    continue
                hist = vector(letters)
                earlier = seen.get(hist, "")
                u = Unit(
                    part,
                    work,
                    n,
                    i,
                    anchor,
                    text,
                    words,
                    hist,
                    earlier,
                    bool(last and not earlier),
                )
                if mode in ("written", "paragraph"):
                    assert "".join(words) == letters
                    assert sum(ab.get(c, 1) for c in letters) == u.total
                data[part].append(u)
                seen.setdefault(hist, u.label)
                last = not earlier
                stats["units"] += 1
                stats["duplicate" if earlier else "retained"] += 1
                stats["joined_words"] += len(words)
        assert (
            stats["eligible_paragraphs"]
            + sum(stats[a] for a in ["numeral", "unfinished", "omission"])
            == stats["numbered"]
        )
    summary = dict(volumes=counters, unknown=unknown, panels={})
    for key, units in data.items():
        usable = [u for u in units if not u.earlier]
        summary["panels"][key] = dict(
            works=len(set(u.work for u in usable)),
            units=len(units),
            unique=len(usable),
            consecutive=sum(u.follow for u in usable),
            text_sha256=stable(
                "\n".join(u.label + " " + " ".join(u.words) for u in units)
            ),
        )
        for j, u in enumerate(usable):
            if u.follow:
                prev = usable[j - 1]
                assert (
                    j > 0
                    and u.work == prev.work
                    and (
                        u.number == prev.number
                        and u.piece == prev.piece + 1
                        or u.number == prev.number + 1
                        and u.piece == 1
                    )
                ), u
    return data, summary


def write_index(out, data, show=False):
    with Path(out).open("w", encoding="utf-8", newline="") as f:
        wr = csv.writer(f, delimiter="\t", lineterminator="\n")
        fields = [
            "panel",
            "reference",
            "BRL",
            "words",
            "letters",
            "value",
            "same_vector_as",
            "follows_previous",
            "panel_rank",
            "tie_size",
        ]
        wr.writerow(fields + (["text"] if show else []))
        for units in data.values():
            order = sorted((u for u in units if not u.earlier), key=lambda u: u.total)
            counts = Counter(u.total for u in order)
            rank = {u.label: i for i, u in enumerate(order, 1)}
            for u in sorted(units, key=lambda u: u.total):
                wr.writerow(
                    [
                        u.part,
                        u.label,
                        u.anchor,
                        len(u.words),
                        sum(u.counts),
                        u.total,
                        u.earlier,
                        int(u.follow),
                        rank.get(u.label, ""),
                        counts[u.total],
                    ]
                    + ([u.raw] if show else [])
                )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--fetch", action="store_true")
    p.add_argument(
        "--show",
        action="store_true",
        help="Include original wording in local output only",
    )
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    data, report = panels(args.folder, fetch=args.fetch)
    print(report)
    save(args.out / "units.json", report)
    write_index(args.out / "units.tsv", data)
    if args.show:
        write_index(args.out / "local-reader.tsv", data, True)


if __name__ == "__main__":
    main()
