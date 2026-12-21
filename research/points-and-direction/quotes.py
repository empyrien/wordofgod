"""Six-order reuse probes. Store locations and orders, not the Qur’án text."""

from collections import Counter, defaultdict
from itertools import permutations
import sys

from sources import article, save, scripture, table, works

JOIN = {"و", "ف"}
SIX = tuple("".join(z) for z in permutations("123"))
TAGS = ("equal", "openers", "list")
Q = "7.179"


def clean_piece(w, i, n):
    return (article(w[i]), *w[i + 1 : i + n])


def repeated(w, allowed=None):
    """All consecutive opener positions. Distances are in words."""
    recent = {}
    for i in range(len(w) - 1):
        head = article(w[i])
        if allowed is not None and head not in allowed:
            continue
        a, b = recent.get(head, (-100, -100))
        recent[head] = (b, i)
        if b - a <= 12 and i - b <= 12 and a >= 0:
            yield (a, b, i), tuple((head, w[n + 1]) for n in (a, b, i))


def triples(w, which=None):
    for i in range(len(w) - 2):
        if len(w[i]) < 3 or len(w[i + 1]) < 4 or len(w[i + 2]) < 4:
            continue
        if not w[i + 1].startswith("و") or not w[i + 2].startswith("و"):
            continue
        firsts = [w[i]]
        if len(w[i]) >= 4 and w[i].startswith("و"):
            firsts.append(w[i][1:])
        for first in firsts:
            if which is None or first in which:
                yield (i, i + 1, i + 2), ((first,), (w[i + 1][1:],), (w[i + 2][1:],))


def templates(verses):
    out = {k: defaultdict(set) for k in TAGS}
    for ref, w in verses.items():

        def add(tag, pos, pieces):
            if len(set(pieces)) == 3:
                out[tag][pieces].add(ref + "/" + str(pos + 1))

        for n in range(2, 9):
            for i in range(len(w) - 3 * n + 1):
                heads = [article(w[i + shift * n]) for shift in range(3)]
                if len(set(heads)) == 1:
                    add("equal", i, tuple(clean_piece(w, i + n * k, n) for k in range(3)))
        for starts, parts in repeated(w):
            add("openers", starts[0], parts)
        for starts, parts in triples(w):
            add("list", starts[0], parts)
    return out


def lookup(patterns):
    index = {k: defaultdict(list) for k in TAGS}
    rows = []
    for tag, groups in patterns.items():
        keys = {v: str(i + 1) for i, v in enumerate(sorted(set(tuple(sorted(p)) for p in groups)))}
        for frame, refs in sorted(groups.items()):
            uid = keys[tuple(sorted(frame))]
            sources = " ".join(sorted(refs))
            for order in SIX:
                obs = tuple(frame[int(k) - 1] for k in order)
                index[tag][obs].append((uid, order, sources))
            rows.append([tag, uid, len(frame[0]), sources])
    return index, rows


def equal(w, sizes):
    """Nondeterminism only at a detached conjunction between pieces."""
    for i in range(len(w) - 1):
        ns = sizes.get((article(w[i]), w[i + 1]))
        if not ns:
            continue
        for n in ns:
            if i + 3 * n > len(w):
                continue
            a = clean_piece(w, i, n)
            for j in (i + n, i + n + 1) if w[i + n] in JOIN else (i + n,):
                if j + 2 * n > len(w):
                    continue
                b = clean_piece(w, j, n)
                if a[0] != b[0] or a == b:
                    continue
                for k in (j + n, j + n + 1) if w[j + n] in JOIN else (j + n,):
                    if k + n <= len(w) and article(w[k]) == a[0]:
                        yield (i, j, k), (a, b, clean_piece(w, k, n))


def special(w, key):
    """Maximal consecutive clauses plus distinct sub-pairs. Also loose nouns."""
    by_word = {piece[1]: k for k, piece in enumerate(key, 1)}
    hits, noun = [], []
    for i, t in enumerate(w):
        core = article(t)
        if core in by_word:
            noun.append((i, str(by_word[core])))
        if i + 5 <= len(w) and core == "لهم":
            clause = clean_piece(w, i, 5)
            if clause in key:
                hits.append((i, str(key.index(clause) + 1)))
    for j, (i, ident) in enumerate(hits):
        yield "clause", ident, (i,)
        ids, pos = [ident], [i]
        for p, k in hits[j + 1 : j + 3]:
            end = pos[-1] + 5
            if k in ids or (p != end and not (p == end + 1 and w[end] in JOIN)):
                break
            ids.append(k)
            pos.append(p)
            yield ("pair" if len(pos) == 2 else "three"), "".join(ids), tuple(pos)
    for z in range(len(noun) - 2):
        pos, k = zip(*noun[z : z + 3])
        if len(set(k)) == 3 and pos[-1] - pos[0] < 35:
            yield "nouns", "".join(k), pos


def indices(index):
    sizes = defaultdict(set)
    for pieces in index["equal"]:
        sizes[pieces[0][:2]].add(len(pieces[0]))
    return (sizes, {f[0][0] for f in index["openers"]}, {f[0][0] for f in index["list"]})


def scans(w, index, params):
    sizes, heads, first = params
    for ps, obs in equal(w, sizes):
        if v := index["equal"].get(obs):
            yield "equal", ps, v, len(obs[0])
    # Ignore only standalone conjunctions in the target opener search.
    at = [i for i, t in enumerate(w) if t not in JOIN]
    for ps, obs in repeated([w[i] for i in at], heads):
        if v := index["openers"].get(obs):
            yield "openers", tuple(at[p] for p in ps), v, 2
    for ps, obs in triples(w, first):
        if v := index["list"].get(obs):
            yield "list", ps, v, 1


def validate(key, index, params):
    for order in SIX:
        for join in ([], ["و"]):
            w = list(key[int(order[0]) - 1])
            for k in order[1:]:
                w += join + list(key[int(k) - 1])
            obs = list(special(w, key))
            assert any(t == "three" and s == order for t, s, _ in obs)
            assert sum(t == "pair" for t, s, _ in obs) == 2
            actual = [
                tag
                for tag, ps, opts, n in scans(w, index, params)
                if any(o == order and Q + "/8" in refs.split() for _, o, refs in opts)
            ]
            assert set(actual) == {"equal", "openers"}, (order, actual)
    # Every oriented source template must be recovered by its own search.
    for tag in TAGS:
        for parts in index[tag]:
            if tag == "list":
                w = [parts[0][0], "و" + parts[1][0], "و" + parts[2][0]]
            else:
                w = [v for piece in parts for v in piece]
            if tag == "openers":
                # A standalone conjunction as an opener or second word
                # cannot survive deletion of standalone conjunctions.
                if any(t in JOIN for t in w):
                    continue
                # A second word identical to the opener may legally
                # occur only after the third anchor.
                if any(article(piece[1]) == piece[0] for piece in parts[:2]):
                    continue
            if tag != "list" and any(article(s[0]) != s[0] for s in parts):
                continue  # A second prefix would change the synthetic opener.
            assert any(
                t == tag and v == index[tag][parts] for t, ps, v, n in scans(w, index, params)
            ), (tag, parts)


def main(collection, extra, simple):
    verses = dict(scripture(simple))
    key = tuple(clean_piece(verses[Q], n, 5) for n in (7, 12, 17))
    groups = templates(verses)
    index, refs = lookup(groups)
    params = indices(index)
    validate(key, index, params)
    rows, focus = [], []
    record = defaultdict(Counter)
    distinct = defaultdict(set)
    for x in works(collection, extra):
        for tag, order, ps in special(x.w, key):
            focus.append([x.key, tag, order, x.refs(ps)])
        for tag, ps, opts, n in scans(x.w, index, params):
            ids = set(v[0] for v in opts)
            assert len(ids) == 1
            seen = {o for _, o, _ in opts}
            used = {s for _, o, ss in opts for s in ss.split()}
            exclude = x.key == "BH00020" or any(v.startswith(Q + "/") for v in used)
            label = "123" if "123" in seen else next(iter(seen)) if len(seen) == 1 else "ambiguous"
            for obj in ["all"] if exclude else ["all", "other"]:
                name = "/".join((tag, obj, x.author))
                record[name][label] += 1
                distinct[name, label].add(opts[0][0])
            orderrefs = " | ".join(o + " " + s for _, o, s in opts)
            rows.append((x.key, tag, x.refs(ps), n, opts[0][0], label, int(exclude), orderrefs))
    table("quotations.csv", "id kind starts width set order calibration alternatives", rows)
    table("frames.csv", "kind set width sources", refs)
    table("heart.csv", "id kind order starts", focus)
    seq = {}
    for tag in TAGS:
        for obj in ("all", "other"):
            for who in ("BB", "BH", "AB", "IT"):
                name = "/".join((tag, obj, who))
                seq[name] = {
                    k: [record[name][k], len(distinct[name, k])] for k in SIX + ("ambiguous",)
                }
    sources = {
        tag: dict(
            starts=sum(len(v) for v in groups[tag].values()),
            ordered=len(groups[tag]),
            sets=len(set(tuple(sorted(k)) for k in groups[tag])),
            oriented_targets=len(index[tag]),
        )
        for tag in TAGS
    }
    save("quotations.json", dict(source=sources, counts=seq))
    print(sources, len(rows), len(focus))


if __name__ == "__main__":
    main(*sys.argv[1:])
