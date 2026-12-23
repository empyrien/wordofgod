"""The planted checks of plan.md. Could the tests see a real effect?

Tests 1 and 2 first lose their real result: every pair is turned round at random, or the kinds are dealt out
again. Then a known share is set in order or into place, and the registered decision is taken with all its
limits. "Found" means that the decision is support. The stricter step of Holm's correction is used (p <= .005),
because the other test may miss. Nothing about the real order or the real lines is written down.

Test 1 has a second trial that decides nothing. Pairs of one place share their words, so turning each by itself makes
the votes steadier than real ones. "whole works" instead trades the two sides of a whole work and keeps its spread.

Test 2 is planted in two ways, and both must pass. "added" sets ten more words of every hundred into place. "tried"
tries each word that is missing with a chance of ten in a hundred, so fewer arrive where many already stand.
"""
from array import array
from collections import Counter
from math import factorial

import fifth_sets as T3
import fifth_stats as S
import fifth_tests as T

TRIALS, SWAPS, LIMITS, FOUND = 100, 999, 199, 80
ORDER_SHARES, ORDER_NEEDED = (0, 5, 10, 15, 20, 30), 15
READ_SHARES, READ_NEEDED = (0, 5, 10, 15), 10
READ_WAYS = ("added", "tried")
# What became of the planted words, for each word of the lines. "other words lost" stood there before.
ARRIVALS = ("set", "stand afterwards", "overwritten", "blanked as quoted", "other words lost")
SENTENCES, WORDS, BACK = 60, 24, 48      # hidden sentences, words in each, how many must come back
LEAST_WORDS = 6                          # telling words of a hidden sentence. The first eight are used
NEAR, WIDE, MARGIN = 8, 40, 20           # words between planted words, and before the first in its window
CHANCE = 1000                            # trials with sets in random order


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


def order_trial(material, percent, trial, whole=False):
    """A table of votes without any real order, in which `percent` of the explained pairs are in order."""
    rnd, table, one = S.Draw("plant", "order", "whole works" if whole else "pairs", percent, trial).random, [], S.ONE
    for w, author, explained, plain in material:
        if whole and rnd() < 0.5:
            explained, plain = plain, explained
        votes = []
        for places, chance in ((explained, percent / 100), (plain, 0)):
            total = 0
            for pairs in places:
                s = 0
                for v in pairs:
                    if not whole and rnd() < 0.5:
                        v = one - v
                    if chance and rnd() < chance:
                        v = one
                    s += v
                total += s // len(pairs)
            votes.append(total // len(places))
        table.append({"work": w, "author": author, "explained": votes[0], "plain": votes[1]})
    return table


def plant_order(study, rows, shares=ORDER_SHARES, trials=TRIALS):
    material, out = order_material(study, rows), {}
    for whole in (False, True):
        found, seen = {}, {}
        for percent in shares:
            n, habits = 0, []
            for trial in range(trials):
                result = T.order_result(order_trial(material, percent, trial, whole), SWAPS, LIMITS,
                                        ("plant", "order swaps", whole, percent, trial))
                n += T.decide_order(result, strict(result["p"]), True)[0] == "support"
                if result["habit"] is not None:
                    habits.append(result["habit"])
            found[str(percent)], seen[str(percent)] = n, T.mean(habits) if habits else None
        out[whole] = {"found": found, "mean habit": seen}
    return {"works": len(material), "trials": trials, **out[False], "whole works, deciding nothing": out[True],
            "passed": enough_found(out[False]["found"], ORDER_NEEDED)}


def enough_found(found, needed):
    return found.get(str(needed), 0) >= FOUND


# Test 2

class Lines:
    """The usable rows of test 2, ready to be altered."""

    def __init__(self, study, reading, rows, words):
        self.rows, self.units, t = [], {}, study.t
        self.authors = t.work_author()
        for row in rows:
            if row["reason"]:
                continue
            following, previous, all_next, all_previous = (
                {words[w] for w in row[k]} for k in ("next", "previous", "next_all", "previous_all"))
            cuts, keys, lo, hi = reading.stretch(row)
            pairs, typed = reading.line_pairs(row), {}
            for i in range(row["source_last"] + 1, row["source_last"] + T.LINE + 1):
                typed.setdefault(study.cut[i], study.key[i])
            new = {"cuts": cuts, "keys": keys, "inner": (lo, hi), "pairs": pairs, "typed": typed, "next": following,
                   "previous": previous, "next_all": all_next, "previous_all": all_previous,
                   "line": sorted(following, key=lambda c: study.cuts[c])}
            new["found"], _ = T.standing(cuts, keys, (lo, hi), pairs, all_next | all_previous)
            new["scores"] = self.scores(new, new["found"])
            self.rows.append(new)
            self.units.setdefault((t.work[row["record"]], row["kind"]), []).append(len(self.rows) - 1)

    @staticmethod
    def scores(row, found):
        """(the counted share, the plan's literal share)"""
        return T.line_score(found, row["next"], row["previous"]), T.line_score(found, row["next_all"], row["previous_all"])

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

    def planted(self, row, chance, draw, way="added", tally=None):
        """Scores of a row after some of its next-line words have been set into place, one by one, at random spots.

        added: `chance` of the whole line, chosen among the words that do not stand there yet. The planted effect is
        then the one that the limits of the decision speak of, as in test 1.
        tried: every missing word with this chance.
        A word can be lost again, when a later one takes its spot or when it lands beside its neighbour of the
        line and is blanked as quoted. It can also take the spot of a word that was counted.
        """
        cuts, keys, (lo, hi) = list(row["cuts"]), list(row["keys"]), row["inner"]
        missing, new = [c for c in row["line"] if c not in row["found"]], []
        for c in missing:
            u = draw.random()
            if u * len(missing) < chance * len(row["line"]) if way == "added" else u < chance:
                spot = lo + draw.below(hi - lo + 1)
                cuts[spot], keys[spot] = c, row["typed"][c]
                new.append((c, spot))
        if not new:
            return row["scores"]
        found, _ = T.standing(cuts, keys, row["inner"], row["pairs"], row["next_all"] | row["previous_all"])
        if tally is not None:
            tally["set"] += len(new)
            for c, spot in new:
                tally["stand afterwards" if c in found else "overwritten" if cuts[spot] != c else "blanked as quoted"] += 1
            tally["other words lost"] += len(row["found"] - found)
        return self.scores(row, found)

    def trial(self, percent, trial, way="added", tally=None):
        """(table of the counted share, table of the literal share) after the kinds were dealt out again."""
        draw = S.Draw("plant", "lines", way, percent, trial)
        kinds, votes, spare = self.deal(draw), ({}, {}), Counter()
        for w, old in sorted(self.units):
            kind = kinds[w, old]
            rows = [self.rows[i] for i in self.units[w, old]]
            scores = [self.planted(row, percent / 100, draw, way, spare) if kind == "explained" else row["scores"]
                      for row in rows]
            if kind == "explained":
                spare["words of the line"] += sum(len(row["line"]) for row in rows)
            for held, mine in zip(votes, zip(*scores)):
                held.setdefault(w, {"explained": None, "cited": None})[kind] = T.mean(mine)
        if tally is not None:
            tally.update(spare)
        return tuple([{"work": w, "author": self.authors[w], **held[w]} for w in sorted(held)] for held in votes)


def plant_lines(study, reading, rows, words, shares=READ_SHARES, trials=TRIALS):
    lines = Lines(study, reading, rows, words)
    out = {"rows": len(lines.rows), "units": len(lines.units), "trials": trials}
    for way in READ_WAYS:
        found, arrived, seen = {}, {}, {}
        for percent in shares:
            n, tally, values = 0, Counter(), {"pooled": [], "dealt": []}
            for trial in range(trials):
                name = ("plant", "line deals", way, percent, trial)
                counted, whole = (T.reading_result(table, SWAPS, LIMITS, name)
                                  for table in lines.trial(percent, trial, way, tally))
                n += T.decide_reading(counted, whole, strict(T.reading_p(counted, whole)), True)[0] == "support"
                for key, held in values.items():
                    if counted[key]["value"] is not None:
                        held.append(counted[key]["value"])
            found[str(percent)] = n
            size = tally["words of the line"]
            arrived[str(percent)] = {k: S.share(tally[k], size) if size else None for k in ARRIVALS}
            seen[str(percent)] = {k: T.mean(v) if v else None for k, v in values.items()}
        out[way] = {"found": found, "of every line word": arrived, "mean result": seen,
                    "passed": enough_found(found, READ_NEEDED)}
    out["passed"] = all(out[way]["passed"] for way in READ_WAYS)
    return out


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
    planted set that repeats three of their words would be dropped as a repetition. Two hosts that share an
    unannounced run are skipped like any such pair, and the sentence counts as lost.
    """
    t = study.t
    plain = T3.Shared(study, runs, windows)
    sentences = hidden_sentences(study, runs, plain.in_windows, wanted)
    cut, key, form = array("I", study.cut), array("I", study.key), array("I", t.form)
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
                cut[spot], key[spot], form[spot] = study.cut[i], study.key[i], t.form[i]
            sides.append((host, first, spots))
        out.append({"home": r, "start": start, "places": places, "sides": sides})
    shared, tally = T3.Shared(study, runs, windows, cut, key, form), Counter()
    shared.starts = windows["explained"]
    found = []
    for k, row in enumerate(out):
        (ra, _, _), (rb, _, _) = row["sides"]
        row["skipped"] = runs.unannounced(t.work[ra], t.work[rb])
        best = None
        for a in study.members[t.work[ra]]:
            for b in study.members[t.work[rb]]:
                x, y = min(a, b), max(a, b)
                if x in shared.starts and y in shared.starts:
                    one = shared.examine(x, y, shared.matches(x, y), tally, [])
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
        row["result"] = ("hosts share an unannounced run" if row["skipped"] else "no set" if not best else
                         "repeats another set" if k not in alive else
                         "in step" if T3.status(best["words"]) == "in step" else "not in step")
        row["back"] = row["result"] == "in step" and row["words"] >= T3.LEAST
        back += row["back"]
    return {"hidden": len(sentences), "planted": len(out), "back": back, "passed": back >= BACK,
            "results": dict(sorted(Counter(row["result"] for row in out).items())),
            "why not": dict(sorted(tally.items()))}, out


def chance_sets(sets, trials=CHANCE):
    """How often would sets of these sizes, each in random order, meet the plan's conditions for support?

    The real order is not looked at. Every set is in step with its chance, one in 120 for five words. The minimum
    numbers, the ratio, the nominal p and the mirrored sets count. The busiest works and all cross-checks are left
    out, so the real rate is lower still.
    """
    rows = [(s["kind"] == "explained", 1 / factorial(len(s["words"]))) for s in sets]
    n_e, n_q = sum(e for e, _ in rows), sum(not e for e, _ in rows)
    met, steps = 0, [0, 0]
    for trial in range(trials):
        rnd, e, q, mirrored = S.Draw("plant", "chance", trial).random, 0, 0, 0
        for explained, one in rows:
            u = rnd()
            if u < one:
                e += explained
                q += not explained
            elif explained and u < 2 * one:
                mirrored += 1
        steps[0] += e
        steps[1] += q
        met += (e >= T3.LEAST_IN_STEP and n_q >= T3.LEAST_PLAIN and e > mirrored
                and S.ratio(e, n_e, q, n_q) >= 2 * S.ONE and S.fisher(e, n_e, q, n_q) <= S.ALPHA)
    return {"trials": trials, "conditions met": met, "explained sets": n_e, "plain sets": n_q,
            "mean in step": {"explained": S.share(steps[0], trials), "plain": S.share(steps[1], trials)}}
