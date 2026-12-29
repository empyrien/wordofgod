"""Check the direction to collect two epistles, using the public PI.
python3 -B candidates.py .work/collection .work/raw OUT
"""
import collections
import csv
import hashlib
import html
import io
import json
from pathlib import Path
import re
import sys
import tarfile
import unicodedata as ud


def clean(s):
    return html.unescape(re.sub(r"<[^>]*>", "", s)).strip(" ,")


def roman(s):
    return re.sub("[^a-z0-9]", "", ud.normalize("NFKD", clean(s)).lower())


def eastern(s):
    return re.sub(r"[^ء-غف-يپچژگ]", "", ud.normalize("NFKD", clean(s)).translate(
        str.maketrans("کیىۀہەؤئأإآٱ", "كييهههوياااا")))


def names(r):
    q = roman(r["Recipient"])
    a = bool(re.search(r"nabil(i)?akbar|muhammad(i)?qain(i)?|fadil(i)?qain", q))
    b = bool(re.search(r"m(u|o)h(a|e)m{1,2}(a|e)d(qabl(i|e)?)?ali", q))
    return {x for x, test in [("A", a), ("B", b), ("other_Nabil", "nabil" in q and not a)] if test}


def tags(s, address=False):
    # Supplementary address pattern, not an identity. Names may be joined or split.
    s = eastern(s)
    start = r"يا(ايها|جناب|حضرت|حضرة|ملا|شيخ|اقا){0,2}" if address else ""
    return {x for x, pat in [("A", r"نبيل(ال)?اكبر"), ("B", r"محمد(قبل)?علي"), ("N", "نبيل")]
            if re.search(start + pat, s)}


rx = re.compile(r"^(.+?)(#|:|\.| p|(?<=\d)p)(\d+)([rv]?)([a-h]?)(?:\.(\d+))?"
                r"(?:-(\d+)([rv]?)([a-h]?)(?:\.(\d+))?)?(x?)$")


def parse(v):
    v = re.sub(r"^(BLIB_Or\d+)\.(\d+)\.(\d{3,}[a-h]?x?)$", r"\1_\2.\3", v)
    m = rx.fullmatch(v)
    if not m:
        return
    shelf, sep, n, face, lit, line, n2, face2, lit2, line2, part = m.groups()
    kind = "item" if sep == "#" else "folio" if face else "page"

    def place(num, f, letter, line):
        return (2 * int(num) + int(f == "v") if kind == "folio" else int(num),
                letter, int(line or "0"))

    return (shelf, kind), place(n, face, lit, line), (
        place(n2, face2, lit2, line2) if n2 and bool(face) == bool(face2) else None), bool(part)


def list_witnesses(records):
    rejected = []
    shelves = collections.defaultdict(list)
    for k, row in records.items():
        for item in clean(row["Manuscripts"]).split(","):
            token = item.strip()
            if not token:
                continue
            v = parse(token)
            if v is None:
                rejected.append((k, token))
                continue
            shelf, start, end, fragment = v
            shelves[shelf].append((start, k, token, end, fragment))
    return shelves, rejected


def compare(shelves, targets, prefix):
    summaries = collections.Counter()
    observations = []
    null = 0
    for (shelf, kind), items in sorted(shelves.items()):
        items = sorted(items, key=lambda v: v[:3])
        selected = [(j, k) for j, (_, k, *_rest) in enumerate(items)
                    if "A" in targets.get(k, set()) or "B" in targets.get(k, set())]
        if not selected:
            continue
        counts = collections.Counter(v[0] for v in items)
        is_bh = [bool(re.fullmatch("BH[0-9]+", v[1])) for v in items]
        all_bh = sum(is_bh)
        near = sum(a and b for a, b in zip(is_bh, is_bh[1:]))
        for i, left in selected:
            for j, right in selected:
                if i >= j or left == right:
                    continue
                if not (("A" in targets[left] and "B" in targets[right]) or
                        ("B" in targets[left] and "A" in targets[right])):
                    continue
                s, _, t, e, x = items[i]
                u, _, w, _, y = items[j]
                summaries["on_same_shelf"] += 1
                between = j - i - 1
                # Reference expectation for adjacency of two marked BH positions drawn
                # without replacement from this volume. Holds all non-BH entries fixed.
                null += near * 2 / (all_bh * (all_bh - 1))
                ambiguity = counts[s] > 1 or counts[u] > 1
                if between:
                    flag = "intervening"
                elif ambiguity:
                    flag = "same_locator"
                elif x or y:
                    flag = "extraction_flag"
                elif kind == "item" and u[0] - s[0] == 1:
                    flag = "numbered_neighbors"
                elif e and 0 <= u[0] - e[0] <= 1 and u >= e:
                    flag = "page_end_neighbors"
                elif e:
                    flag = "other_end"
                else:
                    flag = "start_only"
                summaries[flag] += 1
                observations.append([prefix, left, right, t, w, flag, between,
                                     int(ambiguity), int(x or y), len(items), all_bh])
    summaries["comparison_mean_consecutive_index_positions"] = round(null, 4)
    return dict(summaries), observations


def table(folder, name, fields, rows):
    with (folder / (name + ".csv")).open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(fields.split())
        w.writerows(rows)


def main(collection, raw, folder):
    assert [parse(x)[1][0] for x in ("INBA98:174.06-176.13", "BLIB_Or11096#263x",
                                    "NLAI_BH4.039.06-050.13", "BLIB_Or15734.1.124b",
                                    "Berlin3655.116v-117r")] == [174, 263, 39, 124, 233]
    assert "B" in tags("يا مُحمّد قبل علی", True)
    with tarfile.open(collection / "metadata.tar") as t:
        meta, = [x for x in t if x.name.endswith(".csv")]
        payload = t.extractfile(meta).read()
    records = {row["PIN"]: row for row in csv.DictReader(io.StringIO(payload.decode("utf-8-sig")))}
    bh = {k: r for k, r in records.items() if re.fullmatch("BH[0-9]+", k)}
    panel = {k: names(r) for k, r in bh.items()}
    follow = {k: tags(r["First line (original)"], True) for k, r in bh.items()}
    lang = collections.Counter()
    with (raw / "forms.tsv").open(encoding="utf-8") as f:
        for line in f:
            fields = line.rstrip("\r\n").split("\t")
            if fields[0] not in bh or len(fields) < 3:
                continue
            lang[fields[0]] += 1
            follow[fields[0]].update(tags(" ".join(fields[2:]), True))
    extended = {k: panel[k] | follow[k] for k in bh}
    folder.mkdir()
    shelves, rejected = list_witnesses(records)
    candidate = {k for k in bh if extended[k] or tags(bh[k]["First line (original)"]) or
                 re.search(r"nabil|muhammad(qabl(i)?)?ali", roman(bh[k]["Title"]))}
    table(folder, "candidates", "pin recipient_tags address_tags incipit_mentions name_in_title has_text date_given",
          [(k, "+".join(sorted(panel[k])), "+".join(sorted(follow[k])),
            "+".join(sorted(tags(bh[k]["First line (original)"]))),
            int(bool(re.search(r"nabil|muhammad(qabl(i)?)?ali", roman(bh[k]["Title"])))),
            int(k in lang), int(bool(clean(bh[k]["Date"])))) for k in sorted(candidate)])
    table(folder, "unparsed", "pin witness", sorted((k, token) for k, token in rejected if k in candidate))
    counts, rows = compare(shelves, panel, "catalogue")
    extra, more = compare(shelves, extended, "extended")
    table(folder, "pairs", "type earlier later index1 index2 status between tied fragment items bh_items",
          rows + more)
    used = {k for vs in shelves.values() for _, k, *_ in vs}
    result = {"catalogue_sha256": hashlib.sha256(payload).hexdigest(),
              "records": len(records), "bh_records": len(bh), "bh_texts": len(lang),
              "recipient_field": sum(bool(clean(r["Recipient"])) for r in bh.values()),
              "unparsed_witnesses_all": len(rejected), "shelves": len(shelves),
              "parsed_witnesses_all": sum(len(x) for x in shelves.values()),
              "catalogue_pairs": counts, "extended_pairs": extra}
    for key, group in (("catalogue", panel), ("extended", extended)):
        for mark in ("A", "B", "other_Nabil"):
            hits = [k for k in group if mark in group[k]]
            result[key + "_" + mark] = {"records": len(hits), "with_text": sum(k in lang for k in hits),
                                         "with_locator": sum(k in used for k in hits)}
    (folder / "summary.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
