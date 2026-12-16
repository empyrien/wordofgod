"""Three-way paired masked reading. Only one presentation of a case on any sheet."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
from stage import read
from circle_text import conjunctions
from stride_controls import key
from distance_cases import digest
from intact_spans import load as unpack
from read_screen import load
from leave_alone import L, flat, decision
from whole_order import after, NEW
from number_lookup import write

HERE = Path(__file__).resolve().parent
VERSIONS = ("source", "swapped", "lost")
LABELS = (("cobalt", "gold"), ("umber", "indigo"), ("pine", "cloud"))


def controls():
    q = load(HERE / "whole-order.json")
    data = unpack("whole-details.json.gz")
    selected = []
    extra = {}
    for c in L:
        bounds = q["bounds"][c + "3"]
        keep = []
        used = []
        for d in data:
            if d["language"] != c:
                continue
            m = d["parts"]["3"]
            x = m["scores"]["neighbor"]
            pos, _ = decision(x["gain"], bounds["gain"])
            if after(x) > bounds["sum"] and pos in (d["swap"], d["swap"] + 1):
                keep.append((d, pos))
            else:
                used.append(d)
        assert (
            len(keep)
            == q["panels"][c + "3"]["transfer"]["cases"]["neighbor"]["joint_either_moved"]
        )
        assert len(keep) >= 12
        selected.extend(keep[:12])
        extra[c] = sorted(used, key=lambda u: key("keep-fill", u["pin"]))[:12]
    return selected, extra


def sentences(d, w):
    seven = [w[j : j + 3] for j in range(0, 21, 3)]
    s = d["swap"] - 1
    exchange = seven.copy()
    exchange[s], exchange[s + 1] = exchange[s + 1], exchange[s]
    for name, bits in (("neighbor", exchange), ("intact", seven)):
        assert digest(flat(bits)) == d["parts"]["3"]["sha256"][NEW.index(name)]
    return seven, exchange


def material(cache):
    selected, extras = controls()
    all_docs = [d for d, _ in selected] + [d for rows in extras.values() for d in rows]
    ids = {(d["pin"], d["local"][0]): d["local"][1] - 1 for d in all_docs}
    out = {}
    for k, i, t in read(cache):
        if (k, i) in ids:
            j = ids[(k, i)]
            out[k] = tuple(conjunctions(t).split()[j : j + 21])
    assert len(out) == len(all_docs) == 48
    return selected, extras, out


def sections(cache):
    selected, extra, text = material(cache)
    for panel, labels in enumerate(LABELS):
        for i, (d, pos) in enumerate(selected):
            k = d["pin"]
            s = d["swap"]
            # s is the first of the swapped pair, counted from 1.
            # Omitting position s removes the original s+1 and vice versa.
            missing = 2 * s + 1 - pos
            original, alt = sentences(d, text[k])
            lost = alt[: pos - 1] + alt[pos:]
            assert lost == original[: missing - 1] + original[missing:]
            j = (i + panel) % 3
            seq = [original, alt, lost][j]
            lo = 3 * (s - 2) + 1
            hi = 3 * (s + 2 - (j == 2))
            gap = (missing - 1) * 3 if j == 2 else s * 3
            assert 1 <= lo <= gap < hi <= len(flat(seq))
            yield labels, d, VERSIONS[j], seq, [lo, hi], gap, missing
        for c in L:
            for j in range(4):
                d = extra[c][panel * 4 + j]
                k = d["pin"]
                src, _ = sentences(d, text[k])
                seq = src[: 6 + j // 2]
                if j % 2:
                    seq = [
                        seq[i]
                        for i in sorted(range(len(seq)), key=lambda i: key("keep-shuffle", k, i))
                    ]
                name = "filler_shuffle" if j % 2 else "filler_plain"
                yield labels, d, name, seq, [7, 12], 9, None


def prepare(cache, folder):
    dest = Path(folder)
    dest.mkdir(parents=True, exist_ok=True)
    manifest = []
    sheets = {k: {} for x in LABELS for k in x}
    for labels, d, kind, seq, region, gap, missing in sections(cache):
        w = flat(seq)
        k = d["pin"]
        uid = key("keep-view", kind, k)[:10].upper()
        for label in labels:
            sheets[label][uid] = " ".join(w)
        manifest.append(
            dict(
                uid=uid,
                case=k,
                word=d["word"],
                language=d["language"],
                kind=kind,
                labels=labels,
                n=len(w),
                sha256=digest(w),
                need=region,
                bridge=gap,
                swap=d["swap"],
                missing_original=missing,
            )
        )
    checks = {}
    for label, rows in sheets.items():
        assert len(rows) == 32 and len(set(rows.values())) == 32
        raw = "".join(
            uid + "\t" + rows[uid] + "\n"
            for uid in sorted(rows, key=lambda u: key("keep-order", label, u))
        ).encode()
        checks[label] = sha256(raw).hexdigest()
        (dest / (label + ".tsv")).write_bytes(raw)
    assert len({r["uid"] for r in manifest}) == len(manifest) == 96
    for pin, n in Counter(r["case"] for r in manifest if r["kind"] in VERSIONS).items():
        a = [r for r in manifest if r["case"] == pin]
        assert n == 3 and {r["kind"] for r in a} == set(VERSIONS)
        assert len({z for r in a for z in r["labels"]}) == 6
    return dict(sheets=checks, rows=manifest)


def evaluate(folder, m, prior=None):
    dest = Path(folder)
    rows = load(m)
    votes = {}
    for label, h in rows["sheets"].items():
        raw = (dest / (label + ".tsv")).read_bytes()
        assert sha256(raw).hexdigest() == h
        ids = dict(row.split("\t") for row in raw.decode().splitlines())
        if prior is None:
            v = {}
            for line in (dest / (label + "-votes.tsv")).read_text().splitlines():
                uid, q, st, en, gloss, notes = line.split("\t")
                assert uid not in v
                v[uid] = dict(q=int(q), start=int(st), end=int(en), reading=gloss, roles=notes)
            assert list(v) == list(ids)
        else:
            v = prior["votes"][label]
        assert set(v) == set(ids) == {r["uid"] for r in rows["rows"] if label in r["labels"]}
        for uid, g in v.items():
            words = ids[uid].split()
            match = next(r for r in rows["rows"] if r["uid"] == uid)
            assert match["sha256"] == digest(words)
            assert g["q"] in range(4)
            if g["q"] < 2:
                assert g["start"] == g["end"] == 0
            else:
                assert 1 <= g["start"] < g["end"] <= len(words)
        votes[label] = v
    details = []
    summary = {}
    for row in rows["rows"]:
        uid = row["uid"]
        a, b = [votes[z][uid] for z in row["labels"]]
        l = max(a["start"], b["start"])
        r = min(a["end"], b["end"])
        cover = bool(l and l <= row["need"][0] and r >= row["need"][1])
        crosses = bool(l and l <= row["bridge"] < r)
        assert not cover or crosses
        details.append(
            dict(
                uid=uid,
                pin=row["case"],
                kind=row["kind"],
                overlap=[l, r] if l < r else None,
                cover=cover,
                bridge=crosses,
            )
        )
        for code in (row["language"], "all"):
            summary.setdefault(code, {}).setdefault(row["kind"], Counter()).update(
                n=1, cover=int(cover), bridge=int(crosses), any=int(l < r)
            )
    result = dict(votes=votes, summary=summary, details=details)
    if prior is not None:
        assert result == prior
    return result


if __name__ == "__main__":
    if sys.argv[1] == "--check":
        evaluate(*sys.argv[2:4], load(sys.argv[4]))
    elif sys.argv[1] == "--rate":
        write(evaluate(*sys.argv[2:4]), sys.argv[4])
    else:
        write(prepare(*sys.argv[1:3]), sys.argv[3])
