"""The reading part of the fifth study, stage by stage. See plan.md, methods.md and audit.md.

    python3 -B research/opus-fifth/packet.py STAGE --run RUN [--collection COLLECTION] [--replies FOLDER]

It goes on where study.py ends, in the same RUN:
    sources    a session with no other task tries to name the source of every unknown sequence
    items      the items in two orders, and their last pieces (--collection --replies --outside)
    compare    a further reader compares the translations (--replies)
    stories    does each passage explain the sequence, or tell a story? (--collection --replies)
    evaluate   decode, count and list the typed copies (--collection --replies)
    report     the result by the table of the plan (--outside again for what was found after decoding)
--replies is the folder with the JSON answers to the prompts of the stage before. Only the files in prompts/
are for readers, and every file is for one fresh session. A helper, which is no stage, applies the rule of the
look-up to other texts, such as the Qur’an, and writes the file for --outside:
    search     --collection COLLECTION --texts FILE [FILE ...] --to outside.json
"""
import argparse
from bisect import bisect_right
from collections import Counter
from itertools import permutations
import json
from pathlib import Path
import re
import sys

import fifth_replies as Y
import fifth_seal as Z
import fifth_sets as T3
import fifth_stats as S
import fifth_texts as X
import fifth_words as W
import study as C

STAGES = Z.ORDER[10:]
ITEMS, LEAST_ITEMS = 40, 24      # items of one kind, and how many unknown ones a verdict needs
SPARE, SOURCES = 60, 60          # unknown sequences that get a false one beside them, items in a session for sources
LEAST_PIECES = 3                 # two are shown and one is held back
JOIN = 10                        # neighbours are attested if they stand this near to each other in another work
MOVE = 2                         # a piece of a genuine sentence may move this far to hold a telling word
FEW_GAPS = 10                    # with fewer known distances than this, one to five words are taken
THOUGHT = 3                      # least rating of connected thought
KINDS = ("unknown", "genuine", "false")
ENDS = re.compile(r"[.!?؟؛:۔]")   # marks that end a sentence, as typed
ALL, STRICT = "all items", "without items that may be known or quoted"
AFTER = ", without those found outside afterwards"
FLAGS = {"unanswered": "the question for its source was not answered",
         "loose": "four of its words stand close together in both passages, so both may quote it loosely",
         "copied": "its passages may be two versions of one text, since windows beside them are too much alike or their "
                   "other words agree in order more than in any set without a common order",
         "familiar": "a reader of its own order called it familiar"}

NO_ANSWER = """
Answer with a single JSON object and nothing else, with every item once. If you cannot answer an item, write only
its id and "answered": false. The fields of an item are
  id"""

SOURCES_TEXT = """Each item below is a row of words and short phrases in Arabic or Persian. “…” stands where words are missing. The
words may belong to one sentence of a known text, for example scripture, a tradition, a prayer, a poem, a proverb
or a story. They may also not belong together at all.

Can you name a text in which at least four of the words stand close together, in this order or another? Small
words do not count. Judge every item by itself and from memory. Do not look anything up. Say yes only if you can
name the text and give its words.
""" + NO_ANSWER + """
  known    yes or no
  source   the name and place of the text, or "" if you say no
  words    its words as you remember them, or "" if you say no
"""
SOURCE_FIELDS = (Y.Field("known", choices=("yes", "no")), Y.Field("source", text=True), Y.Field("words", text=True),
                 Y.Needs("known", "yes", "source", "words"))

READ_TEXT = """Each item below is a row of words and short phrases from an Arabic or Persian text. “…” stands where words are
missing, also before the first piece and after the last. Some rows may make no sense. Then say so.

For every item
1. translate the pieces literally into English, in the order given, and keep the “…”;
2. say which neighbouring pieces can be joined across a “…”, and what proves each join: agreement, or a verb with
   its subject or object;
3. name the words that do not attach to anything;
4. say what the row is as a whole: a statement (one statement about one matter), a list, a story (the main words of
   something that happened), or nothing (none of these);
5. say if it is familiar to you, and from where;
6. rate how far it is one connected thought, from 0 (not at all) to 4 (completely).

Judge every item by itself. Do not look anything up.
""" + NO_ANSWER + """
  translation    your literal translation, never empty
  joins          the joins and their proof, or ""
  loose          the words that do not attach, or ""
  whole          statement, list, story or nothing
  familiar       yes or no
  familiar_from  where from, or "" if you say no
  thought        a whole number from 0 to 4
"""
READ_FIELDS = (Y.Field("translation", text=True, filled=True), Y.Field("joins", text=True), Y.Field("loose", text=True),
               Y.Field("whole", choices=("statement", "list", "story", "nothing")),
               Y.Field("familiar", choices=("yes", "no")), Y.Field("familiar_from", text=True),
               Y.Field("thought", low=0, high=4), Y.Needs("familiar", "yes", "familiar_from"))

NEXT_TEXT = """Each item below is a row of words and short phrases from an Arabic or Persian text, in their order. “…” stands
where words are missing. The last piece has been taken out, and three pieces are offered for its place. Which of
them is the last piece of this row? The right one may not be among them. Then answer none.

Judge every item by itself. Do not look anything up.
""" + NO_ANSWER + """
  answer   A, B, C or none
  reason   one short reason
"""
NEXT_FIELDS = (Y.Field("answer", choices=("A", "B", "C", "none")), Y.Field("reason", text=True))

COMPARE_TEXT = """Each item below has four English translations, A to D, of rows of words with gaps (“…”). Decide for each
translation whether it asserts something in spite of its gaps, and which translations assert the same.

Give every translation a number. 0 means that it asserts nothing you could repeat in one sentence. Translations
that assert the same thing about the same matter get the same number from 1 to 4. Translations that assert
different things get different numbers. Judge every item by itself.
""" + NO_ANSWER + """
  A, B, C, D   a whole number from 0 to 4 for each
  assertion    in one sentence, what the largest group asserts, or ""
"""
COMPARE_FIELDS = tuple(Y.Field(x, low=0, high=4) for x in "ABCD") + (Y.Field("assertion", text=True), Y.Together(*"ABCD"))

PASSAGE_TEXT = """Each item below is a passage from an Arabic or Persian text, typed without punctuation. It begins and ends in the
middle of the text. Some words stand in double brackets with a number, like ⟦1: … ⟧. Stretch 1 is the text between
brackets 1 and 2, stretch 2 the text between brackets 2 and 3, and so on.

Say of every stretch whether it explains the words in the bracket before it: what they mean, whom or what they
apply to, or why they are said. Otherwise it goes on with something else, such as the next event of a story or the
next member of a list. Judge every item by itself. Do not look anything up.
""" + NO_ANSWER + """
  stretches   a list with one answer for each stretch in its order: explains, other or unclear
  reason      one or two short sentences
"""


def passage_fields(stretches):
    return (Y.Field("stretches", many=("explains", "other", "unclear"), length=stretches), Y.Field("reason", text=True))


# Which sequences are read

def group(run):
    """(sequences by id, their look-up, ids of the unknown ones, ids of the false ones). Ids follow the SHA-256."""
    sequences = {s["id"]: s for s in run.load("sets", "local/sequences.json")}
    looked = {r["id"]: r for r in run.load("lookup", "local/lookup.json")}
    free = [i for i in sequences if not looked[i]["known"] and len(sequences[i]["pieces"]) >= LEAST_PIECES]
    unknown, false = ([i for i in free if sequences[i]["class"] == c] for c in ("in step", "neither"))
    return sequences, looked, unknown, false


def twins(wanted, pool, sequences):
    """For each wanted sequence the first unused one of the pool with as many pieces, or with the nearest number."""
    left, out = list(pool), []
    size = {i: len(sequences[i]["pieces"]) for i in list(wanted) + left}
    for w in wanted:
        if left:
            out.append(left.pop(min(range(len(left)), key=lambda k: (abs(size[left[k]] - size[w]), k))))
    return out


def row_of(pieces):
    return "… " + " … ".join(pieces) + " …"


def write_packet(out, name, sessions, instructions, fields, show):
    """One prompt file for each session and one key for all. show(item, display) -> (text, notes for the key)."""
    names, key = iter(Y.codes(sum(map(len, sessions)), name)), {}
    for n, rows in enumerate(sessions, 1):
        session, body = "{}-{:02d}".format(name, n), []
        key[session] = {}
        for item, _, display in rows:
            code = next(names)
            text, notes = show(item, display)
            body.append("{}\n{}\n".format(code, text))
            key[session][code] = dict(notes, item=item, display=display)
        body.append(Y.example(session, next(iter(key[session])), fields))
        out.text("prompts/{}.txt".format(session), Y.prompt(instructions, "\n".join(body)))
    out.json("key/{}.json".format(name), key)
    return key


def by_item(key, replies):
    """item -> display -> the answers to it, in the order of the sessions. An absent answer is None."""
    out = {}
    for session in sorted(key):
        for code, entry in sorted(key[session].items()):
            out.setdefault(entry["item"], {}).setdefault(entry["display"], []).append(replies[session][code])
    return out


def expected(key, fields):
    return {session: {code: fields for code in codes} for session, codes in key.items()}


def sources(run, source, args):
    with run.stage("sources") as out:
        sequences, looked, unknown, false = group(run)
        shown = unknown + twins(unknown[:SPARE], false, sequences)
        shown.sort(key=lambda i: S.digest("sources", i))
        parts = [[(i, "", "all") for i in shown[n:n + SOURCES]] for n in range(0, len(shown), SOURCES)]
        write_packet(out, "sources", parts, SOURCES_TEXT, SOURCE_FIELDS,
                     lambda i, _: (row_of([p["text"] for p in sequences[i]["pieces"]]), {}))
        out.csv("index/unknown.csv", ("id", "class", "pieces", "record", "other record"),
                [(i, sequences[i]["class"], len(sequences[i]["pieces"]), sequences[i]["a"], sequences[i]["b"])
                 for i in unknown + [i for i in false if i in shown]])
        copied = [i for i in sequences if sequences[i]["class"] == "in step" and looked[i]["where"].startswith("a copy")]
        out.text("local/unknown.txt", "".join("{}\t{}\t{}\n".format(
            i, " ".join(sequences[i]["all words"]), row_of([p["text"] for p in sequences[i]["pieces"]])) for i in sorted(shown)))
        out.text("local/found_in_copies_only.txt", "".join("{}\t{}\t{} {}\n".format(
            i, row_of([p["text"] for p in sequences[i]["pieces"]]), looked[i]["record"], looked[i]["first"]) for i in copied))
        run.say("{} unknown sequences and {} others for the session that names sources, in {} prompts.".format(
            len(unknown), len(shown) - len(unknown), len(parts)))
        run.say("{} sequences were found only in another copy of a passage. They count as known and are listed in local/.".format(
            len(copied)))
        run.say("Look the ids of local/unknown.txt up in the outside texts too (see 'search'), then run 'items'.")


def read_outside(path, ids):
    """{id: where} from the file of the look-up in outside texts. It must say what was searched."""
    if path is None:
        raise X.Stop("This stage needs the file of the look-up in outside texts (--outside).")
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise X.Stop("The file of the outside look-up cannot be read: {}".format(type(error).__name__))
    if not isinstance(data, dict) or not isinstance(data.get("searched"), list) or not data["searched"] \
            or not isinstance(data.get("found"), list):
        raise X.Stop("The outside look-up needs a list 'searched' that names the texts, and a list 'found'.")
    out, wrong = {}, []
    for n, row in enumerate(data["found"], 1):
        name = row.get("id") if isinstance(row, dict) else None
        if not isinstance(name, str) or name not in ids or name in out or not isinstance(row.get("where"), str) \
                or not row["where"].strip():
            wrong.append("entry {} ({!r}) needs an id that is looked for, once, and a text 'where'".format(n, name))
        else:
            out[name] = row["where"]
    if wrong:
        raise X.Stop("The outside look-up cannot be used:\n  " + "\n  ".join(wrong))
    return out, data


# Genuine sentences

def sentences(source, data):
    """(author, language) -> [(hash, record, first word, last word)] of every sentence, as far as marks show it."""
    out, t = {}, data.texts
    for pin, _, _, paragraphs in source.records("counted"):
        r = data.at[pin]
        place, rows = t.start[r], out.setdefault((t.author[r], t.language[r]), [])
        for _, text in paragraphs:
            whole, parts = len(W.forms(text)), [len(W.forms(p)) for p in ENDS.split(text)]
            for n in parts if sum(parts) == whole else [whole]:
                if n >= 2 * LEAST_PIECES:
                    rows.append((S.digest("genuine", pin, data.offset(place)), r, place, place + n - 1))
                place += n
    for rows in out.values():
        rows.sort()
    return out


def cut_up(data, r, first, last, lengths, gaps):
    """Pieces of these lengths and distances from one sentence, each with a telling word of its own, or None."""
    telling, cut, out, seen = data.study.telling[data.texts.author[r]], data.study.cut, [], set()
    for n, length in enumerate(lengths):
        if n:
            moves = [out[-1][1] + 1 + max(1, gaps[n - 1] + m) for m in sorted(range(-MOVE, MOVE + 1), key=lambda m: (abs(m), m))]
        else:
            moves = range(first, first + 2 * MOVE + 1)
        for lo in moves:
            words = [cut[i] for i in range(lo, min(lo + length, last + 1)) if telling[cut[i]]]
            if lo + length - 1 <= last and words and not seen & set(words):
                out.append((lo, lo + length - 1))
                seen.update(words)
                break
        else:
            return None
    return out


def genuine_items(data, pool, wanted, gaps, avoid):
    """For each wanted (id, author, language, lengths) a sentence that one work alone has.

    The pieces have the number and length of the unknown item. Their distances are drawn from those that the
    words of known sequences keep in the texts where they were found. No work serves twice, and none that gave any
    sequence of test 3, so that nothing used in the test comes back as its own control.
    """
    out, used, touched, t = [], set(avoid), data.runs.touched, data.texts
    for name, author, language, lengths in wanted:
        if len(gaps) >= FEW_GAPS:
            steps = [gaps[int(S.digest("gap", name, n)[:8], 16) % len(gaps)] for n in range(len(lengths) - 1)]
        else:
            steps = [1 + int(S.digest("gap", name, n)[:8], 16) % 5 for n in range(len(lengths) - 1)]
        found = None
        for _, r, first, last in pool.get((author, language), ()):
            if t.work[r] in used:
                continue
            found = cut_up(data, r, first, last, lengths, steps)
            if found and not any(touched[found[0][0]:found[-1][1] + 1]) and passages_of(data, r, found):
                break
            found = None
        out.append(found and (r, found))
        if found:
            used.add(t.work[r])
    return out


def passages_of(data, r, pieces, least=40):
    """The text before and after a genuine sentence, up to 240 words each, from which wrong pieces are taken."""
    first, last = pieces[0][0], pieces[-1][1]
    sides = [(max(data.texts.start[r], first - T3.SIZE), first - 1),
             (last + 1, min(data.texts.start[r + 1] - 1, last + T3.SIZE))]
    return [x for x in sides if x[1] - x[0] + 1 >= least]


def wrong_pieces(data, passages, taken, banned, last, name):
    """Three stretches as long as the last piece: one from each passage and one from either, by hash.

    None overlaps a piece of the item or repeats the last one. As long as there is a choice, none has a telling
    word of the item and each has one of its own."""
    study, t, out, banned = data.study, data.texts, [], set(banned)
    length, right = last[1] - last[0] + 1, study.cut[last[0]:last[1] + 1]
    sides = [0, len(passages) - 1, int(S.digest("wrong side", name)[:8], 16) % len(passages)]
    for n, side in enumerate(sides):
        lo, hi = passages[side]
        r = t.record(lo)
        telling = study.telling[t.author[r]]
        free = [i for i in range(lo, hi - length + 2) if study.cut[i:i + length] != right
                and all(i + length - 1 < a or i > b for a, b in list(taken) + out)]
        clean = [i for i in free if not banned & set(study.cut[i:i + length])]
        good = [i for i in clean if any(telling[c] for c in study.cut[i:i + length])]
        if not free:
            raise X.Stop("No wrong piece can be found for {}.".format(name))
        i = min(good or clean or free, key=lambda i: S.digest("wrong", name, n, data.pin(r), data.offset(i)))
        out.append((i, i + length - 1))
        banned.update(c for c in study.cut[i:i + length] if telling[c])
    return out


# The rival order

def neighbours(texts, spots, pieces, avoid):
    """(x, y) -> number of other works where a word of piece x is followed within ten words by one of piece y."""
    places, out = [sorted({i for c in words for i in spots.get(c, ())}) for words in pieces], {}
    for x, y in permutations(range(len(pieces)), 2):
        works = set()
        for i in places[x]:
            k = bisect_right(places[y], i)
            if k < len(places[y]) and places[y][k] - i <= JOIN and texts.record(places[y][k]) == texts.record(i):
                works.add(texts.work[texts.record(i)])
        out[x, y] = len(works - set(avoid))
    return out


def rival_order(n, joins, name):
    """Of all orders but the item's own: most attested neighbours, then most works, then by hash."""
    def rank(order):
        works = [joins[pair] for pair in zip(order, order[1:])]
        return -sum(w > 0 for w in works), -sum(works), S.digest("rival", name, *order)
    return min((o for o in permutations(range(n)) if o != tuple(range(n))), key=rank)


def items(run, source, args):
    with run.stage("items", source) as out:
        key = run.load("sources", "key/sources.json")
        replies, table, raw = Y.collect(run, "items", args.replies, expected(key, SOURCE_FIELDS))
        Y.keep(out, table, raw)
        sequences, looked, unknown, false = group(run)
        answers = {i: x["all"][0] for i, x in by_item(key, replies).items()}
        named = {i for i, a in answers.items() if a is not None and a["known"] == "yes"}
        outside, searched = read_outside(args.outside, set(answers))
        out.json("local/outside.json", searched)
        gone = named | set(outside)
        left = [i for i in unknown if i not in gone]
        chosen = left[:ITEMS]
        beside = twins(chosen, [i for i in false if i in answers and i not in gone], sequences)

        data = C.Texts(source)
        t, study = data.texts, data.study
        gaps = [b - a - 1 for i, r in looked.items() if r["known"] and r["agrees"] and sequences[i]["class"] == "in step"
                for a, b in zip(r["at"], r["at"][1:]) if b - a > 1]
        built, wanted = [], []
        for kind, ids in (("unknown", chosen), ("false", beside)):
            for i in ids:
                s = sequences[i]
                near, far = ("a", "b") if s["side"] == 1 else ("b", "a")
                places = {x: [(data.place(s[x], p[x][0]), data.place(s[x], p[x][1])) for p in s["pieces"]] for x in "ab"}
                windows = {x: (data.place(s[x], s["start_" + x]), data.place(s[x], s["start_" + x]) + T3.SIZE - 1) for x in "ab"}
                built.append({"kind": kind, "id": i, "places": places[near], "passages": [windows[near], windows[far]],
                              "taken": places["a"] + places["b"], "works": {t.work[data.at[s[x]]] for x in "ab"},
                              "words": [[data.words[w] for w in p["words"]] for p in s["pieces"]],
                              "unanswered": answers[i] is None, "loose": all(looked[i]["close in the passages"]),
                              "copied": s["copied"]})
                if kind == "unknown":
                    r = data.at[s[near]]
                    wanted.append((i, t.author[r], t.language[r], [b - a + 1 for a, b in places[near]]))
        pool = sentences(source, data) if wanted else {}
        used = {t.work[data.at[s[x]]] for s in sequences.values() for x in "ab"}
        for (name, *_), found in zip(wanted, genuine_items(data, pool, wanted, gaps, used)):
            if found:
                r, places = found
                telling = study.telling[t.author[r]]
                built.append({"kind": "genuine", "id": "G" + name[1:], "places": places, "passages": passages_of(data, r, places),
                              "taken": places, "works": {t.work[r]}, "unanswered": False, "loose": False, "copied": False,
                              "words": [[c for c in study.cut[a:b + 1] if telling[c]] for a, b in places]})
        built.sort(key=lambda x: S.digest("item", x["id"]))

        cuts, spots = {c for x in built for words in x["words"] for c in words}, {}
        for i, c in enumerate(study.cut):
            if c in cuts:
                spots.setdefault(c, []).append(i)
        for n, x in enumerate(built, 1):
            x["item"] = "I{:03d}".format(n)
            x["wrong"] = wrong_pieces(data, x["passages"], x["taken"], [c for w in x["words"] for c in w], x["places"][-1], x["id"])
            joins = neighbours(t, spots, x["words"][:-1], x["works"])
            x["rival"] = rival_order(len(x["words"]) - 1, joins, x["id"])
            x["attested"] = sum(joins[pair] > 0 for pair in zip(x["rival"], x["rival"][1:]))
        written = X.written_words(source, "counted", {data.pin(t.record(a)) for x in built for a, _ in x["places"] + x["wrong"]}) \
            if built else {}

        def typed(place):
            r = t.record(place[0])
            return C.text_of(written[data.pin(r)], data.offset(place[0]), data.offset(place[1]))

        rows = {}
        for x in built:
            pieces = [typed(p) for p in x["places"]]
            menus = {"with": [pieces[-1]] + [typed(p) for p in x["wrong"][:2]], "without": [typed(p) for p in x["wrong"]]}
            offered = {}
            for name, menu in menus.items():
                seats = sorted(range(3), key=lambda k: S.digest("menu", x["id"], name, k))
                offered[name] = {"menu": [menu[k] for k in seats], "right": "ABC"[seats.index(0)] if name == "with" else "none"}
            rows[x["item"]] = {"kind": x["kind"], "id": x["id"], "pieces": pieces, "rival": list(x["rival"]), "menus": offered,
                               **{f: x[f] for f in FLAGS if f != "familiar"}}
        out.json("local/items.json", rows)

        def show(item, display):
            x = rows[item]
            if display in ("own", "rival"):
                order = range(len(x["pieces"]) - 1) if display == "own" else x["rival"]
                return row_of([x["pieces"][k] for k in order]), {}
            menu = x["menus"][display]
            return "{}\n  A. {}\n  B. {}\n  C. {}".format(row_of(x["pieces"][:-1]), *menu["menu"]), {"right": menu["right"]}

        displays = [(i, x["kind"], d) for i, x in rows.items()
                    for d in S.Draw("displays", x["id"]).shuffle(["own", "own", "rival", "rival"])]
        read = Y.sessions(displays)
        after = Y.sessions([(i, x["kind"], d) for i, x in rows.items()
                            for d in S.Draw("menus", x["id"]).shuffle(["with", "without"])])
        write_packet(out, "read", read, READ_TEXT, READ_FIELDS, show)
        write_packet(out, "next", after, NEXT_TEXT, NEXT_FIELDS, show)

        def spot(places):
            return " ".join("{}-{}".format(data.offset(a), data.offset(b)) for a, b in places)

        out.csv("index/items.csv", ("item", "kind", "id", "record", "pieces", "places", "rival order",
                                    "attested neighbours in the rival", "wrong pieces", "source question unanswered",
                                    "close together in both passages", "passages may be versions of one text"),
                [(x["item"], x["kind"], x["id"], data.pin(t.record(x["places"][0][0])), len(x["places"]), spot(x["places"]),
                  " ".join(str(k + 1) for k in x["rival"]), x["attested"],
                  " ".join("{}:{}".format(data.pin(t.record(p[0])), spot([p])) for p in x["wrong"]),
                  *("yes" if x[f] else "" for f in ("unanswered", "loose", "copied"))) for x in built])
        fate = [(i, sequences[i]["class"], "named by the session" if i in named else "found outside" if i in outside else
                 "read" if i in chosen or i in beside else "not needed") for i in unknown + [i for i in false if i in answers]]
        out.csv("index/fate.csv", ("id", "class", "what became of it"), fate)
        numbers = {"unknown sequences": len(unknown), "still unknown": len(left),
                   "of these with an unanswered source question": sum(answers[i] is None for i in left),
                   "distances of genuine pieces": "from {} distances in known sequences".format(len(gaps)) if len(gaps) >= FEW_GAPS
                   else "fallback, one to five words, since known sequences give only {}".format(len(gaps)),
                   "fate": C.named(Counter((c, f) for _, c, f in fate)),
                   "items": {k: sum(x["kind"] == k for x in built) for k in KINDS},
                   "missing": {"genuine": len(chosen) - sum(x["kind"] == "genuine" for x in built),
                               "false": len(chosen) - len(beside)},
                   "sessions": {"read": len(read), "next": len(after)}}
        out.json("index/result.json", numbers)
        run.say("items: {}".format(numbers))


# After the first readers

def compare(run, source, args):
    with run.stage("compare") as out:
        keys = {name: run.load("items", "key/{}.json".format(name)) for name in ("read", "next")}
        replies, table, raw = Y.collect(run, "compare", args.replies,
                                        {**expected(keys["read"], READ_FIELDS), **expected(keys["next"], NEXT_FIELDS)})
        Y.keep(out, table, raw)
        read, rows = by_item(keys["read"], replies), {}
        right = {(e["item"], e["display"]): e["right"] for codes in keys["next"].values() for e in codes.values()}
        after = by_item(keys["next"], replies)

        def good(a):
            return a["whole"] == "statement" and a["thought"] >= THOUGHT

        for i, x in sorted(run.load("items", "local/items.json").items()):
            own, rival = read[i]["own"], read[i]["rival"]
            chose = {d: after[i][d][0] and after[i][d][0]["answer"] for d in ("with", "without")}
            rows[i] = {
                "kind": x["kind"], "id": x["id"], **{f: x[f] for f in FLAGS if f != "familiar"},
                "own": [a and {k: a[k] for k in ("whole", "thought", "familiar", "familiar_from")} for a in own],
                "rival": [a and {k: a[k] for k in ("whole", "thought", "familiar", "familiar_from")} for a in rival],
                "familiar": any(a is not None and a["familiar"] == "yes" for a in own),
                "chose": chose, "right": {d: a == right[i, d] for d, a in chose.items()},
                "goes_on": all(a == right[i, d] for d, a in chose.items()),
                "complete": all(a is not None for a in own + rival),
                "statement": all(a is not None and good(a) for a in own),
                "open": all(a is None or good(a) for a in own)}      # nothing that was said rules a statement out
        out.json("held/readings.json", rows)
        able = [(i, x["kind"], "all") for i, x in rows.items() if x["statement"] and x["complete"]]

        def show(item, _):
            texts = [(d, a["translation"]) for d in ("own", "rival") for a in read[item][d]]
            seats = sorted(range(4), key=lambda k: S.digest("compare", rows[item]["id"], k))
            return "\n".join("{}. {}".format(x, " / ".join(texts[k][1].split("\n"))).rstrip() for x, k in zip("ABCD", seats)), \
                {"letters": {x: texts[k][0] for x, k in zip("ABCD", seats)}}

        sessions = Y.sessions(able)
        write_packet(out, "compare", sessions, COMPARE_TEXT, COMPARE_FIELDS, show)
        run.say("{} of {} items go to a further reader, in {} prompts. The others cannot read any more.".format(
            len(able), len(rows), len(sessions)))


def agrees(answer, letters):
    """One assertion in both translations of the item's own order, and not the same in the rival's."""
    if answer is None:
        return False
    own = [answer[x] for x in "ABCD" if letters[x] == "own"]
    return own[0] == own[1] != 0 and own[0] not in [answer[x] for x in "ABCD" if letters[x] == "rival"]


def stories(run, source, args):
    with run.stage("stories", source) as out:
        key = run.load("compare", "key/compare.json")
        replies, table, raw = Y.collect(run, "stories", args.replies, expected(key, COMPARE_FIELDS))
        Y.keep(out, table, raw)
        rows = run.load("compare", "held/readings.json")
        verdict = {e["item"]: (agrees(replies[s][code], e["letters"]), replies[s][code] is not None)
                   for s, codes in key.items() for code, e in codes.items()}
        for i, x in rows.items():
            x["compared"] = i in verdict
            x["further_answer"], x["agrees"] = (verdict[i][1], verdict[i][0]) if i in verdict else (None, False)
            x["reads"] = x["statement"] and x["complete"] and x["agrees"]
            # Could it have read, if the answers that are missing had all been favourable?
            x["might_read"] = x["reads"] or x["open"] and (not x["complete"] or x["compared"] and not x["further_answer"])
        out.json("held/readings.json", rows)
        sequences = {s["id"]: s for s in run.load("sets", "local/sequences.json")}
        passed = sorted(i for i, x in rows.items() if x["kind"] == "unknown" and x["reads"] and x["goes_on"])
        written = X.written_words(source, "counted", {sequences[rows[i]["id"]][x] for i in passed for x in "ab"}) if passed else {}

        def show(item, side):
            s = sequences[rows[item]["id"]]
            words, start = written[s[side]], s["start_" + side]
            body, at = [], start
            for n, p in enumerate(s["pieces"], 1):
                first, last = p[side]
                body += [C.text_of(words, at, first - 1), "⟦{}: {}⟧".format(n, C.text_of(words, first, last))]
                at = last + 1
            body.append(C.text_of(words, at, start + T3.SIZE - 1))
            return " ".join(x for x in body if x), {"stretches": len(s["pieces"]) - 1}

        # The two passages of an item go to two readers.
        sessions = Y.sessions([(i, "unknown", x) for i in passed for x in S.Draw("passages", rows[i]["id"]).shuffle(["a", "b"])])
        write_packet(out, "passages", sessions, PASSAGE_TEXT, passage_fields(None), show)
        run.say("{} unknown items read and go on. Their passages are in {} prompts.".format(len(passed), len(sessions)))


# Counting

def typed_copies(source, data, wanted):
    """Every other record that has at least half of a passage, and where the words of the set stand in it.

    wanted: name -> (record, first word of the passage, places of the set's words in the order of the sequence).
    A place is found through the runs of seven words that hold it. A word that no such run holds counts as changed.
    """
    study, size = data.study, 7
    grams, held = {}, {}
    for name, (r, start, places) in wanted.items():
        line = [i for i in range(start, start + T3.SIZE) if study.key[i]]
        held[name] = (line, {i: k for k, i in enumerate(line)})
        for k in range(len(line) - size + 1):
            grams.setdefault(tuple(study.keys[study.key[i]] for i in line[k:k + size]), []).append((name, k))
    out = []
    others = X.Study(X.Texts(source.records("aside")), study.lexicon)
    for part, s in (("counted", study), ("aside", others)):
        for r in range(s.t.records):
            line = [i for i in range(s.t.start[r], s.t.start[r + 1]) if s.key[i]]
            keys, found = [s.keys[s.key[i]] for i in line], {}
            for k in range(len(keys) - size + 1):
                for name, at in grams.get(tuple(keys[k:k + size]), ()):
                    if part != "counted" or r != wanted[name][0]:
                        found.setdefault(name, {}).setdefault(at, []).append(k)
            for name, matched in sorted(found.items()):
                if 2 * len(matched) < len(held[name][0]) - size + 1:
                    continue
                # A run may stand twice in the copy. The one that lies with most of the others is taken.
                shifts = sorted(k - at for at, ks in matched.items() for k in ks)
                middle = shifts[len(shifts) // 2]
                runs = {at: min(ks, key=lambda k: (abs(k - at - middle), k)) for at, ks in matched.items()}
                spots = []
                for i in wanted[name][2]:
                    x = held[name][1][i]
                    at = next((k for k in range(x, x - size, -1) if k in runs), None)
                    spots.append(None if at is None else line[runs[at] + x - at] - s.t.start[r] + 1)
                kept = [p for p in spots if p is not None]
                out.append({"passage": name, "record": s.t.pins[r], "part": part, "words": len(spots), "found": len(kept),
                            "places": spots, "in step": kept == sorted(kept)})
    return out


def count(rows):
    """The registered numbers of the reading, for some items.

    An absent answer counts against its item. For a false item that would help the theory, so the comparison must
    also hold if every false item with an absent answer that could have read had read.
    """
    out = {k: {"items": 0, "read": 0, "might have read": 0} for k in KINDS}
    for x in rows:
        out[x["kind"]]["items"] += 1
        out[x["kind"]]["read"] += x["reads"]
        out[x["kind"]]["might have read"] += x["might_read"]
    f = out["false"]
    for name, a in (("genuine against false", out["genuine"]), ("unknown against false", out["unknown"])):
        p = worst = None
        if a["items"] and f["items"]:
            p, worst = (S.fisher(a["read"], a["items"], n, f["items"]) for n in (f["read"], f["might have read"]))
        out[name] = {"p": p, "p with absent answers against it": worst,
                     "more": p is not None and max(p, worst) <= S.READING_ALPHA}
    out["valid"] = out["genuine against false"]["more"]
    out["enough"] = out["unknown"]["items"] >= LEAST_ITEMS
    out["passed"] = sorted(x["id"] for x in rows if x.get("passes"))
    return out


def counts(rows, later=()):
    """name -> count(): of all items, and without those that may be known or quoted loosely, before and after `later`."""
    out = {ALL: count(rows), STRICT: count([x for x in rows if not any(x[f] for f in FLAGS)])}
    if later:
        rest = [x for x in rows if x["id"] not in later]
        out[ALL + AFTER] = count(rest)
        out[STRICT + AFTER] = count([x for x in rest if not any(x[f] for f in FLAGS)])
    return out


def evaluate(run, source, args):
    with run.stage("evaluate", source) as out:
        key = run.load("stories", "key/passages.json")
        replies, table, raw = Y.collect(run, "evaluate", args.replies, {
            s: {c: passage_fields(e["stretches"]) for c, e in codes.items()} for s, codes in key.items()})
        Y.keep(out, table, raw)
        rows = run.load("stories", "held/readings.json")
        told = by_item(key, replies)
        for i, x in rows.items():
            x["explains"] = {}
            for side in "ab" if i in told else "":
                answer = told[i][side][0]
                x["explains"][side] = answer and [answer["stretches"].count("explains"), len(answer["stretches"])]
            x["explained"] = i in told and all(e is not None and 2 * e[0] >= e[1] for e in x["explains"].values())
            x["passes"] = x["kind"] == "unknown" and x["reads"] and x["goes_on"] and x["explained"]
            x["absent"] = not x["complete"] or None in x["chose"].values() or x["further_answer"] is False \
                or None in x["explains"].values()
        result = {"counts": counts(list(rows.values())), "kinds": {}}
        for k in KINDS:
            mine = [x for x in rows.values() if x["kind"] == k]
            result["kinds"][k] = {
                "items": len(mine), "read": sum(x["reads"] for x in mine),
                "both call it one statement and rate it 3 or 4": sum(x["statement"] for x in mine),
                "go on": sum(x["goes_on"] for x in mine),
                "read and go on": sum(x["reads"] and x["goes_on"] for x in mine),
                "right when the last piece was on offer": sum(x["right"]["with"] for x in mine),
                "right when it was not": sum(x["right"]["without"] for x in mine),
                "items with an absent answer": sum(x["absent"] for x in mine),
                **{"flagged, " + f: sum(x[f] for x in mine) for f in FLAGS}}
        result["passed"] = result["counts"][ALL]["passed"]
        out.json("index/result.json", result)
        out.json("local/readings.json", rows)

        def judged(answers):
            return tuple("none given" if a is None else "{} {}".format(a["whole"], a["thought"]) for a in answers)

        out.csv("index/readings.csv", ("item", "kind", "id", "own order, first", "own order, second", "rival, first",
                                       "rival, second", "further reader", "reads", "with the right piece",
                                       "without it", "goes on", "first passage", "second passage", "passes") + tuple(FLAGS),
                [(i, x["kind"], x["id"]) + judged(x["own"]) + judged(x["rival"])
                 + ("not asked" if not x["compared"] else "none given" if not x["further_answer"] else
                    "agrees" if x["agrees"] else "does not agree", "yes" if x["reads"] else "no",
                    x["chose"]["with"] or "none given", x["chose"]["without"] or "none given", "yes" if x["goes_on"] else "no")
                 + tuple("" if side not in x["explains"] else "none given" if x["explains"][side] is None else
                         "{} of {} explain".format(*x["explains"][side]) for side in "ab")
                 + ("yes" if x["passes"] else "no",) + tuple("yes" if x[f] else "" for f in FLAGS) for i, x in sorted(rows.items())])
        copies = []
        if result["passed"]:
            data, wanted = C.Texts(source), {}
            sequences = {s["id"]: s for s in run.load("sets", "local/sequences.json")}
            for i in result["passed"]:
                s = sequences[i]
                for x in "ab":
                    wanted[i + x] = (data.at[s[x]], data.place(s[x], s["start_" + x]), [data.place(s[x], n) for n in s["at"][x]])
            copies = typed_copies(source, data, wanted)
        out.csv("index/copies.csv", ("id", "passage", "copy in record", "texts", "words of the set", "found", "in order", "places"),
                [(c["passage"][:-1], c["passage"][-1], c["record"], c["part"], c["words"], c["found"],
                  "yes" if c["in step"] else "no", " ".join("-" if p is None else str(p) for p in c["places"])) for c in copies])
        run.say("reading: {}".format(C.shown_result(result)))


# The table of the plan

def judge(reading, identified):
    """(one word, sentence) for one way of counting the items, if tests 1 and 3 have passed."""
    if not reading["unknown"]["items"]:
        if identified:
            return "ordinary", ("Every sequence in step is known. The rule gives back known verses, sayings and lists. "
                                "This is how commentaries are written.")
        return "no verdict", "No unknown sequence is left to read, but not every sequence was identified."
    if not reading["enough"]:
        return "no verdict", "There are fewer than 24 unknown items. They are listed as leads."
    if not reading["valid"]:
        return "inconclusive", ("Genuine sentences do not read more often than false ones, so the reading cannot tell a "
                                "sentence from loose words.")
    if not reading["unknown"]["read"]:
        return "ordinary", ("No unknown sequence reads. The rule gives back known verses, sayings and lists. This is how "
                            "commentaries are written.")
    if not reading["unknown against false"]["more"]:
        return "inconclusive", "Some unknown sequences read, but not more often than false ones."
    if not reading["passed"]:
        return "inconclusive", ("Unknown sequences read more often than false ones, but none of them also goes on and is "
                                "explained in both passages.")
    return "supported", ("At least one unknown sequence reads, goes on and is explained in both passages. It may be a lost "
                         "saying that two texts explain, and is a forecast for manuscripts and collections of sayings. It "
                         "shows neither a hidden message nor what the authors intended.")


def conclude(first, second, third, readings, identified=False):
    """(one word, sentences) from the decisions of tests 1 to 3 and every way of counting the items.

    The first way counts all items. The others can only take support away."""
    lines = []
    if first == "against":
        return "against", ["An explanation does not go through the words before it in their order.",
                           "The reading is descriptive and cannot reverse this."]
    if first != "support":
        return "inconclusive", ["Test 1 has not decided whether explained words return in their own order.",
                                "Tests that rest on it decide nothing, and the reading is descriptive."]
    lines.append("Explained words return in their own order. By itself this is ordinary commentary.")
    if second == "against":
        lines.append("The explanation keeps to the words it explains and does not read on.")
    elif second == "support":
        lines.append("Explanations also read on in the source.")
    else:
        lines.append("Whether explanations read on in the source is not decided.")
    if third == "against":
        return "against", lines + ["Two explanations share no more of the order than any two passages. A sentence "
                                   "cannot be read back from them."]
    if third != "support":
        return "inconclusive", lines + ["Whether two explanations share more order than other passages is not decided. "
                                        "The reading is descriptive."]
    said = {name: judge(reading, identified) for name, reading in readings.items()}
    word, sentence = said[ALL]
    if word == "supported":
        other = [name for name, x in said.items() if x[0] != "supported"]
        if other:
            return "inconclusive", lines + ["Counting all items an unknown sequence would be supported, but not {}: {}".format(
                "; ".join(other), said[other[-1]][1])]
    return word, lines + [sentence]


def report(run, source, args):
    with run.stage("report") as out:
        load = {name: run.load(name, "index/result.json") for name in
                ("places", "plant", "score", "sets", "lookup", "third", "items", "evaluate")}
        shown = {name: C.shown_result(x) for name, x in load.items()}
        rows, later = run.load("evaluate", "local/readings.json"), {}
        if args.outside:
            later, searched = read_outside(args.outside, {x["id"] for x in rows.values() if x["kind"] != "genuine"})
            out.json("local/outside.json", searched)
        readings = counts(list(rows.values()), later)
        look, fate = load["lookup"], load["items"]
        identified = look["in step"] > 0 and look["found nowhere here"] == fate["unknown sequences"] and not fate["still unknown"]
        one, two = (load["score"][x]["decision"] for x in ("test 1", "test 2"))
        three = load["sets"]["decision"] if one == "support" else "not counted, test 1 has not passed"
        word, lines = conclude(one, two, load["sets"]["decision"], readings, identified)
        before = conclude(one, two, load["sets"]["decision"], {k: v for k, v in readings.items() if AFTER not in k}, identified)
        t1, t2, t3 = shown["score"]["test 1"], shown["score"]["test 2"], shown["sets"]

        def line(form, *values):
            return form.format(*["–" if v is None else v for v in values])

        def decided(name, because):
            return name + (" ({})".format(because) if because else "")

        def yes(value):
            return "yes" if value else "no"

        body = ["# Does the explained sentence go on inside its explanation? Result", "",
                "**{}.** {}".format(word[0].upper() + word[1:], " ".join(lines)), ""]
        if later:
            body += ["Before the last look-up the result was: **{}**. Found afterwards: {}.".format(
                before[0], ", ".join(sorted(later))), ""]
        body += ["| | Decision | Numbers |", "|---|---|---|",
                 line("| Test 1, order | {} | {} works vote. {} have a place of both kinds, {} lack a scored plain place and {} a scored "
                      "explained one. Habit {} ({} to {}), p {}, corrected {} |", decided(t1["decision"], t1["because"]), t1["works"],
                      t1["works_with_a_place_of_both_kinds"], t1["works_without_plain"], t1["works_without_explained"], t1["habit"],
                      t1["low"], t1["high"], t1["p"], t1["adjusted"]),
                 line("| Test 2, reading on, the plan's measure | {} | {} works with explained and {} with cited quotations, {} ({} to {}), "
                      "p {}, corrected {} |", decided(t2["decision"], t2["because"]), t2["explained_works"], t2["cited_works"],
                      t2["pooled"]["value"], t2["pooled"]["low"], t2["pooled"]["high"], t2["p"], t2["adjusted"]),
                 line("| The same within works and authors | both must agree | {} ({} to {}) |", *(t2["dealt"][k] for k in ("value", "low", "high"))),
                 line("| Test 3, two explanations | {} | in step {} of {}, in plain passages {} of {}, mirrored {}, ratio {} "
                      "({} to {}), nominal p {} |", decided(three, t3["because"]), t3["explained"]["in step"], t3["explained"]["sets"],
                      t3["plain"]["in step"], t3["plain"]["sets"], t3["explained"]["mirrored"], t3["ratio"], t3["low"],
                      t3["high"], t3["p"]), "",
                 "In brackets stand the 2.5th and 97.5th percentiles, and the upper one decides. A test whose checks failed has no "
                 "corrected p. The p of test 3 takes sets for independent that share works, so it is no measure of certainty.", "",
                 line("Read as one-sided limits (95th percentile), the upper limits would be {} in test 1, {} and {} in test 2 and {} "
                      "in test 3. The plan's words allow both. These decide nothing.", t1["high_one_sided"],
                      *(t2[k]["high_one_sided"] for k in ("pooled", "dealt")), t3["high_one_sided"]), "",
                 "| Test 2 by author | Works with both kinds | Explained only | Cited only | Difference within works | Between works |",
                 "|---|---|---|---|---|---|"]
        for author, x in t2["authors"].items():
            body.append(line("| {} | {} | {} | {} | {} | {} |", author, x["works with both kinds"], x["works with explained only"],
                             x["works with cited only"], x["their difference"], x["difference of these"]))
        body += ["", "| Check | Passed | Numbers |", "|---|---|---|",
                 "| Places both readers must accept, 45 of 60, and oftener than plain ones | {} | {}. Plain places: {} |".format(
                     yes(load["places"]["passed"]), ", ".join(x for _, x in sorted(load["places"]["accepted"].items())) or "none",
                     ", ".join(x for _, x in sorted(load["places"]["plain places accepted"].items())) or "none")]

        def found(x):
            return ", ".join("{} at {} in 100".format(x[k], k) for k in sorted(x, key=int))

        p1, p2, p3 = (load["plant"]["test {}".format(n)] for n in (1, 2, 3))
        body += ["| Planted, test 1: a habit of .15 found in 80 of 100 trials | {} | {} |".format(yes(p1["passed"]), found(p1["found"])),
                 "| The same with whole works traded, deciding nothing | | {} |".format(found(p1["whole works, deciding nothing"]["found"])),
                 "| Planted, test 2: 10 words in 100 added, found in 80 of 100 trials | {} | {} |".format(
                     yes(p2["added"]["passed"]), found(p2["added"]["found"])),
                 "| The same, every missing word tried with 10 in 100 | {} | {} |".format(yes(p2["tried"]["passed"]), found(p2["tried"]["found"])),
                 "| Planted, test 3: 48 of 60 hidden sentences found | {} | {} of {} |".format(yes(p3["passed"]), p3["back"], p3["planted"]),
                 "| Sets in random order that meet the plan's conditions | | {} of {} trials |".format(
                     p3["sets in random order"]["conditions met"], p3["sets in random order"]["trials"])]
        for name, good in load["sets"]["agree with support"].items():
            x = t3["cross-checks"].get(name)
            body.append(line("| Test 3, {} | {} | {} |", name, yes(good), "" if x is None else line(
                "in step {} of {}, plain {} of {}, ratio {}", x["explained in step"], x["explained sets"], x["plain in step"],
                x["plain sets"], x["ratio"])))
        for way in C.P.READ_WAYS if load["plant"]["test 2"]["units"] else ():
            x = shown["plant"]["test 2"][way]
            body += ["", line(
                "Ten words in 100 {}: a share of {} of all line words was set. {} stand afterwards, {} were overwritten and {} "
                "blanked as quoted. {} stood there before and were lost. The plan's measure moved from {} to {}, the other from "
                "{} to {}.", way, *(x["of every line word"]["10"][k] for k in C.P.ARRIVALS),
                *(x["mean result"][n][k] for k in ("pooled", "dealt") for n in ("0", "10")))]
        left = fate["fate"]
        body += ["", "| Size of set | Explained, in step | mirrored | all | Plain, in step | mirrored | all |", "|---|---|---|---|---|---|---|"]
        for size, x in t3["by size"].items():
            body.append("| {} | {} |".format(size, " | ".join(str(x[k][v]) for k in T3.KINDS for v in ("in step", "mirrored", "sets"))))
        body += ["", line("In random order {} explanation sets and {} plain ones would be in step.",
                          *(t3["in step if order were random"]["expected " + k] for k in T3.KINDS)),
                 "", "Of {} sequences in step, {} are known, {} of them in the same order and {} only through another copy of a passage. "
                 "The other {}: {}.".format(
                     look["in step"], look["known"], look["known, order agrees"], look["known only from a copy of a passage"],
                     look["found nowhere here"], ", ".join("{} {}".format(n, k[8:]) for k, n in sorted(left.items())
                                                           if k.startswith("in step ")) or "none"),
                 "", "Genuine pieces: distances {}.".format(fate["distances of genuine pieces"]), "",
                 "| Items | Read | Go on | Read and go on | With an absent answer |", "|---|---|---|---|---|"]
        for k in KINDS:
            x = load["evaluate"]["kinds"][k]
            body.append("| {} {} | {} | {} | {} | {} |".format(x["items"], k, x["read"], x["go on"], x["read and go on"],
                                                               x["items with an absent answer"]))
        body += ["", "| Counted | Unknown | Genuine | False | Genuine against false, p | Unknown against false, p | Verdict |",
                 "|---|---|---|---|---|---|---|"]
        for name, x in readings.items():
            y = C.shown_result(x)

            def both(key):
                return "–" if y[key]["p"] is None else y[key]["p"] if y[key]["p"] == y[key]["p with absent answers against it"] else \
                    "{} ({} with absent answers against it)".format(y[key]["p"], y[key]["p with absent answers against it"])

            body.append("| {} | {} | {} | {} | {} |".format(
                name[0].upper() + name[1:], " | ".join("{} of {}".format(x[k]["read"], x[k]["items"]) for k in KINDS),
                both("genuine against false"), both("unknown against false"), judge(x, identified)[0]))
        body += ["", "Left out in the second way of counting: " + "; ".join("{} ({})".format(
            FLAGS[f], ", ".join(sorted(x["id"] for x in rows.values() if x[f])) or "none") for f in FLAGS) + ".", "",
                 "Passed: {}.".format(", ".join(readings[ALL]["passed"]) or "none")]
        body += ["", "Reported apart, deciding nothing:", ""]
        for name, x in list(shown["score"]["apart, deciding nothing"].items()) + [("‘Abdu’l-Bahá", shown["third"])]:
            body.append(line("- {}: {} works, habit {} ({} to {})", name, x["works"], x["habit"], x["low"], x["high"]))
        for name in ("all telling words of each line", "with looser quotation blanked as well"):
            x = shown["score"]["test 2 apart"][name]
            body.append(line("- Test 2, {}: {} by the plan's measure, {} within works and authors", name, x["pooled"]["value"], x["dealt"]["value"]))
        for key, x in shown["score"]["test 2 apart"]["without one source work, one after the other"].items():
            if x:
                body.append("- Test 2, {} measure without one of {} source works: from {} to {}".format(
                    "the plan's" if key == "pooled" else "the dealt", x["sources"], x["low"], x["high"]))
        body += ["", "Places and catalogue numbers are in the index files of each stage. The typed texts are not checked "
                     "against manuscripts, and two sessions of one model are not two people."]
        out.text("index/report.md", "\n".join(body) + "\n")
        out.json("index/result.json", {"result": word, "sentences": lines, "test 1": one, "test 2": two, "test 3": three,
                                       "passed": readings[ALL + AFTER if later else ALL]["passed"],
                                       "verdicts": {name: judge(x, identified)[0] for name, x in readings.items()},
                                       "counts": readings, "result before the last look-up": before[0],
                                       "found outside afterwards": sorted(later)})
        sequences = {s["id"]: s for s in run.load("sets", "local/sequences.json")}
        leads = ["# Unknown sequences", ""]
        for i, x in sorted(rows.items()):
            if x["kind"] == "unknown":
                s = sequences[x["id"]]
                leads.append("- {}: {} ({} from word {}, {} from word {}). Reads: {}, goes on: {}, passes: {}.{}".format(
                    x["id"], row_of([p["text"] for p in s["pieces"]]), s["a"], s["start_a"], s["b"], s["start_b"],
                    *(yes(x[k]) for k in ("reads", "goes_on", "passes")),
                    "".join(" Note: {}{}.".format(FLAGS[f], ": " + " / ".join(
                        a["familiar_from"] for a in x["own"] if a and a["familiar"] == "yes") if f == "familiar" else "")
                            for f in FLAGS if x[f])))
        out.text("local/leads.md", "\n".join(leads) + "\n")
        run.say("\n".join(body))


# Other texts

def search(run, source, args):
    """No stage. Which sequences have four telling words within 40 words of a plain-text file?"""
    if not args.texts or not args.to:
        raise X.Stop("search needs --texts FILE [FILE ...] and --to outside.json")
    for name in ("debug", "sets", "sources"):
        run.verify(name)
    run.same_texts(source)
    if Path(args.to).exists():
        raise X.Stop("The file named by --to already exists.")
    ids = {e["item"] for codes in run.load("sources", "key/sources.json").values() for e in codes.values()}
    lexicon = W.Lexicon(X.Texts(source.records("counted")).form_counts())
    lines = {Path(f).name: Path(f).read_text(encoding="utf-8-sig").splitlines() for f in args.texts}
    if len(lines) != len(args.texts):
        raise X.Stop("Two of the files have the same name.")
    texts = X.Texts([(name, name, "other", list(enumerate(text, 1))) for name, text in lines.items()])
    rows = [s for s in run.load("sets", "local/sequences.json") if s["id"] in ids]
    spots = C.spots_in(texts, lexicon, {w for s in rows for w in s["all words"]})
    found = []
    for s in rows:
        best = None
        for x in T3.stretches(texts, spots, s["all words"]):
            best = T3.better(best, x)
        if best:
            name, _, line, word = texts.where(best["first"])
            words = [w for text in lines[name] for w in W.written(text)]
            first = best["first"] - texts.start[texts.record(best["first"])]
            found.append({"id": s["id"], "where": "{}, line {}, word {}".format(name, line, word), "words": best["words"],
                          "agrees": best["agrees"], "text": " ".join(words[first:first + best["last"] - best["first"] + 1])})
    size = {pin: texts.start[r + 1] - texts.start[r] for r, pin in enumerate(texts.pins)}
    searched = [{"name": Path(f).name, "sha256": Z.file_digest(f), "words": size[Path(f).name]} for f in args.texts]
    with open(args.to, "x", encoding="utf-8") as f:
        f.write(Z.dump({"searched": searched, "found": found}))
    run.log("search of {} files, {} of {} sequences found".format(len(args.texts), len(found), len(rows)))
    run.say("{} of {} sequences found. Add what was found by hand to {}.".format(len(found), len(rows), Path(args.to).name))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=STAGES + ("search",))
    parser.add_argument("--run", required=True, help="folder of this run, outside the repository")
    parser.add_argument("--collection", help="PI_browser/data/collection at the pinned commit")
    parser.add_argument("--fixture", help="invented texts, for tests only")
    parser.add_argument("--replies", help="folder with the readers' JSON files")
    parser.add_argument("--outside", help="JSON file of the look-up in outside texts")
    parser.add_argument("--texts", nargs="+", help="plain-text files to search (search only)")
    parser.add_argument("--to", help="file to write (search only)")
    args = parser.parse_args(argv)
    try:
        needs = args.stage in ("items", "stories", "evaluate", "search")     # the others read no texts
        source = X.Source(args.collection, args.fixture) if needs else None
        globals()[args.stage](Z.Run(args.run), source, args)
    except X.Stop as error:
        print("Stopped: {}".format(error), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
