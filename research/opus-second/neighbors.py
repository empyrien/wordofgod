"""Independent pair census for test D. Takes only the verified discovery panel."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
import csv
import json
from pathlib import Path

from verify import grammatical, shape

ALPHABET = "ابتثجحخدذرزسشصضطظعغفقكلمنهويپچژگ"
FORKS = {frozenset(grammatical(w) for w in pair.split())
         for pair in ("حيتان جنتان", "زمرا رمزا", "الغرس العرش")}


def table(mapping):
    """Compute spelling classes directly, without the search's compact encoding."""
    assert sorted(ALPHABET) == sorted(mapping)
    inner = str.maketrans({x: shape(y + "ا")[0] for x, y in zip(ALPHABET, mapping)})
    final = str.maketrans({x: shape(y) for x, y in zip(ALPHABET, mapping)})
    return inner, final


def check_maps(selected):
    """Confirm all 99 partitions are different and meet the spelling exclusions."""
    prior = set()
    genuine = table(ALPHABET)[0]
    for m in selected["selected"]:
        inner, final = table(m["image"])
        assert m["pool"] in ("bands", "no bands")
        if m["pool"] == "bands":
            top = selected["order"]
            assert all(top.index(x) // 8 == top.index(y) // 8
                       for x, y in zip(ALPHABET, m["image"]))
        def pairs(code):
            return frozenset((x, y) for x in ALPHABET for y in ALPHABET
                             if x < y and x.translate(code) == y.translate(code))
        signature = pairs(inner), pairs(final)
        assert signature not in prior
        prior.add(signature)
        for x, y in signature[0]:
            assert x.translate(genuine) != y.translate(genuine)
            assert x not in "اوي" or y not in "اوي"
    return len(prior)


def prepare(audit):
    """Make an inverted file by record, spelling, offset. Mark first/last words."""
    wanted = {w for w, n in audit.support.items() if n >= 6 and len(audit.names[w]) >= 3}
    first = set()
    last = set()
    locations = {}
    for r, rec in enumerate(audit.records):
        start, end = rec[4], rec[5]
        if start == end:
            continue
        a, b = audit.rows[start][0], audit.rows[end - 1][1]
        if b - a < 400:
            continue
        by_word = defaultdict(list)
        for i in range(a, b):
            if audit.words[i] in wanted:
                by_word[audit.words[i]].append(i)
        locations[r] = dict(by_word)
        for i, j, *_ in audit.rows[start:end]:
            first.add(i)
            last.add(j - 1)
    return wanted, locations, first, last


def census(audit, scratch, image):
    wanted, locations, first, last = scratch
    inner, final = table(image)
    names = audit.names
    keys = [w[:-1].translate(inner) + w[-1].translate(final) for w in names]
    grouped = defaultdict(list)
    for w in sorted(wanted):
        grouped[keys[w]].append(w)
    alternates = defaultdict(list)
    for group in grouped.values():
        if len(group) < 2:
            continue
        for i, x in enumerate(group):
            for y in group[i + 1:]:
                if audit.stem[x] == audit.stem[y]:
                    continue
                u, v = names[x], names[y]
                if u[0] in "يتن" and v[0] in "يتن" and u[1:] == v[1:]:
                    continue
                if frozenset([audit.stem[x], audit.stem[y]]) in FORKS:
                    continue
                alternates[x].append(y)
    words = audit.words
    starts = [row[0] for row in audit.rows]

    def alone(i, j):
        if i not in first and j not in first and keys[words[i - 1]] == keys[words[j - 1]]:
            return False
        if i not in last and j not in last and keys[words[i + 1]] == keys[words[j + 1]]:
            return False
        return True

    def find(a, b, distances):
        if len(a) > len(b):
            a, b = b, a
        for i in a:
            for low, high in distances:
                for k in range(bisect_left(b, i + low), bisect_right(b, i + high)):
                    j = b[k]
                    if abs(i - j) <= 12 and bisect_right(starts, i) != bisect_right(starts, j):
                        continue
                    if alone(i, j):
                        return (min(i, j), max(i, j))

    results = {}
    for r, by_word in locations.items():
        label = audit.records[r][1]
        pair_files = results.setdefault(label, ({}, {}))
        for x, a in by_word.items():
            for y in alternates.get(x, ()):
                if y not in by_word:
                    continue
                for places, distance in zip(pair_files, (((-12, 12),), ((-300, -100), (100, 300)))):
                    if (x, y) not in places:
                        hit = find(a, by_word[y], distance)
                        if hit:
                            places[x, y] = hit
    return results


def tally(groups, names):
    counts, unique, medial = [0, 0], [set(), set()], [0, 0]
    for ranges in groups.values():
        for j, pairs in enumerate(ranges):
            counts[j] += len(pairs)
            unique[j].update(pairs)
            for x, y in pairs:
                u, v = names[x], names[y]
                medial[j] += len(u) >= 5 and u[:2] == v[:2] and u[-2:] == v[-2:]
    return {"counted": counts, "unique": list(map(len, unique)), "internal": medial}


def save_locations(audit, groups, destination):
    starts = [r[0] for r in audit.rows]
    def position(i):
        _, _, rec, paragraph, first = audit.rows[bisect_right(starts, i) - 1]
        return [audit.records[rec][0], paragraph, audit.raw[i] - first + 1, audit.names[audit.words[i]]]
    with destination.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["family", "distance", "pin", "p1", "word1", "form1", "p2", "word2", "form2", "gap"])
        for label, results in groups.items():
            for kind, matches in zip(["near", "far"], results):
                for i, j in sorted(matches.values()):
                    left, right = position(i), position(j)
                    assert left[0] == right[0]
                    writer.writerow([label, kind] + left + right[1:] + [j - i])


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def audit_pairs(audit, output, locations, *, all_maps=True):
    """Reconstruct every family's real pairs and, on request, all invented ones."""
    selected = read(output / "maps/selected.json")
    assert check_maps(selected) == 99
    scratch = prepare(audit)
    audit.stem = [grammatical(w) for w in audit.names]
    configurations = [ALPHABET] + [m["image"] for m in selected["selected"]]
    rows = []
    for n, image in enumerate(configurations if all_maps else configurations[:1]):
        groups = census(audit, scratch, image)
        folder = output / (f"controls/{n:02d}" if n else "real")
        reference = {k: row["all"] for k, row in read(folder / "beside.json")}
        assert {k: list(map(len, row)) for k, row in groups.items()} == reference, n
        rows.append(tally(groups, audit.names))
        if n == 0:
            save_locations(audit, groups, locations)
        if n % 10 == 0:
            print(f"verified pair counts through map {n}", flush=True)
    def contrast(label):
        near, far = rows[0][label]
        controls = [r[label] for r in rows[1:]]
        return dict(near=near, far=far,
                    comparisons=sum(v > 0 for u, v in controls),
                    at_least_as_high=sum(v > 0 and u * far >= near * v for u, v in controls) if far else None)
    return {"counts": rows, "contrasts": {k: contrast(k) for k in rows[0]}}
