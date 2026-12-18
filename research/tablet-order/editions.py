"""Trace PI anchor words into uninterrupted Afnan Library transcriptions.

Store only locators, numerical distances and audit information. To inspect
an interval, the source volumes are needed. No text is fetched at runtime.
"""

from pathlib import Path
import re
from difflib import SequenceMatcher
from hashlib import sha256
import sys
from collections import Counter
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from statistics import median_low
from itertools import accumulate
from materials import load, save, documents, tokens, val
from stage import normalize
from spacing import points
from volumes import W, mark
from recover import groups
from edition_sources import SOURCES, INBA49_TXT

NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def source(folder, key):
    p = Path(folder, key)
    assert sha256(p.read_bytes()).hexdigest() == SOURCES[key][1], key
    return p


def rawdata(folder, v):
    if v == "49":
        source(folder, "49.doc")
        p = Path(folder, "49.txt")
        assert sha256(p.read_bytes()).hexdigest() == INBA49_TXT
        return p.read_text(encoding="utf8")
    p = source(folder, v + ".docx")
    s = []
    with ZipFile(p) as book, book.open("word/document.xml") as content:
        for action, e in ET.iterparse(content, ("start", "end")):
            if action == "start":
                assert e.tag not in {NS + "ins", NS + "del", NS + "tbl"}
                if e.tag in {NS + "tab", NS + "br", NS + "cr"}:
                    s.append(" ")
            else:
                if e.tag == NS + "t":
                    s.append(e.text or "")
                if e.tag == NS + "p":
                    s.append("\n")
                e.clear()
    return "".join(s)


def typed(folder, v):
    raw = rawdata(folder, v)
    clean = re.sub(r"(?<!\w)ص\s*[-.ـ]?\s*\d+", " ", raw)
    return tokens(normalize(clean))


def prayers(folder):
    out = {}
    n = None
    for t in ET.parse(source(folder, "pm.xhtml")).iter():
        if not t.tag.endswith("}p"):
            continue
        text = "".join(t.itertext()).strip()
        if t.get("class") == "ub":
            n = int(text)
            out[n] = [[], []]
        elif n is not None:
            if not len(t):
                continue
            out[n][0].append(next(iter(t)).get("id"))
            out[n][1].extend(tokens(normalize(text)))
    assert len(out) == 184
    return out


def index(typed):
    ix = {}
    for j in range(len(typed) - 3):
        key = typed[j : j + 4]
        ix[key] = None if key in ix else j
    return ix


def words(d):
    return tuple(r[0] for line in d.paragraphs.values() for r in line)


def align(src, stream, ix):
    guesses = [
        t - i for i in range(len(src) - 3) if (t := ix.get(src[i : i + 4])) is not None
    ]
    if len(guesses) < 2:
        return {}, dict(anchors=len(guesses))
    center = median_low(guesses)
    margin = max(24, len(src) // 6)
    lo = max(0, center - margin)
    hi = min(len(stream), center + len(src) + margin)
    m = SequenceMatcher(None, src, stream[lo:hi], autojunk=False)
    hits = {}
    count = 0
    for a, b, c in m.get_matching_blocks():
        count += c
        if c < 3:
            continue
        hits.update((a + i, lo + b + i) for i in range(c))
    record = dict(
        anchors=len(guesses),
        center=center + 1,
        tokens=len(src),
        matched=count,
        in_blocks=len(hits),
    )
    if len(hits) < 3 or count * 5 < 4 * len(src):
        return {}, record
    record["range"] = [min(hits.values()) + 1, max(hits.values()) + 1]
    return hits, record


def measurement(s, lens, loci):
    a, b = loci
    if a is None or b is None:
        return
    if a >= b:
        return
    # Character distances are between the first letters of the recognized forms.
    f = lens[b] + int(s[b].startswith("و") and s[b][1:] == mark(s[b]))
    g = lens[a] + int(s[a].startswith("و") and s[a][1:] == mark(s[a]))
    return [a + 1, b + 1, b - a, f - g]


def proof(D, pins, stream):
    ix = index(stream)
    found = {}
    for k in pins:
        mapping, record = align(words(D[k]), stream, ix)
        loc = {w[5]: mapping.get(w[5]) for w in points(D[k])}
        for t, p, j, f, b, i, L in points(D[k]):
            if loc[i] is not None:
                assert mark(stream[loc[i]]) == W[t]
        record["occurrences"] = len(loc)
        record["recognized"] = sum(x is not None for x in loc.values())
        found[k] = record, loc
    return found


def table(D, parts, source_data, v1, v2):
    pairs = []
    for r in parts:
        for x, y in zip(r, r[1:]):
            a = points(D[x])
            b = points(D[y])
            for m in a:
                for n in b:
                    if m[0] != n[0]:
                        continue
                    name = W[m[0]]
                    pin = [
                        x,
                        y,
                        name,
                        m[1],
                        m[2],
                        n[1],
                        n[2],
                        val(name),
                        m[5] + 1,
                        n[5] + 1,
                    ]
                    rec = [m[6] + n[5], m[4] + n[3]]
                    values = []
                    for v in (v1, v2):
                        found, s, lens = source_data[v]
                        z = found[x][1].get(m[5]), found[y][1].get(n[5])
                        values.append(measurement(s, lens, z))
                    pairs.append([pin, rec, *values])
    return pairs


def present(cases):
    for unit, t in enumerate(["words", "letters"]):
        obs = Counter()
        exceptions = []
        for pin, rec, a, b in cases:
            value = pin[7]
            d = [rec[unit]] + [v[unit + 2] if v else None for v in (a, b)]
            joint = all(i is not None for i in d)
            for lab, n in zip(["pi", "first", "second"], d):
                if n is None:
                    continue
                obs["read_" + lab] += 1
                obs["exact_" + lab] += int(n == value)
                obs["near_" + lab] += int(abs(n - value) == 1)
            if joint:
                obs["all"] += 1
                obs["editions_match"] += int(d[1] == d[2])
                obs["editions_exact"] += int(d[1] == d[2] == value)
                obs["all_match"] += int(d[0] == d[1] == d[2])
                obs["all_exact"] += int(d[0] == d[1] == d[2] == value)
            if min(abs(n - value) for n in d if n is not None) <= 1:
                exceptions.append(
                    dict(
                        pin=pin,
                        distances=d,
                        locators=[z[:2] if z else None for z in (a, b)],
                    )
                )
        yield t, dict(counts=obs, close=exceptions)


def main(src, folder, editions):
    D = documents(src, folder)
    order = groups()[0]
    counts = {}
    traces = {}
    coverage = {}
    extra = {}
    six = load("spacing-loci.json.gz")["words/before"]["all/BH07509"]["works"]
    for code, parts in order.items():
        pins = sorted(k for r in parts for k in r)
        data = {}
        for v in code.split("-"):
            s = typed(editions, v)
            loc = proof(D, pins, s)
            lens = list(accumulate((len(z) for z in s), initial=0))
            data[v] = loc, s, lens
            coverage[v] = dict(
                tokens=len(s),
                identified=sum("range" in a[0] for a in loc.values()),
                possible=len(pins),
                works={k: r for k, (r, c) in loc.items()},
            )
        q = table(D, parts, data, *code.split("-"))
        traces[code] = q
        counts[code] = dict(present(q))
        print(
            code,
            len(q),
            [
                (k, r["counts"].get("all", 0), len(r["close"]))
                for k, r in counts[code].items()
            ],
            flush=True,
        )
    for v, pins in [("34", six), ("23", ["BH10623"])]:
        s = typed(editions, v)
        found = proof(D, pins, s)
        extra[v] = {
            k: dict(
                rec=r, aligned=[[a + 1, b + 1] for a, b in loc.items() if b is not None]
            )
            for k, (r, loc) in found.items()
        }
    prayer = prayers(editions)
    for k in order["49-92"][0]:
        m = re.search(r"PMP#(\d+)", D[k].refs)
        if not m:
            continue
        num = int(m[1])
        ids, s = prayer[num]
        a = words(D[k])
        sm = SequenceMatcher(None, a, s, autojunk=False)
        extra[k] = dict(
            pm=num,
            paragraph_ids=ids,
            inventory=len(a),
            published=len(s),
            changes=[
                [op, i + 1, j - i, x + 1, y - x]
                for op, i, j, x, y in sm.get_opcodes()
                if op != "equal"
            ],
        )
    save("edition-intervals.json.gz", traces)
    save(
        "edition-counts.json",
        dict(
            tests=counts,
            extra=extra,
            coverage={
                k: {a: b for a, b in c.items() if a != "works"}
                for k, c in coverage.items()
            },
        ),
    )
    save("edition-locations.json.gz", coverage)


if __name__ == "__main__":
    main(*sys.argv[1:])
