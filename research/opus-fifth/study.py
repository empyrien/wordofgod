"""The counting part of the fifth study, stage by stage. See plan.md, methods.md and audit.md.

    python3 -B research/opus-fifth/study.py STAGE --run RUN --collection COLLECTION [--replies FOLDER]

RUN is a new folder outside the repository. The stages run once each and in this order:
    debug    rehearse every stage on the five families set aside, and on nothing else (may be repeated until freeze)
    freeze   record the SHA-256 of the programs, the notes, the plan and the archives. Publish the digest it prints
    census   count, without looking at any order, and write the packet for the check of places
    places   read the two replies to that packet
    plant    could tests 1 to 3 see a real effect?
    lines    write down the next and previous lines of every source, with a checksum
    score    tests 1 and 2, once
    sets     test 3, once, and the sequences, with a checksum
    lookup   look for the sequences in every other text
    third    test 1 on the records of ‘Abdu’l-Bahá
packet.py goes on from there. --fixture FILE takes the place of --collection for invented texts.
A helper, which is no stage, runs test 1 on other books, such as a commentary. Each plain-text file is one work.
It needs a run whose tests are scored, and leaves its result there:
    book     --run RUN --texts FILE [FILE ...] [--language Ara]

The word lists of the plan, in the letters used for matching. A joined و or ف may stand before any of them.
    look back    يعني اعني معناه تفسيره تاويله
                 المراد المقصود, followed by به or منه
                 معني معناي مضمون مراد مقصود, followed by آن انست اينست انكه (also آن است, اين است, انستكه, اينستكه)
    look ahead   المراد المقصود مراد مقصود, followed by من or از
                 every other use of معني معناي تفسير تاويل, alone, with ب ل ك, the article, a pronoun or the
                 accusative ا, and معنا with a pronoun (معنا alone is "with us")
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
import fifth_words as W

PLACES, PLACES_NEEDED, SHOWN = 60, 45, 60      # places read, how many both must accept, words shown after each
FOILS = 20                                     # plain places among them
STAGES = Z.ORDER[:10]
FALSE_POOL = 400                               # sequences in no common order that are kept, by hash
COPY = 2                                       # one in two runs of a found stretch: another copy of a passage
SCALED = {"habit", "low", "high", "high_one_sided", "explained", "plain", "cited", "difference", "value", "ratio",
          "mean habit", "their difference", "difference of these", "expected explained", "expected plain", "common order",
          "limit", "highest without a common order"}
# The comparisons of test 3. The first is the plan's. The others are cross-checks.
REGISTERED, OVERLAPPING, WHOLE = "registered", "plain windows that overlap like the others", "followed runs erased whole"
BESIDE, REWORDED = "without sets beside a pair of windows too much alike", "without sets whose other words share their order"


class Texts:
    """The counted texts, or the five families, with their runs."""

    def __init__(self, source, part="counted"):
        self.texts = X.Texts(source.records(part))
        self.study = X.Study(self.texts)
        self.runs = R.Runs(self.study)
        self._quotes = None
        self.at = {pin: r for r, pin in enumerate(self.texts.pins)}
        self.words = {name: i for i, name in enumerate(self.study.cuts)}
        self.family = {name: w for w, name in enumerate(self.texts.works)}

    @property
    def quotes(self):
        if self._quotes is None:
            self._quotes = self.runs.quotations()
        return self._quotes

    def pin(self, r):
        return self.texts.pins[r]

    def offset(self, place):
        """Place of a word inside its record, from 1."""
        return place - self.texts.start[self.texts.record(place)] + 1

    def place(self, pin, offset):
        return self.texts.start[self.at[pin]] + offset - 1

    # Windows and sets. Sets are stored without the places of their words, so that no order can be read from the file.

    def windows(self, triplets=False):
        explained, short = T3.explanation_windows(self.study)
        wanted = T3.by_class(self.study, explained)
        plain, missing, offered = T3.plain_windows(self.study, wanted, triplets)
        numbers = {"windows past the end of a record": named(short), "plain windows offered": named(offered),
                   "plain windows missing": named(missing)}
        for kind, windows in (("explanation", explained), ("plain", plain)):
            numbers[kind + " windows"] = named(T3.by_class(self.study, windows))
            numbers["words in " + kind + " windows"] = sum(b - a for x in windows.values() for a, b in T3.covered(x))
        return {"explained": explained, "plain": plain}, numbers

    def shared(self, analysis):
        """The windows of one comparison, ready to be compared."""
        return T3.Shared(self.study, self.runs, self.windows(analysis == OVERLAPPING)[0], wide=analysis == WHOLE)

    def pack(self, s):
        names = sorted(self.study.cuts[w[0]] for w in s["words"])
        works = [self.texts.works[w] for w in s["works"]]
        if s.get("aside"):
            return {"aside": s["aside"], "words": names, "works": works}
        return {"a": self.pin(s["a"]), "b": self.pin(s["b"]), "start_a": self.offset(s["start_a"]),
                "start_b": self.offset(s["start_b"]), "words": names, "works": works}

    def unpack(self, row, kind, shared):
        """The same set with the places of its words: each stands once in either window, erased words apart."""
        works = tuple(sorted(self.family[w] for w in row["works"]))
        if row.get("aside"):
            return {"aside": row["aside"], "words": [(self.words[w],) for w in row["words"]], "works": works, "kind": kind}
        a, b = self.at[row["a"]], self.at[row["b"]]
        start_a, start_b = self.place(row["a"], row["start_a"]), self.place(row["b"], row["start_b"])
        wa, wb = self.texts.work[a], self.texts.work[b]
        words, wanted = [], {self.words[w] for w in row["words"]}
        found = []
        for start, own, other in ((start_a, wa, wb), (start_b, wb, wa)):
            held = {}
            for i in range(start, start + T3.SIZE):
                if shared.cut[i] in wanted and not shared.erased(i, own, other):
                    held.setdefault(shared.cut[i], []).append(i)
            found.append(held)
        for c in sorted(wanted, key=lambda c: (shared.in_windows[c], self.study.cuts[c])):
            (i,), (j,) = found[0][c], found[1][c]
            words.append((c, i, j))
        return {"kind": kind, "a": a, "b": b, "start_a": start_a, "start_b": start_b, "words": words, "works": works,
                "quality": shared.quality(words) + (shared.lot(a, start_a, b, start_b),)}


def places_digest(data, sets):
    """One SHA-256 for the places of all words of some sets, to prove later that the same sets were compared."""
    return S.digest(*(x for s in sets for x in [s["kind"]] + sorted(
        "{}:{}:{}".format(data.study.cuts[c], data.offset(i), data.offset(j)) for c, i, j in s["words"])))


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
    """Sixty explained places by hash and twenty plain ones among them, for two readers in different order."""
    order, t, pool = T.Order(data.study), data.texts, {"explained": [], "plain": []}
    for r in range(t.records):
        for kind, first, last, reason in order.places(r):
            if not reason:
                name = ("places",) if kind == "explained" else ("places", "plain")
                pool[kind].append((S.digest(*name, data.pin(r), data.offset(first)), r, first, last, kind))
    chosen = sorted(pool["explained"])[:PLACES] + sorted(pool["plain"])[:FOILS]
    written = X.written_words(source, "counted", {data.pin(c[1]) for c in chosen})
    key = {}
    for reader in (1, 2) if chosen else ():
        session = "places-{}".format(reader)
        rows = sorted(chosen, key=lambda c: S.digest("places order", reader, c[0]))
        names, body = Y.codes(len(rows), session), []
        key[session] = {}
        for name, (_, r, first, last, kind) in zip(names, rows):
            words, a, b = written[data.pin(r)], data.offset(first), data.offset(last)
            body.append("{}\n{} ⟦{}⟧ {}\n".format(name, text_of(words, a - T.BEFORE, a - 1), text_of(words, a, b),
                                                  text_of(words, b + 1, min(len(words), b + SHOWN))))
            key[session][name] = {"pin": data.pin(r), "first": a, "last": b, "kind": kind}
        body.append(Y.example(session, names[0], PLACES_FIELDS))
        out.text("prompts/{}.txt".format(session), Y.prompt(PLACES_TEXT, "\n".join(body)))
    out.json("key/places.json", key)
    return {kind: sum(c[4] == kind for c in chosen) for kind in pool}


# Stages

def debug(run, source, args):
    """Rehearse every stage on the five families, with made-up answers in place of the readers'.

    Here order may be looked at, since these texts count in no test. The rehearsal is a run of its own in local/.
    """
    import fifth_rehearsal
    with run.stage("debug", source) as out:
        t = X.Texts(source.records("aside"))
        missing = [pin for pin in X.ASIDE if source.data is None and pin not in t.pins]
        if missing:
            raise X.Stop("These records should be set aside and are not: " + " ".join(missing))
        study = X.Study(t)
        out.text("local/phrases.txt", "".join("{}\t{}\t{}\n".format(
            t.pins[r], a - t.start[r] + 1, " ".join(t.names[f] for f in t.form[max(t.start[r], a - 6):min(t.start[r + 1], b + 7)]))
            for a, b in study.marks for r in (t.record(a),)))
        done = fifth_rehearsal.rehearse(source, out.folder / "local" / "rehearsal")
        out.json("index/summary.json", {
            "records": t.pins, "words": len(t.form), "works": t.works, "phrases that look back": len(study.back),
            "phrases that look ahead": len(study.ahead), "stages rehearsed": done})
        run.say("{} records of {} works, {} words. Stages rehearsed: {}.".format(
            t.records, len(t.works), len(t.form), " ".join(done)))


def freeze(run, source, args):
    with run.stage("freeze") as out:
        out.json("index/program.json", Z.program())
        out.json("index/inputs.json", run.load("debug", "index/source.json"))
        out.json("index/limits.json", {module.__name__: {k: v for k, v in sorted(vars(module).items())
                                                         if k.isupper() and isinstance(v, (int, str, tuple))}
                                       for module in (S, T, T3, P, R, X)})
        run.say("\n".join("{}  {}".format(v, k) for k, v in sorted(Z.program().items())))
    run.say("Frozen. Publish this digest with the date before 'census' is started:\n{}".format(
        Z.file_digest(run.path("freeze") / "seal.json")))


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
        lost = [pin for pin in X.ASIDE if pin not in aside.pins or pin in t.pins]
        if lost:
            raise X.Stop("These records are not set aside: " + " ".join(lost))
    if set(t.works) & set(aside.works):
        raise X.Stop("A family is both counted and set aside.")
    return dict(found, **{"records set aside": aside.records, "works set aside": len(aside.works),
                          "words set aside": len(aside.form)})


def word_numbers(data):
    """Telling words of each author, and what the cuts do. Returns (numbers, rows for a local list of all cuts)."""
    study, t = data.study, data.texts
    lexicon, seen, total = study.lexicon, {}, len(t.form)
    for form, n in sorted(t.form_counts().items()):
        match, cut, _ = lexicon.parts(form)
        if cut != match:
            old = seen.get((match, cut), 0)
            seen[match, cut] = old + n
    rows = [(match, cut, n, lexicon.count[match], lexicon.count.get(cut, 0)) for (match, cut), n in sorted(seen.items())]
    lost = [r for r in rows if r[3] * X.RATE <= total < r[4] * X.RATE]
    rare = {a: [c for c in range(1, len(study.cuts)) if study.telling[a][c]] for a in sorted(study.telling)}
    places = {a: Counter() for a in rare}
    for r in range(t.records):
        flag = study.telling[t.author[r]]
        places[t.author[r]]["places"] += sum(flag[c] for c in study.cut[t.start[r]:t.start[r + 1]])
    return {"telling words": {a: {"words": len(rare[a]), "places": places[a]["places"]} for a in rare},
            "words cut": {"spellings": len(rows), "places": sum(r[2] for r in rows)},
            "rare words that a cut makes common": {"spellings": len(lost), "places": sum(r[2] for r in lost)}}, rows


def census(run, source, args):
    with run.stage("census", source) as out:
        data, aside = Texts(source), X.Texts(source.records("aside"))
        study, t = data.study, data.texts
        totals = check_totals(source, data, aside)
        order = T.Order(study)
        rows, counts = order.run()
        both = [v for v in T.votes(study, rows) if v["explained"] is not None and v["plain"] is not None]
        reading = T.ReadingOn(study, data.runs)
        lines = reading.rows(data.quotes)
        # Test 3 is made ready three times: as the plan has it, and with two changes that serve as cross-checks.
        held, tally, made, largest = {}, {}, {}, 0
        for analysis in (REGISTERED, OVERLAPPING, WHOLE):
            shared = None                                   # its lists are large, so there is one of them at a time
            shared, tally[analysis], held[analysis] = data.shared(analysis), {}, {}
            if analysis != WHOLE:
                made[analysis] = data.windows(analysis == OVERLAPPING)[1]
            for kind in T3.KINDS:
                kept, before, tally[analysis][kind] = shared.sets(kind)
                held[analysis][kind] = {"sets": [data.pack(s) for s in kept]}
                if analysis == REGISTERED:
                    held[analysis][kind].update(before=[data.pack(s) for s in before], digest=places_digest(data, kept),
                                                beside=[shared.beside_skipped(s) for s in kept])
            largest = max(largest, shared.largest)
        shared = None
        kinds = Counter()
        for q in data.quotes:
            kinds[t.author[q["record"]], t.language[q["record"]],
                  "explained" if T.is_explained(study, q) else "cited"] += 1
        phrases = Counter((t.author[t.record(a)], t.language[t.record(a)], "back") for a, _ in study.back)
        phrases.update((t.author[t.record(a)], t.language[t.record(a)], "ahead") for a, _ in study.ahead)
        doubtful = Counter((t.author[t.record(a)], t.language[t.record(a)]) for a in study.doubtful)
        work_kinds, authors = {}, t.work_author()
        for r in lines:
            if not r["reason"]:
                work_kinds.setdefault(t.work[r["record"]], set()).add(r["kind"])
        word_counts, cuts = word_numbers(data)
        numbers = {
            "totals": totals, "words of each author": dict(sorted(study.words_of.items())), **word_counts,
            "explanation words": named(phrases), "of these, looking back only if a bare ان is آن": named(doubtful),
            "places": named(counts), "works with a place of both kinds": order.with_both,
            "works with a scored place of both kinds": named(Counter(v["author"] for v in both)),
            "quotations": named(kinds), "quotations with a source": sum(bool(q["source"]) for q in data.quotes),
            "quotations only from possible versions of the same text": len(data.runs.versions),
            "lines": named(Counter((r["kind"], r["reason"] or "used") for r in lines)),
            "works with used lines": named(Counter(
                (authors[w], "both kinds" if len(k) == 2 else min(k) + " only") for w, k in work_kinds.items())),
            "windows": made, "sets": {a: {k: dict(sorted(v.items())) for k, v in x.items()} for a, x in tally.items()},
            "size of the work": dict(data.runs.counts, **{"most matches of one record in test 3": largest}),
            "marks outside the letter table": sorted("U+{:04X}".format(c) for c in W.OUTSIDE)}
        out.json("index/counts.json", numbers)
        out.json("held/sets.json", held)
        out.text("local/cuts.tsv", "word\tcut to\tplaces\tplaces of the spelling\tplaces of what is left\n" + "".join(
            "\t".join(str(x) for x in r) + "\n" for r in cuts))
        out.csv("index/records.csv", ("record", "work", "author", "language", "words", "compared words"),
                [(data.pin(r), t.works[t.work[r]], t.author[r], t.language[r], t.start[r + 1] - t.start[r],
                  data.runs.start[r + 1] - data.runs.start[r]) for r in range(t.records)])
        out.csv("index/set_aside.csv", ("record", "work", "words"),
                [(aside.pins[r], aside.works[aside.work[r]], aside.start[r + 1] - aside.start[r]) for r in range(aside.records)])
        reasons, plain = {}, []
        for r in range(t.records):
            seen = Counter()
            for kind, first, last, reason in order.places(r):
                if kind == "explained":
                    reasons[first] = reason or "taken"
                else:
                    seen[reason or "taken"] += 1
            if seen:
                plain.append((data.pin(r), seen["taken"], seen["room"], seen["explanation word near"]))
        out.csv("index/plain_places.csv", ("record", "taken", "no room", "explanation word near"), plain)
        back = set(study.back)
        out.csv("index/explanation_words.csv",
                ("record", "word", "paragraph", "word in paragraph", "words", "looks", "rests on a bare ان", "explained place"),
                [t.where(a)[:4] + (b - a + 1, "back" if (a, b) in back else "ahead", "yes" if a in study.doubtful else "",
                                   reasons.get(a, "")) for a, b in study.marks])
        out.csv("index/quotations.csv", ("record", "first", "last", "counted from", "words", "works with it", "kind",
                                         "partner", "partner first", "source", "source first", "source last", "left out"),
                [(data.pin(q["record"]), data.offset(q["first"]), data.offset(q["last"]), data.offset(q["end"]) + 1, q["words"],
                  q["works"], "explained" if T.is_explained(study, q) else "cited", data.pin(q["partner"]),
                  data.offset(q["partner_first"]))
                 + ((data.pin(q["source"]["record"]), data.offset(q["source"]["source_first"]),
                     data.offset(q["source"]["source_last"])) if q["source"] else ("", "", "")) + (why,)
                 for quotes, why in ((data.quotes, ""), (data.runs.versions, "possible version of the same text")) for q in quotes])
        windows = data.windows()[0]
        out.csv("index/windows.csv", ("kind", "record", "first word"),
                [(kind, data.pin(r), data.offset(s)) for kind in T3.KINDS for r, starts in windows[kind].items()
                 for s in starts])
        shown = places_packet(out, source, data)
        for key in sorted(numbers):
            run.say("{}: {}".format(key, numbers[key]))
        run.say("places for the two readers: {}. Only prompts/ may be given to them.".format(shown))


def places(run, source, args):
    """The plan's check of places. Plain places stand among the others, so that a reader who accepts all fails."""
    with run.stage("places") as out:
        key = run.load("census", "key/places.json")
        replies, table, raw = Y.collect(run, "places", args.replies, {
            s: {name: PLACES_FIELDS for name in items} for s, items in key.items()})
        Y.keep(out, table, raw)
        rows, accepted = [], {}
        for session in sorted(key):
            seen = accepted[session] = {kind: [0, 0] for kind in ("explained", "plain")}
            for name in sorted(key[session], key=lambda n: (key[session][n]["pin"], key[session][n]["first"])):
                entry, answer = key[session][name], replies[session][name]
                word = "none given" if answer is None else answer["answer"]
                seen[entry["kind"]][0] += word == "yes"
                seen[entry["kind"]][1] += 1
                rows.append((session, entry["pin"], entry["first"], entry["kind"], word))
        shown = min([x["explained"][1] for x in accepted.values()], default=0)
        enough = shown == PLACES and all(x["explained"][0] >= PLACES_NEEDED for x in accepted.values())
        # Without plain places to show, or if they are accepted as often, "yes" tells nothing.
        telling = bool(accepted) and all(x["plain"][1] and x["explained"][0] * x["plain"][1] > x["plain"][0] * x["explained"][1]
                                         for x in accepted.values())
        out.csv("index/places.csv", ("session", "record", "word", "kind", "answer"), rows)
        out.json("index/result.json", {
            "shown": shown, "accepted": {s: "{} of {}".format(*x["explained"]) for s, x in accepted.items()},
            "plain places accepted": {s: "{} of {}".format(*x["plain"]) for s, x in accepted.items()},
            "needed": PLACES_NEEDED, "enough accepted": enough, "accepted oftener than plain places": telling,
            "passed": enough and telling})
        run.say("accepted: {}. Of the plain places: {}. Needed by both: {} of 60, and a larger share than of the plain ones. {}"
                .format(*({s: "{} of {}".format(*x[k]) for s, x in accepted.items()} for k in ("explained", "plain")), PLACES_NEEDED,
                        "Passed." if enough and telling else "Not passed. Test 1 will be inconclusive."))


def held_sets(run, data, analysis, shared):
    """kind -> (sets, everything before repetitions were dropped) of one comparison of the census, with places."""
    rows = run.load("census", "held/sets.json")[analysis]
    return {kind: ([data.unpack(s, kind, shared) for s in rows[kind]["sets"]],
                   [data.unpack(s, kind, shared) for s in rows[kind].get("before", ())]) for kind in T3.KINDS}


def plant(run, source, args):
    with run.stage("plant", source) as out:
        data = Texts(source)
        study = data.study
        rows, _ = T.Order(study).run()
        result = {"test 1": P.plant_order(study, rows)}
        reading = T.ReadingOn(study, data.runs)
        result["test 2"] = P.plant_lines(study, reading, reading.rows(data.quotes), data.words)
        shared = data.shared(REGISTERED)
        sets_ = held_sets(run, data, REGISTERED, shared)
        result["test 3"], sentences = P.plant_sets(study, data.runs, shared.windows, sets_["explained"][0])
        result["test 3"]["sets in random order"] = P.chance_sets(sets_["explained"][0] + sets_["plain"][0])
        for name in sorted(result):
            run.say("{}, planted: {}".format(name, shown_result(result[name])))
        out.json("index/result.json", result)
        out.csv("index/hidden.csv", ("record", "first word", "places of its words", "host", "window", "places set",
                                     "other host", "other window", "other places set", "words back", "result"),
                [(data.pin(s["home"]), data.offset(s["start"]), " ".join(str(data.offset(i)) for i in s["places"]))
                 + tuple(x for host, first, spots in s["sides"] for x in
                         (data.pin(host), data.offset(first), " ".join(str(data.offset(i)) for i in spots)))
                 + (s["words"], s["result"]) for s in sentences])


ROW_PLACES = (("first", "record"), ("last", "record"), ("end", "record"), ("from", "record"), ("to", "record"),
              ("source_first", "source"), ("source_last", "source"))


def packed_line(data, row):
    """A row of test 2 with places from 1, for the held file.

    They are counted in the row's own record or source. `from` can lie beyond the end of a record, if a quotation
    stands too near to it, and must not be numbered in the next one."""
    out = dict(row, record=data.pin(row["record"]), source=data.pin(row["source"]))
    for name, home in ROW_PLACES:
        out[name] = None if row[name] is None else row[name] - data.texts.start[row[home]] + 1
    return out


def unpacked_line(data, row):
    out = dict(row, record=data.at[row["record"]], source=data.at[row["source"]])
    for name, home in ROW_PLACES:
        out[name] = None if row[name] is None else data.place(row[home], row[name])
    return out


def lines(run, source, args):
    with run.stage("lines", source) as out:
        data = Texts(source)
        rows = [packed_line(data, r) for r in T.ReadingOn(data.study, data.runs).rows(data.quotes)]
        digest = out.json("held/lines.json", rows)
        out.csv("index/lines.csv", ("record", "first", "last", "ends for counting at", "kind", "words", "works with it", "source",
                                    "source first", "source last", "looked at from", "to", "next words",
                                    "previous words", "all next words", "all previous words", "left out because"),
                [(r["record"], r["first"], r["last"], r["end"], r["kind"], r["words"], r["works"], r["source"],
                  r["source_first"], r["source_last"], r["from"], r["to"], len(r["next"]), len(r["previous"]),
                  len(r["next_all"]), len(r["previous_all"]), r["reason"]) for r in rows])
        out.json("index/result.json", {"rows": len(rows), "used": sum(not r["reason"] for r in rows),
                                       "sha256 of held/lines.json": digest})
        run.say("lines of {} quotations written down. SHA-256 {}".format(len(rows), digest))


def shown_result(result):
    """The same numbers as decimals, for people. The whole numbers stay beside them."""
    out = {}
    for key, value in result.items():
        if isinstance(value, dict):
            out[key] = {k: S.show(v) if isinstance(v, int) else v for k, v in value.items()} if key == "mean habit" \
                or key == "mean in step" else shown_result(value)
        elif key in ("p", "adjusted", "p with absent answers against it") and value is not None:
            out[key] = "under 0.00001" if value < S.ONE // 10 ** 5 else S.show(value, 5)
        elif key in ("pooled", "dealt") + P.ARRIVALS and isinstance(value, int):
            out[key] = S.show(value)
        elif key in SCALED and isinstance(value, int):
            out[key] = "no upper bound" if value >= S.HUGE else "no lower bound" if value <= -S.HUGE else S.show(value)
        else:
            out[key] = value
    return out


def score(run, source, args):
    with run.stage("score", source) as out:
        data = Texts(source)
        study, t = data.study, data.texts
        planted, place_check = run.load("plant", "index/result.json"), run.load("places", "index/result.json")

        order = T.Order(study)
        rows, counts = order.run()
        table = T.votes(study, rows)
        first = dict(T.order_result(table), works_with_a_place_of_both_kinds=order.with_both)

        reading = T.ReadingOn(study, data.runs)
        held = [unpacked_line(data, r) for r in run.load("lines", "held/lines.json")]
        if held != reading.rows(data.quotes):
            raise X.Stop("The lines written down are not the lines of these texts.")
        scored = T.score_lines(reading, held, data.words)
        read_table = T.reading_votes(study, scored)
        second = T.reading_result(read_table)
        whole = T.reading_result(T.reading_votes(study, scored, "score_all"))

        # A test whose checks failed cannot make the other test's step easier.
        good_one = planted["test 1"]["passed"] and place_check["passed"]
        good_two = planted["test 2"]["passed"]
        both_p = T.reading_p(second, whole)
        adjusted = S.holm(first["p"] if good_one else None, both_p if good_two else None)
        one = T.decide_order(first, adjusted[0], good_one)
        two = T.decide_reading(second, whole, adjusted[1], good_two)

        # What the plan leaves open, scored the other way. None of it decides anything.
        def again(name, *how, **only):
            return T.order_result(T.votes(study, rows, *how, **only), name=(name,))

        persian = X.Study(t, W.Lexicon(t.form_counts(), W.PERSIAN))
        apart = {"pairs closer than 60 words": again("near", "near"),
                 "words whose neighbours have changed": again("changed", "changed"),
                 "without the words of explanation phrases": again("unlisted", "unlisted"),
                 "one place where explanation words stand within 24 words": again("again", only=lambda x: not x["again"]),
                 "without places that rest on a bare ان": again("doubtful", only=lambda x: not x["doubtful"]),
                 "with Persian ش and شان cut as pronouns": T.order_result(
                     T.votes(persian, T.Order(persian).run()[0]), name=("persian",)),
                 "explained against cited quotations": T.order_result(
                     T.votes(study, T.Order(study).quotations(data.quotes)), name=("quotations",))}
        for language in sorted(set(t.language)):
            apart["records catalogued " + language] = again(
                "language " + language, only=lambda x: t.language[x["record"]] == language)
        looked = {kind: [x["to"] - x["from"] + 1 for x in scored if x["kind"] == kind] for kind in ("explained", "cited")}
        apart_two = {"all telling words of each line": whole,
                     "with looser quotation blanked as well": T.reading_result(
                         T.reading_votes(study, scored, "score_loose"), name=("loose",)),
                     "without one source work, one after the other": T.without_each_source(study, scored),
                     "words looked at after a quotation": {
                         kind: {"quotations": len(x), "mean": sum(x) // len(x) if x else None} for kind, x in looked.items()}}
        # A test whose checks failed keeps its raw p and has no corrected one.
        result = {"test 1": dict(first, adjusted=adjusted[0] if good_one else None, decision=one[0], because=one[1]),
                  "test 2": dict(second, adjusted=adjusted[1] if good_two else None, decision=two[0], because=two[1]),
                  "apart, deciding nothing": apart, "test 2 apart": apart_two}
        out.json("index/result.json", result)
        out.json("index/result_decimals.json", shown_result(result))
        out.csv("index/order_places.csv", ("record", "first", "last", "kind", "telling words", "returning",
                                           "pairs", "score", "closer pairs", "closer score"),
                [(data.pin(r["record"]), data.offset(r["first"]), data.offset(r["last"]), r["kind"], r["telling"],
                  r["returning"], len(r["pairs"]), S.show(T.place_score(r["pairs"]), 6) if r["pairs"] else "",
                  len(r["near"]), S.show(T.place_score(r["near"]), 6) if r["near"] else "") for r in rows])
        works = t.works
        out.csv("index/order_works.csv", ("work", "author", "explained", "plain", "explained places", "plain places"),
                [(works[v["work"]], v["author"], S.show(v["explained"], 6), S.show(v["plain"], 6),
                  v["explained_places"], v["plain_places"]) for v in table])
        out.csv("index/reading_rows.csv", ("record", "first", "source", "kind", "next words", "found", "previous words",
                                           "found of these", "words blanked", "score", "score of all words", "score, looser blanking"),
                [(data.pin(r["record"]), data.offset(r["first"]), data.pin(r["source"]), r["kind"], len(r["next"]),
                  r["found_next"], len(r["previous"]), r["found_previous"], r["blanked"], S.show(r["score"], 6),
                  S.show(r["score_all"], 6), S.show(r["score_loose"], 6)) for r in scored])
        out.csv("index/reading_works.csv", ("work", "author", "explained", "cited", "explained places", "cited places"),
                [(works[v["work"]], v["author"], S.show(v["explained"], 6), S.show(v["cited"], 6),
                  v["explained_places"], v["cited_places"]) for v in read_table])
        for name, r in (("Test 1", result["test 1"]), ("Test 2", result["test 2"])):
            run.say("{}: {}. {}".format(name, r["decision"], shown_result({k: v for k, v in r.items() if k != "decision"})))


def sequence_rows(source, data, shared, sets):
    """The sets that are in step, and some in no common order by hash, as pieces in one order."""
    study, rows = data.study, []
    for s in sets:
        if s["status"] != "mirrored":
            names = sorted(study.cuts[c] for c, _, _ in s["words"])
            # Without a common order, the order of one window is taken, by hash.
            side = 1 if s["status"] == "in step" or int(S.digest("side", *names)[:8], 16) % 2 else 2
            line = [study.cuts[c] for c, _, _ in sorted(s["words"], key=lambda w: w[side])]
            rows.append((S.digest("sequence", *line), side, line, s))
    rows.sort(key=lambda x: x[0])
    spare = [x[0] for x in rows if x[3]["status"] == "neither"][:FALSE_POOL]
    rows = [x for x in rows if x[3]["status"] == "in step" or x[0] in set(spare)]
    pins = {data.pin(s["a" if side == 1 else "b"]) for _, side, _, s in rows}
    written, out = X.written_words(source, "counted", pins) if pins else {}, []
    for n, (name, side, line, s) in enumerate(rows, 1):
        made = T3.pieces(shared, s, side)
        near = "a" if side == 1 else "b"
        chosen = sorted(s["words"], key=lambda w: w[side])
        erased = [sum(shared.erased(i, *works) for i in range(start, start + T3.SIZE)) for start, works in (
            (s["start_a"], (data.texts.work[s["a"]], data.texts.work[s["b"]])),
            (s["start_b"], (data.texts.work[s["b"]], data.texts.work[s["a"]])))]
        out.append({"id": "S{:04d}".format(n), "class": s["status"], "side": side, "words": line, "name": name,
                    "at": {"a": [data.offset(w[1]) for w in chosen], "b": [data.offset(w[2]) for w in chosen]},
                    "all words": [study.cuts[c] for c in T3.telling_words(shared, s, made, side)],
                    "a": data.pin(s["a"]), "b": data.pin(s["b"]), "start_a": data.offset(s["start_a"]),
                    "start_b": data.offset(s["start_b"]), "copied": s["copied"], "common order": s["common order"],
                    "quoted words in the passages": erased,
                    "pieces": [{"a": [data.offset(i) for i in p["a"]], "b": [data.offset(i) for i in p["b"]],
                                "words": [study.cuts[c] for c in p["words"]],
                                "text": text_of(written[data.pin(s[near])], *[data.offset(i) for i in p[near]])}
                               for p in made]})
    return out


def sets(run, source, args):
    with run.stage("sets", source) as out:
        data = Texts(source)
        shared = data.shared(REGISTERED)
        stored, held = run.load("census", "held/sets.json")[REGISTERED], held_sets(run, data, REGISTERED, shared)
        rows = []
        for kind in T3.KINDS:
            if places_digest(data, held[kind][0]) != stored[kind]["digest"]:
                raise X.Stop("The sets are not the ones of the census.")
            for s, beside in zip(held[kind][0], stored[kind]["beside"]):
                s.update(status=T3.status(s["words"]), beside=beside, **{"common order": shared.common_order(s)})
                rows.append(s)
            for s in held[kind][1]:
                if not s.get("aside"):
                    s["status"] = T3.status(s["words"])
        before = {kind: held[kind][1] for kind in T3.KINDS}
        result = T3.compare(rows, before)
        # Words other than those of the set: more order in common than 95 in 100 of the sets without any order have.
        usual = sorted(s["common order"] for s in rows if s["status"] == "neither")
        limit, highest = (usual[min(len(usual) - 1, len(usual) * 95 // 100)], usual[-1]) if usual else (S.ONE, S.ONE)
        for s in rows:                                   # two versions of one text rather than two explanations?
            s["copied"] = s["beside"] or s["common order"] > highest
        others = {BESIDE: T3.plain_verdict([s for s in rows if not s["beside"]]),
                  REWORDED: T3.plain_verdict([s for s in rows if s["common order"] <= limit])}
        for analysis in (OVERLAPPING, WHOLE):
            changed = data.shared(analysis)
            mine = held_sets(run, data, analysis, changed)
            others[analysis] = T3.plain_verdict([dict(s, status=T3.status(s["words"])) for kind in T3.KINDS for s in mine[kind][0]])
        agreed = T3.checks(result, others)
        decision = T3.decide_sets(result, run.load("plant", "index/result.json")["test 3"]["passed"], agreed)
        first = run.load("score", "index/result.json")["test 1"]["decision"]
        for x in result["without busiest"].values():
            x["works"] = [data.texts.works[w] for w in x["works"]]
        result.update(decision=decision[0], because=decision[1], counts=first == "support",
                      **{"cross-checks": others, "agree with support": agreed,
                         "order shared by the other words": {"limit": limit, "highest without a common order": highest, "sets above the limit": {
                             kind: sum(s["kind"] == kind and s["common order"] > limit for s in rows) for kind in T3.KINDS}},
                         "sets that may join two versions of one text": {
                             kind: sum(s["kind"] == kind and s["copied"] for s in rows) for kind in T3.KINDS}})
        found = sequence_rows(source, data, shared, [s for s in rows if s["kind"] == "explained"])
        digest = out.json("local/sequences.json", found)
        works = data.texts.works
        out.csv("index/sets.csv", ("kind", "work", "other work", "record", "window", "other record", "other window",
                                   "words", "places", "other places", "works with each word", "order",
                                   "beside a pair too much alike", "order shared by the other words"),
                [(s["kind"], works[s["works"][0]], works[s["works"][1]], data.pin(s["a"]), data.offset(s["start_a"]),
                  data.pin(s["b"]), data.offset(s["start_b"]), len(s["words"]),
                  " ".join(str(data.offset(w[1])) for w in s["words"]), " ".join(str(data.offset(w[2])) for w in s["words"]),
                  " ".join(str(shared.in_windows[w[0]]) for w in s["words"]), s["status"], "yes" if s["beside"] else "",
                  S.show(s["common order"])) for s in rows])
        out.csv("index/sequences.csv", ("id", "class", "record", "other record", "order taken from", "pieces", "telling words",
                                        "places", "other places", "quoted words in the passages",
                                        "order shared by the other words", "SHA-256 of its words"),
                [(s["id"], s["class"], s["a"], s["b"], s["a"] if s["side"] == 1 else s["b"], len(s["pieces"]), len(s["all words"]),
                  " ".join("{}-{}".format(*p["a"]) for p in s["pieces"]), " ".join("{}-{}".format(*p["b"]) for p in s["pieces"]),
                  " ".join(str(n) for n in s["quoted words in the passages"]), S.show(s["common order"]), s["name"]) for s in found])
        result["sequences"] = {"in step": sum(s["class"] == "in step" for s in found),
                               "in no common order": sum(s["status"] == "neither" and s["kind"] == "explained" for s in rows),
                               "of these kept by hash": sum(s["class"] == "neither" for s in found),
                               "sha256 of local/sequences.json": digest}
        out.json("index/result.json", result)
        out.json("index/result_decimals.json", shown_result(result))
        run.say("Test 3: {}. {}".format(result["decision"], shown_result(result)))
        if first != "support":
            run.say("Test 1 has not passed, so test 3 decides nothing.")
        run.say("sequences written down. SHA-256 {}".format(digest))


def spots_in(texts, lexicon, wanted):
    """cut form -> places, for the wanted cut forms of some texts."""
    number = {f: w for f, w in ((f, lexicon.parts(name)[1]) for f, name in enumerate(texts.names)) if w in wanted}
    out = {}
    for i, f in enumerate(texts.form):
        if f in number:
            out.setdefault(number[f], []).append(i)
    return out


class Copies:
    """Is a stretch of some text another typed copy of one of two passages, and not a text of its own?"""

    def __init__(self, data, passages):
        self.lexicon, study = data.study.lexicon, data.study
        self.lines = [[study.keys[study.key[i]] for i in range(start, start + T3.SIZE) if study.key[i]] for start in passages]

    def __call__(self, texts, first, last, size=7, more=3):
        """Half of the runs of seven words in and around the stretch must stand in one of the passages."""
        r = texts.record(first)
        lo, hi = max(texts.start[r], first - more), min(texts.start[r + 1] - 1, last + more)
        words = [k for k in (X.compared(self.lexicon.match(texts.names[f])) for f in texts.form[lo:hi + 1]) if k]
        size = min(size, len(words))
        runs = [tuple(words[i:i + size]) for i in range(len(words) - size + 1)]
        for line in self.lines:
            there = {tuple(line[i:i + size]) for i in range(len(line) - size + 1)}
            if COPY * sum(x in there for x in runs) >= len(runs):
                return True
        return False


def lookup(run, source, args):
    """Is there a stretch of 40 words anywhere that has four telling words of a sequence, neighbours included?

    The two passages themselves do not count, except for the words that were blanked in them as quoted. The rest
    of their records does, since the sentence is often quoted just before its explanation. A stretch that is only
    another typed copy of one of the passages counts too, as the plan says "every other record", but it is told apart.
    """
    with run.stage("lookup", source) as out:
        sequences = run.load("sets", "local/sequences.json")
        if Z.file_digest(run.path("sets") / "local/sequences.json") != run.load("sets", "index/result.json")[
                "sequences"]["sha256 of local/sequences.json"]:
            raise X.Stop("The sequences are not the ones that were written down.")
        wanted = {w for s in sequences for w in s["all words"]}
        data = Texts(source)
        groups = [("counted", data.texts), ("aside", X.Texts(source.records("aside"))),
                  ("third", X.Texts(source.records("third")))]
        spots = {name: spots_in(texts, data.study.lexicon, wanted) for name, texts in groups}
        rows, wants = [], {name: set() for name, _ in groups}
        for s in sequences:
            wa, wb = data.texts.work[data.at[s["a"]]], data.texts.work[data.at[s["b"]]]
            starts = data.place(s["a"], s["start_a"]), data.place(s["b"], s["start_b"])
            inside = tuple(zip(starts, (wb, wa)))
            copied = Copies(data, starts)

            def free(i):
                """Not in one of the two passages, or blanked there."""
                return all(not first <= i < first + T3.SIZE or data.runs.blank_at(i, other) for first, other in inside)

            best, works, agrees = {"text": None, "copy": None}, {}, False
            for n, (name, texts) in enumerate(groups):
                here = {w: [i for i in spots[name].get(w, ()) if name != "counted" or free(i)] for w in s["all words"]}
                seen = set()
                for x in T3.stretches(texts, here, s["all words"]):
                    kind = "copy" if copied(texts, x["first"], x["last"]) else "text"
                    x.update(group=name, n=n, chosen=sum(w in s["words"] for w in s["all words"] for i in here[w] if i in x["places"]))
                    if kind == "text":
                        seen.add(texts.work[texts.record(x["first"])])
                        agrees = agrees or x["agrees"]
                    old = best[kind]
                    if old is None or (-x["words"], x["last"] - x["first"], n, x["first"]) < (
                            -old["words"], old["last"] - old["first"], old["n"], old["first"]):
                        best[kind] = x
                works[name] = len(seen)
            found = best["text"] or best["copy"]
            # Do four of the words stand close together in the passages themselves, so that both may quote it loosely?
            close = [any(True for _ in T3.stretches(data.texts, {
                w: [i for i in spots["counted"].get(w, ()) if start <= i < start + T3.SIZE and not free(i)]
                for w in s["all words"]}, s["all words"])) for start in starts]
            row = {"id": s["id"], "class": s["class"], "known": bool(found), "works": works, "close in the passages": close,
                   "where": "another text" if best["text"] else "a copy of a passage only" if found else ""}
            if found:
                texts = dict(groups)[found["group"]]
                pin, first, _, _ = texts.where(found["first"])
                row.update(group=found["group"], record=pin, first=first, last=first + found["last"] - found["first"],
                           words=found["words"], agrees=found["agrees"], any_agrees=agrees,
                           at=[first + i - found["first"] for i in found["places"]],
                           by_chosen_words=found["chosen"] >= T3.NEED,
                           own=found["group"] == "counted" and texts.work[texts.record(found["first"])] in (wa, wb))
                wants[found["group"]].add(pin)
            rows.append(row)
        written = {name: X.written_words(source, name, pins) for name, pins in wants.items() if pins}
        for row in rows:
            if row["known"]:
                row["text"] = text_of(written[row["group"]][row["record"]], row["first"], row["last"])
        out.json("local/lookup.json", rows)

        def yes(value):
            return "yes" if value else "no"

        out.csv("index/lookup.csv", ("id", "class", "known", "from", "group", "record", "first", "last", "words",
                                     "order agrees", "order agrees in some place", "four of the chosen words",
                                     "in a work of the two passages", "works, counted", "works, set aside",
                                     "works, third author", "close in the first passage", "close in the second passage"),
                [(r["id"], r["class"], yes(r["known"]), r["where"], r.get("group", ""), r.get("record", ""), r.get("first", ""),
                  r.get("last", ""), r.get("words", "")) + (tuple(yes(r[k]) for k in ("agrees", "any_agrees", "by_chosen_words", "own"))
                                                            if r["known"] else ("",) * 4)
                 + (r["works"]["counted"], r["works"]["aside"], r["works"]["third"])
                 + tuple(yes(x) for x in r["close in the passages"]) for r in rows])
        step = [r for r in rows if r["class"] == "in step"]
        result = {"in step": len(step), "known": sum(r["known"] for r in step),
                  "known, order agrees": sum(r["known"] and r["agrees"] for r in step),
                  "known only from a copy of a passage": sum(r["where"].startswith("a copy") for r in step),
                  "known only with neighbouring words": sum(r["known"] and not r["by_chosen_words"] for r in step),
                  "found nowhere here": sum(not r["known"] for r in step),
                  "of these, close together in both passages": sum(not r["known"] and all(r["close in the passages"]) for r in step),
                  "in no common order, found nowhere here": sum(not r["known"] for r in rows if r["class"] == "neither"),
                  "searched": {name: {"records": texts.records, "words": len(texts.form)} for name, texts in groups},
                  "records of the third author in the plan": X.EXPECT["third"]}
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


def book(run, source, args):
    """No stage. Test 1 on other books: each file is one work, each line a paragraph, and all count as one author.

    The registered tests must be scored first, and the result is kept in the run, so that this cannot serve to try
    things out unseen."""
    run.verify("score")
    run._same_program("score")
    texts = X.Texts([("OT " + Path(f).name, Path(f).name, X.label(args.language),
                      list(enumerate(Path(f).read_text(encoding="utf-8-sig").splitlines(), 1))) for f in args.texts])
    study = X.Study(texts)
    rows, counts = T.Order(study).run()
    result = T.order_result(T.votes(study, rows), name=("book",))
    shown = Z.dump({"files": {Path(f).name: Z.file_digest(f) for f in args.texts}, "words": len(texts.form),
                    "places": named(counts), "test 1": result, "test 1 in decimals": shown_result(result)})
    folder = run.folder / "books"
    folder.mkdir(exist_ok=True)
    n = 1
    while (folder / "{}.json".format(n)).exists():
        n += 1
    (folder / "{}.json".format(n)).write_text(shown, encoding="utf-8")
    run.log("book {} scored, {} files".format(n, len(args.texts)))
    run.say(shown.rstrip())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=STAGES + ("book",))
    parser.add_argument("--run", required=True, help="folder of this run, outside the repository")
    parser.add_argument("--collection", help="PI_browser/data/collection at the pinned commit")
    parser.add_argument("--fixture", help="invented texts, for tests only")
    parser.add_argument("--replies", help="folder with the readers' JSON files (stage places)")
    parser.add_argument("--texts", nargs="+", help="plain-text files (book only)")
    parser.add_argument("--language", default="Ara", help="Ara, Per or mixed (book only)")
    args = parser.parse_args(argv)
    if args.stage == "book" and not args.texts:
        parser.error("book needs --texts")
    try:
        source = None if args.stage in ("freeze", "places", "book") else X.Source(args.collection, args.fixture)
        globals()[args.stage](Z.Run(args.run), source, args)
    except X.Stop as error:
        print("Stopped: {}".format(error), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
