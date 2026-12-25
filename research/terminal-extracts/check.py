#!/usr/bin/env python3
"""Find whole short works that recur inside, or at the close of, longer works.

Usage: python3 -B check.py RAW OUT

Offline, Python 3.9 standard library only. The rules are explained in seam.md.
Every rule is a constant below and none is changed by the data.
OUT/public has no source wording. OUT/private quotes the source.
"""
import csv
import hashlib
import sys
import time
import unicodedata
from array import array
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from math import comb, fsum
from pathlib import Path

PANELS = ("BB", "BH")        # works tested; every panel counts towards rarity
MIN_S, MAX_S = 20, 250       # length of a short work, in joined tokens
COVER = 0.80                 # least share of matched tokens, on both sides
GRID = (0.70, 0.80, 0.90)    # sensitivity only
EDGE = 4                     # tokens allowed outside a match at a host's edge
MIN_BODY = 20                # least host text outside the match (or half of S)
SEED_DF = 12                 # 4-grams in more families than this are not seeds
RARE_DF = 4                  # a rare 4-gram occurs in at most this many families
MIN_RARE = 6                 # least number of rare shared 4-grams
RARE_SHARE = 0.50            # least rare share among the shared 4-grams
CUE_SPAN = 6                 # host tokens searched for a citation cue
SLOT_BITS = 25               # size of the repeat filter; affects memory only
PLACES = ("TERMINAL", "INITIAL", "INTERIOR")
CLASSES = PLACES + ("CITED", "WHOLE", "LONGER", "COMMON")

# Already seen before the rules were written: never counted as new evidence.
EXPOSED = ("BB00461", "BB00674", "BB00675")
# Counted by hand from public.txt for BB00674 in BB00461:
# class, matched tokens, start paragraph and word, end paragraph and word.
EXPECTED = ("TERMINAL", 31, 8, 33, 8, 70)

LEADS = ("و", "می", "نمی")
CUES = ("قوله", "قال", "یقول", "نزل", "نازل", "فرمود", "فرموده", "فرمودند",
        "فرموده‌اند", "میفرماید", "میفرمایند", "مذکور", "مسطور")
ENDERS = ("انتهی",)

FOLD_TO = {
    "ى": "ی", "ي": "ی", "ې": "ی",
    "ے": "ی",                                        # yeh forms
    "ك": "ک", "ڪ": "ک",                    # kaf forms
    "ة": "ه", "ھ": "ه", "ہ": "ه",
    "ۃ": "ه", "ە": "ه",                    # heh, teh marbuta
    "ٱ": "ا",                                        # alef wasla
    "ء": "", "ٴ": "",                                # bare hamza
}


# ---------------------------------------------------------------- wording

class Fold(dict):
    """Character table for str.translate, filled as characters are met."""

    def __missing__(self, code):
        parts = unicodedata.normalize("NFKD", chr(code))
        value = "".join(FOLD_TO.get(c, c) for c in parts
                        if unicodedata.category(c) == "Lo")
        self[code] = value
        return value


class Vocab(dict):
    """Written form -> integer for its folded form; 0 means no letters."""

    def __init__(self):
        super().__init__()
        self.fold = Fold()
        self.index = {"": 0}
        self.words = [""]
        self.glued = {}
        self.lead = {self.number(w.translate(self.fold)) for w in LEADS}

    def number(self, word):
        found = self.index.get(word)
        if found is None:
            found = self.index[word] = len(self.words)
            self.words.append(word)
        return found

    def __missing__(self, written):
        found = self[written] = self.number(written.translate(self.fold))
        return found

    def glue(self, left, right):
        key = (left, right)
        found = self.glued.get(key)
        if found is None:
            found = self.number(self.words[left] + self.words[right])
            self.glued[key] = found
        return found

    def join(self, written):
        """Fold one paragraph and attach detached leads to the next word.

        Returns token numbers and the first and last written-word index
        (from 1) that each token covers.
        """
        out, first, last = [], [], []
        hold = hold_at = hold_last = 0
        lead = self.lead
        for k, form in enumerate(written, 1):
            t = self[form]
            if not t:
                continue
            at = k
            is_lead = t in lead
            if hold:
                t = self.glue(hold, t)
                at = hold_at
                hold = 0
            if is_lead:
                hold, hold_at, hold_last = t, at, k
                continue
            out.append(t)
            first.append(at)
            last.append(k)
        if hold:
            out.append(hold)
            first.append(hold_at)
            last.append(hold_last)
        return out, first, last

    def codes(self, words):
        return {self.number((lead + w).translate(self.fold))
                for w in words for lead in ("", "و")}


# ---------------------------------------------------------------- input

class Record:
    __slots__ = ("pin", "family", "panel", "lang", "split", "fam",
                 "toks", "ends", "raw_ends")

    def __init__(self, pin, family, panel, lang, split):
        self.pin, self.family, self.panel = pin, family, panel
        self.lang, self.split, self.fam = lang, split, 0
        self.toks, self.ends, self.raw_ends = array("i"), array("i"), array("i")


def rows(path):
    with open(path, encoding="utf-8-sig", newline="\n") as handle:
        for line in handle:
            cells = line.rstrip("\r\n").split("\t")
            if len(cells) < 2 or not cells[0].strip():
                continue
            yield cells[0], int(cells[1]), cells[2:]


def load(raw, vocab):
    meta = {}
    with open(raw / "records.csv", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            meta[row["pin"]] = (row["family"], row["panel"], row["lang"],
                                row["split"])
    recs, place, strays = [], {}, set()
    current, rec, written = None, None, 0
    for pin, _, words in rows(raw / "forms.tsv"):
        if pin not in meta:
            strays.add(pin)
            continue
        if pin != current:
            if pin in place:
                raise SystemExit("rows of one record are not contiguous: " + pin)
            place[pin] = len(recs)
            rec = Record(pin, *meta[pin])
            recs.append(rec)
            current, written = pin, 0
        rec.toks.extend(vocab.join(words)[0])
        rec.ends.append(len(rec.toks))
        written += len(words) - words.count("")
        rec.raw_ends.append(written)
    numbers = {}
    for rec in recs:
        rec.fam = numbers.setdefault(rec.family, len(numbers) + 1)
    notes = [("input", "records_in_csv", len(meta)),
             ("input", "records_with_text", len(recs)),
             ("input", "text_records_absent_from_csv", len(strays)),
             ("input", "families", len(numbers)),
             ("input", "written_words", sum(r.raw_ends[-1] for r in recs)),
             ("input", "joined_tokens", sum(len(r.toks) for r in recs))]
    return recs, place, notes


def compare(raw, recs, place):
    """Do paragraph lengths in forms.tsv agree with records.tsv?"""
    seen = agree = absent = 0
    with open(raw / "records.tsv", encoding="utf-8-sig") as handle:
        for line in handle:
            cells = line.split()
            if not cells:
                continue
            seen += 1
            if cells[0] not in place:
                absent += 1
                continue
            n = int(cells[4])
            ends = [int(c) for c in cells[5:5 + n]]
            total = ends[-1] if ends else 0
            rest = len(cells) - 5 - n
            mine = set(recs[place[cells[0]]].raw_ends) - {0}
            # rest == total covers a file with no separate total field
            agree += rest in (total, total + 1) and set(ends) - {0} == mine
    return [("input", "records_tsv_rows", seen),
            ("input", "records_tsv_rows_agreeing_with_forms", agree),
            ("input", "records_tsv_rows_without_text", absent)]


# ---------------------------------------------------------------- search

def grams(t):
    """64-bit hashes of 4-token runs. Integer hashing is not randomised."""
    return map(hash, zip(t, t[1:], t[2:], t[3:]))


def make_units(recs, exposed):
    """S: whole short works. C and M: closing and middle control fragments of
    equal length, cut from an unrelated longer work of the same panel."""
    short = [i for i, r in enumerate(recs)
             if r.panel in PANELS and MIN_S <= len(r.toks) <= MAX_S]
    units = [("S", i, 0, len(recs[i].toks)) for i in short]
    pools = {p: sorted((i for i, r in enumerate(recs)
                        if r.panel == p and len(r.toks) >= 3 * MIN_S
                        and r.family not in exposed),
                       key=lambda i: recs[i].pin) for p in PANELS}
    for i in short:
        rec, pool = recs[i], pools[recs[i].panel]
        m = len(rec.toks)
        if not pool or rec.family in exposed:
            continue
        at = int(hashlib.sha256(rec.pin.encode()).hexdigest(), 16) % len(pool)
        for step in range(min(len(pool), 500)):
            d = pool[(at + step) % len(pool)]
            n = len(recs[d].toks)
            if n >= 3 * m and recs[d].family != rec.family:
                units.append(("C", d, n - m, n))
                units.append(("M", d, (n - m) // 2, (n - m) // 2 + m))
                break
    return units


def candidates(recs, units):
    """Pairs sharing enough uncommon 4-grams, wherever these fall in the host."""
    order = sorted(range(len(recs)), key=lambda i: (recs[i].family, recs[i].pin))
    # Pass 1: mark slots reached from two families. This may keep an unneeded
    # 4-gram but cannot lose one that two families share.
    mask = (1 << SLOT_BITS) - 1
    seen = array("i", [0]) * (1 << SLOT_BITS)
    multi = bytearray(1 << SLOT_BITS)
    for i in order:
        fam = recs[i].fam
        for h in grams(recs[i].toks):
            slot = h & mask
            was = seen[slot]
            if was != fam:
                if was:
                    multi[slot] = 1
                else:
                    seen[slot] = fam
    del seen
    number = {}
    for _, i, a, b in units:
        for h in grams(recs[i].toks[a:b]):
            if multi[h & mask] and h not in number:
                number[h] = len(number)
    del multi
    # Pass 2: exact family frequency, counted over every panel.
    df = array("i", [0]) * len(number)
    last = array("i", [0]) * len(number)
    hit_gram, hit_rec = array("i"), array("i")
    for i in order:
        fam = recs[i].fam
        for h in set(grams(recs[i].toks)):
            g = number.get(h)
            if g is None:
                continue
            hit_gram.append(g)
            hit_rec.append(i)
            if last[g] != fam:
                last[g] = fam
                df[g] += 1
    posts = defaultdict(list)
    for g, i in zip(hit_gram, hit_rec):
        if 2 <= df[g] <= SEED_DF and recs[i].panel in PANELS:
            posts[g].append(i)
    wanted = defaultdict(list)
    for u, (_, i, a, b) in enumerate(units):
        tally = Counter()
        for h in set(grams(recs[i].toks[a:b])):
            g = number.get(h)
            if g is not None:
                for j in posts.get(g, ()):
                    tally[j] += 1
        for j, count in tally.items():
            if count >= MIN_RARE and recs[j].fam != recs[i].fam:
                wanted[j].append(u)
    return wanted, number, df


def gap(left, right):
    return max(right.a - left.a - left.size, right.b - left.b - left.size)


def align(unit, own, spots, host):
    """Best single region of the host; ties go to the earliest region."""
    m = len(unit)
    slack = 4 + m // 5
    points = sorted((p - q, p, h) for h, q in own.items()
                    for p in spots.get(h, ()))
    if not points:
        return None
    best, live, left = None, Counter(), 0
    for shift, _, h in points:
        live[h] += 1
        while shift - points[left][0] > slack:
            old = points[left][2]
            live[old] -= 1
            if not live[old]:
                del live[old]
            left += 1
        if best is None or len(live) > best[0]:
            best = (len(live), points[left][0], shift)
    lo = max(0, best[1] - 4)
    hi = min(len(host), best[2] + m + 4)
    blocks = [x for x in SequenceMatcher(None, unit, list(host[lo:hi]), False)
              .get_matching_blocks() if x.size]
    # A stray single word far from the rest must not move an edge.
    while len(blocks) > 1 and blocks[0].size < 2 and gap(blocks[0], blocks[1]) > 3:
        blocks.pop(0)
    while len(blocks) > 1 and blocks[-1].size < 2 and gap(blocks[-2], blocks[-1]) > 3:
        blocks.pop()
    if not blocks:
        return None
    end = blocks[-1]
    return (blocks[0].a, end.a + end.size, lo + blocks[0].b,
            lo + end.b + end.size, sum(x.size for x in blocks))


def runs_on(donor, a, b, host, start, end):
    """Does a control fragment belong to a longer passage shared by both?"""
    sides = ((donor[max(0, a - 20):a], host[max(0, start - 20):start]),
             (donor[b:b + 20], host[end:end + 20]))
    for left, right in sides:
        blocks = SequenceMatcher(None, list(left), list(right),
                                 False).get_matching_blocks()
        if sum(x.size for x in blocks) >= 10:
            return True
    return False


def classify(recs, unit, j, start, end, shared, rare, cues, enders):
    kind, i, a, b = unit
    host = recs[j].toks
    n = len(host)
    if rare < MIN_RARE or rare < RARE_SHARE * shared:
        return "COMMON"
    if n - (end - start) < max(MIN_BODY, (b - a) / 2):
        return "WHOLE"
    if kind != "S" and runs_on(recs[i].toks, a, b, host, start, end):
        return "LONGER"
    if (cues & set(host[max(0, start - CUE_SPAN):start])
            or enders & set(host[end:end + EDGE])):
        return "CITED"
    if n - end <= EDGE:
        return "TERMINAL"
    if start <= EDGE:
        return "INITIAL"
    return "INTERIOR"


def examine(recs, units, wanted, number, df, cues, enders, exposed):
    links = []
    for j in sorted(wanted):
        host = recs[j].toks
        local, need = [], set()
        for u in wanted[j]:
            _, i, a, b = units[u]
            own = {}
            for q, h in enumerate(grams(recs[i].toks[a:b])):
                own.setdefault(h, q)
            local.append((u, own))
            need.update(own)
        spots = defaultdict(list)
        for p, h in enumerate(grams(host)):
            if h in need:
                spots[h].append(p)
        for u, own in local:
            kind, i, a, b = units[u]
            found = align(list(recs[i].toks[a:b]), own, spots, host)
            if found is None:
                continue
            q0, q1, start, end, matched = found
            cover, compact = matched / (b - a), matched / (end - start)
            if min(cover, compact) < min(GRID):
                continue
            shared = [h for h in own
                      if any(start <= p <= end - 4 for p in spots.get(h, ()))]
            rare = sum(df[number[h]] <= RARE_DF for h in shared)
            links.append({
                "u": u, "kind": kind, "s": i, "h": j, "s0": a + q0, "s1": a + q1,
                "start": start, "end": end, "matched": matched,
                "cover": cover, "compact": compact,
                "score": min(cover, compact), "shared": len(shared), "rare": rare,
                "class": classify(recs, units[u], j, start, end, len(shared),
                                  rare, cues, enders),
                "exposed": int(recs[i].family in exposed
                               or recs[j].family in exposed)})
    return links


# ---------------------------------------------------------------- counting

def groups(pairs):
    parent = {}

    def root(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in sorted(pairs):
        ra, rb = root(a), root(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)
    out = defaultdict(list)
    for x in sorted(parent):
        out[root(x)].append(x)
    return out


def families(recs, link):
    return recs[link["s"]].family, recs[link["h"]].family


def pins(recs, link):
    return recs[link["s"]].pin, recs[link["h"]].pin


def slots(recs, link):
    """Paragraph ends the passage could occupy, and how many are terminal."""
    host = recs[link["h"]]
    n, span = len(host.toks), link["end"] - link["start"]
    fit = {e for e in host.ends if e >= span}
    return len(fit), sum(n - e <= EDGE for e in fit)


def placement(recs, links):
    """One vote per linked family group, chosen by length and never by place."""
    placed = [x for x in links if x["class"] in PLACES]
    member = {}
    for name, fams in groups({families(recs, x) for x in placed}).items():
        for f in fams:
            member[f] = name
    votes = {}
    for x in sorted(placed, key=lambda x: (-x["matched"],) + pins(recs, x)):
        votes.setdefault(member[families(recs, x)[0]], x)
    chances, hits = [], 0
    for x in votes.values():
        total, terminal = slots(recs, x)
        if terminal < total:
            chances.append(terminal / total)
            hits += x["class"] == "TERMINAL"
    dist = [1.0]
    for p in chances:
        grown = [0.0] * (len(dist) + 1)
        for k, mass in enumerate(dist):
            grown[k] += mass * (1 - p)
            grown[k + 1] += mass * p
        dist = grown
    ends = Counter(x["class"] for x in votes.values())
    t, i = ends["TERMINAL"], ends["INITIAL"]
    upper = sum(comb(t + i, k) for k in range(max(t, i), t + i + 1)) / 2 ** (t + i)
    return [("test", "family_groups_voting", len(votes)),
            ("test", "groups_with_informative_host", len(chances)),
            ("test", "terminal_observed", hits),
            ("test", "terminal_expected_by_paragraph_placement",
             "%.3f" % fsum(chances)),
            ("test", "primary_p_one_sided", "%.4g" % min(1.0, fsum(dist[hits:]))),
            ("test", "mirror_terminal_votes", t),
            ("test", "mirror_initial_votes", i),
            ("test", "mirror_p_two_sided", "%.4g" % min(1.0, 2 * upper))]


def dedup(recs, links, label, splits):
    ordered = {families(recs, x) for x in links}
    pairs = {tuple(sorted(p)) for p in ordered}
    found = groups(pairs)
    touched = sum(len(v) for v in found.values())
    crossing = {p for p in ordered if splits[p[0]] != splits[p[1]]}
    section = "dedup_" + label
    return [(section, "family_pairs", len(pairs)),
            (section, "family_pairs_across_splits",
             len({tuple(sorted(p)) for p in crossing})),
            (section, "short_families_not_independent",
             len({s for s, _ in ordered})),
            (section, "short_families_with_partner_in_other_split",
             len({s for s, _ in crossing})),
            (section, "families_touched", touched),
            (section, "groups", len(found)),
            (section, "independent_units_lost", touched - len(found)),
            (section, "largest_group", max(map(len, found.values()), default=0))]


def summarise(recs, units, links, exposed):
    splits = {r.family: r.split for r in recs}
    good = [x for x in links if x["kind"] == "S" and x["score"] >= COVER]
    new = [x for x in good if not x["exposed"]]
    scope = {r.family for r in recs if r.panel in PANELS}
    short = {recs[i].family for kind, i, _, _ in units if kind == "S"}
    out = [("scope", "BB_BH_families", len(scope)),
           ("scope", "short_families_eligible", len(short)),
           ("scope", "short_families_eligible_not_exposed", len(short - exposed))]
    out += placement(recs, new)

    counts = Counter()
    for cls, way, _, _ in {(x["class"], recs[x["s"]].panel + ">"
                            + recs[x["h"]].panel) + families(recs, x)
                           for x in new}:
        counts[cls, way] += 1
    for cls in CLASSES:
        if cls != "LONGER":
            for s in PANELS:
                for h in PANELS:
                    way = s + ">" + h
                    out.append(("pairs_short>host", cls + " " + way,
                                counts[cls, way]))
    main_only = {families(recs, x) for x in new if x["class"] == "TERMINAL"
                 and pins(recs, x) == families(recs, x)}
    out.append(("pairs_short>host", "TERMINAL main records only", len(main_only)))

    # The controls pass through exactly the same steps as the short works.
    totals = Counter(kind for kind, i, _, _ in units
                     if recs[i].family not in exposed)
    reached = Counter()
    for kind, cls, _ in {(x["kind"], x["class"], x["u"]) for x in links
                         if x["score"] >= COVER and not x["exposed"]}:
        reached[kind, cls] += 1
    for kind, name in (("S", "short_works"), ("C", "control_closings"),
                       ("M", "control_middles")):
        out.append(("control", name + " tested", totals[kind]))
        for cls in CLASSES:
            out.append(("control", name + " " + cls, reached[kind, cls]))

    for level in GRID:
        kept = [x for x in links if x["kind"] == "S" and not x["exposed"]
                and x["score"] >= level]
        for cls in PLACES:
            out.append(("sensitivity", "%s at %.2f" % (cls, level),
                        len({families(recs, x) for x in kept
                             if x["class"] == cls})))

    out += dedup(recs, [x for x in new if x["class"] == "TERMINAL"],
                 "terminal_new", splits)
    out += dedup(recs, [x for x in new if x["class"] != "COMMON"],
                 "all_specific_new", splits)
    out += dedup(recs, [x for x in good if x["class"] != "COMMON"],
                 "all_specific_with_exposed", splits)
    return out, good


# ---------------------------------------------------------------- output

def locate(raw, vocab, recs, place, wanted, quoted):
    where = {p: (array("i"), array("i"), array("i")) for p in wanted}
    text = {p: {} for p in quoted}
    for pin, par, words in rows(raw / "forms.tsv"):
        if pin not in where:
            continue
        ids, first, last = vocab.join(words)
        spot = where[pin]
        spot[0].extend([par] * len(ids))
        spot[1].extend(first)
        spot[2].extend(last)
        if pin in text:
            text[pin][par] = words
    for pin, spot in where.items():
        if len(spot[0]) != len(recs[place[pin]].toks):
            raise SystemExit("coordinates do not match the first reading: " + pin)
    return where, text


def coordinates(where, pin, x, y):
    par, first, last = where[pin]
    return par[x], first[x], par[y - 1], last[y - 1]


def quote(where, text, pin, x, y):
    if x >= y:
        return ""
    p0, w0, p1, w1 = coordinates(where, pin, x, y)
    out = []
    for p in sorted(text[pin]):
        if p0 <= p <= p1:
            words = text[pin][p]
            out.append(" ".join(words[w0 - 1 if p == p0 else 0:
                                      w1 if p == p1 else len(words)]))
    return " / ".join(out)


def blind(recs, link):
    return hashlib.sha256("|".join(pins(recs, link)).encode()).hexdigest()


def choose(recs, good):
    """A few links per class and direction, picked and ordered by pin hash."""
    quota = {"TERMINAL": 3, "INITIAL": 1, "INTERIOR": 1, "CITED": 1, "COMMON": 1}
    used, out = Counter(), []
    for x in sorted(good, key=lambda x: blind(recs, x)):
        key = (x["class"], recs[x["s"]].panel, recs[x["h"]].panel)
        if x["exposed"] or used[key] >= quota.get(x["class"], 0):
            continue
        used[key] += 1
        out.append(x)
    return out


def write_csv(path, header, body):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(body)


def main(raw, out):
    began = time.process_time()
    raw, out = Path(raw), Path(out)
    vocab = Vocab()
    recs, place, table = load(raw, vocab)
    table += compare(raw, recs, place)
    vocab.clear()                      # drop written forms, keep folded words
    exposed = {recs[place[p]].family for p in EXPOSED if p in place}
    units = make_units(recs, exposed)
    wanted, number, df = candidates(recs, units)
    links = examine(recs, units, wanted, number, df, vocab.codes(CUES),
                    vocab.codes(ENDERS), exposed)
    del number, df, wanted
    more, good = summarise(recs, units, links, exposed)
    table += more

    good.sort(key=lambda x: (CLASSES.index(x["class"]),) + pins(recs, x))
    sample = choose(recs, good)
    where, text = locate(raw, vocab, recs, place,
                         {p for x in good for p in pins(recs, x)},
                         {p for x in sample for p in pins(recs, x)})

    # Positive control: reported, never used to adjust a rule.
    got = None
    for x in good:
        if pins(recs, x) == ("BB00674", "BB00461"):
            got = (x["class"], x["matched"]) + coordinates(
                where, "BB00461", x["start"], x["end"])
    table.append(("exposed_example", "expected", " ".join(map(str, EXPECTED))))
    table.append(("exposed_example", "found",
                  " ".join(map(str, got)) if got else "not found"))
    table.append(("exposed_example", "agrees", int(got == EXPECTED)))

    public, private = out / "public", out / "private"
    public.mkdir(parents=True, exist_ok=True)
    private.mkdir(parents=True, exist_ok=True)
    write_csv(public / "summary.csv", ("section", "item", "value"), table)

    body = []
    for x in good:
        s, h = recs[x["s"]], recs[x["h"]]
        total, terminal = slots(recs, x)
        body.append((x["class"], s.panel + ">" + h.panel, x["exposed"],
                     s.pin, s.family, s.lang, s.split, len(s.toks))
                    + coordinates(where, s.pin, x["s0"], x["s1"])
                    + (h.pin, h.family, h.lang, h.split, len(h.toks))
                    + coordinates(where, h.pin, x["start"], x["end"])
                    + (x["start"], len(h.toks) - x["end"],
                       int(x["start"] == 0 or x["start"] in h.ends),
                       total, terminal, x["matched"], "%.3f" % x["cover"],
                       "%.3f" % x["compact"], x["shared"], x["rare"],
                       int(s.split != h.split),
                       int(s.pin == s.family and h.pin == h.family)))
    write_csv(public / "seams.csv", (
        "class", "short>host", "exposed",
        "s_pin", "s_family", "s_lang", "s_split", "s_tokens",
        "s_par", "s_word", "s_end_par", "s_end_word",
        "h_pin", "h_family", "h_lang", "h_split", "h_tokens",
        "h_par", "h_word", "h_end_par", "h_end_word",
        "h_tokens_before", "h_tokens_after", "starts_paragraph",
        "par_end_slots", "terminal_slots", "matched", "cover", "compact",
        "shared_4grams", "rare_4grams", "across_splits", "both_main"), body)

    size, facts = Counter(), {}
    for r in recs:
        size[r.family] += len(r.toks)
        facts.setdefault(r.family, (r.panel, r.split))
    specific = [families(recs, x) for x in good if x["class"] != "COMMON"]
    as_short = Counter(s for s, _ in set(specific))
    as_host = Counter(h for _, h in set(specific))
    body = []
    for name, fams in sorted(groups(set(specific)).items()):
        longest = min(fams, key=lambda f: (-size[f], f))
        for f in fams:
            body.append((name, f) + facts[f] + (size[f], as_short[f], as_host[f],
                                                facts[longest][1]))
    write_csv(public / "groups.csv", (
        "group", "family", "panel", "split", "tokens", "times_short",
        "times_host", "suggested_split"), body)

    key = []
    with open(private / "contexts.txt", "w", encoding="utf-8") as handle:
        for k, x in enumerate(sample, 1):
            s, h = pins(recs, x)
            n = len(recs[x["h"]].toks)
            handle.write("[%02d]\nSHORT WORK: %s\nHOST BEFORE: %s\n"
                         "HOST SHARED: %s\nHOST AFTER: %s\n\n" % (
                             k,
                             quote(where, text, s, 0, len(recs[x["s"]].toks)),
                             quote(where, text, h, max(0, x["start"] - 25),
                                   x["start"]),
                             quote(where, text, h, x["start"], x["end"]),
                             quote(where, text, h, x["end"],
                                   min(n, x["end"] + 25))))
            key.append((k, x["class"], s, h)
                       + coordinates(where, h, x["start"], x["end"]))
    write_csv(private / "key.csv", ("item", "class", "short_pin", "host_pin",
                                    "h_par", "h_word", "h_end_par",
                                    "h_end_word"), key)
    print("links written:", len(good), "contexts:", len(sample))
    print("cpu seconds: %.1f" % (time.process_time() - began))
    try:
        import resource
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        print("peak memory MB: %.0f" % (
            peak / (1 << 20 if sys.platform == "darwin" else 1 << 10)))
    except ImportError:
        pass


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: python3 -B check.py RAW OUT")
    main(sys.argv[1], sys.argv[2])
