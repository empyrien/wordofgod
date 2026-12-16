"""Test sensitivity to open boundaries and subtler transpositions. See edges-plan.md."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from hashlib import sha256
import sys
from stride_model import CUE, study
from stride_controls import key
from read_screen import load
from number_lookup import write
from read_ratings import vote, describe


def tag(x):
    s = x.startswith("و")
    return s, x[int(s) :].startswith("ال")


def change(uid, words):
    variants = defaultdict(list)
    for x, y in combinations(range(15), 2):
        a, b = words[x], words[y]
        if a == b:
            continue
        level = 3 if a in CUE or b in CUE else 2 if y - x < 3 else 1 if tag(a) != tag(b) else 0
        variants[level].append((key("near-swap", uid, x, y), x, y))
    n = min(variants)
    _, i, j = min(variants[n])
    return i, j, n


def prepare(cache, ratings, out):
    inp = load(ratings)["rows"]
    by = defaultdict(list)
    for r in inp:
        if r["kind"] in ("primary", "other_raw", "uninterrupted"):
            by["ordinary" if r["kind"] == "uninterrupted" else "seven"].append(r)
    wanted = {r["pin"] for grp in by.values() for r in grp}
    books = {b.k: b for b in study(cache) if b.k in wanted}
    rows = []
    for kind, records in by.items():
        for index, r in enumerate(sorted(records, key=lambda q: key("edges-assign", q["uid"]))):
            u = r["uid"]
            book = books[r["pin"]]
            gap = 1 if kind == "ordinary" else 7
            mid = [i - 1 for i in r["positions"]]
            assert mid == list(range(mid[0], mid[-1] + 1, gap))
            L = [mid[0] - gap * h for h in range(5, 0, -1) if mid[0] >= gap * h]
            R = [mid[-1] + gap * h for h in range(1, 6) if mid[-1] + gap * h < len(book.w)]
            i, j, level = change(u, book.take(mid))
            for swap in (0, 1):
                ids = mid.copy()
                if swap:
                    ids[i], ids[j] = ids[j], ids[i]
                a, b, c = [" ".join(book.take(z)) for z in (L, ids, R)]
                if not swap:
                    assert sha256(b.encode()).hexdigest() == r["digest"]
                text = f"{a} [ {b} ] {c}".strip()
                rows.append(
                    dict(
                        uid=key("edges-label", u, swap)[:8].upper(),
                        origin=u,
                        pin=book.k,
                        line_start=book.at(mid[0]),
                        line_end=book.at(mid[-1]),
                        previous=r["both_ge2"],
                        kind=kind + ("/swap" if swap else "/intact"),
                        page=(index + swap) % 2 + 1,
                        positions=[x + 1 for x in L + ids + R],
                        left=len(L),
                        right=len(R),
                        moved=[i + 1, j + 1] if swap else [],
                        relaxation=level if swap else None,
                        digest=sha256(text.encode()).hexdigest(),
                        text=text,
                    )
                )
    assert len(rows) == 60 == len(set(r["uid"] for r in rows))
    root = Path(out)
    root.mkdir(exist_ok=True, parents=True)
    write(rows, root / "key.json")
    pages = []
    for page in (1, 2):
        cases = sorted(
            [r for r in rows if r["page"] == page], key=lambda r: key("edges-sort", r["uid"])
        )
        assert len(cases) == len(set(r["origin"] for r in cases)) == 30
        s = "".join(r["uid"] + "\t" + r["text"] + "\n" for r in cases)
        (root / f"page{page}.tsv").write_text(s, encoding="utf8")
        pages.append(
            dict(sha256=sha256(s.encode()).hexdigest(), types=Counter(q["kind"] for q in cases))
        )
    return dict(
        pages=pages,
        exterior=Counter(str(r["left"]) + "+" + str(r["right"]) for r in rows if not r["moved"]),
        swap_constraints=Counter(str(r["relaxation"]) for r in rows if r["moved"]),
    )


def verify(folder, packet, res):
    d = Path(folder)
    data = load(d / "key.json")
    assert len(data) == len(res["rows"]) == 60
    for page, p in enumerate(load(packet)["pages"], 1):
        s = (d / f"page{page}.tsv").read_text()
        assert p["sha256"] == sha256(s.encode()).hexdigest()
        idx = dict(r.split("\t") for r in s.splitlines())
        assert len(idx) == 30 and set(idx) == {r["uid"] for r in data if r["page"] == page}
        for item in data:
            if item["page"] == page:
                assert idx[item["uid"]] == item["text"]
    for row, r in zip(res["rows"], data):
        assert {k: v for k, v in row.items() if k not in ("readings", "both_ge2")} == {
            k: v for k, v in r.items() if k != "text"
        }
        assert len(row["readings"]) == 2
        assert row["both_ge2"] == all(v["rating"] >= 2 for v in row["readings"])
    assert res["summary"] == describe(res["rows"])
    return res


def rate(folder, packet):
    d = Path(folder)
    rows = []
    items = load(d / "key.json")
    readers = {p: [vote(d / f"{a}{p}.tsv") for a in ("a", "b")] for p in (1, 2)}
    for p, rs in readers.items():
        assert all(set(r) == {t["uid"] for t in items if t["page"] == p} for r in rs)
    for q in items:
        rid = q["uid"]
        votes = [s[rid] for s in readers[q["page"]]]
        rows.append(
            dict(
                **{k: v for k, v in q.items() if k != "text"},
                readings=votes,
                both_ge2=all(t["rating"] >= 2 for t in votes),
            )
        )
    return verify(
        folder,
        packet,
        dict(
            model="gpt-6.2-sol",
            sessions=4,
            summary=describe(rows),
            note="New masked AI sessions. Interpret brackets as a mark of the 15 words under review. Five additional words are shown at each edge when present. Readings are unedited observations and may be wrong. The previous rating is for the unextended, unswapped item.",
            rows=rows,
        ),
    )


if __name__ == "__main__":
    if sys.argv[1] == "--check":
        verify(sys.argv[2], sys.argv[3], load(sys.argv[4]))
    elif sys.argv[1] == "--rate":
        write(rate(*sys.argv[2:4]), sys.argv[4])
    else:
        write(prepare(*sys.argv[1:4]), sys.argv[4])
