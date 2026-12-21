"""Create two independent sheet orders and check stored span judgments."""

from collections import Counter
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import sys
from intact_read import analyze
from intact_spans import library, load as unpack, payload
from intrusion_challenge import puzzles
from number_lookup import write
from distance_cases import digest
from read_screen import load
from shared_scan import HERE
from stride_controls import key


def omit(bits, i):
    return bits[: i - 1] + bits[i:]


def flatten(bits):
    return tuple(t for b in bits for t in b)


def prepare(paths, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    rows = []
    texts = {}
    aliases = {}
    studies = ("intact-review", "middle-review", "shared-review")
    previous = {r["sha256"] for s in studies for r in load(HERE / (s + ".json"))["rows"]}

    def add(group, case, kind, bits, drop=None, old=None, **params):
        if not bits:
            return
        kept = omit(bits, drop) if drop else bits
        plain = flatten(kept)
        uid = key("intrusion-audit", group, case, kind)[:10].upper()
        dg = digest(plain)
        code = aliases.setdefault(dg, uid)
        texts[code] = " ".join(plain)
        row = dict(
            group=group,
            case=case,
            kind=kind,
            uid=uid,
            scored_as=code,
            sha256=dg,
            count=len(plain),
            joins=list(accumulate(map(len, kept)))[:-1],
            prior_sheet=dg in previous,
            **params,
        )
        if drop is not None:
            row.update(omission=drop, bridge=drop - 1)
        if old is not None:
            assert len(old) == len(kept) - 1
            row["inherited"] = old
        rows.append(row)

    raw = unpack("shared-spans.json.gz")
    test = load(HERE / "intrusion.json")
    assert test["source"] == sha256(payload(raw)).hexdigest()
    winners = [
        (k, w)
        for k, data in test["panels"].items()
        if k[1:] in ("BH", "BB")
        for w in data["winners"]
    ]
    targets = {r["pin"] for k, r in winners}
    books = {k: w for k, w, _, _ in library(paths, targets)}
    for label, r in winners:
        pin = r["pin"]
        rec = next(q for q in raw["panels"][label]["records"] if q["pin"] == pin)
        index = next(g for g in rec["groups"] if g["tag"] == r["tag"])
        pos = index["spans"]
        seq = [books[pin][a:b] for a, b in pos]
        assert sha256(payload(seq)).hexdigest() == index["digest"]
        j = r["first"] - 1
        seven = seq[j : j + 7]
        assert r["spans"] == [[a + 1, b] for a, b in pos[j : j + 7]]
        add(label, pin, "full", seven)
        for kind, d in (("reading", r["omit"]), ("alternative", r["alternative"])):
            h = r["scores"][d - 2]
            assert (
                h["omit"] == d
                and sha256(payload(flatten(omit(seven, d)))).hexdigest() == h["digest"]
            )
            add(label, pin, kind, seven, d, h["inherited"], eligible=h["eligible"])
        add(label, pin, "next", seq[j + 7 : j + 13])

    counts = Counter()
    for m, seven, scores, eligible, old in puzzles(paths):
        tag = m["language"] + "-" + ("source" if m["kind"] == "source" else "composed")
        counts[tag] += 1
        if counts[tag] > 3:
            continue
        add(tag, m["id"], "positive", seven, 4, synthetic=m["synthetic"])
        choices = sorted(range(2, 7), key=lambda d: (not eligible[d - 2], -scores[d - 2], d))
        alt = next(
            (d for d in choices if flatten(omit(seven, d)) != flatten(omit(seven, 4))), None
        )
        assert alt is not None
        add(
            tag,
            m["id"],
            "permuted",
            seven,
            alt,
            synthetic=m["synthetic"],
            eligible=eligible[alt - 2],
        )
    assert len(counts) == 4 and set(counts.values()) == {12}
    assert len(rows) == len({r["uid"] for r in rows})
    sheets = {}
    for u in "ab":
        ids = sorted(texts, key=lambda t: key("intrusion-shuffle", u, t))
        data = "".join(v + "\t" + texts[v] + "\n" for v in ids).encode()
        (folder / (u + ".tsv")).write_bytes(data)
        sheets[u] = sha256(data).hexdigest()
    return dict(sheet=sheets, distinct=len(texts), total=len(rows), rows=rows)


def judge(folder, manifest, old=None):
    result = analyze(folder, manifest, None if old is None else old["base"])
    packet = load(manifest)
    combined = {}
    checks = []
    for r, d in zip(packet["rows"], result["details"]):
        assert r["uid"] == d["uid"]
        c = combined.setdefault(r["kind"], Counter())
        c.update(
            n=1,
            span_any=int(bool(d["overlap"])),
            span3=int(len(d["overlap"]) >= 3),
            complete=int(len(r["joins"]) == (6 if r["kind"] == "full" else 5)),
        )
        if "bridge" not in r:
            continue
        bridge = r["bridge"] - 1
        joins = r["joins"]
        mask = [
            j in d["overlap"] and not prev
            for j, prev in zip(joins, r.get("inherited", [False] * len(joins)))
        ]
        assert len(mask) == 5
        success = any(all(mask[i : i + 3]) and i <= bridge < i + 3 for i in range(3))
        c.update(bridge=int(mask[bridge]), span3_with_bridge=int(success))
        checks.append(
            dict(
                uid=r["uid"],
                case=r["case"],
                kind=r["kind"],
                mask=mask,
                bridge=bridge + 1,
                span3_with_bridge=success,
            )
        )
    out = dict(base=result, totals=combined, checks=checks)
    if old is not None:
        assert old == out
    return out


if __name__ == "__main__":
    if sys.argv[1] == "--check":
        judge(*sys.argv[2:4], load(sys.argv[4]))
    elif sys.argv[1] == "--rate":
        write(judge(*sys.argv[2:4]), sys.argv[4])
    else:
        write(prepare(sys.argv[1:4], sys.argv[4]), sys.argv[5])
