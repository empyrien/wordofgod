"""Make a reader's sheet and a separate answer key with reproducible source positions.
The output folder is local. Emit only prompt materials to a reader.
"""

import sys
from hashlib import sha256
from pathlib import Path
from read_screen import generate, seqhash, load, write, positions
from read_streams import books, CODES, RULES, lang, family

SALT = "unprompted-reading-v1/"


def tag(*args):
    return sha256((SALT + "/".join(map(str, args))).encode()).hexdigest()


def genuine(paths, mode, skip):
    pool = {}
    for b in books(paths, mode):
        if family(b.k) in skip:
            continue
        for a, z in zip(b.p, b.p[1:]):
            if z - a < 28:
                continue
            c = lang(b.w[a:z])
            if c not in CODES:
                continue
            for rule in RULES:
                n = 9 if rule == "three" else 7
                code = rule + "/" + c
                key = tag(mode, "positive", code, b.k, a)
                if code in pool and pool[code][0] <= key:
                    continue
                j = a + 3 + int(key[:8], 16) % (z - a - n - 5)
                w = b.take(range(j, j + n))
                if len(set(w)) < (6 if n == 9 else 5):
                    continue
                pool[code] = (key, w, b.k, tuple(range(j, j + n)))
    return pool


def assemble(paths, report, mode, related_file):
    data = load(report)[mode]
    info, cases = generate(paths, mode)
    assert info["positions_hash"] == data["positions_hash"]
    other = load(related_file)["related"]
    check, ext = generate(paths, "related")
    assert check["positions_hash"] == other["positions_hash"]
    rows = []

    def add(name, label, pin, idx, w, group=0):
        assert len(idx) == len(w) and len(w) in (7, 9)
        rows.append(
            dict(
                screen=name,
                kind=label,
                pin=pin,
                positions=positions(idx),
                sequence=seqhash(w),
                text=" ".join(w),
                batch=group,
            )
        )

    for name, summary in data["screens"].items():
        if not summary["cases"]:
            continue
        s = cases[name]
        m = summary["main"]
        a = s[m["index"]]
        assert m["hash"] == seqhash(a.words)
        idx = a.a.idx
        add(name, "output", a.pin, idx, a.words)
        perm = sorted(range(len(idx)), key=lambda j: tag(mode, name, "shuffle", j))
        if tuple(a.words[j] for j in perm) == a.words:
            perm = perm[1:] + perm[:1]
        add(name, "same_words", a.pin, [idx[j] for j in perm], tuple(a.words[j] for j in perm), 1)
        rng = next((t for t in (4, -4, 5, -5, 3, -3) if t in a.shifted), None)
        if rng is not None:
            add(name, "near", a.pin, [i + rng for i in idx], a.shifted[rng], 1)
        p = summary["permuted"]["first"]
        b = s[p["index"]]
        perm = [i - 1 for i in p["order"]]
        add(
            name,
            "best_scrambled_search",
            b.pin,
            [b.a.idx[j] for j in perm],
            tuple(b.words[j] for j in perm),
        )
        if other["screens"][name]["cases"]:
            b = ext[name][other["screens"][name]["main"]["index"]]
            add(name, "related", b.pin, b.a.idx, b.words)
        t = summary.get("extendible")
        if t:
            b = s[t["index"]]
            if b is not a:
                add(name, "start", b.pin, b.a.idx, b.words)
            add(name, "continuation", b.pin, b.a.next, b.nxt, 1)
        # Best alternative position over the entire non-marker shifts
        # beyond either immediate neighbor of a two-word frame.
        candidates = [(j, u) for j, u in summary["shifted"].items() if abs(int(j)) >= 3]
        if candidates:
            j, u = max(candidates, key=lambda v: v[1]["summary"]["max"])
            b = s[u["index"]]
            add(
                name,
                "best_shifted_search",
                b.pin,
                [i + int(j) for i in b.a.idx],
                b.shifted[int(j)],
                1,
            )
    good = genuine(paths, mode, {family(r["pin"]) for r in rows})
    for name, (_, w, k, idx) in sorted(good.items()):
        add(name, "prose", k, idx, w)
    more = genuine(paths, "related", {family(r["pin"]) for r in rows})
    for name, (_, w, k, idx) in sorted(more.items()):
        add(name, "related_prose", k, idx, w, 1)
    for r in rows:
        # Make identity labels independent of source, score and claim.
        r["uid"] = tag(mode, "id", r["screen"], r["kind"])[:6].upper()
    assert len(set(r["uid"] for r in rows)) == len(rows)
    return rows


def make(paths, report, mode, related_file, out):
    rows = assemble(paths, report, mode, related_file)
    folder = Path(out)
    folder.mkdir(parents=True, exist_ok=True)
    write(rows, folder / "key.json")
    result = dict(mode=mode, n=len(rows), items=[])
    for group in (0, 1):
        page = sorted(
            (r for r in rows if r["batch"] == group), key=lambda r: tag("presentation", r["uid"])
        )
        text = "".join(r["uid"] + "\t" + r["text"] + "\n" for r in page)
        dest = folder / ("page" + str(group + 1) + ".tsv")
        dest.write_text(text, encoding="utf8")
        result["items"].append(
            dict(file=dest.name, n=len(page), sha256=sha256(text.encode()).hexdigest())
        )
    return result


if __name__ == "__main__":
    write(make(sys.argv[1:3], *sys.argv[3:7]), sys.argv[7])
