"""Tests 1 and 2 of plan.md.

Nothing here says why words return in an order. A list taken up item by item, a commentary that follows its
text and any other ordinary habit of prose give the same score as a deliberate thread.
"""
from bisect import bisect_left, bisect_right
from collections import Counter

import fifth_stats as S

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


def mean(values):
    return sum(values) // len(values)


def place_score(pairs):
    return mean([S.share(g, t) for g, t in pairs])


class Order:
    """Test 1. One row for every explained and plain place."""

    def __init__(self, study):
        self.s = study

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
        """Score the return of the words at places `words`, looking behind word `last`."""
        s, t = self.s, self.s.t
        lo, hi = t.start[r], t.start[r + 1]
        telling, count = s.telling[t.author[r]], Counter(s.cut[i] for i in words)
        chosen = [i for i in words if telling[s.cut[i]] and count[s.cut[i]] == 1]
        a, b = last + SKIP + 1, min(last + REACH, hi - 1)
        found, changed = [], []
        for i in chosen:
            places = spots.get(s.cut[i], ())
            here = places[bisect_left(places, a):bisect_right(places, b)]
            if here:
                found.append(here)
                left, right = self._beside(i, -1, lo, hi), self._beside(i, 1, lo, hi)
                other = [j for j in here
                         if self._beside(j, -1, lo, hi) != left and self._beside(j, 1, lo, hi) != right]
                if other:
                    changed.append(other)
        return {"telling": len(chosen), "returning": len(found), "pairs": pair_shares(found),
                "near": pair_shares(found, True), "changed": pair_shares(changed)}

    def run(self):
        """(rows of usable places, counts of all places by author, language, kind and reason)."""
        t, rows, counts = self.s.t, [], Counter()
        for r in range(t.records):
            spots = None
            for kind, first, last, reason in self.places(r):
                base = (t.author[r], t.language[r], kind)
                counts[base + (reason or "taken",)] += 1
                if reason:
                    continue
                spots = self.s.spots(r) if spots is None else spots
                found = self.measure(r, range(first - BEFORE, first), last, spots)
                if found["pairs"] or found["near"]:
                    rows.append(dict(found, record=r, kind=kind, first=first, last=last))
                if found["pairs"]:
                    counts[base + ("usable",)] += 1
        return rows, counts

    def quotations(self, quotes):
        """The same score for quoted sentences, explained and cited. Reported apart."""
        t, rows, held = self.s.t, [], None
        for q in quotes:
            r = q["record"]
            if t.start[r + 1] - 1 - q["last"] < ROOM:
                continue
            if held != r:
                held, spots = r, self.s.spots(r)
            found = self.measure(r, range(q["first"], q["last"] + 1), q["last"], spots)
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
           "low": None, "high": None, "authors": {}}
    if not rows:
        return out
    n = len(rows)
    hits, all_draws = S.swap_test([d for d, _, _ in rows], draws, S.Draw(*name))
    groups = [[(d, q) for d, q, a in rows if a == author] for author in sorted({a for _, _, a in rows})]
    low, high = S.habit_limits(groups, limit_draws, S.Draw("test 1", "limits", *name))
    out.update(p=S.p_of(hits, all_draws), hits=hits, draws=all_draws, low=low, high=high,
               habit=S.habit(sum(d for d, _, _ in rows), sum(q for _, q, _ in rows), n),
               explained=mean([d + q for d, q, _ in rows]), plain=mean([q for _, q, _ in rows]))
    for author in AUTHORS:
        mine = [(d, q) for d, q, a in rows if a == author]
        if mine:
            out["authors"][author] = {"works": len(mine), "difference": mean([d for d, _ in mine]),
                                      "habit": S.habit(sum(d for d, _ in mine), sum(q for _, q in mine), len(mine))}
    return out


def decide_order(result, adjusted_p, enough=True):
    """Support, against or inconclusive, by the registered limits. `enough` is false if a check failed."""
    if result["works"] < LEAST_WORKS or result["habit"] is None:
        return "inconclusive", "fewer than 150 works with both kinds of place"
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
    """An explanation word begins within the twelve words after the quotation."""
    r = quote["record"]
    return study.mark_starts_in(quote["last"] + 1, min(quote["last"] + EXPLAINED_WITHIN, study.t.start[r + 1] - 1))


class ReadingOn:
    """Test 2. The lines of the source are written down before the quoting text is scored."""

    def __init__(self, study, runs):
        self.s, self.runs = study, runs

    def rows(self, quotes):
        """One row for every quotation with a source, with the reason if it is left out."""
        s, t, out = self.s, self.s.t, []
        for q in quotes:
            if not q["source"]:
                continue
            r, src = q["record"], q["source"]
            sr, first, last = src["record"], src["first"], src["last"]
            row = {"record": r, "first": first, "last": last, "words": src["words"], "works": src["works"],
                   "source": sr, "source_first": src["source_first"], "source_last": src["source_last"],
                   "kind": "explained" if is_explained(s, {"record": r, "last": last}) else "cited",
                   "next": [], "previous": [], "from": None, "to": None}
            row["reason"] = self._reason(row, quotes)
            out.append(row)
        return out

    def _reason(self, row, quotes):
        s, t = self.s, self.s.t
        r, sr = row["record"], row["source"]
        if row["works"] > FEW_WORKS:
            return "sentence in more than three works"
        if self.runs.unannounced(t.work[r], t.work[sr]):
            return "a further shared run without a word of saying"
        a, b = row["source_first"], row["source_last"]
        if a - LINE < t.start[sr] or b + LINE > t.start[sr + 1] - 1:
            return "fewer than 40 words before or after the sentence in the source"
        row["from"] = row["last"] + LOOSE + 1
        end = min(row["last"] + FAR, t.start[r + 1] - 1)
        for q in quotes:
            if q["record"] == r and sr in q["partners"] and q["first"] > row["last"]:
                end = min(end, q["first"] - 1)
        row["to"] = end
        if end - row["from"] + 1 < LEAST_STRETCH:
            return "fewer than 140 words to look at"
        sentence = {s.cut[i] for i in range(row["first"], row["last"] + 1)}
        sentence |= {s.cut[i] for i in range(a, b + 1)}
        after = {s.cut[i] for i in range(b + 1, b + LINE + 1)}
        before = {s.cut[i] for i in range(a - LINE, a)}
        one, two = s.telling[t.author[r]], s.telling[t.author[sr]]
        for name, line, other in (("next", after, before), ("previous", before, after)):
            row[name] = sorted(s.cuts[c] for c in line - other - sentence if one[c] and two[c])
        if not row["next"] or not row["previous"]:
            return "no telling word in one of the lines"
        return ""

    def line_pairs(self, row):
        """Every two compared words in a row of either line."""
        s, out = self.s, set()
        for lo, hi in ((row["source_last"] + 1, row["source_last"] + LINE),
                       (row["source_first"] - LINE, row["source_first"] - 1)):
            keys = [s.key[i] for i in range(lo, hi + 1) if s.key[i]]
            out.update(zip(keys, keys[1:]))
        return out

    def stretch(self, row):
        """Cut forms and compared words of the stretch, with one word more on either side for the blanking."""
        s, t = self.s, self.s.t
        a, b = row["from"], row["to"]
        lo, hi = a, b
        while lo > t.start[row["record"]] and lo > a - 3:
            lo -= 1
            if s.key[lo]:
                break
        while hi < t.start[row["record"] + 1] - 1 and hi < b + 3:
            hi += 1
            if s.key[hi]:
                break
        return list(s.cut[lo:hi + 1]), list(s.key[lo:hi + 1]), a - lo, b - lo


def standing(cuts, keys, inner, pairs, wanted):
    """Which wanted cut forms stand in the inner part, once words quoted in a row are blanked."""
    stream = [i for i, k in enumerate(keys) if k]
    blank = set()
    for i, j in zip(stream, stream[1:]):
        if (keys[i], keys[j]) in pairs:
            blank.add(i)
            blank.add(j)
    lo, hi = inner
    return {cuts[i] for i in range(lo, hi + 1) if cuts[i] in wanted and i not in blank}, \
        sum(lo <= i <= hi for i in blank)


def line_score(found, following, previous):
    """Share of the next line's words that stand there, less the same share of the previous line's words."""
    return S.share(len(found & following), len(following)) - S.share(len(found & previous), len(previous))


def score_lines(reading, rows, words):
    """Score every usable row. `words` maps a cut form's spelling to its number in the texts."""
    out = []
    for row in rows:
        if row["reason"]:
            continue
        following, previous = {words[w] for w in row["next"]}, {words[w] for w in row["previous"]}
        cuts, keys, lo, hi = reading.stretch(row)
        found, blank = standing(cuts, keys, (lo, hi), reading.line_pairs(row), following | previous)
        out.append(dict(row, found_next=len(found & following), found_previous=len(found & previous),
                        blanked=blank, score=line_score(found, following, previous)))
    return out


def reading_votes(study, scored):
    """One line for each work: its vote for explained and for cited quotations, or None."""
    held = {}
    for row in scored:
        slot = held.setdefault(study.t.work[row["record"]], {"explained": [], "cited": []})
        slot[row["kind"]].append(row["score"])
    authors = study.t.work_author()
    return [{"work": w, "author": authors[w],
             "explained": mean(held[w]["explained"]) if held[w]["explained"] else None,
             "cited": mean(held[w]["cited"]) if held[w]["cited"] else None,
             "explained_places": len(held[w]["explained"]), "cited_places": len(held[w]["cited"])}
            for w in sorted(held)]


def reading_result(table, draws=DRAWS, limit_draws=LIMIT_DRAWS, name=()):
    works = [(v["author"], v["explained"], v["cited"]) for v in table]
    out = {"explained_works": sum(w[1] is not None for w in works), "cited_works": sum(w[2] is not None for w in works),
           "works_with_both": sum(w[1] is not None and w[2] is not None for w in works),
           "p": None, "reading_on": None, "low": None, "high": None, "authors": {}}
    value = S.gap(works)
    if value is None:
        return out
    hits, all_draws = S.deal_test(works, draws, S.Draw(*name))
    low, high = S.gap_limits(works, limit_draws, S.Draw("test 2", "limits", *name))
    out.update(p=S.p_of(hits, all_draws), hits=hits, draws=all_draws, reading_on=value, low=low, high=high,
               explained=mean([w[1] for w in works if w[1] is not None]),
               cited=mean([w[2] for w in works if w[2] is not None]))
    for author in AUTHORS:
        mine = [w for w in works if w[0] == author]
        if mine:
            out["authors"][author] = {"explained_works": sum(w[1] is not None for w in mine),
                                      "cited_works": sum(w[2] is not None for w in mine), "reading_on": S.gap(mine)}
    return out


def decide_reading(result, adjusted_p, enough=True):
    if result["explained_works"] < LEAST_EXPLAINED or result["reading_on"] is None:
        return "inconclusive", "fewer than 60 works with an explained quotation and a source"
    if not enough:
        return "inconclusive", "the planted check failed"
    if result["high"] < READ_AGAINST:
        return "against", "the upper limit is below 10 words in 100"
    if adjusted_p <= S.ALPHA and result["reading_on"] >= READ_SUPPORT:
        return "support", ""
    return "inconclusive", "neither the conditions for support nor the one for against are met"
