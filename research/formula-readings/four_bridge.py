# Claude Code, independent proposal 95. The code below was supplied before
# any results on these four-word masks. See bridge-plan.md for its test.
"""Fill a four-word gap only where two related passages meet inside it."""

REACH = 8   # visible words compared beyond the pair beside the gap (starting guess)
CREDIT = 2  # how many of them must match in the same position (starting guess)


def build(units):
    """Record every adjacent word pair as (paragraph, position)."""
    text = [tuple(unit) for unit in units]
    places = {}
    for p, words in enumerate(text):
        for i, pair in enumerate(zip(words, words[1:])):
            places.setdefault(pair, []).append((p, i))
    return text, places


def is_known(index, held, four):
    """True if the four words already run together in another paragraph."""
    text, places = index
    return any(p != held and text[p][i:i + 4] == four
               for p, i in places.get(four[:2], ()))


def halves(index, held, pair, beyond, forward):
    """Map each offer of three gap words to its [(paragraph, credit), ...].

    Credit is the number of visible words beyond the pair that the other
    passage has in the same position. It never depends on the offer itself.
    """
    text, places = index
    offers = {}
    for p, i in places.get(pair, ()):
        if p == held:
            continue
        words = text[p]
        if forward:
            offer, outer = words[i + 2:i + 5], words[max(i - REACH, 0):i][::-1]
        else:
            offer, outer = words[max(i - 3, 0):i], words[i + 2:i + 2 + REACH]
        if len(offer) == 3:
            credit = sum(a == b for a, b in zip(beyond, outer))
            offers.setdefault(offer, []).append((p, credit))
    return offers


def joins(index, held, left, right):
    """All new fillings whose two halves agree on gap words 2 and 3."""
    if len(left) < 2 or len(right) < 2:
        return {}
    heads = halves(index, held, tuple(left[-2:]), left[-2 - REACH:-2][::-1], True)
    tails = halves(index, held, tuple(right[:2]), right[2:2 + REACH], False)
    by_middle = {}
    for tail in tails:
        by_middle.setdefault(tail[:2], []).append(tail)
    found = {head[:1] + tail: (heads[head], tails[tail])
             for head in heads for tail in by_middle.get(head[1:], ())}
    if any(is_known(index, held, four) for four in found):
        return {}  # a run found elsewhere could fill the gap: that is copying
    return {four: (a, b) for four, (a, b) in found.items()
            if len({p for p, _ in a + b}) > 1}  # two different paragraphs


def predict(index, held, left, right):
    """The one filling with position-matched passages on both sides, or None."""
    kept = []
    for four, (a, b) in joins(index, held, left, right).items():
        before = {p for p, credit in a if credit >= CREDIT}
        after = {p for p, credit in b if credit >= CREDIT}
        if before and after and len(before | after) > 1:
            kept.append(four)
    return kept[0] if len(kept) == 1 else None


def rival(index, held, left, right):
    """Matched rival: same candidates, highest pooled count, positions ignored."""
    found = joins(index, held, left, right)
    return max(found, default=None,
               key=lambda four: (len(found[four][0]) * len(found[four][1]), four))


def self_test():
    base = [line.split() for line in (
        "o people of the east seek truth and never despair for morning is near",  # held
        "o people of the east seek truth and never sleep again",
        "hope and never despair for morning is near",
        "gulls flying east seek shelter and never return",
        "rooks turning east seek shelter and never return",
    )]
    left, gap, right = base[0][:6], tuple(base[0][6:10]), base[0][10:]

    def run(units, method=predict):
        return method(build(units), 0, left, right)

    assert run(base) == gap                           # new combination recovered
    assert run(base, rival) == ("shelter", *gap[1:])  # counts pick the wrong one
    twin = "o people of the east seek mercy and never sleep again".split()
    assert run(base + [twin]) is None                 # two readings fit: refuse
    assert run(base[:1] + base[2:]) is None           # answer only in held text: refuse
    song = "truth and never despair sang the choir".split()
    assert run(base + [song]) is None                 # known run: refuse


if __name__ == "__main__":
    self_test()
    print("self-test passed")
