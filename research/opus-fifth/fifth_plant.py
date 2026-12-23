"""The planted checks of plan.md. Could the tests see a real effect?

Tests 1 and 2 first lose their real result: every pair is turned round at random, or the kinds are dealt out
again. Then a known share is set in order or into place, and the registered decision is taken with all its
limits. "Found" means that the decision is support. The stricter step of Holm's correction is used (p <= .005),
because the other test may miss. Nothing about the real order or the real lines is written down.
"""
from array import array
from collections import Counter

import fifth_sets as T3
import fifth_stats as S
import fifth_tests as T

TRIALS, SWAPS, LIMITS, FOUND = 100, 999, 199, 80
ORDER_SHARES, ORDER_NEEDED = (5, 10, 15, 20, 30), 15
READ_SHARES, READ_NEEDED = (5, 10, 15), 10
SENTENCES, WORDS, BACK = 60, 24, 48      # hidden sentences, words in each, how many must come back
LEAST_WORDS = 6                          # telling words of a hidden sentence. The first eight are used
NEAR, WIDE, MARGIN = 8, 40, 20           # words between planted words, and before the first in its window


def strict(p):
    return S.ONE if p is None else min(S.ONE, 2 * p)


# Test 1

def order_material(study, rows):
    """[(work, author, explained places, plain places)] for works with both. A place is a list of pair shares."""
    held, t, authors = {}, study.t, study.t.work_author()
    for row in rows:
        if row["pairs"]:
            slot = held.setdefault(t.work[row["record"]], ([], []))
            slot[row["kind"] == "plain"].append([S.share(g, n) for g, n in row["pairs"]])
    return [(w, authors[w], held[w][0], held[w][1]) for w in sorted(held) if held[w][0] and held[w][1]]


def order_trial(material, percent, trial):
    """A table of votes without any real order, in which `percent` of the explained pairs are in order."""
    rnd, table, one = S.Draw("plant", "order", percent, trial).random, [], S.ONE
    for w, author, explained, plain in material:
        votes = []
        for places, chance in ((explained, percent / 100), (plain, 0)):
            total = 0
            for pairs in places:
                s = 0
                for v in pairs:
                    if rnd() < 0.5:
                        v = one - v
                    if chance and rnd() < chance:
                        v = one
                    s += v
                total += s // len(pairs)
            votes.append(total // len(places))
        table.append({"work": w, "author": author, "explained": votes[0], "plain": votes[1]})
    return table


def plant_order(study, rows, shares=ORDER_SHARES, trials=TRIALS):
    material, found = order_material(study, rows), {}
    for percent in shares:
        n = 0
        for trial in range(trials):
            result = T.order_result(order_trial(material, percent, trial), SWAPS, LIMITS,
                                    ("plant", "order swaps", percent, trial))
            n += T.decide_order(result, strict(result["p"]))[0] == "support"
        found[str(percent)] = n
    return {"works": len(material), "trials": trials, "found": found,
            "passed": found.get(str(ORDER_NEEDED), 0) >= FOUND}


# Test 2

class Lines:
    """The usable rows of test 2, ready to be altered."""

    def __init__(self, study, reading, rows, words):
        self.rows, self.units, t = [], {}, study.t
        self.authors = t.work_author()
        for row in rows:
            if row["reason"]:
                continue
            following, previous = {words[w] for w in row["next"]}, {words[w] for w in row["previous"]}
            cuts, keys, lo, hi = reading.stretch(row)
            pairs, typed = reading.line_pairs(row), {}
            for i in range(row["source_last"] + 1, row["source_last"] + T.LINE + 1):
                typed.setdefault(study.cut[i], study.key[i])
            found, _ = T.standing(cuts, keys, (lo, hi), pairs, following | previous)
            self.rows.append({"cuts": cuts, "keys": keys, "inner": (lo, hi), "pairs": pairs, "typed": typed,
                              "next": following, "previous": previous, "found": found,
                              "line": sorted(following, key=lambda c: study.cuts[c]),
                              "score": T.line_score(found, following, previous)})
            self.units.setdefault((t.work[row["record"]], row["kind"]), []).append(len(self.rows) - 1)

    def deal(self, draw):
        """New kinds for the same works: two votes of one work swap or stay, single votes are shared out again."""
        out, by_author = {}, {}
        works = sorted({w for w, _ in self.units})
        for w in works:
            kinds = [k for k in ("explained", "cited") if (w, k) in self.units]
            if len(kinds) == 2:
                turn = draw.random() < 0.5
                out[w, "explained"], out[w, "cited"] = ("cited", "explained") if turn else ("explained", "cited")
            else:
                by_author.setdefault(self.authors[w], []).append((w, kinds[0]))
        for author in sorted(by_author):
            kinds = draw.shuffle([k for _, k in by_author[author]])
            for (w, old), new in zip(by_author[author], kinds):
                out[w, old] = new
        return out

    def planted(self, row, chance, draw):
        """The score of a row after `chance` of its next-line words have been set into place, one by one.

        Words that already stand there are not set again. The others are drawn so much oftener that the number of
        words added is still `chance` of the whole line. The planted effect is then the one that the limits of
        the decision speak of, as in test 1.
        """
        cuts, keys, (lo, hi) = list(row["cuts"]), list(row["keys"]), row["inner"]
        missing = [c for c in row["line"] if c not in row["found"]]
        for c in missing:
            if draw.random() * len(missing) < chance * len(row["line"]):
                spot = lo + draw.below(hi - lo + 1)
                cuts[spot], keys[spot] = c, row["typed"][c]
        found, _ = T.standing(cuts, keys, row["inner"], row["pairs"], row["next"] | row["previous"])
        return T.line_score(found, row["next"], row["previous"])

    def trial(self, percent, trial):
        draw = S.Draw("plant", "lines", percent, trial)
        kinds, votes = self.deal(draw), {}
        for w, old in sorted(self.units):
            kind = kinds[w, old]
            scores = [self.planted(self.rows[i], percent / 100, draw) if kind == "explained" else self.rows[i]["score"]
                      for i in self.units[w, old]]
            votes.setdefault(w, {"explained": None, "cited": None})[kind] = T.mean(scores)
        return [{"work": w, "author": self.authors[w], **votes[w]} for w in sorted(votes)]


def plant_lines(study, reading, rows, words, shares=READ_SHARES, trials=TRIALS):
    lines, found = Lines(study, reading, rows, words), {}
    for percent in shares:
        n = 0
        for trial in range(trials):
            result = T.reading_result(lines.trial(percent, trial), SWAPS, LIMITS,
                                      ("plant", "line deals", percent, trial))
            n += T.decide_reading(result, strict(result["p"]))[0] == "support"
        found[str(percent)] = n
    return {"rows": len(lines.rows), "units": len(lines.units), "trials": trials, "found": found,
            "passed": found.get(str(READ_NEEDED), 0) >= FOUND}


# Test 3

def hidden_sentences(study, runs, in_windows, wanted=SENTENCES):
    """Stretches of 24 words, one for each work, of which no other work shares seven words in a row."""
    t, pool, used, out = study.t, [], set(), []
    rates = [study.rate[a] for a in sorted(study.rate)]
    for r in range(t.records):
        for start in range(t.start[r], t.start[r + 1] - WORDS + 1, WORDS):
            pool.append((S.digest("hidden", t.pins[r], start - t.start[r] + 1), r, start))
    for _, r, start in sorted(pool):
        if t.work[r] in used or any(runs.touched[start:start + WORDS]):
            continue
        count = Counter(study.cut[start:start + WORDS])
        good = [i for i in range(start, start + WORDS)
                if study.cut[i] and count[study.cut[i]] == 1 and in_windows[study.cut[i]] + 2 <= T3.COMMON
                and all(rate[study.cut[i]] for rate in rates)]
        if len(good) >= LEAST_WORDS:
            out.append((r, start, good[:T3.MOST]))
            used.add(t.work[r])
            if len(out) == wanted:
                break
    return out


def spaced(draw, n):
    """n places in a window, 8 to 40 words apart."""
    while True:
        out = [draw.below(MARGIN + 1)]
        while len(out) < n:
            out.append(out[-1] + NEAR + draw.below(WIDE - NEAR + 1))
        if out[-1] < T3.SIZE:
            return out


def plant_sets(study, runs, windows, real_sets, wanted=SENTENCES):
    """Open hidden sentences in two unrelated records each and see whether the program finds them again.

    real_sets are the sets of the census, without any word on their order. They take part only because a
    planted set that repeats three of their words would be dropped as a repetition.
    """
    t = study.t
    plain = T3.Shared(study, runs, windows)
    sentences = hidden_sentences(study, runs, plain.in_windows, wanted)
    cut, key = array("I", study.cut), array("I", study.key)
    for r, start, _ in sentences:
        for i in range(start, start + WORDS):
            cut[i] = key[i] = 0
    taken = {t.work[r] for r, _, _ in sentences}
    hosts = []
    for _, r, start in sorted((S.digest("host", t.pins[r], s - t.start[r] + 1), r, s)
                              for r, starts in windows["explained"].items() for s in starts):
        if t.work[r] not in taken:
            taken.add(t.work[r])
            hosts.append((r, start))
    out = []
    for k, (r, start, places) in enumerate(sentences[:len(hosts) // 2]):
        draw, sides = S.Draw("plant", "sentence", k), []
        for host, first in hosts[2 * k:2 * k + 2]:
            spots = [first + x for x in spaced(draw, len(places))]
            for spot, i in zip(spots, places):
                cut[spot], key[spot] = study.cut[i], study.key[i]
            sides.append((host, first, spots))
        out.append({"home": r, "start": start, "places": places, "sides": sides})
    shared, tally = T3.Shared(study, runs, windows, cut, key), Counter()
    shared.starts = windows["explained"]
    found = []
    for k, row in enumerate(out):
        (ra, _, _), (rb, _, _) = row["sides"]
        best = None
        for a in study.members[t.work[ra]]:
            for b in study.members[t.work[rb]]:
                x, y = min(a, b), max(a, b)
                if x in shared.starts and y in shared.starts:
                    one = shared.examine(x, y, shared.matches(x, y), tally)
                    if one and (best is None or one["quality"] < best["quality"]):
                        best = one
        row["set"] = best
        if best:
            best["planted"] = k
            found.append(best)
    kept = T3.different(sorted(list(real_sets) + found, key=lambda s: s["quality"]))
    alive = {s["planted"] for s in kept if "planted" in s}
    back = 0
    for k, row in enumerate(out):
        best, mine = row["set"], {study.cut[i] for i in row["places"]}
        row["words"] = len([c for c, _, _ in best["words"] if c in mine]) if best else 0
        row["result"] = ("no set" if not best else "repeats another set" if k not in alive
                         else "in step" if T3.status(best["words"]) == "in step" else "not in step")
        row["back"] = row["result"] == "in step" and row["words"] >= T3.LEAST
        back += row["back"]
    return {"hidden": len(sentences), "planted": len(out), "back": back, "passed": back >= BACK,
            "why not": dict(sorted(tally.items()))}, out
