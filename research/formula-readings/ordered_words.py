"""Word-order coherence of unspaced Arabic or Persian text (Python 3.12, stdlib only)."""
import random
import time
from array import array
from bisect import bisect_left
from collections import Counter
from itertools import accumulate, pairwise
from math import log

FUNCTION = 250       # frequent, widely dispersed words that each keep their own state
AFFIXES = 16         # learned prefixes and suffixes that classify all other words
LONGEST = 14         # longest word considered, in letters
LETTER = 11.0        # spelling out a new word costs this factor per letter (3.5 bits)
PRIOR = 1.0          # pseudo-count: sparse word joins lean on classes, classes on neutral
DISCOUNT = 0.75      # subtracted from each observed word-pair count
CAP = 20.0           # shuffling 20 words still makes any given join 1 time in 20
CONTENT = 0.7        # weight of joins that involve no function word
NEUTRAL = (0, 0, 0)  # (word id, class, count) for a cut-off word


def ranked(tally, size):  # number the most common items 1, 2, 3, ...
    return {item: rank for rank, (item, _) in enumerate(Counter(tally).most_common(size), 1)}


def prefix_mass(weights):  # f(p) = total weight of the keys that start with p
    keys = sorted(weights)
    upto = array("q", accumulate((weights[k] for k in keys), initial=0))
    return lambda p: upto[bisect_left(keys, p + "\U0010ffff")] - upto[bisect_left(keys, p)]


def make_scorer(paragraphs):
    """Train on one language's segmented paragraphs; return score(text), higher = more coherent."""
    count = Counter(w for p in paragraphs for w in p.split())
    spread = Counter(w for p in paragraphs for w in set(p.split()))
    total = count.total()
    grammar = ranked({w: n * spread[w] for w, n in count.items()}, FUNCTION)
    del spread  # keeps peak memory down
    heads = ranked((w[:k] for w in count for k in (1, 2, 3)
                    if len(w) > k + 1 and w[k:] in count), AFFIXES)
    tails = ranked((w[-k:] for w in count for k in (1, 2, 3)
                    if len(w) > k + 1 and w[:-k] in count), AFFIXES)

    def word_class(word):  # own class for a function word, else its longest known affixes
        head = tail = 0
        for k in range(1, min(4, len(word) - 1)):
            head = heads.get(word[:k], head)
            tail = tails.get(word[-k:], tail)
        return grammar.get(word, FUNCTION + 1 + head * (AFFIXES + 1) + tail)

    lexicon = {w: (i, word_class(w), n) for i, (w, n) in enumerate(count.items(), 1)}
    base = len(lexicon) + 1
    width = FUNCTION + 1 + (AFFIXES + 1) ** 2
    mass, joint, pairs = Counter(), Counter(), Counter()
    for p in paragraphs:
        states = [lexicon[w] for w in p.split()]
        mass.update(a[1] for a in states)
        joint.update(a[1] * width + b[1] for a, b in pairwise(states))
        pairs.update(a[0] * base + b[0] for a, b in pairwise(states) if min(a[2], b[2]) > 1)
    strength = array("d", ((joint[r * width + c] + PRIOR) / (mass[r] * mass[c] / total + PRIOR)
                           for r in range(width) for c in range(width)))
    once = Counter(len(w) for w, n in count.items() if n == 1)  # new-word rate by length
    starting = prefix_mass(count)
    ending = prefix_mass({w[::-1]: n for w, n in count.items()})

    def readings(text, i, j):  # weighted ways to read text[i:j] as one word
        word = text[i:j]
        state = lexicon.get(word) or (0, word_class(word), 0)
        scale = LETTER ** (j - i) / total  # relative to spelling it out; avoids underflow
        yield state[2] * scale or (once[j - i] + 1) / total, state
        if i == 0 or j == len(text):  # the first or last word may be cut off
            longer = ending(word[::-1]) if i == 0 else starting(word)
            yield (longer - state[2]) * scale, NEUTRAL

    def join(a, b):  # how many times likelier b is after a than anywhere
        expected = a[2] * b[2] / total
        ratio = strength[a[1] * width + b[1]] * PRIOR / (expected + PRIOR)
        seen = pairs.get(a[0] * base + b[0])
        if seen:
            ratio += (seen - DISCOUNT) / expected
        ratio = min(CAP, max(1 / CAP, ratio))
        return ratio if min(a[1], b[1]) <= FUNCTION else ratio ** CONTENT

    def score(text):  # log-odds of ordered over order-free words, summed over segmentations
        nodes = [[(1.0, 1.0, NEUTRAL)]] + [[] for _ in text]
        for i, arrived in enumerate(nodes):
            plain = sum(x for x, _, _ in arrived)
            ordered = sum(y for _, y, _ in arrived)
            left = [(y, a) for _, y, a in arrived if y > 1e-6 * ordered]
            for j in range(i + 1, min(len(text), i + LONGEST) + 1):
                for weight, b in readings(text, i, j):
                    gain = sum(y * join(a, b) for y, a in left)
                    nodes[j].append((plain * weight, gain * weight, b))
        return log(ordered / plain)

    return score


if __name__ == "__main__":  # plumbing check on toy sentences, not evidence of accuracy
    rng = random.Random(1)
    slots = "وصل خرج دخل رجع|الرجل الملك التاجر الامير|من الى في على|المدينه البيت الطريق الجبل".split("|")
    toy = [" ".join(rng.choice(slot.split()) for slot in slots * 7) for _ in range(500)]
    score = make_scorer(toy[1:])
    words = toy[0].split()
    for label in ("genuine", "shuffled"):
        began = time.process_time()
        value = score("".join(words)[1:-1])
        print(f"{label}: {value:+.2f}, {1000 * (time.process_time() - began):.1f} ms CPU")
        rng.shuffle(words)
