"""Audit the 15-word search, both missed controls and a second text of the Persian Hidden Words."""

from pathlib import Path
from collections import Counter, defaultdict
from hashlib import sha256
from math import comb
from xml.etree import ElementTree as ET
from difflib import SequenceMatcher
import sys
import numpy as np
from read_streams import all_docs, family
from read_screen import load
from official_openings import joined
from number_lookup import write
from stride_engine import open_files
from stride_model import MIN, study

HWP = "fdb9d60b21f6becf690bffc270c590ff0623d00cef923259699f9350ebd943f0"


def check_hosts(controls, path):
    sizes, audit, stats, dist, start = open_files(path)
    assert len(sizes) == len(controls) == 192
    by = defaultdict(list)
    origins = defaultdict(dict)
    ranks = []
    for j, row in enumerate(controls):
        scores = dist[start[j] : start[j + 1]]
        assert sizes[j][0] == str(j)
        modes = ["straight"] + (["free"] if row["change"] in ("added", "omitted") else [])
        for mode in modes:
            for i, flt in enumerate(("raw", "speech")):
                m = row["picks"][mode][flt]
                a = scores[:, 2 * int(mode == "free") + i]
                valid = a[a > MIN]
                if not len(valid):
                    assert m["tried"] == 0
                    continue
                assert m["peak"] == int(valid.max()) and int(np.argmax(a)) + 1 == m["start"]
                if mode == "straight":
                    assert (
                        len(valid) == m["tried"] and int((valid == m["peak"]).sum()) == m["ties"]
                    )
                if not m["gold_eligible"]:
                    continue
                true = m["gold_score"]
                assert int(a[row["start"] - 1]) >= true
                if mode == "straight":
                    assert int(a[row["start"] - 1]) == true
                q = dict(
                    id=row["id"],
                    change=row["change"],
                    search=mode,
                    filter=flt,
                    starts=int(len(valid)),
                    above=int((valid > true).sum()),
                    tied=int((valid == true).sum()),
                    target_start_score=int(a[row["start"] - 1]),
                    target_route_score=true,
                )
                ranks.append(q)
                label = "historical" if row["kind"] == "source" else "new"
                by["/".join([label, row["language"], row["change"], mode, flt])].append(q)
        if row["change"] in ("intact", "shuffled"):
            m = row["picks"]["straight"]["raw"]
            origins[row["id"]][row["change"]] = m
    pairs = Counter(
        ("1" if rec["intact"]["exact"] else "0") + ("1" if rec["shuffled"]["exact"] else "0")
        for rec in origins.values()
    )
    n = pairs["10"] + pairs["01"]
    tail = sum(comb(n, r) for r in range(pairs["10"], n + 1)) / 2**n
    return dict(
        cases=len(origins),
        pairs=pairs,
        upper_conditional=tail,
        rows=ranks,
        note="First digit is exact location on the real insertion, second on the same words shuffled. Retrospective one-sided sign comparison for controls only. Above and tied count starts at the score of the specified planted path. For free repair, only the better comparison score over all changes is used at each start. At a shifted or disrupted start, straight refers to the unadjusted route, not necessarily the inserted passage.",
    )


def hidden(path, doc, positions):
    raw = Path(path).read_bytes()
    assert sha256(raw).hexdigest() == HWP
    txt = []
    ids = []
    section = []
    n = None
    for p in ET.fromstring(raw).iter():
        if p.get("class") == "zd xc":
            n = int("".join(p.itertext()))
        if p.get("class") in ("zd", "zd dd"):
            ts = joined("".join(p.itertext()))
            txt.extend(ts)
            ids.extend([list(p)[0].get("id")] * len(ts))
            section.extend([n] * len(ts))
    w = doc.w
    first = positions[0] - 1
    last = positions[-1] - 1
    m = SequenceMatcher(None, w, txt, autojunk=False)
    off = next(y - x for x, y, z in m.get_matching_blocks() if x <= first < x + z)
    assert any(y - x == off and x <= last < x + z for x, y, z in m.get_matching_blocks())
    idx = [p - 1 + off for p in positions]
    delta = [
        [i + 1, w[i], txt[off + i], i + 1 in positions]
        for i in range(first, last + 1)
        if w[i] != txt[off + i]
    ]
    return dict(
        pin=doc.k,
        brl_sha256=HWP,
        source_span=[first + 1, last + 1],
        lines=[doc.at(first), doc.at(last)],
        brl_positions=[p + 1 for p in idx],
        brl_sayings=list(dict.fromkeys(section[first + off : last + off + 1])),
        brl_ids=list(dict.fromkeys(ids[first + off : last + off + 1])),
        changed=delta,
        identical=sum(txt[b] == w[a - 1] for a, b in zip(positions, idx)),
    )


def analyze(paths, packet, controls, plantdir, hwp):
    items = [
        r for r in load(packet)["rows"] if r["kind"] in ("primary", "other_raw", "uninterrupted")
    ]
    need = {r["pin"] for r in items}
    docs = {b.k: b for b in study(paths[0]) if b.k in need}
    pairs = defaultdict(list)
    seq = {}
    coordinates = {}
    for r in items:
        book = docs[r["pin"]]
        u = r["uid"]
        idx = [x - 1 for x in r["positions"]]
        z = book.take(idx)
        assert sha256(" ".join(z).encode()).hexdigest() == r["digest"]
        coordinates[u] = dict(
            pin=book.k, start=book.at(idx[0]), stop=book.at(idx[-1]), group=family(book.k)
        )
        if r["kind"] == "uninterrupted":
            continue
        seq[u] = z
        for j in range(13):
            pairs[z[j : j + 3]].append((u, j))
    match = defaultdict(dict)

    def note(u, j, k, line, i, n):
        for cat in (
            "any",
            k[:2],
            "same_family" if family(k) == coordinates[u]["group"] else "different_family",
        ):
            d = match[u]
            z = d.get(cat)
            if not z or n > z["length"]:
                d[cat] = dict(
                    length=n,
                    span_position=j + 1,
                    pin=k,
                    line=line,
                    word_in_line=i + 1,
                    instances=1,
                )
            elif n == z["length"]:
                z["instances"] += 1

    examples = defaultdict(list)
    oath = defaultdict(Counter)
    for k, ps in all_docs(*paths):
        cat = k[:2]
        for line, w in ps:
            for i in range(len(w) - 2):
                for u, j in pairs.get(w[i : i + 3], ()):
                    n = 3
                    while n + j < 15 and n + i < len(w) and seq[u][n + j] == w[i + n]:
                        n += 1
                    note(u, j, k, line, i, n)
                if w[i] != "هل":
                    continue
                pos = next(
                    (
                        x
                        for x in range(i + 2, min(i + 14, len(w) - 1))
                        if w[x] == "لا" and w[x + 1].startswith("و") and len(w[x + 1]) >= 3
                    ),
                    None,
                )
                if pos is None:
                    continue
                oath[cat]["possible"] += 1
                if w[pos + 1] == "ولوح":
                    oath[cat]["lawh"] += 1
                if w[pos + 1 : pos + 3] == ("ولوح", "محفوظ"):
                    oath[cat]["lawh_mahfuz"] += 1
                if k == "BH00875" or w[pos + 1] == "ولوح" or len(examples[cat]) < 6:
                    examples[cat].append([k, line, i + 1, pos + 1, w[pos + 1]])
    order = [r for r in items if r["kind"] != "uninterrupted"]
    other = []
    for j, a in enumerate(order):
        for b in order[:j]:
            if a["family"] != b["family"]:
                continue
            same = set(a["positions"]) & set(b["positions"]) if a["pin"] == b["pin"] else set()
            other.append([a["uid"], b["uid"], len(same)])
    h = next(r["positions"] for r in order if r["pin"] == "BH00113")
    return dict(
        host=check_hosts(load(controls)["rows"], plantdir),
        coordinates=coordinates,
        repeated_families=other,
        overlaps={u: match[u] for u in seq},
        question_frame=dict(
            pattern="Within one paragraph, هل then one through twelve words then لا and a word of 3 or more letters beginning with waw. Only the first qualifying لا per هل. Proximity heuristic, includes false positives. Less than three consecutive words of literal prose reuse has no entry in the overlap scan.",
            counts=oath,
            examples=examples,
        ),
        hidden=hidden(hwp, docs["BH00113"], h),
    )


if __name__ == "__main__":
    write(analyze(sys.argv[1:3], *sys.argv[3:7]), sys.argv[7])
