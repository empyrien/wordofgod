"""Check the surprising readings against the grammatical and source alternatives."""

from collections import defaultdict, Counter
from hmac import compare_digest
from itertools import product, permutations
from pathlib import Path
import sys
from hashlib import sha256
from read_streams import Book, all_docs, part, train, family, triple
from read_screen import summarize, seqhash, load, write, score, positions
from circle_text import quran

ROW = (1221, 1228, 1235)
NAME_POS = 28544
SIDE = {"AB": (0, 1, 2), "AD": (0, 4, 2), "CB": (3, 1, 2), "CD": (3, 4, 2)}
ACTUAL = ("AD",) * 3
IDENT = (0, 1, 2)
HUB = ("يا", "ذا")


def make(rows, choices=ACTUAL, order=IDENT):
    return tuple(rows[j] + i for j in order for i in SIDE[choices[j]])


def variants(b, m):
    for choices in product(SIDE, repeat=3):
        for order in permutations(range(3)):
            idx = make(ROW, choices, order)
            u = b.take(idx)
            yield choices, order, u, score(m, u)


def tail(vals, x):
    return dict(
        n=len(vals),
        ge=sum(a >= x for a in vals),
        eq=sum(a == x for a in vals),
        min=min(vals),
        max=max(vals),
        score=x,
    )


def sequence_runs(b):
    w = b.w
    idx = defaultdict(list)
    for a, z in zip(b.p, b.p[1:]):
        for i in range(a, z - 1):
            idx[(w[i], w[i + 1])].append(i)
    for k, g in idx.items():
        first = None
        for j, (i, z) in enumerate(zip(g, g[1:])):
            if z == i + 7:
                if first is None:
                    first = j
            if z != i + 7 or j == len(g) - 2:
                if first is not None:
                    stop = j + int(z == i + 7)
                    if stop - first >= 3:
                        yield k, tuple(g[first : stop + 1])
                    first = None


def samples(book, docs):
    r = {}
    for ch in SIDE:
        r["uniform_" + ch] = (book, make(ROW, (ch,) * 3))
    r["row_order"] = (book, make(ROW, ACTUAL, (1, 2, 0)))
    r["surface"] = (book, tuple(range(ROW[1] - 2, ROW[1] + 7)))
    b = docs["BB00272"]
    i = next(i for i in range(len(b.w) - 3) if b.w[i : i + 3] == ["ولك", "القوة", "والارتفاع"])
    r["parallel"] = (b, tuple(range(i - 3, i + 6)))
    b = docs["AB00778"]
    r["uninterrupted"] = (b, tuple(range(243, 252)))
    r["swap"] = (book, make(ROW, ACTUAL, (2, 1, 0)))
    return r


def write_packet(examples, folder):
    root = Path(folder)
    root.mkdir(parents=True, exist_ok=True)
    key = []
    for k, (b, v) in examples.items():
        words = b.take(v)
        key.append(
            dict(
                uid=seqhash(("grammar-v1", k))[:6].upper(),
                pin=b.k,
                positions=positions(v),
                text=" ".join(words),
                kind=k,
            )
        )
    order = sorted(key, key=lambda r: sha256(("sort/" + r["uid"]).encode()).hexdigest())
    assert len(set(r["uid"] for r in key)) == len(key)
    s = "".join(r["uid"] + "\t" + r["text"] + "\n" for r in order)
    (root / "page.tsv").write_text(s, encoding="utf8")
    write(key, root / "key.json")
    return dict(n=len(order), sha256=sha256(s.encode()).hexdigest())


def groups_book(paths):
    return {
        k: Book(k, p)
        for k, p in all_docs(*paths)
        if k in ("BB00024", "BB00272", "AB00778", "BB00011")
    }


def alternative_hits(seq, paths, example):
    # Index all distinct candidate n-grams once. Report occurrences by stage
    # and author, never interpreting two copies of one work as independent.
    targets = defaultdict(set)
    for _, _, u, _ in seq:
        for a in range(9):
            for z in range(a + 2, 10):
                targets[u[a : a + 2]].add(u[a:z])
    hits = defaultdict(list)
    runs = defaultdict(Counter)
    long = {}
    prayer = []
    for k, p in all_docs(*paths):
        phase = part(k)
        if phase in ("excluded", "repeat"):
            continue
        b = Book(k, p)
        w = b.w
        side = (
            "self"
            if k == "BB00024"
            else "same_group"
            if family(k) == family(example.k)
            else "parallel"
            if k == "BB00272"
            else phase + "_" + k[:2]
        )
        starts = dict(zip(b.p, b.lines))
        for i, pair in enumerate(zip(w, w[1:])):
            if pair not in targets:
                continue
            for z in range(2, 10):
                x = tuple(w[i : i + z])
                if len(x) != z or x not in targets[pair]:
                    break
                matches = hits[x]
                pos = b.at(i)
                matches.append((side, k, pos[0], pos[1], int(i in starts)))
        if k.startswith("AB"):
            continue
        for key, ix in sequence_runs(b):
            n = len(ix) - 1
            typ = k[:2]
            words = [w[i + 2 : i + 7] for i in ix[:-1]]
            # All intervals are exactly five. Count the same conjunction shell separately.
            literal = key == HUB
            for label, ok in (
                ("any", True),
                ("distinct", len(set(b.take(triple(ix[:4])))) >= 6),
                ("ya_dha", literal),
                (
                    "shell",
                    literal
                    and all(
                        r[2] == "ولك"
                        and r[0].startswith("ال")
                        and r[1].startswith("وال")
                        and r[3].startswith("ال")
                        and r[4].startswith("وال")
                        for r in words
                    ),
                ),
            ):
                if not ok:
                    continue
                nm = typ + "_" + label
                runs[nm][n] += 1
                if nm not in long or n > long[nm]["n"]:
                    long[nm] = dict(pin=k, paragraph=b.at(ix[0])[0], first=ix[0] + 1, n=n)
            if literal:
                prayer.append(
                    dict(pin=k, coordinates=positions(ix), central=[u[2] for u in words])
                )

    def info(u):
        ht = hits[u]
        return dict(
            occurrences=len(ht),
            works=len(set(a[1] for a in ht)),
            families=len(set(family(a[1]) for a in ht)),
            starts=sum(a[-1] for a in ht),
            sources=dict(Counter(a[0] for a in ht)),
            examples=ht[:6],
        )

    data = {}
    for ch in SIDE:
        u = example.take(make(ROW, (ch,) * 3))
        pieces = []
        for n in range(2, 10):
            for i in range(10 - n):
                token = u[i : i + n]
                if n == 2 or hits[token]:
                    pieces.append(dict(where=i + 1, n=n, **info(token)))
        data[ch] = pieces

    def longest(u):
        return max(
            (n for n in range(2, 10) for i in range(10 - n) if hits[u[i : i + n]]), default=1
        )

    return dict(
        pieces=data,
        max_seen=dict(Counter(longest(u) for _, _, u, _ in seq)),
        distinct_targets=sum(len(s) for s in targets.values()),
        runs=runs,
        longest=long,
        ya_dha=prayer,
    )


def source_context(book):
    v = ROW[0] - 2
    i = [j for j in range(v, len(book.w) - 1) if tuple(book.w[j : j + 2]) == HUB]
    assert i[:4] == [x - 2 for x in ROW] + [ROW[-1] + 5]
    out = []
    for u, q in zip(i[:8], i[1:9]):
        t = triple([u, q])
        out.append(
            dict(
                first=u + 3,
                length=q - u - 2,
                coordinates=positions(t),
                reading=book.take(t),
                within5=tuple(book.w[u + 2 : u + 7]) if q - u == 7 else None,
            )
        )
        if not t:
            break
    return out


def names(b, qpath, paths):
    # Descriptive recovery of Q 59.23, plus neighbouring material.
    n = NAME_POS
    refs = quran(qpath, "simple")
    core = tuple(refs["59.23"][7:15])
    assert core == tuple("الملك القدوس السلام المؤمن المهيمن العزيز الجبار المتكبر".split())
    row = tuple(n + 7 * i for i in range(8))
    assert b.take(row) == core
    assert all(b.w[j + 1 : j + 7] == "وحدك لا اله الا انت وانت".split() for j in row)
    total = tuple(n + 7 * i for i in range(-3, 13))
    assert all(b.w[j + 1 : j + 7] == "وحدك لا اله الا انت وانت".split() for j in total[:-1])
    long = b.take(total)
    bank = load(Path(__file__).with_name("names-lists.json"))
    lists = {}
    for k, r in bank.items():
        keys = [v[0] for v in r["normalized"]]
        indices = []
        for w in long:
            h = sha256(w.encode()).hexdigest()
            indices.append(keys.index(h) + 1 if h in keys else None)
        lists[k] = dict(source=r["source"], positions=indices)
    # Restrict source coverage to a paragraph. Use every stage here since
    # the original trial is over. List model-training coverage separately.
    targets = [core, core[:7], core[1:], long[:11], long]
    freq = {n: Counter() for n in range(len(targets))}
    loc = {n: [] for n in range(len(targets))}
    pair = Counter()
    pairs = set(zip(core, core[1:]))
    starts = {t[0] for t in targets}
    for k, ps in all_docs(*paths):
        for i, p in ps:
            for j, t in enumerate(p):
                if t not in starts:
                    continue
                for l, a in enumerate(targets):
                    if p[j : j + len(a)] == a:
                        freq[l][part(k) + "_" + k[:2]] += 1
                        if len(loc[l]) < 6:
                            loc[l].append((k, i, j + 1))
            if part(k) == "train":
                for v in zip(p, p[1:]):
                    if v in pairs:
                        pair[v] += 1
    return dict(
        positions=positions(total),
        words=long,
        at=[b.at(t) for t in total],
        frame=b.w[n + 1 : n + 7],
        reference_59_23=core,
        lists=lists,
        literal=[dict(n=len(a), groups=freq[i], here=loc[i]) for i, a in enumerate(targets)],
        all_training_pair_counts=[pair[u] for u in zip(core, core[1:])],
    )


def run(paths, qpath, folder):
    docs = groups_book(paths)
    b = docs["BB00024"]
    model = train(paths)[0]["ar"]
    seq = list(variants(b, model))
    assert len(seq) == 384
    obs = b.take(make(ROW))
    data = load(Path(__file__).with_name("read-scores.json"))
    assert compare_digest(seqhash(obs), data["explore"]["screens"]["three/ar"]["main"]["hash"])
    score0 = score(model, obs)
    vals = {
        n: tail([v for t, p, u, v in seq if pred(t, p)], score0)
        for n, pred in (
            ("uniform", lambda t, p: len(set(t)) == 1 and p == IDENT),
            ("same_order", lambda t, p: p == IDENT),
            ("other_rows", lambda t, p: t == ACTUAL),
            ("all", lambda t, p: True),
        )
    }
    by_ty = {ch: summarize(model, b.take(make(ROW, (ch,) * 3))) for ch in SIDE}
    packet = write_packet(samples(b, docs), folder)
    return dict(
        note="Exploratory grammatical alternatives. All six row permutations and two times two slot choices within each of three rows. A and C are the two plain nouns, B and D have an initial conjunction. One-based coordinates. Contiguous reuse counts include cross-paragraph spans. Starts are paragraph starts. Ties included.",
        estimates=vals,
        distinct=len({u for _, _, u, v in seq}),
        types=by_ty,
        context=source_context(b),
        controls=packet,
        literary=alternative_hits(seq, paths, b),
        names=names(docs["BB00011"], qpath, paths),
    )


if __name__ == "__main__":
    write(run(sys.argv[1:3], *sys.argv[3:5]), sys.argv[5])
