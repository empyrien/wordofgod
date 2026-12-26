"""Descriptive follow-up to inspection.md. No tuning and no probability attached to the named pair.
python3 -B linkage.py .work/raw RUN OUT
RUN contains candidates.csv from candidates.py. OUT is new.
"""
import csv
import json
import sys
from pathlib import Path
from collections import defaultdict, Counter
from bisect import bisect_right
from xml.etree import ElementTree as et
from hashlib import sha256
from candidates import eastern, table

# Copy sequence by starting page from the prior script's source.
VOLUME = """BH00082 BH00409 BH00586 BH01084 BH00085 BH00018 BH02561 BH08747 BH07023
BH03756 BH06040 BH00279 BH01271""".split()
QUERIES = {
    "book": "کتاب هیکل", "term": "مستغاث",
    "purpose_before": "مقصود از کتاب هیکل", "purpose_after": "از کتاب هیکل مقصود",
    "reread": "نزدش قرائت نما",
    "heading": "صحیفة الله المهیمن القیوم",
    "quote": "چه کسی عالم بظهور نیست غیر الله هر وقت شود باید کل تصدیق بنقطه حقیقت نمایند",
    "mustaghat_word": "لفظ مستغاث",
    "nab_before_akbar": "بالنبیل قبل اکبر", "muhammad": "یا محمد قبل علی",
}
MAIN = [("BH00085", "BH00018"), ("BH10117", "BH06453"), ("BH00223", "BH00653")]
# BRL references, not indexes. The paragraph breaks can differ from PI.
REVIEW = [
    ("BH00383", 6, "311481252"),
    ("BH00085", 25, "909173043"), ("BH00085", 26, "909173043"),
    ("BH00085", 40, "909173048"), ("BH00018", 10, "752310945"),
    ("BH00018", 15, "752310948"), ("BH00018", 65, "814067171"),
    ("BH00018", 86, "463278222"), ("BH00018", 87, "463278222"),
    ("BH00018", 88, "463278222"),
]


def pos(ends, p):
    i = bisect_right(ends, p)
    return "%d:%d" % (i + 1, 1 + p - (ends[i - 1] if i else 0))


def official(raw, out):
    # Compare in reading order ignoring only token boundaries, vocalization
    # and the character mappings in candidates.py. Do not equate ة with ه.
    f = raw.parent / "additional-tablets-bahaullah.xhtml"
    if not f.is_file():
        return None
    refs = {}
    for p in et.parse(f).iter():
        if p.tag.endswith("}p"):
            for c in p.iter():
                if c.get("id"):
                    refs[c.get("id")] = eastern("".join(p.itertext()))
    need = {(a, str(b)) for a, b, _ in REVIEW}
    data = {}
    for line in (raw / "forms.tsv").open(encoding="utf-8"):
        a, b, *w = line.rstrip("\r\n").split("\t") if "\t" in line else ("", "")
        if (a, b) in need:
            data[a, b] = eastern("".join(w))
    rows = []
    for k, p, ref in REVIEW:
        v = data[k, str(p)]
        at = refs[ref].find(v)
        rows.append((k, p, ref, len(v), at + 1, sha256(v.encode()).hexdigest()))
    table(out, "anchors", "pin para brl chars at_or_zero text_sha256", rows)
    return {"xhtml_sha256": sha256(f.read_bytes()).hexdigest(),
            "checks": len(rows), "normalized_substring": sum(r[4] > 0 for r in rows)}


def records(raw):
    for line in (raw / "records.tsv").open(encoding="utf-8"):
        k, family, _, _, p, *v = line.split()
        i = int(p)
        ends = tuple(map(int, v[:i]))
        words = tuple(map(int, v[i+1:]))
        assert int(v[i]) == len(words)
        yield k, family, ends, words


def measure(raw, run, out):
    out.mkdir()
    meta = {r["pin"]: r for r in csv.DictReader((raw / "records.csv").open(encoding="utf-8"))}
    candidates = list(csv.DictReader((run / "candidates.csv").open(encoding="utf-8")))
    aa, bb = [[r["pin"] for r in candidates if mark in r["recipient_tags"].split("+")
               and r["pin"] in meta] for mark in ("A", "B")]
    pairs = defaultdict(set)
    for a in aa:
        for b in bb:
            if a != b:
                pairs[a, b].add("names")
    for a, b in zip(VOLUME, VOLUME[1:]):
        pairs[a, b].add("volume")
    for a, b in MAIN:
        pairs[a, b].add("review")
    # A descriptive baseline: all other ordered pairs within 10% of each
    # target's length, both in the BH panel, no shared family with either.
    l, r = MAIN[0]
    target_fam = {meta[l]["family"], meta[r]["family"]}

    def similar(x):
        n = int(meta[x]["words"])
        return [k for k, v in meta.items() if v["panel"] == "BH" and
                v["family"] not in target_fam and abs(int(v["words"])-n)*10 <= n]
    for a in similar(l):
        for b in similar(r):
            if meta[a]["family"] != meta[b]["family"]:
                pairs[a, b].add("length")
    needed = {k for pair in pairs for k in pair}
    text = {}
    ends = {}
    fam = {}
    words = {}
    for line in (raw / "forms-index.tsv").open(encoding="utf-8"):
        x, _, w = line.rstrip("\n").split("\t")
        words[int(x)] = eastern(w)
    probes = {name: tuple(map(eastern, st.split())) for name, st in QUERIES.items()}
    lookup = defaultdict(list)
    for name, seq in probes.items():
        lookup[seq[0]].append((name, seq))
    appearances = []
    for k, family, e, t in records(raw):
        if k in needed:
            text[k], ends[k], fam[k] = t, e, family
        labels = tuple(words[w] for w in t)
        for i, q in enumerate(labels):
            if q not in lookup:
                continue
            for name, seq in lookup[q]:
                if seq == labels[i:i+len(seq)]:
                    appearances.append([name, k, family, pos(e, i), len(seq)])
    table(out, "references", "cue pin family start length", sorted(appearances))
    # Track whether *each* shared four-word window also occurs outside the two
    # families. All comparisons allow source paragraph crossings, never record crossings.
    grams = defaultdict(set)
    for k in sorted(needed):
        t = text[k]
        for i in range(len(t)-3):
            g = t[i:i+4]
            if len(grams[g]) < 3:
                grams[g].add(fam[k])
    for k, family, _, t in records(raw):
        if k in needed:
            continue
        for i in range(len(t)-3):
            g = t[i:i+4]
            if g in grams and len(grams[g]) < 3:
                grams[g].add(family)

    stats = []
    places = []
    for a in sorted({p[0] for p in pairs}):
        x = text[a]
        index = defaultdict(list)
        for i in range(len(x)-3):
            index[x[i:i+4]].append(i)
        for b in sorted(q[1] for q in pairs if q[0] == a):
            y = text[b]
            best = rare = n = 0
            u = v = p = q = 0
            for j in range(len(y)-3):
                for i in index.get(y[j:j+4], ()):
                    if i and j and y[j-1] == x[i-1]:
                        continue
                    size = 4
                    while i+size < len(x) and j+size < len(y) and x[i+size] == y[j+size]:
                        size += 1
                    n += 1
                    if size > best:
                        best, u, v = size, i, j
                    # Drop any four-word window seen outside the pair.
                    # Count remaining consecutive unique windows. They need
                    # not be independent words or passages.
                    unique = 0
                    for shift in range(size-3):
                        g = x[i+shift:i+shift+4]
                        if grams[g] - {fam[a], fam[b]}:
                            unique = 0
                        else:
                            unique += 1
                            if unique+3 > rare:
                                rare, p, q = unique+3, i+1+shift-unique, j+1+shift-unique
                    if (a, b) in MAIN:
                        places.append([a, b, pos(ends[a], i), pos(ends[b], j), size])
            stats.append(["+".join(sorted(pairs[a, b])), a, b, len(x), len(y), n, best,
                          pos(ends[a], u) if best else "", pos(ends[b], v) if best else "", rare,
                          pos(ends[a], p) if rare else "", pos(ends[b], q) if rare else ""])
    table(out, "matches", "groups a b len_a len_b maximal_runs longest pos_a pos_b restricted from_a from_b", stats)
    table(out, "runs", "a b from_a from_b size", sorted(places, key=lambda p: (p[:2], -p[-1])))
    results = {"terms": {}, "comparisons": {}, "official": official(raw, out),
               "a_available": len(aa), "b_available": len(bb)}
    for cue in sorted(probes):
        xs = [row for row in appearances if row[0] == cue]
        results["terms"][cue] = {"hits": len(xs), "records": dict(Counter(k[:2] for k in set(v[1] for v in xs)))}
    for cue in ["book", "purpose_before", "purpose_after"]:
        by_cue = {t: {k for t0, k, *_ in appearances if t0 == t} for t in probes}
        results[cue + "_with_term"] = sorted(by_cue[cue] & by_cue["term"])
    for mark in ("names", "volume", "length"):
        rows = [r for r in stats if mark in r[0].split("+")]
        results["comparisons"][mark] = {
            "pairs": len(rows),
            "max": max((r[6] for r in rows), default=None),
            "max_restricted": max((r[9] for r in rows), default=None),
            "at_least": {a + "/" + b: {
                "longest": sum(r[6] >= base[6] for r in rows),
                "restricted": sum(r[9] >= base[9] for r in rows)}
                for a, b in MAIN for base in stats if base[1:3] == [a, b]}}
    (out / "link.json").write_text(json.dumps(results, indent=2, sort_keys=True)+"\n", encoding="utf-8")


if __name__ == "__main__":
    measure(*map(Path, sys.argv[1:]))
