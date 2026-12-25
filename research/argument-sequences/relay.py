#!/usr/bin/env python3
"""Do two long works take up distinct ideas in the same order?

Usage: python3 -B relay.py RAW OUT

Offline, Python 3.9 standard library only. The rule is described in path.md.
Output holds catalogue codes, coordinates, vocabulary numbers and scores.
It holds no source wording.
"""
import csv
import html
import json
import math
import random
import re
import sys
import unicodedata
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

SEED = "relay-1"
FIRST, SECOND = "BH00085", "BH00018"
TARGETS = (FIRST, SECOND)
PROBES = {
    "opening_1": "یک تجلی از تجلیات اسم کریم",
    "opening_2": "الحمد لله الذی اظهر بسلطانه ما اراد",
}
PUBLISHED = (210, 221)          # BRL_DA numbers given in the request

TRIM = 0.05                     # share ignored at each end of a work
PARTS = 12                      # equal segments of the remaining words
APART = 2                       # segments apart before a pair of ideas counts
CELL_CAP = 3                    # most votes from one pair of segments
SITE_GAP = 40                   # repeats this close are one place
WINDOW, STEP = 20, 5            # near-duplicate windows
CONTENT_SHARE = 0.20            # commoner stems are ignored in that scan
CAPS = (0.01, 0.02, 0.04)       # possible limits on how common a word may be
NEARS = (20, 40)                # possible distances between words of an idea
MIN_IDEAS, MIN_SEGMENTS = 6, 5
MIN_CONTROLS, MAX_CONTROLS, FREE_PAIRS = 19, 40, 100
PLANT_BASES, PLANT_COUNTS, PLANT_MAIN = 12, (6, 12, 24), 12
DRAWS_CONTROL, DRAWS_TARGET, DRAWS_CHECK = 1000, 20000, 2000

FILES = ("identity.json", "controls.tsv", "calibration.tsv", "pairs.tsv",
         "sensitivity.tsv", "ideas.tsv", "removed.tsv", "summary.json")

PREFIXES = ("وال", "فال", "بال", "کال", "ولل", "نمی", "لل", "ال", "می",
            "و", "ف", "ب", "ل")
SUFFIXES = ("هایی", "های", "هما", "ها", "ات", "ان", "ین", "ون", "هم", "کم",
            "نا", "ه", "ی", "ک", "ش")
DIVINE = """الله اله الهی رب رحمن رحیم کریم علیم حکیم قدیر قادر مقتدر قیوم
مهیمن عزیز جبار مختار غفور غفار عطوف وهاب فضال فیاض بصیر سمیع خبیر محمود حمید
مجید عظیم علی اعلی ابهی سبحان متعال متعالی قوی غالب قاهر سلطان ملک مالک ظاهر
باهر باطن ناطق مبین واحد احد فرد صمد حی باقی معطی مجیب شاهد جواد ستار رزاق
خالق باری حق""".split()

LETTERS = {"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ی", "ي": "ی",
           "ئ": "ی", "ك": "ک", "ؤ": "و", "ة": "ه", "ۀ": "ه", "ە": "ه",
           "ء": "", "ـ": ""}


# ---------- reading the files ----------

def norm(word):
    out = []
    for ch in unicodedata.normalize("NFKC", word):
        ch = LETTERS.get(ch, ch)
        if ch and unicodedata.category(ch).startswith("L"):
            out.append(ch)
    return "".join(out)


def squash(text):
    """Letters only, so that a change of word spacing does not matter."""
    return "".join(norm(t) for t in text.split())


class Record:
    __slots__ = ("pin", "family", "lang", "ends", "ids", "forms")

    def __init__(self, pin, family, lang, ends, ids, forms):
        self.pin, self.family, self.lang = pin, family, lang
        self.ends, self.ids, self.forms = ends, ids, forms

    def place(self, i):
        p = bisect_right(self.ends, i)
        return "%d.%d" % (p + 1, i - (self.ends[p - 1] if p else 0) + 1)


def load_index(path):
    words, number, form_of = [""], {"": 0}, {}
    with path.open(encoding="utf-8-sig") as fh:
        for line in fh:
            row = line.rstrip("\r\n").split("\t")
            if len(row) < 3:
                continue
            word = norm(row[2])
            if word not in number:
                number[word] = len(words)
                words.append(word)
            form_of[int(row[0])] = number[word]
    return words, form_of


def load_records(raw, form_of):
    panel = {}
    with (raw / "records.csv").open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            panel[row["pin"]] = row["panel"]
    counts, kept, malformed = Counter(), {}, 0
    with (raw / "records.tsv").open(encoding="utf-8-sig") as fh:
        for line in fh:
            part = line.split()
            if not part:
                continue
            n = int(part[4])
            ends = [int(x) for x in part[5:5 + n]]
            total = int(part[5 + n])
            ids = array("i", (int(x) for x in part[6 + n:]))
            if len(ids) != total or (ends and ends[-1] != total):
                malformed += 1
                continue
            forms = array("i", (form_of.get(x, 0) for x in ids))
            counts.update(forms)
            if total and panel.get(part[0], part[0][:2]) == "BH":
                kept[part[0]] = Record(part[0], part[1], part[2], ends, ids,
                                       forms)
    return kept, counts, malformed


def check_forms(path, records, words):
    """Compare the written forms of the two works with the numbered ones."""
    state = {pin: {"rows": 0, "rows_of_other_length": 0, "words": 0,
                   "words_spelled_otherwise": 0} for pin in TARGETS}
    opening = {pin: [] for pin in TARGETS}
    with path.open(encoding="utf-8-sig") as fh:
        for line in fh:
            if not line.startswith(TARGETS):
                continue
            row = line.rstrip("\r\n").split("\t")
            pin, tokens = row[0], [t for t in row[2:] if t]
            if pin not in state or not tokens:
                continue
            rec, p, note = records[pin], int(row[1]), state[pin]
            note["rows"] += 1
            note["words"] += len(tokens)
            if len(opening[pin]) < 80:
                opening[pin].extend(tokens)
            low = rec.ends[p - 2] if 2 <= p <= len(rec.ends) + 1 else 0
            high = rec.ends[p - 1] if p <= len(rec.ends) else -1
            if high - low != len(tokens):
                note["rows_of_other_length"] += 1
                continue
            for k, token in enumerate(tokens):
                if norm(token) != words[rec.forms[low + k]]:
                    note["words_spelled_otherwise"] += 1
    return state, {pin: squash(" ".join(opening[pin])) for pin in TARGETS}


def plain(text):
    text = re.sub(r"<br[^>]*>", ",", text or "", flags=re.I)
    return html.unescape(re.sub(r"<[^>]*>", "", text))


def items(text):
    return [x.strip() for x in re.split(r"[,;\n]+", plain(text)) if x.strip()]


def codices(text):
    out = defaultdict(list)
    for item in items(text):
        found = re.match(r"([^:.#\s]+)[:.#]", item)
        if found:
            out[found.group(1)].append(item[:60])
    return out


def year(text):
    found = re.search(r"(?<!\d)18\d\d(?!\d)", plain(text))
    return int(found.group(0)) if found else None


def load_catalog(path):
    csv.field_size_limit(10 ** 8)
    want = ("Title", "Word count", "Language", "First line (original)",
            "Manuscripts", "Publications", "Date", "Period")
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            pin = plain(row["PIN"]).strip()
            if pin.startswith("BH"):
                rows[pin] = {k: row.get(k) or "" for k in want}
    return rows


def identify(catalog, records, words, openings):
    works, seen, books = {}, {}, {}
    for pin in TARGETS:
        row = catalog.get(pin, {})
        rec = records[pin]
        texts = {
            "catalogue_first_line": squash(plain(
                row.get("First line (original)", ""))),
            "numbered_text": "".join(words[f] for f in rec.forms[:80]),
            "written_text": openings[pin],
        }
        found = {name: [src for src, text in sorted(texts.items())
                        if squash(probe) in text]
                 for name, probe in PROBES.items()}
        seen[pin] = {name for name, where in found.items() if where}
        books[pin] = codices(row.get("Manuscripts", ""))
        works[pin] = {
            "title": plain(row.get("Title", ""))[:80],
            "date": plain(row.get("Date", ""))[:40],
            "period": plain(row.get("Period", ""))[:40],
            "catalogue_language": plain(row.get("Language", ""))[:20],
            "catalogue_word_count": plain(row.get("Word count", ""))[:12],
            "prepared_words": len(rec.forms),
            "prepared_language": rec.lang,
            "openings_found_in": found,
            "brl_da_numbers": [n for n in PUBLISHED if re.search(
                r"BRL_DA#0*%d(?!\d)" % n, plain(row.get("Publications", "")))],
            "publications": [x[:60] for x in
                             items(row.get("Publications", ""))[:40]],
        }
    one, two = seen[FIRST], seen[SECOND]
    stated = "opening_1" in one and "opening_2" in two
    swapped = "opening_2" in one and "opening_1" in two
    size = Counter()
    for row in catalog.values():
        size.update(set(codices(row["Manuscripts"])))
    shared = [{"codex": c, FIRST: books[FIRST][c], SECOND: books[SECOND][c],
               "catalogued_BH_works_in_codex": size[c]}
              for c in sorted(set(books[FIRST]) & set(books[SECOND]))]
    return {
        "confirmed": stated or swapped,
        "ids_match_openings_in_stated_order": stated,
        "works": works,
        "codices_in_common": shared,
        "note": "A shared codex does not show a shared rubric. Rubrics are "
                "not a field of these inputs.",
    }


# ---------- words ----------

def build_stems(words, counts):
    """Light affix removal, only toward a form at least as common."""
    have = {w: counts.get(i, 0) for i, w in enumerate(words) if w}

    def once(w):
        for p in PREFIXES:
            rest = w[len(p):]
            if (w.startswith(p) and len(rest) >= 3
                    and have.get(rest, 0) >= max(1, have.get(w, 0))):
                w = rest
                break
        for s in SUFFIXES:
            rest = w[:-len(s)]
            if (w.endswith(s) and len(rest) >= 3
                    and have.get(rest, 0) >= max(1, have.get(w, 0))):
                w = rest
                break
        return w

    def stem(w):
        for _ in range(3):
            shorter = once(w)
            if shorter == w:
                break
            w = shorter
        return w

    names, number, stem_of = [""], {"": 0}, []
    for w in words:
        s = stem(w) if w else ""
        if s not in number:
            number[s] = len(names)
            names.append(s)
        stem_of.append(number[s])
    return names, stem_of, {stem(norm(w)) for w in DIVINE}


class Lexicon:
    def __init__(self, names, share, divine=frozenset()):
        self.names, self.share = names, share
        self.content = bytearray(int(s > 0 and share[s] <= CONTENT_SHARE)
                                 for s in range(len(names)))
        self.allowed = bytearray(int(len(w) >= 3 and w not in divine)
                                 for w in names)

    def kinds(self, members):
        """Different words, not counting forms with the same three letters."""
        return len({self.names[m[2]][:3] for m in members})


def family_share(records, stem_of, size):
    families = defaultdict(list)
    for rec in records.values():
        families[rec.family].append(rec)
    df = Counter()
    for recs in families.values():
        seen = set()
        for rec in recs:
            seen.update(stem_of[f] for f in set(rec.forms))
        df.update(seen)
    return [df.get(s, 0) / len(families) for s in range(size)], len(families)


class Text:
    def __init__(self, name, stems):
        self.name, self.stems, self.n = name, stems, len(stems)
        self.cache = {}

    def places(self, lex, cap):
        """Distinctive stems found at a single place, with that place."""
        if cap not in self.cache:
            where = defaultdict(list)
            for i, s in enumerate(self.stems):
                if lex.allowed[s] and lex.share[s] <= cap:
                    where[s].append(i)
            self.cache[cap] = {
                s: at[0] for s, at in where.items()
                if all(b - a <= SITE_GAP for a, b in zip(at, at[1:]))}
        return self.cache[cap]


# ---------- removing quotations and near duplicates ----------

def common_order(a, b):
    row = [0] * (len(b) + 1)
    for x in a:
        diagonal = 0
        for j, y in enumerate(b, 1):
            above = row[j]
            row[j] = diagonal + 1 if x == y else max(above, row[j - 1])
            diagonal = above
    return row[-1]


def windows(text, lex):
    if text.n < WINDOW:
        return []
    starts = sorted(set(range(0, text.n - WINDOW + 1, STEP))
                    | {text.n - WINDOW})
    return [(s, [x for x in text.stems[s:s + WINDOW] if lex.content[x]])
            for s in starts]


class Pair:
    def __init__(self, a, b, lex):
        self.a, self.b = a, b
        self.ma, self.mb = bytearray(a.n), bytearray(b.n)
        self._runs(lex)
        self._windows(lex)
        self.retired = {a.stems[i] for i in range(a.n) if self.ma[i]}
        self.retired |= {b.stems[j] for j in range(b.n) if self.mb[j]}
        self.ra, self.ta = self._left(self.ma)
        self.rb, self.tb = self._left(self.mb)

    def _runs(self, lex):
        """Any three stems in a row, or two in a row that are both rare."""
        a, b = self.a.stems, self.b.stems

        def phrase(text, i, size):
            key = tuple(text[i:i + size])
            if 0 in key:
                return None
            if size == 2 and not all(lex.allowed[s]
                                     and lex.share[s] <= max(CAPS)
                                     for s in key):
                return None
            return key

        for size in (3, 2):
            index, done, full = defaultdict(list), set(), b"\1" * size
            for j in range(len(b) - size + 1):
                key = phrase(b, j, size)
                if key:
                    index[key].append(j)
            for i in range(len(a) - size + 1):
                key = phrase(a, i, size)
                if key and key in index:
                    self.ma[i:i + size] = full
                    if key not in done:
                        done.add(key)
                        for j in index[key]:
                            self.mb[j:j + size] = full

    def _windows(self, lex):
        here, there = windows(self.a, lex), windows(self.b, lex)
        holder, full = defaultdict(list), b"\1" * WINDOW
        for w, (_, content) in enumerate(there):
            for s in set(content):
                holder[s].append(w)
        for start, content in here:
            hits = Counter()
            for s in set(content):
                hits.update(holder.get(s, ()))
            for w, shared in hits.items():
                if shared < 4:
                    continue
                other_start, other = there[w]
                need = max(4, (min(len(content), len(other)) + 1) // 2)
                if shared >= need and common_order(content, other) >= need:
                    self.ma[start:start + WINDOW] = full
                    self.mb[other_start:other_start + WINDOW] = full

    @staticmethod
    def _left(mask):
        """Number the words that remain between the trimmed ends."""
        n, cut = len(mask), int(len(mask) * TRIM)
        order, k = array("i", [-1]) * n, 0
        for i in range(cut, n - cut):
            if not mask[i]:
                order[i] = k
                k += 1
        return order, k


# ---------- ideas and their order ----------

def find_ideas(pair, lex, cap, near, parts):
    """Group words that are close together in both works.

    Returns (segment in A, segment in B, [(place A, place B, stem), ...]).
    """
    pa, pb = pair.a.places(lex, cap), pair.b.places(lex, cap)
    points = sorted((pa[s], pb[s], s) for s in pa.keys() & pb.keys()
                    if s not in pair.retired
                    and pair.ra[pa[s]] >= 0 and pair.rb[pb[s]] >= 0)
    parent = list(range(len(points)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, p in enumerate(points):
        for j in range(i + 1, len(points)):
            q = points[j]
            if q[0] - p[0] > near:
                break
            if abs(q[1] - p[1]) <= near:
                parent[root(j)] = root(i)
    groups = defaultdict(list)
    for i, p in enumerate(points):
        groups[root(i)].append(p)
    out = []
    for members in groups.values():
        x, y = min(m[0] for m in members), min(m[1] for m in members)
        out.append((pair.ra[x] * parts // pair.ta,
                    pair.rb[y] * parts // pair.tb, members))
    out.sort(key=lambda g: (g[0], g[1], g[2][0]))
    return out


def matrix(groups, parts):
    w = [[0] * parts for _ in range(parts)]
    for i, j, _ in groups:
        w[i][j] = min(CELL_CAP, w[i][j] + 1)
    return w


def turned(w):
    return [list(col) for col in zip(*w)]


def ahead(w):
    """Votes for column j standing at least APART rows before column l."""
    k = len(w)
    later = [[0] * k for _ in range(k + APART)]
    for i in range(k - 1, -1, -1):
        later[i] = [later[i + 1][c] + w[i][c] for c in range(k)]
    out = []
    for j in range(k):
        for l in range(k):
            if j != l:
                v = sum(w[i][j] * later[i + APART][l] for i in range(k))
                if v:
                    out.append((j, l, v))
    return out


def agreement(entries, place):
    up = down = 0
    for j, l, v in entries:
        d = place[l] - place[j]
        if d >= APART:
            up += v
        elif d <= -APART:
            down += v
    return (up - down) / (up + down) if up + down else 0.0


def shuffle_segments(w, rng, draws):
    entries, place = ahead(w), list(range(len(w)))
    seen, values, high = agreement(entries, place), [], 0
    for _ in range(draws):
        rng.shuffle(place)
        v = agreement(entries, place)
        values.append(v)
        high += v >= seen - 1e-12
    mean = sum(values) / draws
    sd = math.sqrt(sum((v - mean) ** 2 for v in values) / draws)
    z = (seen - mean) / sd if sd > 1e-12 else 0.0
    return seen, z, (1 + high) / (1 + draws)


def order_test(w, rng, draws):
    """Shuffle each work's segments in turn and keep the weaker result."""
    t, z1, p1 = shuffle_segments(w, rng, draws)
    _, z2, p2 = shuffle_segments(turned(w), rng, draws)
    return t, min(z1, z2), max(p1, p2)


def longest_chain(groups):
    cells, best = sorted({(g[0], g[1]) for g in groups}), []
    for i, (r, c) in enumerate(cells):
        prior = max((best[h] for h in range(i)
                     if cells[h][0] < r and cells[h][1] < c),
                    key=len, default=[])
        best.append(prior + [(r, c)])
    return max(best, key=len, default=[])


def evaluate(pair, lex, setting, draws, broad=False):
    cap, near, parts = setting
    groups = find_ideas(pair, lex, cap, near, parts)
    strong = [g for g in groups if lex.kinds(g[2]) >= 2]
    rng = random.Random("|".join(
        [SEED, pair.a.name, pair.b.name, str(cap), str(near), str(parts)]))
    t, z, p = order_test(matrix(strong, parts), rng, draws)
    line = longest_chain(strong)
    out = {
        "ideas": len(strong), "strong": strong, "chain": line,
        "T": t, "Z": z, "p": p,
        "usable": (len(strong) >= MIN_IDEAS
                   and len({g[0] for g in strong}) >= MIN_SEGMENTS
                   and len({g[1] for g in strong}) >= MIN_SEGMENTS),
    }
    if broad:
        out["places"] = len(groups)
        out["wide_T"], out["wide_Z"], out["wide_p"] = order_test(
            matrix(groups, parts), rng, draws)
    return out


# ---------- controls ----------

def choose_controls(target, reps, skip):
    """Nearest works by length limits and frequent-word profile."""
    n = len(target.forms)
    pool = [r for r in reps if r.family not in skip
            and 0.5 * n <= len(r.forms) <= 2 * n]
    same = [r for r in pool if r.lang == target.lang]
    relaxed = len(same) < MIN_CONTROLS
    if not relaxed:
        pool = same
    if len(pool) < 2:
        return [], relaxed
    common = Counter()
    for r in pool:
        common.update(r.forms)
    common.pop(0, None)
    keys = [f for f, _ in sorted(common.items(),
                                 key=lambda x: (-x[1], x[0]))[:80]]

    def profile(r):
        c = Counter(r.forms)
        return [c.get(f, 0) / len(r.forms) for f in keys]

    rows = [profile(r) for r in pool]
    spread = []
    for col in zip(*rows):
        mean = sum(col) / len(col)
        spread.append(math.sqrt(sum((v - mean) ** 2 for v in col)
                                / len(col)) or 1.0)
    mine = profile(target)
    scored = sorted(
        (sum(abs(a - b) / s for a, b, s in zip(row, mine, spread))
         / len(keys), r.pin, r) for row, r in zip(rows, pool))
    return [(r, d) for d, _, r in scored[:MAX_CONTROLS]], relaxed


def plant(a, b, lex, count, in_order, rng):
    """Put two-word ideas from A into B, in A's order or scrambled."""
    absent = set(b.stems)
    spots = sorted((p, s) for s, p in a.places(lex, max(CAPS)).items()
                   if s not in absent and 0.07 * a.n <= p <= 0.93 * a.n)
    duos, i = [], 0
    while i + 1 < len(spots):
        (p, s), (q, t) = spots[i], spots[i + 1]
        if 3 <= q - p <= min(NEARS) and lex.names[s][:3] != lex.names[t][:3]:
            duos.append((p, s, t))
            i += 2
        else:
            i += 1
    if len(duos) > count:
        duos = [duos[(2 * k + 1) * len(duos) // (2 * count)]
                for k in range(count)]
    at = [d[0] / a.n for d in duos]
    if not in_order:
        rng.shuffle(at)
    stems, used = list(b.stems), []
    for (_, s, t), f in zip(duos, at):
        q = int(b.n * min(0.93, max(0.07, f + rng.gauss(0, 0.04))))
        while any(abs(q - u) < 12 for u in used):
            q += 12
        if q + 6 < b.n:
            used.append(q)
            stems[q], stems[q + 6] = t, s     # reversed, six words apart
    name = "%s+%d%s" % (b.name, count, "ordered" if in_order else "scrambled")
    return Text(name, stems), len(used)


def calibrate(free, lex):
    """Pick the word limit and distance on control works alone."""
    planted = []
    for number, base in enumerate(free[:PLANT_BASES]):
        for count in PLANT_COUNTS:
            for in_order in (True, False):
                rng = random.Random("%s|plant|%d|%d|%s"
                                    % (SEED, number, count, in_order))
                text, _ = plant(base.a, base.b, lex, count, in_order, rng)
                planted.append((count, in_order, Pair(base.a, text, lex)))
    table = []
    for cap in CAPS:
        for near in NEARS:
            setting = (cap, near, PARTS)
            plain_runs = [evaluate(p, lex, setting, DRAWS_CONTROL)
                          for p in free]
            passed = Counter()
            for count, in_order, pair in planted:
                r = evaluate(pair, lex, setting, DRAWS_CONTROL)
                passed[count, in_order] += r["usable"] and r["p"] <= 0.01
            row = {
                "word_limit": cap, "distance": near,
                "free_pairs": len(free),
                "usable_free_pairs": sum(r["usable"] for r in plain_runs),
                "free_pairs_passing_shuffle": sum(
                    r["usable"] and r["p"] <= 0.01 for r in plain_runs),
                "bases": min(PLANT_BASES, len(free)),
            }
            for count in PLANT_COUNTS:
                row["ordered_%d_found" % count] = passed[count, True]
                row["scrambled_%d_found" % count] = passed[count, False]
            table.append(row)
    eligible = [r for r in table if r["usable_free_pairs"] >= MIN_CONTROLS]
    if eligible:
        best = max(eligible, key=lambda r: (
            r["ordered_%d_found" % PLANT_MAIN],
            -r["scrambled_%d_found" % PLANT_MAIN],
            -r["word_limit"], -r["distance"]))
    else:
        best = table[-1]
    for r in table:
        r["chosen"] = int(r is best)
    return table, best, bool(eligible)


# ---------- output ----------

def show(v):
    return "%.4f" % v if isinstance(v, float) else str(v)


def write_tsv(path, head, rows):
    with path.open("x", encoding="utf-8", newline="\n") as fh:
        fh.write("\t".join(head) + "\n")
        for row in rows:
            fh.write("\t".join(show(row.get(h, "")) for h in head) + "\n")


def write_json(path, data):
    with path.open("x", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")


def rank(value, others):
    return (1 + sum(o >= value for o in others)) / (1 + len(others))


def idea_rows(role, pair, result, records, lex):
    a, b = records[pair.a.name], records[pair.b.name]
    chain = set(result["chain"])
    for n, (i, j, members) in enumerate(result["strong"], 1):
        yield {
            "pair": role, "first": a.pin, "second": b.pin, "idea": n,
            "first_segment": i + 1, "second_segment": j + 1,
            "on_longest_chain": int((i, j) in chain),
            "first_places": " ".join(a.place(m[0]) for m in members),
            "second_places": " ".join(b.place(m[1]) for m in members),
            "first_vocabulary_ids": " ".join(str(a.ids[m[0]])
                                             for m in members),
            "second_vocabulary_ids": " ".join(str(b.ids[m[1]])
                                              for m in members),
            "family_shares": " ".join("%.4f" % lex.share[m[2]]
                                      for m in members),
        }


def removed_rows(rec, mask):
    i, n = 0, len(mask)
    while i < n:
        if mask[i]:
            j = i
            while j + 1 < n and mask[j + 1]:
                j += 1
            yield {"work": rec.pin, "from": rec.place(i), "to": rec.place(j),
                   "words": j - i + 1}
            i = j
        i += 1


# ---------- small checks on invented data ----------

def selftest():
    def cells(second):
        return [(i, j, []) for i, j in zip((0, 2, 4, 6, 8, 10), second)]

    def value(second):
        return agreement(ahead(matrix(cells(second), 12)), list(range(12)))

    assert abs(value((1, 3, 5, 6, 9, 11)) - 1) < 1e-9
    assert abs(value((11, 9, 6, 5, 3, 1)) + 1) < 1e-9
    assert abs(value((1, 3, 9, 6, 5, 11)) - 10 / 14) < 1e-9
    assert len(longest_chain(cells((1, 3, 9, 6, 5, 11)))) == 4
    assert common_order([1, 2, 3, 4], [2, 9, 4, 3]) == 2

    lex = Lexicon([""] + ["w%03d" % i for i in range(1, 600)], [0.0] * 600)
    a = Text("a", list(range(1, 61)))
    quoted = Text("b", list(range(200, 230)) + [5, 6, 7]
                  + list(range(230, 260)))
    pair = Pair(a, quoted, lex)
    assert [i for i in range(a.n) if pair.ma[i]] == [4, 5, 6]
    assert [j for j in range(quoted.n) if pair.mb[j]] == [30, 31, 32]
    mixed = [x for k in range(10) for x in (10 + k, 300 + k)]
    pair = Pair(a, Text("c", mixed + list(range(400, 440))), lex)
    assert all(pair.mb[:20]) and not any(pair.mb[40:])


# ---------- main ----------

def main():
    if len(sys.argv) != 3:
        sys.exit("usage: python3 -B relay.py RAW OUT")
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    selftest()
    out.mkdir(parents=True, exist_ok=True)
    present = [f for f in FILES if (out / f).exists()]
    if present:
        sys.exit("OUT already holds: " + ", ".join(present))

    words, form_of = load_index(raw / "forms-index.tsv")
    records, counts, malformed = load_records(raw, form_of)
    missing = [p for p in TARGETS if p not in records]
    if missing:
        sys.exit("no prepared text for " + ", ".join(missing))
    catalog = load_catalog(raw / "catalog.csv")
    forms_check, openings = check_forms(raw / "forms.tsv", records, words)
    identity = identify(catalog, records, words, openings)
    write_json(out / "identity.json", identity)

    names, stem_of, divine = build_stems(words, counts)
    share, families = family_share(records, stem_of, len(names))
    lex = Lexicon(names, share, divine)

    # One record for each family, so that copies are not counted twice.
    reps = {}
    for pin in sorted(records):
        rec = records[pin]
        old = reps.get(rec.family)
        key = (rec.pin == rec.family, len(rec.forms))
        if old is None or key > (old.pin == old.family, len(old.forms)):
            reps[rec.family] = rec
    skip = {records[p].family for p in TARGETS}
    reps = [reps[f] for f in sorted(reps)]
    like_first, relaxed_1 = choose_controls(records[FIRST], reps, skip)
    like_second, relaxed_2 = choose_controls(records[SECOND], reps, skip)

    def field(pin, name):
        return catalog.get(pin, {}).get(name, "")

    rows = []
    for stands_for, chosen, relaxed in ((FIRST, like_first, relaxed_1),
                                        (SECOND, like_second, relaxed_2)):
        mine = set(codices(field(stands_for, "Manuscripts")))
        for rec, delta in chosen:
            rows.append({
                "stands_for": stands_for, "pin": rec.pin, "lang": rec.lang,
                "words": len(rec.forms), "style_distance": delta,
                "year": year(field(rec.pin, "Date")) or "",
                "codices_shared_with_target": len(
                    mine & set(codices(field(rec.pin, "Manuscripts")))),
                "language_label_relaxed": int(relaxed)})
    write_tsv(out / "controls.tsv",
              ("stands_for", "pin", "lang", "words", "style_distance", "year",
               "codices_shared_with_target", "language_label_relaxed"), rows)

    summary = {
        "question": "Do %s and %s take up distinct ideas in the same order?"
                    % TARGETS,
        "identity_confirmed": identity["confirmed"],
        "malformed_records": malformed, "BH_families": families,
        "written_forms_check": forms_check,
        "controls": {FIRST: len(like_first), SECOND: len(like_second)},
    }
    if min(len(like_first), len(like_second)) < MIN_CONTROLS:
        summary["outcome"] = "not testable: too few matched controls"
        write_json(out / "summary.json", summary)
        print(summary["outcome"])
        return

    texts = {}

    def text(pin):
        if pin not in texts:
            texts[pin] = Text(pin, [stem_of[f] for f in records[pin].forms])
        return texts[pin]

    # Settings are fixed here, before the two Tablets are compared.
    choices = [(c.pin, d.pin) for c, _ in like_first for d, _ in like_second
               if c.family != d.family]
    chosen = random.Random(SEED + "|free").sample(
        choices, min(FREE_PAIRS, len(choices)))
    free = [Pair(text(c), text(d), lex) for c, d in chosen]
    table, best, eligible = calibrate(free, lex)
    write_tsv(out / "calibration.tsv", list(table[0]), table)
    setting = (best["word_limit"], best["distance"], PARTS)
    recovery = best["ordered_%d_found" % PLANT_MAIN] / best["bases"]

    target = Pair(text(FIRST), text(SECOND), lex)
    groups = {
        "first_held": [Pair(text(FIRST), text(d.pin), lex)
                       for d, _ in like_second],
        "second_held": [Pair(text(c.pin), text(SECOND), lex)
                        for c, _ in like_first],
        "free": free,
    }
    main_result = evaluate(target, lex, setting, DRAWS_TARGET, broad=True)
    scored = {g: [(p, evaluate(p, lex, setting, DRAWS_CONTROL, broad=True))
                  for p in pairs] for g, pairs in groups.items()}

    def line(role, pair, r):
        return {
            "group": role, "first": pair.a.name, "second": pair.b.name,
            "first_words_removed": sum(pair.ma),
            "second_words_removed": sum(pair.mb),
            "ideas": r["ideas"], "usable": int(r["usable"]),
            "T": r["T"], "Z": r["Z"], "p": r["p"], "chain": len(r["chain"]),
            "single_or_grouped_places": r["places"], "wide_T": r["wide_T"],
            "wide_Z": r["wide_Z"], "wide_p": r["wide_p"]}

    rows = [line("target", target, main_result)]
    for role, results in scored.items():
        rows += [line(role, p, r) for p, r in results]
    write_tsv(out / "pairs.tsv", list(rows[0]), rows)

    # Ranks against controls that have enough ideas to be scored.
    ranks = {}
    for role in ("first_held", "second_held"):
        good = [r for _, r in scored[role] if r["usable"]]
        ranks[role] = {
            "usable_controls": len(good),
            "order_rank": rank(main_result["Z"], [r["Z"] for r in good]),
            "raw_T_rank": rank(main_result["T"], [r["T"] for r in good]),
            "number_of_ideas_rank": rank(
                main_result["ideas"], [r["ideas"] for _, r in scored[role]]),
        }
        held, varied = ((FIRST, SECOND) if role == "first_held"
                        else (SECOND, FIRST))
        when = year(field(varied, "Date"))
        if when:
            close = []
            for p, r in scored[role]:
                other = p.b.name if held == FIRST else p.a.name
                y = year(field(other, "Date"))
                if r["usable"] and y and abs(y - when) <= 5:
                    close.append(r["Z"])
            ranks[role]["controls_within_5_years"] = len(close)
            ranks[role]["order_rank_within_5_years"] = rank(
                main_result["Z"], close)

    # Drop each segment of each work in turn.
    w, worst = matrix(main_result["strong"], PARTS), 0.0
    for side in (w, turned(w)):
        for k in range(PARTS):
            less = [[0] * PARTS if i == k else row
                    for i, row in enumerate(side)]
            rng = random.Random("%s|drop|%d|%s" % (SEED, k, side is w))
            worst = max(worst, order_test(less, rng, DRAWS_CHECK)[2])

    others = [(c, n, PARTS) for c in CAPS for n in NEARS
              if (c, n, PARTS) != setting]
    others += [(setting[0], setting[1], 8), (setting[0], setting[1], 16)]
    rows = []
    for s in others:
        r = evaluate(target, lex, s, DRAWS_CHECK)
        row = {"word_limit": s[0], "distance": s[1], "segments": s[2],
               "ideas": r["ideas"], "usable": int(r["usable"]), "T": r["T"],
               "Z": r["Z"], "p": r["p"], "chain": len(r["chain"])}
        for role in ("first_held", "second_held"):
            good = [x for x in (evaluate(p, lex, s, DRAWS_CONTROL)
                                for p in groups[role]) if x["usable"]]
            row[role + "_usable"] = len(good)
            row[role + "_rank"] = rank(r["Z"], [x["Z"] for x in good])
        rows.append(row)
    write_tsv(out / "sensitivity.tsv", list(rows[0]), rows)

    # Coordinates for readers, with the strongest controls as decoys.
    rows = list(idea_rows("target", target, main_result, records, lex))
    for role in ("first_held", "second_held"):
        top = sorted((x for x in scored[role] if x[1]["usable"]),
                     key=lambda x: (-x[1]["Z"], x[0].a.name, x[0].b.name))
        for p, r in top[:2]:
            rows += idea_rows(role, p, r, records, lex)
    write_tsv(out / "ideas.tsv",
              ("pair", "first", "second", "idea", "first_segment",
               "second_segment", "on_longest_chain", "first_places",
               "second_places", "first_vocabulary_ids",
               "second_vocabulary_ids", "family_shares"), rows)
    write_tsv(out / "removed.tsv", ("work", "from", "to", "words"),
              list(removed_rows(records[FIRST], target.ma))
              + list(removed_rows(records[SECOND], target.mb)))

    chain = main_result["chain"]
    enough = {
        "ideas": main_result["usable"],
        "controls": all(ranks[r]["usable_controls"] >= MIN_CONTROLS
                        for r in ranks),
    }
    order = {
        "segment_shuffles_p_at_most_0.01": main_result["p"] <= 0.01,
        "first_held_rank_at_most_0.05":
            ranks["first_held"]["order_rank"] <= 0.05,
        "second_held_rank_at_most_0.05":
            ranks["second_held"]["order_rank"] <= 0.05,
        "any_segment_dropped_p_at_most_0.05": worst <= 0.05,
        "chain_of_5_over_half_of_each_work": (
            len(chain) >= 5 and chain[-1][0] - chain[0][0] >= PARTS // 2
            and chain[-1][1] - chain[0][1] >= PARTS // 2),
    }
    if not all(enough.values()):
        outcome = "not testable: too few ideas or usable controls"
    elif all(order.values()):
        outcome = "candidate for blind reading"
        if not identity["confirmed"]:
            outcome += ", identity of the works unresolved"
    elif recovery < 0.5:
        outcome = "inconclusive: planted order was usually missed"
    else:
        outcome = "not supported by this rule"
    summary.update({
        "outcome": outcome,
        "setting": {"word_limit": setting[0], "distance": setting[1],
                    "segments": PARTS, "chosen_among_eligible": eligible},
        "planted_order_recovered": recovery,
        "target": {k: v for k, v in main_result.items()
                   if k not in ("strong", "chain")},
        "target_chain_segments": [[i + 1, j + 1] for i, j in chain],
        "target_words_removed": {FIRST: sum(target.ma),
                                 SECOND: sum(target.mb)},
        "largest_p_with_a_segment_dropped": worst,
        "ranks": ranks, "enough_material": enough, "order_checks": order,
    })
    write_json(out / "summary.json", summary)
    print(outcome)


if __name__ == "__main__":
    main()
