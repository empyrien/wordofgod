"""Tests 1 and 2 of plan.md.

Nothing here says why words return in an order. A list taken up item by item, a commentary that follows its
text and any other ordinary habit of prose give the same score as a deliberate thread.

Test 2 has two measures of one deal. "pooled" is the plan's own: the mean of all explained votes less the mean of
all cited votes. If one author has more explained quotations, a difference between the authors enters it. "dealt" is
what the deal really tests: each work with both kinds against itself, and the others within their author. A decision
needs both. Support also needs the plan's literal share of all telling words of a line.
"""
from bisect import bisect_left, bisect_right
from collections import Counter

import fifth_stats as S
from fifth_words import F_LISTED

BEFORE, ROOM, REACH, SKIP = 24, 200, 400, 8       # words before a place, room after it, reach, words left out
APART, GRID, CLEAR = 60, 40, 100                  # two spots, plain places, distance from explanation words
LEAST_WORKS = 150
HABIT_SUPPORT, HABIT_AGAINST = S.ONE // 10, 15 * S.ONE // 100

FEW_WORKS = 3                                     # sentences found in more works are left out
EXPLAINED_WITHIN = 12                             # an explanation word this soon after a quotation
LINE, LOOSE, FAR = 40, 60, 460                    # words of each line, words left out, last word looked at
LEAST_STRETCH = ROOM - LOOSE                      # the same room after a quotation as in test 1
LEAST_EXPLAINED = 60
READ_SUPPORT, READ_AGAINST = 5 * S.ONE // 100, 10 * S.ONE // 100
DRAWS, LIMIT_DRAWS = 99999, 9999
AUTHORS = ("BB", "BH")
VERSIONS = "a further shared run without a word of saying"


def mean(values):
    return sum(values) // len(values)


# Test 1

def pair_shares(spots, near=False):
    """For every two words, x before y in the sentence: [spots in that order, all spots that count]."""
    out = []
    for i in range(len(spots) - 1):
        for j in range(i + 1, len(spots)):
            good = total = 0
            for a in spots[i]:
                for b in spots[j]:
                    if (abs(a - b) < APART) == near:
                        total += 1
                        good += a < b
            if total:
                out.append((good, total))
    return out


def place_score(pairs):
    return mean([S.share(g, t) for g, t in pairs])


class Order:
    """Test 1. One row for every explained and plain place."""

    def __init__(self, study):
        self.s, self.with_both = study, None

    def places(self, r):
        """(kind, first word, last word, reason or '') for record r. The reason says why a place is left out."""
        t = self.s.t
        lo, hi = t.start[r], t.start[r + 1]
        i = bisect_left(self.s.back, (lo, 0))
        while i < len(self.s.back) and self.s.back[i][0] < hi:
            first, last = self.s.back[i]
            reason = "before" if first - BEFORE < lo else "after" if hi - 1 - last < ROOM else ""
            yield "explained", first, last, reason
            i += 1
        for place in range(lo + GRID - 1, hi, GRID):
            if place - BEFORE < lo or hi - 1 - place < ROOM:
                yield "plain", place, place, "room"
            elif self.s.marks_in(max(lo, place - CLEAR), min(hi - 1, place + CLEAR)):
                yield "plain", place, place, "explanation word near"
            else:
                yield "plain", place, place, ""

    def _beside(self, i, step, lo, hi):
        """The next compared word on one side of word i, or -1 at the edge of the record."""
        key, j = self.s.key, i + step
        while lo <= j < hi:
            if key[j]:
                return key[j]
            j += step
        return -1

    def measure(self, r, words, last, spots):
        """Score the return of the words at places `words`, looking behind word `last`.

        pairs counts. The others are reported apart: near, pairs closer than 60 words; changed, spots where both
        neighbours differ from those in the sentence; unlisted, without the words that explanation phrases
        are made of, which stand in explained sentences but never in plain ones.
        """
        s, t = self.s, self.s.t
        lo, hi = t.start[r], t.start[r + 1]
        telling, count = s.telling[t.author[r]], Counter(s.cut[i] for i in words)
        chosen = [i for i in words if telling[s.cut[i]] and count[s.cut[i]] == 1]
        a, b = last + SKIP + 1, min(last + REACH, hi - 1)
        found, changed, unlisted = [], [], []
        for i in chosen:
            places = spots.get(s.cut[i], ())
            here = places[bisect_left(places, a):bisect_right(places, b)]
            if here:
                found.append(here)
                if not s.flag_form[t.form[i]] & F_LISTED:
                    unlisted.append(here)
                left, right = self._beside(i, -1, lo, hi), self._beside(i, 1, lo, hi)
                other = [j for j in here
                         if self._beside(j, -1, lo, hi) != left and self._beside(j, 1, lo, hi) != right]
                if other:
                    changed.append(other)
        return {"telling": len(chosen), "returning": len(found), "pairs": pair_shares(found),
                "near": pair_shares(found, True), "changed": pair_shares(changed), "unlisted": pair_shares(unlisted)}

    def run(self):
        """(rows of usable places, counts of all places by author, language, kind and reason).

        with_both is then the number of works that have a place of each kind, scored or not. A work votes only if
        both kinds have a pair of words 60 apart, so fewer works vote.
        """
        t, rows, counts, kinds = self.s.t, [], Counter(), {}
        for r in range(t.records):
            spots = kept = None
            for kind, first, last, reason in self.places(r):
                base = (t.author[r], t.language[r], kind)
                counts[base + (reason or "taken",)] += 1
                if reason:
                    continue
                kinds.setdefault(t.work[r], set()).add(kind)
                spots = self.s.spots(r) if spots is None else spots
                found = self.measure(r, range(first - BEFORE, first), last, spots)
                again = kind == "explained" and kept is not None and first - kept < BEFORE
                if kind == "explained" and not again:
                    kept = first
                if found["pairs"] or found["near"]:
                    rows.append(dict(found, record=r, kind=kind, first=first, last=last, again=again,
                                     doubtful=kind == "explained" and first in self.s.doubtful))
                if found["pairs"]:
                    counts[base + ("usable",)] += 1
        self.with_both = sum(len(k) == 2 for k in kinds.values())
        return rows, counts

    def quotations(self, quotes):
        """The same score for quoted sentences, explained and cited. Reported apart."""
        t, rows, held = self.s.t, [], None
        for q in quotes:
            r = q["record"]
            if t.start[r + 1] - 1 - q["end"] < ROOM:
                continue
            if held != r:
                held, spots = r, self.s.spots(r)
            found = self.measure(r, range(q["first"], q["last"] + 1), q["end"], spots)
            if found["pairs"]:
                rows.append(dict(found, record=r, kind="explained" if is_explained(self.s, q) else "plain",
                                 first=q["first"], last=q["last"]))
        return rows


def votes(study, rows, what="pairs", only=lambda row: True):
    """One line for each work: mean score of its explained places, and of its plain places, or None."""
    held = {}
    for row in rows:
        if row[what] and only(row):
            slot = held.setdefault(study.t.work[row["record"]], {"explained": [], "plain": []})
            slot[row["kind"]].append(place_score(row[what]))
    authors, out = study.t.work_author(), []
    for w in sorted(held):
        e, q = held[w]["explained"], held[w]["plain"]
        out.append({"work": w, "author": authors[w], "explained": mean(e) if e else None,
                    "plain": mean(q) if q else None, "explained_places": len(e), "plain_places": len(q)})
    return out


def order_result(table, draws=DRAWS, limit_draws=LIMIT_DRAWS, name=()):
    """The registered numbers of test 1 from the table of votes."""
    both = [v for v in table if v["explained"] is not None and v["plain"] is not None]
    rows = [(v["explained"] - v["plain"], v["plain"], v["author"]) for v in both]
    out = {"works": len(rows), "works_without_explained": sum(v["explained"] is None for v in table),
           "works_without_plain": sum(v["plain"] is None for v in table), "p": None, "habit": None,
           "low": None, "high": None, "high_one_sided": None, "authors": {}}
    if not rows:
        return out
    n = len(rows)
    hits, all_draws = S.swap_test([d for d, _, _ in rows], draws, S.Draw(*name))
    groups = [[(d, q) for d, q, a in rows if a == author] for author in sorted({a for _, _, a in rows})]
    low, high, one_sided = S.habit_limits(groups, limit_draws, S.Draw("test 1", "limits", *name))
    out.update(p=S.p_of(hits, all_draws), hits=hits, draws=all_draws, low=low, high=high, high_one_sided=one_sided,
               habit=S.habit(sum(d for d, _, _ in rows), sum(q for _, q, _ in rows), n),
               explained=mean([d + q for d, q, _ in rows]), plain=mean([q for _, q, _ in rows]))
    for author in AUTHORS:
        mine = [(d, q) for d, q, a in rows if a == author]
        if mine:
            out["authors"][author] = {"works": len(mine), "difference": mean([d for d, _ in mine]),
                                      "habit": S.habit(sum(d for d, _ in mine), sum(q for _, q in mine), len(mine))}
    return out


def decide_order(result, adjusted_p, enough):
    """Support, against or inconclusive, by the registered limits. `enough` is false if a check failed."""
    if result["works"] < LEAST_WORKS:
        return "inconclusive", "fewer than 150 works with a scored place of both kinds"
    if result["habit"] is None:
        return "inconclusive", "the habit cannot be formed"
    if not enough:
        return "inconclusive", "a planted check or the check of places failed"
    if result["high"] < HABIT_AGAINST:
        return "against", "the upper limit of the habit is below .15"
    signs = [result["authors"].get(a, {}).get("difference", 0) > 0 for a in AUTHORS]
    if adjusted_p <= S.ALPHA and result["habit"] >= HABIT_SUPPORT and all(signs):
        return "support", ""
    return "inconclusive", "neither the conditions for support nor the one for against are met"


# Test 2

def is_explained(study, quote):
    """An explanation word begins within the twelve words after the end of the quotation."""
    r = quote["record"]
    return study.mark_starts_in(quote["end"] + 1, min(quote["end"] + EXPLAINED_WITHIN, study.t.start[r + 1] - 1))


class ReadingOn:
    """Test 2. The lines of the source are written down before the quoting text is scored."""

    def __init__(self, study, runs):
        self.s, self.runs = study, runs

    def rows(self, quotes):
        """One row for every quotation with a source, with the reason if it is left out."""
        by_record = {}
        for q in quotes:
            by_record.setdefault(q["record"], []).append(q)
        out = [self._row(q, by_record[q["record"]], "") for q in quotes if q["source"]]
        out += [self._row(q, (), VERSIONS) for q in self.runs.versions if q["source"]]
        return sorted(out, key=lambda x: (x["record"], x["first"], x["last"], x["reason"]))

    def _row(self, q, others, reason):
        src = q["source"]
        row = {"record": q["record"], "first": q["first"], "last": q["last"], "end": q["end"], "words": q["words"],
               "works": q["works"], "source": src["record"], "source_first": src["source_first"],
               "source_last": src["source_last"], "source_words": src["words"],
               "kind": "explained" if is_explained(self.s, q) else "cited",
               "next": [], "previous": [], "next_all": [], "previous_all": [], "from": None, "to": None}
        row["reason"] = reason or self._reason(row, others)
        return row

    def _reason(self, row, others):
        s, t = self.s, self.s.t
        r, sr = row["record"], row["source"]
        if row["works"] > FEW_WORKS:
            return "sentence in more than three works"
        a, b = row["source_first"], row["source_last"]
        if a - LINE < t.start[sr] or b + LINE > t.start[sr + 1] - 1:
            return "fewer than 40 words before or after the sentence in the source"
        row["from"] = row["end"] + LOOSE + 1
        end = min(row["end"] + FAR, t.start[r + 1] - 1)
        for q in others:
            if row["end"] < q["first"] <= end and self.runs.stands_in(sr, q):
                end = q["first"] - 1
        row["to"] = end
        if end - row["from"] + 1 < LEAST_STRETCH:
            return "fewer than 140 words to look at"
        sentence = set(s.cut[row["first"]:row["end"] + 1]) | set(s.cut[a:b + 1])
        after, before = set(s.cut[b + 1:b + LINE + 1]), set(s.cut[a - LINE:a])
        one, two = s.telling[t.author[r]], s.telling[t.author[sr]]
        for name, line, other in (("next", after, before), ("previous", before, after)):
            good = [c for c in line if one[c] and two[c]]
            row[name + "_all"] = sorted(s.cuts[c] for c in good)
            row[name] = sorted(s.cuts[c] for c in good if c not in other and c not in sentence)
        if not row["next"] or not row["previous"]:
            return "no telling word in one of the lines"
        return ""

    def _beyond(self, i, step, r):
        """The nearest compared word beyond place i in record r, as a list of one place or none."""
        lo, hi = self.s.t.start[r], self.s.t.start[r + 1]
        i += step
        while lo <= i < hi:
            if self.s.key[i]:
                return [i]
            i += step
        return []

    def line_pairs(self, row):
        """What counts as quoted from the lines: (two words in a row by match letters, by cut form, every second word).

        A row may reach over the end of a line into the sentence or beyond, so one word more is taken on each side.
        """
        s, by_key, by_cut, second = self.s, set(), set(), set()
        for lo, hi in ((row["source_last"] + 1, row["source_last"] + LINE),
                       (row["source_first"] - LINE, row["source_first"] - 1)):
            line = self._beyond(lo, -1, row["source"]) + [i for i in range(lo, hi + 1) if s.key[i]] \
                + self._beyond(hi, 1, row["source"])
            by_key.update((s.key[i], s.key[j]) for i, j in zip(line, line[1:]))
            by_cut.update((s.cut[i], s.cut[j]) for i, j in zip(line, line[1:]))
            second.update((s.key[i], s.key[j]) for i, j in zip(line, line[2:]))
        return by_key, by_cut, second

    def stretch(self, row):
        """Cut forms and compared words of the stretch, with two words more on either side for the blanking."""
        s, r = self.s, row["record"]
        lo, hi = row["from"], row["to"]
        for _ in range(2):
            lo = (self._beyond(lo, -1, r) or [lo])[0]
            hi = (self._beyond(hi, 1, r) or [hi])[0]
        return list(s.cut[lo:hi + 1]), list(s.key[lo:hi + 1]), row["from"] - lo, row["to"] - lo


def standing(cuts, keys, inner, pairs, wanted, loose=False):
    """(wanted cut forms that stand in the inner part, words blanked there). Words quoted in a row are blanked.

    With `loose`, words that agree with every second word of a line are blanked as well.
    """
    by_key, by_cut, second = pairs
    stream, blank = [i for i, k in enumerate(keys) if k], set()
    for i, j in zip(stream, stream[1:]):
        if (keys[i], keys[j]) in by_key or (cuts[i], cuts[j]) in by_cut:
            blank.add(i)
            blank.add(j)
    if loose:
        for i, j in zip(stream, stream[2:]):
            if (keys[i], keys[j]) in second:
                blank.add(i)
                blank.add(j)
    lo, hi = inner
    return {cuts[i] for i in range(lo, hi + 1) if cuts[i] in wanted and i not in blank}, \
        sum(lo <= i <= hi for i in blank)


def line_score(found, following, previous):
    """Share of the next line's words that stand there, less the same share of the previous line's words."""
    return S.share(len(found & following), len(following)) - S.share(len(found & previous), len(previous))


def score_lines(reading, rows, words):
    """Score every usable row. `words` maps a cut form's spelling to its number in the texts.

    score      words of one line only, not in the sentence: what is counted
    score_all  all telling words of each line, the plan's literal share: must agree before anything is supported
    score_loose  like score, but with looser quotation blanked too: reported apart
    """
    out = []
    for row in rows:
        if row["reason"]:
            continue
        following, previous, all_next, all_previous = (
            {words[w] for w in row[k]} for k in ("next", "previous", "next_all", "previous_all"))
        cuts, keys, lo, hi = reading.stretch(row)
        pairs, wanted = reading.line_pairs(row), all_next | all_previous
        found, blank = standing(cuts, keys, (lo, hi), pairs, wanted)
        loose, _ = standing(cuts, keys, (lo, hi), pairs, wanted, True)
        out.append(dict(row, found_next=len(found & following), found_previous=len(found & previous),
                        blanked=blank, score=line_score(found, following, previous),
                        score_all=line_score(found, all_next, all_previous),
                        score_loose=line_score(loose, following, previous)))
    return out


def reading_votes(study, scored, what="score"):
    """One line for each work: its vote for explained and for cited quotations, or None."""
    held = {}
    for row in scored:
        slot = held.setdefault(study.t.work[row["record"]], {"explained": [], "cited": []})
        slot[row["kind"]].append(row[what])
    authors = study.t.work_author()
    return [{"work": w, "author": authors[w],
             "explained": mean(held[w]["explained"]) if held[w]["explained"] else None,
             "cited": mean(held[w]["cited"]) if held[w]["cited"] else None,
             "explained_places": len(held[w]["explained"]), "cited_places": len(held[w]["cited"])}
            for w in sorted(held)]


def reading_result(table, draws=DRAWS, limit_draws=LIMIT_DRAWS, name=()):
    """p of the deal, and both measures of it with their limits."""
    works = [(v["author"], v["explained"], v["cited"]) for v in table]
    none = {"value": None, "low": None, "high": None, "high_one_sided": None}
    out = {"explained_works": sum(w[1] is not None for w in works), "cited_works": sum(w[2] is not None for w in works),
           "works_with_both": sum(w[1] is not None and w[2] is not None for w in works),
           "p": None, "pooled": dict(none), "dealt": dict(none), "authors": {}}
    for author, (both, difference, e, c, sum_e, sum_c) in S.strata(works).items():
        out["authors"][author] = {
            "works with both kinds": both, "their difference": difference // both if both else None,
            "works with explained only": e, "works with cited only": c,
            "difference of these": (sum_e * c - sum_c * e) // (e * c) if e and c else None}
    values = {"pooled": S.gap(works), "dealt": S.contrast(works)}
    if values["pooled"] is None:
        return out
    hits, all_draws = S.deal_test(works, draws, S.Draw(*name))
    limits = S.deal_limits(works, limit_draws, S.Draw("test 2", "limits", *name))
    out.update(p=S.p_of(hits, all_draws), hits=hits, draws=all_draws,
               explained=mean([w[1] for w in works if w[1] is not None]),
               cited=mean([w[2] for w in works if w[2] is not None]))
    for (key, value), (low, high, one_sided) in zip(values.items(), limits):
        if value is not None:
            out[key] = {"value": value, "low": low, "high": high, "high_one_sided": one_sided}
    return out


def reading_p(result, whole):
    """The larger p of the counted and the literal share, so that neither can carry a decision alone."""
    return None if result["p"] is None or whole["p"] is None else max(result["p"], whole["p"])


def decide_reading(result, whole, adjusted_p, enough):
    """The registered limits, applied to both measures of the deal. `whole` has the plan's literal shares."""
    if result["explained_works"] < LEAST_EXPLAINED:
        return "inconclusive", "fewer than 60 works with an explained quotation and a source"
    if result["pooled"]["value"] is None or result["dealt"]["value"] is None:
        return "inconclusive", "no author has quotations of both kinds that can be exchanged"
    if not enough:
        return "inconclusive", "the planted check failed"
    said = {}
    for key in ("pooled", "dealt"):
        x = result[key]
        said[key] = "against" if x["high"] < READ_AGAINST else \
            "support" if adjusted_p <= S.ALPHA and x["value"] >= READ_SUPPORT else "inconclusive"
    if said["pooled"] != said["dealt"]:
        return "inconclusive", "the plan's pooled measure says {}, the contrast that the deal tests says {}".format(
            said["pooled"], said["dealt"])
    if said["pooled"] == "against":
        return "against", "the upper limits are below 10 words in 100"
    if said["pooled"] == "support":
        if all(whole[k]["value"] is not None and whole[k]["value"] >= READ_SUPPORT for k in ("pooled", "dealt")):
            return "support", ""
        return "inconclusive", "counted over all telling words of a line it is less than 5 in 100"
    return "inconclusive", "neither the conditions for support nor the one for against are met"


def without_each_source(study, scored):
    """Lowest and highest value of both measures if the quotations from one source work are left out, one by one.

    Quoting works that share a source are drawn as if they were independent. This shows how much rests on one."""
    out = {"pooled": [], "dealt": []}
    for w in sorted({study.t.work[row["source"]] for row in scored}):
        works = [(v["author"], v["explained"], v["cited"]) for v in reading_votes(
            study, [row for row in scored if study.t.work[row["source"]] != w])]
        for key, value in (("pooled", S.gap(works)), ("dealt", S.contrast(works))):
            if value is not None:
                out[key].append(value)
    return {k: {"low": min(v), "high": max(v), "sources": len(v)} if v else None for k, v in out.items()}
