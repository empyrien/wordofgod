import random
from collections import Counter, defaultdict

AL, YA = 31, 10  # article gained; indefinite ending lost

# One spelling for variant yeh, kaf and alif.
FOLD = str.maketrans("\u064a\u0649\u0643\u0623\u0625\u0622",
                     "\u06cc\u06cc\u06a9\u0627\u0627\u0627")
KIND = {w: kind for kind, words in {
    "question": "هل ایا کیف چه",
    "vocative": "یا ای ایها",
    "command": "قل بگو",
    "negation": "لا لم لن نه",
    "statement": "و ثم پس که",
}.items() for w in words.translate(FOLD).split()}
PARTICLES = set("ان ما من فی به از در این علی را است".translate(FOLD).split())


def extract(question, reply):
    asked = {value for _, value in question}
    return [i for i, (_, value) in enumerate(reply)
            if value - AL in asked or value + YA in asked]


def _groups(reply):
    kind, groups = "statement", []
    for word, _ in reply:
        word = word.translate(FOLD)
        kind = KIND.get(word, kind)
        groups.append((kind, word in KIND, word in PARTICLES))
    return groups


def control(question, reply, rng):
    groups, pools = _groups(reply), defaultdict(list)
    for i, group in enumerate(groups):
        pools[group].append(i)
    need = Counter(groups[i] for i in extract(question, reply))
    return sorted(i for group, n in need.items()
                  for i in rng.sample(pools[group], n))


def _test():
    letters = {c: v for v, c in zip(
        (1, 5, 6, 10, 9, 30, 40, 100, 1000), "اهویطلمقغ")}
    pair = lambda w: (w, sum(letters[c] for c in w))
    stems = ["غ" * k for k in range(1, 26)]  # invented words
    question = [pair(s) for s in stems] + [pair(s + "ی") for s in stems]
    question[-1] = pair("ما")  # ma = 41, so la = 31 is caught
    reply = [pair(stems[i % 25] + "ط") for i in range(200)]
    for i in range(0, 200, 10):
        reply[i] = pair("هل و قل لا".split()[i // 10 % 4])
    planted = range(5, 200, 12)
    for n, i in enumerate(planted):
        reply[i] = pair(("ال" if n % 2 else "") + stems[n])

    picks = extract(question, reply)
    assert picks == sorted([*planted, *range(30, 200, 40)])
    assert len(picks) >= 12 and extract([], reply) == []
    groups = _groups(reply)
    mix = lambda chosen: Counter(groups[i] for i in chosen)
    for seed in range(20):
        sham = control(question, reply, random.Random(seed))
        assert sham == sorted(set(sham)) and sham != picks
        assert mix(sham) == mix(picks)


if __name__ == "__main__":
    _test()
