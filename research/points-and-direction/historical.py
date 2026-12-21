"""Historical controls. Retain the OpenITI PageV...P... label after a page.
One volume at a time, with no links across volumes or between texts."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import re
import sys

from sources import HERE, pack, inv, table, save

PAGE = re.compile(r"PageV([^P\s]{1,4})P([0-9]+)")


def pages(folder):
    for code, meta in json.loads((HERE / "earlier.json").read_text()).items():
        path = Path(folder) / meta["url"].rsplit("/", 1)[1]
        raw = path.read_bytes()
        assert sha256(raw).hexdigest() == meta["sha256"]
        text = raw.decode().split("#META#Header#End#", 1)[1]
        del raw
        start = 0
        seen = Counter()
        for m in PAGE.finditer(text):
            volume, page = m.groups()
            seen[volume, page] += 1
            key = page if seen[volume, page] == 1 else page + "_" + str(seen[volume, page])
            if val := inv.normalize(text[start : m.start()]):
                yield code + "v" + volume, key, val
            start = m.end()
        if val := inv.normalize(text[start:]):
            yield code + "v" + volume, "end", val


def older(folder):
    for tag, rows in groupby(pages(folder), key=lambda z: z[0]):
        yield pack(tag, ((n, s) for _, n, s in rows))


def main(folder, simple):
    from sources import scripture
    from acts import AR, PLAIN, threes
    from chain import hits, links, following
    from directions import DOT, frames
    from echo import events, titles, shortest
    from quotes import clean_piece, special
    from origin import FIXED, BROAD, bouts
    from amounts import NUMWORD, EXPLICIT

    sources = dict(scripture(simple))
    key = tuple(clean_piece(sources["7.179"], i, 5) for i in (7, 12, 17))
    size = defaultdict(Counter)
    trig, triple, order, signs, blocks, abj, measures = [], [], [], [], [], [], []
    for x in older(folder):
        who = x.key.split("v")[0]
        w = x.w
        size[who]["volumes"] += 1
        size[who]["words"] += len(w)
        for kind, vocab in (("bare", PLAIN), ("rivers", AR)):
            items = [(i, vocab[t]) for i, t in enumerate(w) if t in vocab]
            if kind == "rivers":
                triple.extend(threes(x, items))
            for seq, ps in frames(items, 4, 80):
                if len(set(seq)) == 4:
                    order.append([x.key, kind, seq, x.refs(ps), " ".join(w[i] for i in ps)])
        for kind, vocab in (("bare_motion", FIXED), ("broad_motion", BROAD)):
            items = [(i, vocab[t]) for i, t in enumerate(w) if t in vocab]
            for ps, seq, adj in bouts(items):
                if adj:
                    order.append([x.key, kind, seq, x.refs(ps), " ".join(w[i] for i in ps)])
        for kind, seq, ps in special(w, key):
            if kind != "clause":
                order.append([x.key, kind, seq, x.refs(ps), ""])
        for seq, ps in links(hits(w)):
            blocks.append([x.key, seq, x.refs(ps), " ".join(w[i] for i in ps), *following(w, ps[-1])])
        e = events(w)
        es = [(i, k) for i, k in e if k != "P" or DOT.fullmatch(w[i])]
        for kind, ee in (("loose", e), ("whole", es)):
            for pattern in ("PGRHS", "PGR@HS"):
                fit = shortest(ee, pattern)
                if fit:
                    length, a, b, terms = fit
                    trig.append([x.key, kind, pattern, length, x.loc(a), x.loc(b)])
        for seq, ps in titles(w):
            fit = shortest(es, "PGRHS", (ps[0], ps[-1]))
            signs.append([x.key, seq, x.refs(ps), fit[0] if fit else ""])
        # Strong explicit operations are rare. Index the broader
        # numerical neighborhoods first and then read them.
        arith = {t for t in set(w) if any(s in t for s in ("ابجد", "حساب", "جمل", "قيم", "عدد"))}
        for i, t in enumerate(w):
            if t in ("ماء", "الماء", "والماء", "وماء"):
                lo = max(i - 20, 0)
                rng = range(lo, min(i + 21, len(w)))
                forty = [j for j in rng if NUMWORD.get(w[j]) == 40]
                labels = [j for j in rng if w[j] in arith]
                if forty and labels:
                    abj.append([x.key, x.loc(i), x.refs(forty), x.refs(labels)])
        nums = [(i, NUMWORD[t]) for i, t in enumerate(w) if NUMWORD.get(t) in (20, 50, 1000)]
        for p, (i, n) in enumerate(nums):
            if n not in (20, 50):
                continue
            pts = [(i, n)]
            for j, v in nums[p + 1 :]:
                if j - i > 100:
                    break
                pts.append((j, v))
            if not any(v == 70 - n for j, v in pts):
                continue
            lo, hi = max(0, i - 100), min(len(w), pts[-1][0] + 101)
            op = [j for j in range(lo, hi) if EXPLICIT.search(w[j])]
            if op and any(NUMWORD.get(t) == 1000 for t in w[lo:hi]):
                measures.append([x.key, x.loc(i), x.refs(j for j, v in pts), x.refs(op)])
    table("historical-orders.csv", "id kind order positions words", order)
    table(
        "historical-three.csv",
        "id missing order positions rivers min adjacent preceding word h1 h0 terms",
        triple,
    )
    table("historical-chain.csv", "id order positions words letters consecutive_kn any_kn", blocks)
    table("historical-analogies.csv", "id check pattern width start end", trig)
    table("historical-titles.csv", "id order positions width", signs)
    table("historical-water.csv", "id position forty terms", abj)
    table("historical-operands.csv", "id position operands operations", measures)
    save(
        "historical.json",
        dict(
            collection=size,
            orders={k: Counter(a[2] for a in order if a[1] == k) for k in {a[1] for a in order}},
        ),
    )
    print(size, len(order), len(triple), len(trig), len(signs), len(blocks), len(measures), len(abj))


if __name__ == "__main__":
    main(*sys.argv[1:])
