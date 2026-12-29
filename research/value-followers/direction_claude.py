"""Word-order evidence for one language in Arabic script (Python 3.12 stdlib, no I/O).

make_direction(paragraphs) returns D with D(x, y) == -D(y, x) and -1 <= D <= 1.
D is 2P - 1, where P estimates how often neighbouring words x and y stand in the
order "x y". Over all orderings of a fixed bag of words the scores cancel to zero,
so vocabulary alone cannot earn a sentence a positive expected total.
"""

from array import array
from collections import Counter
from collections.abc import Callable, Iterable
from functools import lru_cache
from math import exp, log, sumprod, tanh

_SLOTS = 134_217_689                # prime below 2**27: a 16 MiB bitmap of contexts
_LOW = (1 << 20) - 1
_ANCHORS, _OPEN = 40, 24            # commonest words as own classes; learned classes
_CORE, _RICH = 8_000, 50_000        # words that train classes; words with own profiles
_AFFIX = 4                          # longest prefix or suffix considered
_START = ((0.0, 0.5, 0.5, 0.25),    # initial weights for a pair never met,
          (0.7, 0.35, 0.35, 0.15))  # and for a pair met in at least one order


def _encode(paragraphs):
    """Return words by falling frequency, the number that recur, and integer rows.

    Ids are frequency ranks from 1; 0 pads both paragraph edges. A paragraph
    repeated word for word is kept once.
    """
    if isinstance(paragraphs, (str, bytes)):
        raise TypeError("paragraphs must be an iterable of strings, not one string")
    first, rows, known = {}, [], set()
    for text in paragraphs:
        row = array("i", [first.setdefault(w, len(first) + 1) for w in text.split()])
        image = row.tobytes()
        if len(row) > 1 and image not in known:
            known.add(image)
            rows.append(row)
    freq = Counter()
    for row in rows:
        freq.update(row)
    words = sorted(first, key=lambda w: (-freq[first[w]], w))
    rank = array("i", [0]) * (len(words) + 1)
    for r, w in enumerate(words, 1):
        rank[first[w]] = r
    rows = [array("i", [0, *(rank[i] for i in row), 0]) for row in rows]
    return words, sum(n > 1 for n in freq.values()), rows


def _joins(row, size):
    """Yield each neighbouring pair as (key, left-context slot, right-context slot)."""
    for left, x, y, right in zip(row, row[1:], row[2:], row[3:]):
        if x != y:
            key = x * size + y
            yield (key, (key * size + left) * 2 % _SLOTS,
                   ((key * size + right) * 2 + 1) % _SLOTS)


def _marked(bits, slot):
    return bits[slot >> 3] >> (slot & 7) & 1


def _learn(rows, size, bits, tally):
    """Tally distinct left contexts, right contexts and paragraphs of each ordered pair."""
    for row in rows:
        here = set()
        for key, a, b in _joins(row, size):
            gain = 0
            if key not in here:
                here.add(key)
                gain = 1 << 40
            for slot, unit in ((a, 1), (b, 1 << 20)):
                if not _marked(bits, slot):
                    bits[slot >> 3] |= 1 << (slot & 7)
                    gain += unit
            if gain:
                tally[key] = tally.get(key, 0) + gain


def _settle(tally):
    """Credit a pair with its scarcest support, so a fixed quotation counts about once."""
    return {k: n for k, v in tally.items()
            if (n := min(v & _LOW, v >> 20 & _LOW, v >> 40))}


def _shapes(words):
    """Learn affixes whose removal leaves an attested word; return a word -> shape map."""
    known, tallies = set(words), (Counter(), Counter())
    for w in words:
        for k in range(1, min(_AFFIX, len(w) - 2) + 1):
            if w[k:] in known:
                tallies[0][w[:k]] += k
            if w[:-k] in known:
                tallies[1][w[-k:]] += k
    tables = []
    for tally, most in zip(tallies, (12, 18)):
        good = sorted((a for a in tally if tally[a] >= 3 * len(a)),
                      key=lambda a: (-tally[a], a))
        tables.append({a: i for i, a in enumerate(good[:most], 1)})
    prefixes, suffixes = tables
    wide = len(suffixes) + 1

    def shape(w):
        p = s = 0
        for k in range(min(_AFFIX, len(w) - 2), 0, -1):
            p = p or prefixes.get(w[:k], 0)
            s = s or suffixes.get(w[-k:], 0)
        return 1 + p * wide + s if len(w) > 2 else 0

    return shape, 1 + (len(prefixes) + 1) * wide


def _cluster(counts, size, form, forms, anchors, total, core, rich):
    """Sort words into classes by hard EM on the classes found before and after them.

    The commonest words open as classes of their own, and the anchors stay so. Word
    shape supplies the prior, which alone decides for words too rare to profile.
    """
    label = [w - 1 if 0 < w <= total else -1 for w in range(size)]
    opened = range(anchors, total)

    def lean(limit):
        """log P(class | shape), smoothed towards class size."""
        joint = Counter((form[w], label[w]) for w in range(anchors + 1, limit + 1)
                        if label[w] >= 0)
        by_class, by_form = Counter(), Counter()
        for (f, k), n in joint.items():
            by_class[k] += n
            by_form[f] += n
        norm = sum(by_class.values()) + len(opened)
        return [[log((joint[f, k] + 2.0 * (by_class[k] + 1) / norm) / (by_form[f] + 2.0))
                 for k in opened] for f in range(forms)]

    def sweep(limit):
        after = array("f", [0.0]) * ((limit + 1) * total)
        before = after[:]
        for key, n in counts.items():
            x, y = divmod(key, size)
            if x <= limit and label[y] >= 0:
                after[x * total + label[y]] += n
            if y <= limit and label[x] >= 0:
                before[y * total + label[x]] += n

        def profile(w):
            span = slice(w * total, (w + 1) * total)
            return (after[span] + before[span]).tolist()

        flow = [[0.1] * (2 * total) for _ in opened]
        for w in range(anchors + 1, limit + 1):
            if label[w] >= 0:
                k, seen = label[w] - anchors, profile(w)
                share = min(1.0, 100.0 / (sum(seen) or 1.0))   # no word rules its class
                flow[k] = [a + share * b for a, b in zip(flow[k], seen)]
        theta = []
        for row in flow:
            a, b = sum(row[:total]), sum(row[total:])
            theta.append([log(v / a) for v in row[:total]] + [log(v / b) for v in row[total:]])
        prior, moved = lean(limit), 0
        for w in range(anchors + 1, limit + 1):
            seen = profile(w)
            fit = [sumprod(seen, t) + p for t, p in zip(theta, prior[form[w]])]
            best = anchors + fit.index(max(fit))
            moved += best != label[w]
            label[w] = best
        return moved

    for _ in range(8):
        if sweep(core) * 500 <= core:
            break
    sweep(rich)
    home = [anchors + row.index(max(row)) for row in lean(rich)]
    for w in range(rich + 1, size):
        label[w] = home[form[w]]
    return label, home


def _tables(counts, size, label, form, forms, anchors, total, rich):
    """Order log-odds by class, shape and word-with-class; each pair type votes once."""
    blocks, shapes = [2.0] * (total * total), [4.0] * (forms * forms)
    dev = array("f", [0.0]) * ((rich + 1) * total)
    before = dev[:]
    for key in counts:
        x, y = divmod(key, size)
        c, d = label[x], label[y]
        blocks[c * total + d] += 1.0
        shapes[form[x] * forms + form[y]] += 1.0
        if anchors < x <= rich:
            dev[x * total + d] += 1.0
        if anchors < y <= rich:
            before[y * total + c] += 1.0

    def odds(m, n):
        return array("d", [log(m[i * n + j] / m[j * n + i])
                           for i in range(n) for j in range(n)])

    block, morph = odds(blocks, total), odds(shapes, forms)
    for i in range(forms):              # anchors already speak through their own classes
        morph[i * forms + forms - 1] = morph[(forms - 1) * forms + i] = 0.0
    for w in range(anchors + 1, rich + 1):
        at, base = w * total, label[w] * total
        for c in range(total):
            f, b = dev[at + c], before[at + c]
            if f or b:                  # Beta posterior centred on the class, less the class
                h = block[base + c]
                p = 4.0 / (1.0 + exp(-h))
                dev[at + c] = log((f + p) / (b + 4.0 - p)) - h
    return block, morph, dev


def _stack(rows, start):
    """Nonnegative logistic weights; each row holds the features of one true order."""
    weights, columns = list(start), [list(c) for c in zip(*rows)]
    margins = [sumprod(weights, row) for row in rows]
    for _ in range(40):
        largest = 0.0
        for k, column in enumerate(columns):
            pull = sumprod(column, [1.0 / (1.0 + exp(m)) for m in margins])
            pull -= 8.0 * (weights[k] - start[k])
            goal = weights[k] + pull / (0.25 * sumprod(column, column) + 8.0)
            step = min(3.0, max(0.0, goal)) - weights[k]
            weights[k] += step
            margins = [m + step * f for m, f in zip(margins, column)]
            largest = max(largest, abs(step))
        if largest < 1e-4:
            break
    return weights


def make_direction(paragraphs: Iterable[str]) -> Callable[[str, str], float]:
    """Return D(x, y): positive if the reference favours "x y" over "y x"."""
    words, recurring, rows = _encode(paragraphs)
    size = len(words) + 1                       # pair key = left id * size + right id
    anchors = min(_ANCHORS, len(words) // 20)
    total = anchors + min(_OPEN, max(2, len(words) // 10))
    rich = min(len(words), _RICH, max(total, recurring))
    shape, forms = _shapes(words)
    forms += 1                                  # spare shape for edges and anchors
    form = [forms - 1] * (anchors + 1) + [shape(w) for w in words[anchors:]]

    gap = max(5, sum(map(len, rows)) // 120_000)
    trial = rows[gap - 1::gap]                  # order evidence held out for the weights
    bits, tally = bytearray((_SLOTS >> 3) + 1), {}
    _learn((row for i, row in enumerate(rows, 1) if i % gap), size, bits, tally)
    counts = _settle(tally)
    label, home = _cluster(counts, size, form, forms, anchors, total,
                           min(_CORE, rich), rich)
    layout = size, label, form, forms, anchors, total, rich
    block, morph, dev = _tables(counts, *layout)
    cards = [(i, label[i], form[i], i * total if i <= rich else 0) for i in range(size)]

    def features(u, v):
        """Four antisymmetric log-odds, and whether the pair was met in either order."""
        i, c, s, r = u
        j, d, t, q = v
        a, b = counts.get(i * size + j, 0), counts.get(j * size + i, 0)
        return (log((a + 0.5) / (b + 0.5)), block[c * total + d],
                dev[r + d] - dev[q + c], morph[s * forms + t]), a + b > 0

    exams, used = ([], []), set()
    for row in trial:
        for key, a, b in _joins(row, size):
            if a in used or b in used or _marked(bits, a) or _marked(bits, b):
                continue                        # shares a three-word run: maybe a quotation
            used.update((a, b))
            i, j = divmod(key, size)
            vector, met = features(cards[i], cards[j])
            exams[met].append(vector)
    weights = [_stack(rows_, start) for rows_, start in zip(exams, _START)]

    counts.clear()                              # weights are fixed; now use all paragraphs
    _learn(trial, size, bits, tally)
    counts = _settle(tally)
    tally.clear()
    block, morph, dev = _tables(counts, *layout)
    find = dict(zip(words, cards[1:])).get

    @lru_cache(maxsize=1 << 14)
    def stranger(w):
        s = shape(w)
        return 0, home[s], s, 0

    @lru_cache(maxsize=1 << 16)
    def direction(x, y):
        """Preference for "x y" over "y x", from -1 to 1; 0 means none."""
        if x == y:
            return 0.0
        if y < x:                               # one stored orientation: exact antisymmetry
            return 0.0 - direction(y, x)
        vector, met = features(find(x) or stranger(x), find(y) or stranger(y))
        return tanh(0.5 * sumprod(weights[met], vector))

    return direction


def _self_test():
    """Invented language: al-nouns precede -at verbs. Raises AssertionError on failure."""
    stems = "kab nur sim dal rum fiz".split()
    duos = [(a, b) for a in stems for b in stems if (a, b) != ("fiz", "fiz")]
    text = [f"al{a} {b}at wa al{c} {d}at"
            for (a, b), (c, d) in zip(duos, duos[7:] + duos[:7])]
    text += [f"al{a} {b}at wa zum simat alnur qor" for a, b in duos[::5]]  # reversed formula
    text.append(" ".join(stems))
    mirrored = [t for p in text for t in (p, " ".join(reversed(p.split())))]
    d, blank = make_direction(iter(text)), make_direction(mirrored)
    sample = sorted({w for p in text for w in p.split()} | {"alqum", "qumat", ""})
    pairs = [(x, y) for x in sample for y in sample]
    checks = {
        "antisymmetry and bounds": all(
            d(x, y) == -d(y, x) and abs(d(x, y)) <= 1.0 for x, y in pairs),
        "unseen pair of known words": d("alfiz", "fizat") > 0.2,
        "unseen words with known affixes": d("alqum", "qumat") > 0.2,
        "repeated formula is one witness": d("alnur", "simat") > 0.0,
        "mirrored text shows no order": all(abs(blank(x, y)) < 1e-12 for x, y in pairs),
        "empty reference is neutral": make_direction([])("x", "y") == 0.0,
    }
    failed = [name for name, passed in checks.items() if not passed]
    if failed:
        raise AssertionError("self-test failed: " + ", ".join(failed))


if __name__ == "__main__":
    _self_test()
