"""The counting part of the fifth study, stage by stage. See plan.md and methods.md.

    python3 -B research/opus-fifth/study.py STAGE --run RUN --collection COLLECTION [--replies FOLDER]

RUN is a new folder outside the repository. The stages run once each and in this order:
    debug    try everything on the five families set aside, and on nothing else (may be repeated until freeze)
    freeze   record the SHA-256 of the programs, the notes and the plan
    census   count, without looking at any order, and write the packet for the check of places
    places   read the two replies to that packet
    plant    could tests 1 to 3 see a real effect?
    lines    write down the next and previous lines of every source, with a checksum
    score    tests 1 and 2, once
    sets     test 3, once, and the sequences, with a checksum
    lookup   look for the sequences in every other text
    third    test 1 on the records of ‘Abdu’l-Bahá
packet.py goes on from there. --fixture FILE takes the place of --collection for invented texts.
A helper, which is no stage, runs test 1 on other books, such as a commentary. Each plain-text file is one work:
    book     --texts FILE [FILE ...] [--language Ara]

The word lists of the plan, in the letters used for matching. A joined و or ف may stand before any of them.
    look back    يعني اعني معناه تفسيره تاويله
                 المراد المقصود, followed by به or منه
                 معني معناي مضمون مراد مقصود, followed by آن انست اينست انكه (also آن است, اين است)
    look ahead   المراد المقصود مراد مقصود, followed by من or از
                 every other use of معني معناي تفسير تاويل, alone, with ب ل ك, the article or a pronoun,
                 and معنا with a pronoun (معنا alone is "with us")
    saying       قال يقول قيل فرمود فرموده فرمودند فرمودهاند فرمودهاست ميفرمايد ميفرمايند (also مي فرمايد)
                 قوله حديث مذكور مسطور, also with ب ل ك or the article
What the plan leaves open is in methods.md.
"""
import argparse
from collections import Counter
from pathlib import Path
import sys

import fifth_plant as P
import fifth_replies as Y
import fifth_runs as R
import fifth_seal as Z
import fifth_sets as T3
import fifth_stats as S
import fifth_tests as T
import fifth_texts as X

PLACES, PLACES_NEEDED, SHOWN = 60, 45, 60      # places read, how many both must accept, words shown after each
STAGES = Z.ORDER[:10]
SCALED = {"habit", "low", "high", "explained", "plain", "cited", "difference", "reading_on", "ratio"}


class Texts:
    """The counted texts, or the five families, with their runs and quotations."""

    def __init__(self, source, part="counted"):
        self.texts = X.Texts(source.records(part))
        self.study = X.Study(self.texts)
        self.runs = R.Runs(self.study)
        self.quotes = self.runs.quotations()
        self.at = {pin: r for r, pin in enumerate(self.texts.pins)}
        self.words = {name: i for i, name in enumerate(self.study.cuts)}

    def pin(self, r):
        return self.texts.pins[r]

    def offset(self, place):
        """Place of a word inside its record, from 1."""
        return place - self.texts.start[self.texts.record(place)] + 1

    def place(self, pin, offset):
        return self.texts.start[self.at[pin]] + offset - 1

    # Sets are stored with catalogue numbers and places from 1, never with the program's own numbers.

    def pack(self, s, counts):
        base_a, base_b = self.texts.start[s["a"]] - 1, self.texts.start[s["b"]] - 1
        return {"kind": s["kind"], "a": self.pin(s["a"]), "b": self.pin(s["b"]),
                "start_a": s["start_a"] - base_a, "start_b": s["start_b"] - base_b,
                "words": [[self.study.cuts[c], i - base_a, j - base_b, counts[c]] for c, i, j in s["words"]]}

    def unpack(self, row):
        a, b = self.at[row["a"]], self.at[row["b"]]
        base_a, base_b = self.texts.start[a] - 1, self.texts.start[b] - 1
        words = [(self.words[w], i + base_a, j + base_b) for w, i, j, _ in row["words"]]
        few = sorted(n for _, _, _, n in row["words"])
        return {"kind": row["kind"], "a": a, "b": b, "start_a": row["start_a"] + base_a,
                "start_b": row["start_b"] + base_b, "words": words,
                "works": (self.texts.work[a], self.texts.work[b]),
                "quality": (-len(words), sum(few), few, sorted(w for w, _, _, _ in row["words"]),
                            min((i, j) for _, i, j in words))}

    def windows(self):
        explained, short = T3.explanation_windows(self.study)
        wanted = T3.by_class(self.study, explained)
        plain, missing, offered = T3.plain_windows(self.study, wanted)
        return {"explained": explained, "plain": plain}, {
            "explanation windows": named(wanted), "windows past the end of a record": named(short),
            "plain windows": named(T3.by_class(self.study, plain)), "plain windows offered": named(offered),
            "plain windows missing": named(missing)}


def named(counts):
    return {" ".join(str(x) for x in (k if isinstance(k, tuple) else (k,))): n for k, n in sorted(counts.items())}


def text_of(words, first, last):
    return " ".join(words[first - 1:last])


# Places: what the two readers see

PLACES_TEXT = """Each item below is a passage of Arabic or Persian, typed without punctuation. It begins and ends in the
middle of the text. One word or short phrase stands in double brackets.

Question. Does the text after the brackets explain, restate or interpret something in the text before them?
  yes      it does
  no       it does not
  unclear  you cannot tell

Judge each item by itself. Do not look anything up. Give one short reason in English.

Answer with a single JSON object and nothing else, with every item once. The fields of an item are
id, answer (yes, no or unclear) and reason. If you cannot answer an item, write only its id and "answered": false.
"""
PLACES_FIELDS = (Y.Field("answer", choices=("yes", "no", "unclear")), Y.Field("reason", text=True))


def places_packet(out, source, data):
    """Sixty explained places by hash, the same for two readers but in different order and under other codes."""
    order, t = T.Order(data.study), data.texts
    pool = []
    for r in range(t.records):
        for kind, first, last, reason in order.places(r):
            if kind == "explained" and not reason:
                pool.append((S.digest("places", data.pin(r), data.offset(first)), r, first, last))
    chosen = sorted(pool)[:PLACES]
    written = X.written_words(source, "counted", {data.pin(r) for _, r, _, _ in chosen})
    key = {}
    for reader in (1, 2) if chosen else ():
        session = "places-{}".format(reader)
        rows = sorted(chosen, key=lambda c: S.digest("places order", reader, c[0]))
        names, body = Y.codes(len(rows), session), []
        key[session] = {}
        for name, (_, r, first, last) in zip(names, rows):
            words, a, b = written[data.pin(r)], data.offset(first), data.offset(last)
            body.append("{}\n{} ⟦{}⟧ {}\n".format(name, text_of(words, a - T.BEFORE, a - 1), text_of(words, a, b),
                                                  text_of(words, b + 1, min(len(words), b + SHOWN))))
            key[session][name] = {"pin": data.pin(r), "first": a, "last": b}
        body.append(Y.example(session, names[0], PLACES_FIELDS))
        out.text("prompts/{}.txt".format(session), Y.prompt(PLACES_TEXT, "\n".join(body)))
    out.json("key/places.json", key)
    return len(chosen)


# Stages

def debug(run, source, args):
    """Only the five families are read. Here order may be looked at, since these texts count in no test."""
    with run.stage("debug", source) as out:
        data = Texts(source, "aside")
        study, t = data.study, data.texts
        rows, counts = T.Order(study).run()
        table = T.votes(study, rows)
        reading = T.ReadingOn(study, data.runs)
        lines = reading.rows(data.quotes)
        scored = T.score_lines(reading, lines, data.words)
        windows, made = data.windows()
        shared, sets, tally = T3.Shared(study, data.runs, windows), [], {}
        for kind in T3.KINDS:
            found, tally[kind] = shared.sets(kind)
            sets += [dict(data.pack(s, shared.in_windows), status=T3.status(s["words"])) for s in found]
        summary = {
            "records": t.records, "words": len(t.form), "works": t.works,
            "phrases that look back": len(study.back), "phrases that look ahead": len(study.ahead),
            "places": named(counts), "test 1": T.order_result(table, 999, 199, ("debug",)),
            "quotations": len(data.quotes), "lines": Counter(r["reason"] or "used" for r in lines),
            "test 2": T.reading_result(T.reading_votes(study, scored), 999, 199, ("debug",)),
            "windows": made, "sets": {k: dict(sorted(v.items())) for k, v in tally.items()},
            "order of the sets": named(Counter((s["kind"], s["status"]) for s in sets))}
        out.json("index/summary.json", summary)
        out.json("local/sets.json", sets)
        out.text("local/phrases.txt", "".join("{}\t{}\t{}\n".format(
            data.pin(r), data.offset(a), " ".join(t.names[f] for f in t.form[max(t.start[r], a - 6):min(t.start[r + 1], b + 7)]))
            for a, b in study.marks for r in (t.record(a),)))
        for key in sorted(summary):
            run.say("{}: {}".format(key, summary[key]))


def freeze(run, source, args):
    with run.stage("freeze") as out:
        out.json("index/program.json", Z.program())
        out.json("index/limits.json", {module.__name__: {k: v for k, v in sorted(vars(module).items())
                                                         if k.isupper() and isinstance(v, (int, str, tuple))}
                                       for module in (S, T, T3, P, R, X)})
        run.say("Frozen. " + "\n".join("{}  {}".format(v, k) for k, v in sorted(Z.program().items())))


def check_totals(source, data, aside):
    """The whole collection must be there: records, authors, families and words, as plan.md names them."""
    t = data.texts
    found = {"records": t.records + aside.records, "words": len(t.form) + len(aside.form),
             "works": len(set(t.works) | set(aside.works)),
             **{a: t.author.count(a) + aside.author.count(a) for a in ("BB", "BH")}}
    if source.data is None:
        wrong = {k: (found[k], X.EXPECT[k]) for k in found if found[k] != X.EXPECT[k]}
        if wrong:
            raise X.Stop("The collection is not the one in the plan (found, expected): {}".format(wrong))
    return dict(found, **{"records set aside": aside.records, "works set aside": len(aside.works),
                          "words set aside": len(aside.form)})


def census(run, source, args):
    with run.stage("census", source) as out:
        data, aside = Texts(source), X.Texts(source.records("aside"))
        study, t = data.study, data.texts
        totals = check_totals(source, data, aside)
        rows, counts = T.Order(study).run()
        usable = T.votes(study, rows)
        both = [v for v in usable if v["explained"] is not None and v["plain"] is not None]
        reading = T.ReadingOn(study, data.runs)
        lines = reading.rows(data.quotes)
        windows, made = data.windows()
        shared, held, tally = T3.Shared(study, data.runs, windows), [], {}
        for kind in T3.KINDS:
            found, tally[kind] = shared.sets(kind)
            held += [data.pack(s, shared.in_windows) for s in found]
        kinds = Counter()
        for q in data.quotes:
            kinds[t.author[q["record"]], t.language[q["record"]],
                  "explained" if T.is_explained(study, q) else "cited"] += 1
        phrases = Counter((t.author[t.record(a)], t.language[t.record(a)], "back") for a, _ in study.back)
        phrases.update((t.author[t.record(a)], t.language[t.record(a)], "ahead") for a, _ in study.ahead)
        numbers = {
            "totals": totals, "words of each author": dict(sorted(study.words_of.items())),
            "explanation words": named(phrases), "places": named(counts),
            "works with both kinds of usable place": named(Counter(v["author"] for v in both)),
            "quotations": named(kinds), "quotations with a source": sum(bool(q["source"]) for q in data.quotes),
            "lines": named(Counter((r["kind"], r["reason"] or "used") for r in lines)),
            "works with used lines": named(Counter(k for _, k in {(t.work[r["record"]], r["kind"])
                                                                  for r in lines if not r["reason"]})),
            "windows": made, "sets": {k: dict(sorted(v.items())) for k, v in tally.items()},
            "marks outside the letter table": sorted("U+{:04X}".format(c) for c in X.W.OUTSIDE)}
        out.json("index/counts.json", numbers)
        out.json("held/sets.json", held)
        out.csv("index/records.csv", ("record", "work", "author", "language", "words", "compared words"),
                [(data.pin(r), t.works[t.work[r]], t.author[r], t.language[r], t.start[r + 1] - t.start[r],
                  data.runs.start[r + 1] - data.runs.start[r]) for r in range(t.records)])
        out.csv("index/set_aside.csv", ("record", "work", "words"),
                [(aside.pins[r], aside.works[aside.work[r]], aside.start[r + 1] - aside.start[r]) for r in range(aside.records)])
        reasons = {}
        order = T.Order(study)
        plain = []
        for r in range(t.records):
            tally_plain = Counter()
            for kind, first, last, reason in order.places(r):
                if kind == "explained":
                    reasons[first] = reason or "taken"
                else:
                    tally_plain[reason or "taken"] += 1
            if tally_plain:
                plain.append((data.pin(r), tally_plain["taken"], tally_plain["room"], tally_plain["explanation word near"]))
        out.csv("index/plain_places.csv", ("record", "taken", "no room", "explanation word near"), plain)
        back = set(study.back)
        out.csv("index/explanation_words.csv",
                ("record", "word", "paragraph", "word in paragraph", "words", "looks", "explained place"),
                [t.where(a)[:4] + (b - a + 1, "back" if (a, b) in back else "ahead", reasons.get(a, ""))
                 for a, b in study.marks])
        out.csv("index/quotations.csv", ("record", "first", "last", "words", "works with it", "kind", "partner",
                                         "partner first", "source", "source first", "source last"),
                [(data.pin(q["record"]), data.offset(q["first"]), data.offset(q["last"]), q["words"], q["works"],
                  "explained" if T.is_explained(study, q) else "cited", data.pin(q["partner"]),
                  data.offset(q["partner_first"])) + ((data.pin(q["source"]["record"]),
                                                       data.offset(q["source"]["source_first"]),
                                                       data.offset(q["source"]["source_last"])) if q["source"]
                                                      else ("", "", "")) for q in data.quotes])
        out.csv("index/windows.csv", ("kind", "record", "first word"),
                [(kind, data.pin(r), data.offset(s)) for kind in T3.KINDS for r, starts in windows[kind].items()
                 for s in starts])
        shown = places_packet(out, source, data)
        for key in sorted(numbers):
            run.say("{}: {}".format(key, numbers[key]))
        run.say("places for the two readers: {}. Only prompts/ may be given to them.".format(shown))


def places(run, source, args):
    with run.stage("places") as out:
        key = run.load("census", "key/places.json")
        replies, raw = Y.read(args.replies, {s: set(items) for s, items in key.items()}, PLACES_FIELDS)
        Y.keep(out, raw)
        rows, accepted = [], {}
        for session in sorted(key):
            accepted[session] = 0
            for name in sorted(key[session], key=lambda n: (key[session][n]["pin"], key[session][n]["first"])):
                answer = replies[session][name]
                word = "none given" if answer is None else answer["answer"]
                accepted[session] += word == "yes"
                rows.append((session, key[session][name]["pin"], key[session][name]["first"], word))
        shown = min([len(items) for items in key.values()], default=0)
        passed = shown == PLACES and min(accepted.values()) >= PLACES_NEEDED
        out.csv("index/places.csv", ("session", "record", "word", "answer"), rows)
        out.json("index/result.json", {"shown": shown, "accepted": accepted, "needed": PLACES_NEEDED, "passed": passed})
        run.say("accepted: {} of {}. Needed by both: {}. {}".format(
            accepted, shown, PLACES_NEEDED, "Passed." if passed else "Not passed. Test 1 will be inconclusive."))


def plant(run, source, args):
    with run.stage("plant", source) as out:
        data = Texts(source)
        study, t = data.study, data.texts
        rows, _ = T.Order(study).run()
        result = {"test 1": P.plant_order(study, rows)}
        run.say("test 1, found by planted habit: {}".format(result["test 1"]))
        reading = T.ReadingOn(study, data.runs)
        result["test 2"] = P.plant_lines(study, reading, reading.rows(data.quotes), data.words)
        run.say("test 2, found by planted words in 100: {}".format(result["test 2"]))
        real = [data.unpack(s) for s in run.load("census", "held/sets.json") if s["kind"] == "explained"]
        result["test 3"], sentences = P.plant_sets(study, data.runs, data.windows()[0], real)
        run.say("test 3, hidden sentences: {}".format(result["test 3"]))
        out.json("index/result.json", result)
        out.csv("index/hidden.csv", ("record", "first word", "places of its words", "host", "window", "places set",
                                     "other host", "other window", "other places set", "words back", "result"),
                [(data.pin(s["home"]), data.offset(s["start"]), " ".join(str(data.offset(i)) for i in s["places"]))
                 + tuple(x for host, first, spots in s["sides"] for x in
                         (data.pin(host), data.offset(first), " ".join(str(data.offset(i)) for i in spots)))
                 + (s["words"], s["result"]) for s in sentences])


def packed_line(data, row):
    """A row of test 2 with places from 1, for the held file."""
    out = {k: row[k] for k in ("words", "works", "kind", "next", "previous", "reason")}
    out["record"], out["source"] = data.pin(row["record"]), data.pin(row["source"])
    for name in ("first", "last", "source_first", "source_last", "from", "to"):
        out[name] = None if row[name] is None else data.offset(row[name])
    return out


def unpacked_line(data, row):
    out = dict(row, record=data.at[row["record"]], source=data.at[row["source"]])
    for name, pin in (("first", "record"), ("last", "record"), ("from", "record"), ("to", "record"),
                      ("source_first", "source"), ("source_last", "source")):
        out[name] = None if row[name] is None else data.place(row[pin], row[name])
    return out


def lines(run, source, args):
    with run.stage("lines", source) as out:
        data = Texts(source)
        rows = [packed_line(data, r) for r in T.ReadingOn(data.study, data.runs).rows(data.quotes)]
        digest = out.json("held/lines.json", rows)
        out.csv("index/lines.csv", ("record", "first", "last", "kind", "words", "works with it", "source",
                                    "source first", "source last", "looked at from", "to", "next words",
                                    "previous words", "left out because"),
                [(r["record"], r["first"], r["last"], r["kind"], r["words"], r["works"], r["source"],
                  r["source_first"], r["source_last"], r["from"], r["to"], len(r["next"]), len(r["previous"]),
                  r["reason"]) for r in rows])
        out.json("index/result.json", {"rows": len(rows), "used": sum(not r["reason"] for r in rows),
                                       "sha256 of held/lines.json": digest})
        run.say("lines of {} quotations written down. SHA-256 {}".format(len(rows), digest))


def shown_result(result):
    """The same numbers as decimals, for people. The whole numbers stay beside them."""
    out = {}
    for key, value in result.items():
        if isinstance(value, dict):
            out[key] = shown_result(value)
        elif key in ("p", "adjusted") and value is not None:
            out[key] = "under 0.00001" if value < S.ONE // 10 ** 5 else S.show(value, 5)
        elif key in SCALED and value is not None:
            out[key] = "no upper bound" if value >= S.HUGE else S.show(value)
        else:
            out[key] = value
    return out


def score(run, source, args):
    with run.stage("score", source) as out:
        data = Texts(source)
        study = data.study
        planted, place_check = run.load("plant", "index/result.json"), run.load("places", "index/result.json")

        rows, counts = T.Order(study).run()
        table = T.votes(study, rows)
        first = T.order_result(table)

        reading = T.ReadingOn(study, data.runs)
        held = [unpacked_line(data, r) for r in run.load("lines", "held/lines.json")]
        if [packed_line(data, r) for r in reading.rows(data.quotes)] != run.load("lines", "held/lines.json"):
            raise X.Stop("The lines written down are not the lines of these texts.")
        scored = T.score_lines(reading, held, data.words)
        read_table = T.reading_votes(study, scored)
        second = T.reading_result(read_table)

        adjusted = S.holm(first["p"], second["p"])
        one = T.decide_order(first, adjusted[0], planted["test 1"]["passed"] and place_check["passed"])
        two = T.decide_reading(second, adjusted[1], planted["test 2"]["passed"])
        apart = {"pairs closer than 60 words": T.order_result(T.votes(study, rows, "near"), name=("near",)),
                 "words whose neighbours have changed": T.order_result(T.votes(study, rows, "changed"), name=("changed",)),
                 "explained against cited quotations": T.order_result(
                     T.votes(study, T.Order(study).quotations(data.quotes)), name=("quotations",))}
        for language in sorted(set(data.texts.language)):
            apart["records catalogued " + language] = T.order_result(T.votes(
                study, rows, only=lambda row: data.texts.language[row["record"]] == language), name=("language", language))
        result = {"test 1": dict(first, adjusted=adjusted[0], decision=one[0], because=one[1]),
                  "test 2": dict(second, adjusted=adjusted[1], decision=two[0], because=two[1]),
                  "apart, deciding nothing": apart}
        out.json("index/result.json", result)
        out.json("index/result_decimals.json", shown_result(result))
        out.csv("index/order_places.csv", ("record", "first", "last", "kind", "telling words", "returning",
                                           "pairs", "score", "closer pairs", "closer score"),
                [(data.pin(r["record"]), data.offset(r["first"]), data.offset(r["last"]), r["kind"], r["telling"],
                  r["returning"], len(r["pairs"]), S.show(T.place_score(r["pairs"]), 6) if r["pairs"] else "",
                  len(r["near"]), S.show(T.place_score(r["near"]), 6) if r["near"] else "") for r in rows])
        works = data.texts.works
        out.csv("index/order_works.csv", ("work", "author", "explained", "plain", "explained places", "plain places"),
                [(works[v["work"]], v["author"], S.show(v["explained"], 6), S.show(v["plain"], 6),
                  v["explained_places"], v["plain_places"]) for v in table])
        out.csv("index/reading_rows.csv", ("record", "first", "source", "kind", "next words", "found", "previous words",
                                           "found of these", "words blanked", "score"),
                [(data.pin(r["record"]), data.offset(r["first"]), data.pin(r["source"]), r["kind"], len(r["next"]),
                  r["found_next"], len(r["previous"]), r["found_previous"], r["blanked"], S.show(r["score"], 6))
                 for r in scored])
        out.csv("index/reading_works.csv", ("work", "author", "explained", "cited", "explained places", "cited places"),
                [(works[v["work"]], v["author"], S.show(v["explained"], 6), S.show(v["cited"], 6),
                  v["explained_places"], v["cited_places"]) for v in read_table])
        for name, r in (("Test 1", result["test 1"]), ("Test 2", result["test 2"])):
            run.say("{}: {}. {}".format(name, r["decision"], shown_result({k: v for k, v in r.items() if k != "decision"})))


def sequence_rows(source, data, shared, sets):
    """Every explanation set that is in step or in no common order, as pieces in one order."""
    pins = {data.pin(s[x]) for s in sets for x in ("a", "b") if s["status"] != "mirrored"}
    written, out = X.written_words(source, "counted", pins) if pins else {}, []
    for s in sets:
        if s["status"] == "mirrored":
            continue
        words = sorted(data.study.cuts[c] for c, _, _ in s["words"])
        # Without a common order, the order of one window is taken, by hash.
        side = 1 if s["status"] == "in step" or int(S.digest("side", *words)[:8], 16) % 2 else 2
        found = T3.pieces(shared, s, side)
        pin = data.pin(s["a"] if side == 1 else s["b"])
        line = [data.study.cuts[c] for c, i, j in sorted(s["words"], key=lambda w: w[side])]
        out.append({"class": s["status"], "side": side, "words": line, "name": S.digest("sequence", *line),
                    "a": data.pin(s["a"]), "b": data.pin(s["b"]), "start_a": data.offset(s["start_a"]),
                    "start_b": data.offset(s["start_b"]),
                    "pieces": [{"a": [data.offset(i) for i in p["a"]], "b": [data.offset(i) for i in p["b"]],
                                "words": [data.study.cuts[c] for c in p["words"]],
                                "text": text_of(written[pin], *[data.offset(i) for i in p["a" if side == 1 else "b"]])}
                               for p in found]})
    out.sort(key=lambda s: s["name"])
    for n, s in enumerate(out, 1):
        s["id"] = "S{:04d}".format(n)
    return out


def sets(run, source, args):
    with run.stage("sets", source) as out:
        data = Texts(source)
        rows = [data.unpack(s) for s in run.load("census", "held/sets.json")]
        for s in rows:
            s["status"] = T3.status(s["words"])
        result = T3.compare(rows)
        decision = T3.decide_sets(result, run.load("plant", "index/result.json")["test 3"]["passed"])
        first = run.load("score", "index/result.json")["test 1"]["decision"]
        result.update(decision=decision[0], because=decision[1], counts=first == "support",
                      busiest=[data.texts.works[w] for w in result["busiest"]])
        shared = T3.Shared(data.study, data.runs, data.windows()[0])
        found = sequence_rows(source, data, shared, [s for s in rows if s["kind"] == "explained"])
        digest = out.json("local/sequences.json", found)
        out.csv("index/sets.csv", ("kind", "work", "other work", "record", "window", "other record", "other window",
                                   "words", "places", "other places", "works with each word", "order"),
                [(p["kind"], data.texts.works[s["works"][0]], data.texts.works[s["works"][1]], p["a"], p["start_a"],
                  p["b"], p["start_b"], len(p["words"]), " ".join(str(w[1]) for w in p["words"]),
                  " ".join(str(w[2]) for w in p["words"]), " ".join(str(w[3]) for w in p["words"]), s["status"])
                 for p, s in zip(run.load("census", "held/sets.json"), rows)])
        out.csv("index/sequences.csv", ("id", "class", "record", "other record", "order taken from", "pieces",
                                        "places", "other places", "SHA-256 of its words"),
                [(s["id"], s["class"], s["a"], s["b"], s["a"] if s["side"] == 1 else s["b"], len(s["pieces"]),
                  " ".join("{}-{}".format(*p["a"]) for p in s["pieces"]),
                  " ".join("{}-{}".format(*p["b"]) for p in s["pieces"]), s["name"]) for s in found])
        result["sequences"] = {"in step": sum(s["class"] == "in step" for s in found),
                               "in no common order": sum(s["class"] == "neither" for s in found),
                               "sha256 of local/sequences.json": digest}
        out.json("index/result.json", result)
        out.json("index/result_decimals.json", shown_result(result))
        run.say("Test 3: {}. {}".format(result["decision"], shown_result(result)))
        if first != "support":
            run.say("Test 1 has not passed, so test 3 decides nothing.")
        run.say("sequences written down. SHA-256 {}".format(digest))


def spots_in(texts, cut_name, wanted):
    """cut form -> places, for the wanted cut forms of some texts."""
    number = {f: w for f, w in ((f, cut_name(name)) for f, name in enumerate(texts.names)) if w in wanted}
    out = {}
    for i, f in enumerate(texts.form):
        if f in number:
            out.setdefault(number[f], []).append(i)
    return out


def lookup(run, source, args):
    """Is there a stretch of 40 words anywhere that has four telling words of a sequence?

    The two passages themselves do not count, except for the words that were blanked in them as quoted. The rest
    of their records does, since the sentence is often quoted just before its explanation. So do other copies.
    """
    with run.stage("lookup", source) as out:
        sequences = run.load("sets", "local/sequences.json")
        if Z.file_digest(run.path("sets") / "local/sequences.json") != run.load("sets", "index/result.json")[
                "sequences"]["sha256 of local/sequences.json"]:
            raise X.Stop("The sequences are not the ones that were written down.")
        wanted = {w for s in sequences for w in s["words"]}
        data = Texts(source)
        lexicon = data.study.lexicon

        def cut_name(form):
            return lexicon.cut(lexicon.match(form))[0]

        groups = [("counted", data.texts), ("aside", X.Texts(source.records("aside"))),
                  ("third", X.Texts(source.records("third")))]
        spots = {name: spots_in(texts, cut_name, wanted) for name, texts in groups}
        rows, wants = [], {name: set() for name, _ in groups}
        for s in sequences:
            a, b = data.at[s["a"]], data.at[s["b"]]
            wa, wb = data.texts.work[a], data.texts.work[b]
            inside = ((data.place(s["a"], s["start_a"]), wb), (data.place(s["b"], s["start_b"]), wa))

            def free(i):
                """Not in one of the two passages, or blanked there."""
                return all(not first <= i < first + T3.SIZE or data.runs.blank_at(i, other) for first, other in inside)

            best, works = None, {}
            for n, (name, texts) in enumerate(groups):
                here = {w: [i for i in spots[name].get(w, ()) if name != "counted" or free(i)] for w in s["words"]}
                found = T3.best_stretch(texts, here, s["words"])
                works[name] = found["works"] if found else 0
                if found and (best is None or (-found["words"], found["last"] - found["first"], n) < best[0]):
                    best = ((-found["words"], found["last"] - found["first"], n), name, found, texts)
            row = {"id": s["id"], "class": s["class"], "known": bool(best), "works": works}
            if best:
                _, name, found, texts = best
                pin, first, _, _ = texts.where(found["first"])
                row.update(group=name, record=pin, first=first, last=first + found["last"] - found["first"],
                           words=found["words"], agrees=found["agrees"],
                           at=[first + i - found["first"] for i in found["places"]],
                           own=name == "counted" and texts.work[texts.record(found["first"])] in (wa, wb))
                wants[name].add(pin)
            rows.append(row)
        written = {name: X.written_words(source, name, pins) for name, pins in wants.items() if pins}
        for row in rows:
            if row["known"]:
                row["text"] = text_of(written[row["group"]][row["record"]], row["first"], row["last"])
        out.json("local/lookup.json", rows)
        out.csv("index/lookup.csv", ("id", "class", "known", "group", "record", "first", "last", "words",
                                     "order agrees", "in a work of the two passages", "works, counted",
                                     "works, set aside", "works, third author"),
                [(r["id"], r["class"], "yes" if r["known"] else "no", r.get("group", ""), r.get("record", ""),
                  r.get("first", ""), r.get("last", ""), r.get("words", ""),
                  "" if not r["known"] else "yes" if r["agrees"] else "no",
                  "" if not r["known"] else "yes" if r["own"] else "no",
                  r["works"]["counted"], r["works"]["aside"], r["works"]["third"]) for r in rows])
        step = [r for r in rows if r["class"] == "in step"]
        result = {"in step": len(step), "known": sum(r["known"] for r in step),
                  "known, order agrees": sum(r["known"] and r["agrees"] for r in step),
                  "found nowhere here": sum(not r["known"] for r in step),
                  "in no common order, found nowhere here": sum(not r["known"] for r in rows if r["class"] == "neither")}
        out.json("index/result.json", result)
        run.say("look-up: {}".format(result))


def third(run, source, args):
    """Test 1 on the records of ‘Abdu’l-Bahá. Each is its own work. Reported apart, deciding nothing."""
    with run.stage("third", source) as out:
        texts = X.Texts(source.records("third"))
        study = X.Study(texts)
        rows, counts = T.Order(study).run()
        table = T.votes(study, rows)
        result = T.order_result(table, name=("third",))
        differences = [v["explained"] - v["plain"] for v in table if v["explained"] is not None and v["plain"] is not None]
        result.update(records=texts.records, records_with_words=sum(b > a for a, b in zip(texts.start, texts.start[1:])),
                      records_in_the_plan=X.EXPECT["third"], words=len(texts.form), places=named(counts),
                      difference=T.mean(differences) if differences else None)
        out.json("index/result.json", result)
        out.csv("index/order_works.csv", ("record", "explained", "plain", "explained places", "plain places"),
                [(texts.works[v["work"]], S.show(v["explained"], 6), S.show(v["plain"], 6),
                  v["explained_places"], v["plain_places"]) for v in table])
        run.say("Test 1 on the third author, deciding nothing: {}".format(shown_result(result)))


def book(args):
    """Test 1 on other books. Each file is one work, each line a paragraph, and all count as one author."""
    texts = X.Texts([("OT " + Path(f).name, Path(f).name, X.label(args.language),
                      list(enumerate(Path(f).read_text(encoding="utf-8-sig").splitlines(), 1))) for f in args.texts])
    study = X.Study(texts)
    rows, counts = T.Order(study).run()
    result = T.order_result(T.votes(study, rows), name=("book",))
    print(Z.dump({"files": {Path(f).name: Z.file_digest(f) for f in args.texts}, "words": len(texts.form),
                  "places": named(counts), "test 1": shown_result(result)}), end="")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=STAGES + ("book",))
    parser.add_argument("--run", help="folder of this run, outside the repository")
    parser.add_argument("--collection", help="PI_browser/data/collection at the pinned commit")
    parser.add_argument("--fixture", help="invented texts, for tests only")
    parser.add_argument("--replies", help="folder with the readers' JSON files (stage places)")
    parser.add_argument("--texts", nargs="+", help="plain-text files (book only)")
    parser.add_argument("--language", default="Ara", help="Ara, Per or mixed (book only)")
    args = parser.parse_args(argv)
    if args.stage == "book":
        if not args.texts:
            parser.error("book needs --texts")
        book(args)
        return 0
    if not args.run:
        parser.error("a stage needs --run")
    try:
        source = None if args.stage in ("freeze", "places") else X.Source(args.collection, args.fixture)
        globals()[args.stage](Z.Run(args.run), source, args)
    except X.Stop as error:
        print("Stopped: {}".format(error), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
