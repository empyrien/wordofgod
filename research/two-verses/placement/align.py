#!/usr/bin/env python3
"""Compare the two lines of BB00675 with unlabelled Arabic couplets.

Usage:  python3 -I align.py DATA OUT

Reads   DATA/public.txt   (only lines beginning "BB00675 ")
        DATA/verses.tsv   (no header; opaque ID, TAB, full couplet)
Writes  OUT/summary.tsv   one outcome per query, control and whole fragment
        OUT/scores.tsv    every query and control against every verse
        OUT/words.tsv     word and letter coordinates for every comparison
        OUT/run.txt       input hashes and counts

Score = 1 - edits / (letters in the longer line).  Edits are single-letter
insertions, deletions and substitutions, in reading order, ignoring spaces.
Nothing is weighted and no word may move.  See review.md.

Python 3.9 standard library only; offline; never overwrites a file.
"""

import hashlib
import os
import sys
import unicodedata
from collections import Counter
from fractions import Fraction

TEXT_ID = "BB00675"
EXPECTED_WORDS = [11, 10]
OUTPUTS = ["summary.tsv", "scores.tsv", "words.tsv", "run.txt"]

# Letters treated as the same.  Hamza and madda on a carrier, vowel signs,
# shadda, superscript alef and tatweel are removed separately in fold().
# Teh marbuta, heh and teh stay distinct, as does a free-standing hamza.
SAME = {
    "ى": "ي",  # alef maksura   -> yeh
    "ی": "ي",  # Farsi yeh      -> yeh
    "ک": "ك",  # keheh          -> kaf
    "ٱ": "ا",  # alef wasla     -> alef
    "ہ": "ه",  # heh goal       -> heh
    "ھ": "ه",  # heh doachashmee-> heh
    "ە": "ه",  # ae             -> heh
}
ALLOWED = {chr(c) for c in range(0x0621, 0x064B)} | set("پچژگ")


def check(condition, message):
    if not condition:
        sys.exit("align.py: " + message)


# ---------------------------------------------------------------- reading

def raw_words(text):
    """Split at anything that is not a letter, mark or invisible joiner."""
    words, current = [], ""
    for ch in text + " ":
        category = unicodedata.category(ch)
        if category[0] in "LM":
            current += ch
        elif category == "Cf":
            continue
        elif current:
            words.append(current)
            current = ""
    return words


def fold(word):
    """Return [(folded letter, letter as written), ...] for one word."""
    pairs = []
    for written in word:
        for ch in unicodedata.normalize("NFKD", written):
            if unicodedata.category(ch) in ("Lo", "Ll", "Lu"):
                pairs.append((SAME.get(ch, ch), written))
    return pairs


def prepare(text, where):
    """Letters are (folded, as written, word number, letter number)."""
    words = [w for w in raw_words(text) if fold(w)]
    check(words, where + ": no letters found")
    letters = []
    for word_no, word in enumerate(words, 1):
        for letter_no, (folded, written) in enumerate(fold(word), 1):
            check(folded in ALLOWED, "%s: unexpected letter U+%04X in word %d"
                  % (where, ord(folded), word_no))
            letters.append((folded, written, word_no, letter_no))
    return {
        "text": " ".join(text.split()),
        "words": words,
        "folded_words": ["".join(f for f, _ in fold(w)) for w in words],
        "letters": letters,
        "folded": "".join(x[0] for x in letters),
    }


def reverse_word_order(line):
    """Control: same words, last to first, keeping original coordinates."""
    letters = [x for word_no in range(len(line["words"]), 0, -1)
               for x in line["letters"] if x[2] == word_no]
    return dict(line, letters=letters, folded="".join(x[0] for x in letters))


def load_queries(path):
    lines = []
    with open(path, encoding="utf-8-sig") as handle:
        for file_line, row in enumerate(handle, 1):
            parts = row.rstrip("\n").split(" ", 2)
            if parts[0] != TEXT_ID:
                continue
            where = "public.txt line %d" % file_line
            check(len(parts) == 3, where + ": expected ID, number, text")
            line = prepare(parts[2], where)
            line["id"] = TEXT_ID + "." + parts[1]
            line["kind"] = "query"
            lines.append(line)
    found = [len(line["words"]) for line in lines]
    check(found == EXPECTED_WORDS, "%s: expected words per line %s, found %s"
          % (TEXT_ID, EXPECTED_WORDS, found))
    return lines


def load_verses(path):
    verses, seen = [], set()
    with open(path, encoding="utf-8-sig") as handle:
        for file_line, row in enumerate(handle, 1):
            if not row.strip():
                continue
            where = "verses.tsv line %d" % file_line
            verse_id, tab, text = row.rstrip("\n").partition("\t")
            verse_id = verse_id.strip()
            check(tab and verse_id, where + ": expected ID, TAB, text")
            check(verse_id not in seen, where + ": repeated ID " + verse_id)
            seen.add(verse_id)
            verse = prepare(text, where)
            verse["id"] = verse_id
            verse["file_line"] = file_line
            verses.append(verse)
    check(len(verses) >= 2, "verses.tsv: at least two verses are needed")
    return verses


# -------------------------------------------------------------- alignment

def align(a, b):
    """Return (edits, matched letters, path) for two folded strings.

    The path has the fewest edits and, among those, the most matched letters.
    Any remaining choice is made by a fixed rule, working back from the line
    end: pair two letters, else leave an a-letter alone, else a b-letter.
    Edits and matches never depend on that rule; coordinates can.
    """
    rows, cols = len(a), len(b)
    table = [[(0, 0)] * (cols + 1) for _ in range(rows + 1)]
    for i in range(1, rows + 1):
        table[i][0] = (i, 0)
    for j in range(1, cols + 1):
        table[0][j] = (j, 0)

    def paired(i, j):
        edits, minus_matches = table[i - 1][j - 1]
        if a[i - 1] == b[j - 1]:
            return (edits, minus_matches - 1)
        return (edits + 1, minus_matches)

    def alone(cell):
        return (cell[0] + 1, cell[1])

    for i in range(1, rows + 1):
        for j in range(1, cols + 1):
            table[i][j] = min(paired(i, j), alone(table[i - 1][j]),
                              alone(table[i][j - 1]))

    path, i, j = [], rows, cols
    while i or j:
        if i and j and paired(i, j) == table[i][j]:
            i, j = i - 1, j - 1
            path.append((i, j))
        elif i and alone(table[i - 1][j]) == table[i][j]:
            i -= 1
            path.append((i, None))
        else:
            j -= 1
            path.append((None, j))
    path.reverse()
    edits, minus_matches = table[rows][cols]
    return edits, -minus_matches, path


def name(ch):
    full = unicodedata.name(ch, "U+%04X" % ord(ch))
    return full.replace("ARABIC LETTER ", "").replace(" ", "_")


def explain(query, verse, edits, path):
    """Describe one path word by word.

    Letter notes use Unicode names, so they read left to right:
      SEEN@3>SHEEN@5.3  query letter 3 differs from verse word 5, letter 3
      ALEF@2>-          query letter 2 has no partner in the verse
      ->WAW@5.1         verse word 5, letter 1 has no partner in the query
      ALEF_MAKSURA@2~YEH@7.2   written differently but counted as the same
    """
    rows = {}
    for _, _, word_no, _ in query["letters"]:
        row = rows.setdefault(word_no, {"letters": 0, "matched": 0,
                                        "verse_words": [], "edits": [],
                                        "equated": []})
        row["letters"] += 1

    linked = {}  # verse word -> query words paired with it, in path order
    for qi, vj in path:
        if qi is not None and vj is not None:
            owners = linked.setdefault(verse["letters"][vj][2], [])
            if query["letters"][qi][2] not in owners:
                owners.append(query["letters"][qi][2])

    verse_only, previous = {}, None
    for qi, vj in path:
        if qi is not None:
            q_folded, q_written, q_word, q_letter = query["letters"][qi]
            row, previous = rows[q_word], q_word
        if vj is not None:
            v_folded, v_written, v_word, v_letter = verse["letters"][vj]
            spot = "@%d.%d" % (v_word, v_letter)
        if vj is None:
            row["edits"].append("%s@%d>-" % (name(q_folded), q_letter))
        elif qi is None:
            note = "->" + name(v_folded) + spot
            owners = linked.get(v_word, [])
            if not owners:
                verse_only.setdefault(v_word, []).append(note)
            else:
                owner = previous if previous in owners else owners[0]
                rows[owner]["edits"].append(note)
        else:
            if v_word not in row["verse_words"]:
                row["verse_words"].append(v_word)
            if q_folded == v_folded:
                row["matched"] += 1
                if q_written != v_written:
                    row["equated"].append("%s@%d~%s%s" % (
                        name(q_written), q_letter, name(v_written), spot))
            else:
                row["edits"].append("%s@%d>%s%s" % (
                    name(q_folded), q_letter, name(v_folded), spot))

    for row in rows.values():
        if not row["edits"]:
            whole = (len(row["verse_words"]) == 1 and
                     len(verse["folded_words"][row["verse_words"][0] - 1])
                     == row["letters"])
            row["status"] = "same" if whole else "same_letters_other_spacing"
        elif row["matched"]:
            row["status"] = "partial"
        else:
            row["status"] = "no_letter_matched"

    listed = (sum(len(row["edits"]) for row in rows.values())
              + sum(len(notes) for notes in verse_only.values()))
    check(listed == edits, "internal error: %s against %s lists %d edits, not %d"
          % (query["id"], verse["id"], listed, edits))
    return rows, verse_only


def compare(query, verse):
    edits, matched, path = align(query["folded"], verse["folded"])
    longer = max(len(query["folded"]), len(verse["folded"]))
    rows, verse_only = explain(query, verse, edits, path)
    shared = Counter(query["folded_words"]) & Counter(verse["folded_words"])
    statuses = Counter(row["status"] for row in rows.values())
    return {
        "verse": verse, "edits": edits, "matched": matched, "longer": longer,
        "score": Fraction(longer - edits, longer),
        "rows": rows, "verse_only": verse_only, "statuses": statuses,
        "shared": sum(shared.values()),
    }


# --------------------------------------------------------------- outcomes

def place(ranked, verses):
    """PLACED, NEAREST_ONLY or TIED.

    PLACED: one verse has the top score, and twice its edits from the query is
    less than its edits from any other verse.  By the triangle inequality the
    query is then strictly nearer to it than to every other verse listed.
    """
    top = ranked[0]["score"]
    best = [r for r in ranked if r["score"] == top]
    rest = [r for r in ranked if r["score"] < top]
    second = [r for r in rest if r["score"] == rest[0]["score"]]
    result = {
        "best": best, "second": second, "near": [], "gap": None,
        "margin": top - second[0]["score"] if second else None,
    }
    if len(best) > 1:
        alike = len({r["verse"]["folded"] for r in best}) == 1
        result["outcome"] = "TIED"
        result["margin"] = Fraction(0)
        result["reason"] = "%d verses share the top score; their letters are %s" % (
            len(best), "identical" if alike else "not all identical")
        return result
    winner = best[0]["verse"]
    gaps = [(align(winner["folded"], v["folded"])[0], v["id"])
            for v in verses if v is not winner]
    gap = min(g for g, _ in gaps)
    result["gap"] = gap
    result["near"] = [verse_id for g, verse_id in gaps if g == gap]
    doubled = 2 * best[0]["edits"]
    result["outcome"] = "PLACED" if doubled < gap else "NEAREST_ONLY"
    result["reason"] = "2 x %d edits = %d, %s %d edits from %s to its nearest other verse" % (
        best[0]["edits"], doubled, "less than" if doubled < gap else "not less than",
        gap, winner["id"])
    return result


# ---------------------------------------------------------------- output

def decimal(value):
    return "-" if value is None else "%.4f" % float(value)


def ids(results):
    return ",".join(r["verse"]["id"] for r in results) or "-"


def summary_row(query, result):
    return [query["id"], query["kind"], result["outcome"], ids(result["best"]),
            decimal(result["best"][0]["score"]),
            ",".join(str(r["edits"]) for r in result["best"]),
            ids(result["second"]),
            decimal(result["second"][0]["score"] if result["second"] else None),
            decimal(result["margin"]), ",".join(result["near"]) or "-",
            "-" if result["gap"] is None else result["gap"], result["reason"]]


def fragment_row(results):
    """The 21 words are placed only if both lines are, on different verses."""
    chosen = [ids(r["best"]) for r in results]
    if any(r["outcome"] != "PLACED" for r in results):
        outcome, reason = "NOT_PLACED", "at least one line is not PLACED"
    elif len(set(chosen)) < len(chosen):
        outcome, reason = "NOT_PLACED", "both lines fall on the same verse"
    else:
        outcome, reason = "PLACED", "both lines are PLACED, on different verses"
    return [TEXT_ID, "fragment", outcome, ";".join(chosen)] + ["-"] * 7 + [reason]


def score_rows(query, ranked):
    rows = []
    for r in ranked:
        verse, statuses = r["verse"], r["statuses"]
        rows.append([
            query["id"], query["kind"],
            1 + sum(other["score"] > r["score"] for other in ranked),
            sum(other["score"] == r["score"] for other in ranked),
            verse["id"], verse["file_line"], decimal(r["score"]),
            "%d/%d" % (r["longer"] - r["edits"], r["longer"]),
            r["edits"], r["matched"], len(query["folded"]), len(verse["folded"]),
            len(query["words"]), len(verse["words"]), statuses["same"],
            statuses["same_letters_other_spacing"], r["shared"],
            "yes" if query["kind"] == "query" and query["text"] == verse["text"]
            else "no"])
    return rows


def word_rows(query, ranked, verses):
    rows = []
    for r in ranked:
        verse = r["verse"]
        for word_no, row in r["rows"].items():
            folded = query["folded_words"][word_no - 1]
            rows.append([
                query["id"], query["kind"], verse["id"], word_no,
                query["words"][word_no - 1],
                "+".join(str(n) for n in row["verse_words"]) or "-",
                " ".join(verse["words"][n - 1] for n in row["verse_words"]) or "-",
                row["letters"], row["matched"], row["status"],
                " ".join(row["edits"]) or "-", " ".join(row["equated"]) or "-",
                sum(folded in v["folded_words"] for v in verses)])
        for word_no, notes in r["verse_only"].items():
            rows.append([query["id"], query["kind"], verse["id"], "-", "-", word_no,
                         verse["words"][word_no - 1], "-", "-", "verse_only",
                         " ".join(notes), "-", "-"])
    return rows


def write_tsv(path, header, rows):
    with open(path, "x", encoding="utf-8", newline="\n") as handle:
        for row in [header] + rows:
            handle.write("\t".join(str(cell) for cell in row) + "\n")


def sha256(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def self_test():
    """Small invented strings, none taken from the texts under study."""
    def edits(a, b):
        return align(prepare(a, "test")["folded"], prepare(b, "test")["folded"])[0]
    check(edits("كتب", "كتب") == 0, "self-test: identity")
    check(edits("كتب", "كتاب") == 1, "self-test: one added letter")
    check(edits("كتب قلم", "كتبقلم") == 0, "self-test: spacing is ignored")
    check(edits("کتبی", "كتّبى") == 0, "self-test: kaf, yeh and shadda")
    check(edits("كتب قلم", "قلم كتب") > 0, "self-test: word order counts")
    check(edits("كتبة", "كتبه") == 1, "self-test: teh marbuta is not heh")


def main():
    check(len(sys.argv) == 3, "usage: python3 -I align.py DATA OUT")
    data, out = sys.argv[1], sys.argv[2]
    public_path = os.path.join(data, "public.txt")
    verses_path = os.path.join(data, "verses.tsv")
    for path in (public_path, verses_path):
        check(os.path.isfile(path), "missing input " + path)
    for filename in OUTPUTS:
        check(not os.path.lexists(os.path.join(out, filename)),
              "%s already exists in %s; choose a new OUT" % (filename, out))

    self_test()
    queries = load_queries(public_path)
    verses = load_verses(verses_path)
    controls = []
    for query in queries:
        control = reverse_word_order(query)
        control["id"] = query["id"] + ".reversed"
        control["kind"] = "control_word_order"
        controls.append(control)

    summary, scores, words, query_results = [], [], [], []
    for query in queries + controls:
        ranked = [compare(query, verse) for verse in verses]
        ranked.sort(key=lambda r: (-r["score"], r["verse"]["file_line"]))
        result = place(ranked, verses)
        if query["kind"] == "query":
            query_results.append(result)
        summary.append(summary_row(query, result))
        scores.extend(score_rows(query, ranked))
        words.extend(word_rows(query, ranked, verses))
    summary.append(fragment_row(query_results))

    os.makedirs(out, exist_ok=True)
    write_tsv(os.path.join(out, "summary.tsv"), [
        "query", "kind", "outcome", "best_ids", "score", "edits",
        "next_ids", "next_score", "margin", "nearest_other_to_best",
        "edits_best_to_other", "reason"], summary)
    write_tsv(os.path.join(out, "scores.tsv"), [
        "query", "kind", "rank", "verses_at_rank", "verse_id", "file_line",
        "score", "score_fraction", "edits", "letters_matched", "query_letters",
        "verse_letters", "query_words", "verse_words", "words_same",
        "words_same_letters_other_spacing", "words_shared_any_order",
        "text_identical"], scores)
    write_tsv(os.path.join(out, "words.tsv"), [
        "query", "kind", "verse_id", "query_word_no", "query_word",
        "verse_word_no", "verse_word", "letters", "letters_matched", "status",
        "edits", "equated", "verses_with_word"], words)
    write_tsv(os.path.join(out, "run.txt"), ["item", "value"], [
        ["public.txt sha256", sha256(public_path)],
        ["verses.tsv sha256", sha256(verses_path)],
        ["align.py sha256", sha256(os.path.abspath(__file__))],
        ["verses read", len(verses)],
        ["query letters", ",".join(str(len(q["folded"])) for q in queries)],
        ["python", sys.version.split()[0]],
        ["unicode data", unicodedata.unidata_version]])
    for row in summary:
        print("%s\t%s\t%s\t%s" % (row[0], row[2], row[3], row[11]))


if __name__ == "__main__":
    main()
