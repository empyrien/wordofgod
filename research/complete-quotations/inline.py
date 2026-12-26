"""Proposed structural quotation screen for the prepared Arabic/Persian corpus.

No membership, recipient, catalogue or pairing information enters the parser.
The command defaults to development split 0; --split is explicit for replication.
Coordinates are zero-based flattened word offsets, with a half-open body.
"""
from collections import Counter, defaultdict
import argparse
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
import unicodedata

TRANSLATE = str.maketrans("کیىۀہەؤئأإآٱ", "كييهههوياااا")
ARABIC = re.compile(r"[^ء-غف-يپچژگ]")
REPORT = re.compile(r"(?:و|ف)?قوله")
STOP = re.compile(r"(?:و|ف)?انتهي(?:الخ)?")
# Conventional verbal honorifics only. The noun inventory constrains the
# following word so a name or arbitrary noun cannot be consumed as a suffix.
VERBS = set("عز جل عظم كبر تبارك جلت عظمت عم".split())
PRAISE = set(("جلاله كبريايه بيانه ذكره اجلاله اعزازه عظمته شانه بهايه ثنايه "
              "قوله مقامه امره برهانه نواله سلطانه اقتداره استقلاله احسانه "
              "كلمته اثاره").split())
QURAN = set(("القران الفرقان المصحف بالفرقان بالقران "
              "كالفرقان كالقران قران فرقان").split())


def letters(text):
    return ARABIC.sub("", unicodedata.normalize("NFKD", text).translate(TRANSLATE))


@dataclass(frozen=True)
class Token:
    paragraph: int
    word: int
    norm: str


@dataclass(frozen=True)
class Opening:
    cue: int
    start: int
    style: str
    quran: bool


def honorific_atom(words, pos):
    if pos == len(words):
        return None
    a = words[pos]
    b = words[pos+1] if pos+1 < len(words) else ""
    if a in VERBS and b in PRAISE:
        return pos+2
    if a in {"تعالي", "تبارك"}:
        return pos+1
    return None


def honorific(words, cue):
    """Longest sequence from a closed honorific grammar, then stop."""
    pos = cue + 1
    if pos >= len(words):
        return None

    # Bare paired verbs are conventional; bare verbs elsewhere are ambiguous.
    if words[pos:pos+3] in (["عز", "و", "جل"], ["جل", "و", "عز"]):
        end = pos + 3
    else:
        head = honorific_atom(words, pos)
        if head is None:
            return None
        end = head

    # Coordinate honorifics with a separate or prefixed conjunction.
    # Limit to three full honorific atoms; preserve all other words.
    for _ in range(2):
        if end == len(words):
            break
        if words[end] == "و":
            following = honorific_atom(words, end+1)
        elif words[end].startswith("و") and len(words[end]) > 1:
            # Work on a bounded copy; end coordinates remain unchanged.
            atom = [words[end][1:]] + list(words[end+1:end+2])
            result = honorific_atom(atom, 0)
            following = end+result if result else None
        else:
            following = None
        if following is None:
            break
        end = following
    return end


def openings(words):
    for i, word in enumerate(words):
        if not REPORT.fullmatch(word):
            continue
        end = honorific(words, i)
        if end is None:
            continue
        form = tuple(words[i+1:end])
        style = "weak" if form in {("تعالي",), ("تبارك",)} else "strong"
        explicit_quran = bool(set(words[max(0, i-8):i]) & QURAN)
        yield Opening(i, end, style, explicit_quran)


def boundaries(tokens):
    """Return one audit row for every conventional close and an open tail.

    The possible body begins after the first qualified opening since the
    previous close. Uncertain alternatives are listed, never resolved by scores.
    """
    words = [token.norm for token in tokens]
    starts = iter(openings(words))
    pending = next(starts, None)
    previous_end = 0
    for close in range(len(words)+1):
        if close < len(words) and not STOP.fullmatch(words[close]):
            continue
        terminal = close == len(words)
        found = []
        while pending is not None and pending.cue < close:
            found.append(pending)
            pending = next(starts, None)
        bare = [j for j in range(previous_end, close) if REPORT.fullmatch(words[j])
                and all(o.cue != j for o in found)]
        if terminal and not found and not bare:
            break

        if not found:
            status = "open_tail_unparsed" if terminal else "no_qualified_opening"
            yield dict(close=None if terminal else close, prior=previous_end,
                       status=status, bare_cues=bare, openings=[])
        else:
            first, *interior = found
            if terminal:
                status = "open_tail"
            elif first.start >= close:
                status = "empty"
            elif any(j < first.cue for j in bare):
                status = "unparsed_earlier_cue"
            elif first.quran and first.style == "weak":
                status = "possible_quran_outer"
            elif any(not (j.quran and j.style == "weak") for j in interior):
                status = "multiple_possible_outer"
            elif interior and tokens[interior[-1].cue].paragraph == tokens[close].paragraph:
                status = "nested_same_paragraph_close"
            else:
                status = "complete"

            if first.start < close:
                context_start = max(previous_end, first.cue-60)
                body_hash = sha256(" ".join(words[first.start:close]).encode()).hexdigest()
            else:
                context_start, body_hash = first.cue, None
            yield dict(close=None if terminal else close, prior=previous_end,
                       status=status, start=first.start, cue=first.cue,
                       style=first.style, context_start=context_start, context_end=first.cue,
                       legacy_context_start=max(previous_end, first.start-60), legacy_context_end=first.start,
                       nested_cues=[n.cue for n in interior],
                       bare_cues=bare, openings=[o.__dict__ for o in found],
                       body_sha256=body_hash, words=max(0, close-first.start))

        # A standalone ellipsis abbreviation may follow an otherwise signed
        # close. Do not make it part of the next description.
        previous_end = close+1
        if previous_end < len(words) and words[previous_end] == "الخ":
            previous_end += 1


def records(raw, split, control_pins=()):
    meta = {}
    with (raw/"records.tsv").open(encoding="utf-8-sig") as source:
        for line in source:
            pin, family, _, arm, _ = line.split(maxsplit=4)
            selected = arm == str(split) or pin in control_pins
            if selected and re.fullmatch(r"BH[0-9]+", pin):
                if pin in meta:
                    raise ValueError("Repeated record ID")
                meta[pin] = family
    content = defaultdict(dict)
    with (raw/"forms.tsv").open(encoding="utf-8-sig") as source:
        for line in source:
            pin = line.partition("\t")[0]
            if pin not in meta:
                continue
            pin, para, *forms = line.split()
            para = int(para)
            if para in content[pin]:
                raise ValueError("Repeated paragraph coordinate")
            content[pin][para] = [Token(para, i, letters(word)) for i, word in enumerate(forms, 1)]
    for pin in sorted(meta):
        paragraphs = content.get(pin, {})
        yield pin, meta[pin], [token for p in sorted(paragraphs) for token in paragraphs[p]]


def coordinates(tokens, i):
    if i is None or not 0 <= i < len(tokens):
        return None
    token = tokens[i]
    return [token.paragraph, token.word]


def self_test():
    def case(text):
        tokens = [Token(p, i, v) for p, line in enumerate(text.split("|"), 1)
                  for i, v in enumerate(line.split(), 1)]
        return list(boundaries(tokens))

    result = case("ذكر قوله تبارك و تعالي | هو العزيز يا س انتهي ذكر قوله تعالي نعم انتهي فلان")
    assert [x["status"] for x in result] == ["complete", "complete"]
    assert [x["words"] for x in result] == [4, 1]
    result = case("ذكر قوله عز بيانه و جل برهانه يا س في الفرقان قوله تعالي ا ب | ثم ان ض انتهي")
    assert result[0]["status"] == "complete" and len(result[0]["nested_cues"]) == 1
    assert case("قوله جل جلاله يا س في الفرقان قوله تعالي ا ب انتهي")[0]["status"] == "nested_same_paragraph_close"
    assert case("ذكر قوله في كتاب قوله تعالي ا انتهي")[0]["status"] == "unparsed_earlier_cue"
    assert case("في الفرقان قوله تعالي ا ب انتهي")[0]["status"] == "possible_quran_outer"
    assert case("قوله جل جلاله ا قوله عز بيانه ب انتهي")[0]["status"] == "multiple_possible_outer"
    assert case("قوله تعالي ا")[0]["status"] == "open_tail"
    assert case("ذكر انتهي منه")[0]["status"] == "no_qualified_opening"
    assert case("قوله تعالي بسم انتهيالخ موقع")[0]["words"] == 1
    assert case("قوله جل و عز بسم انتهي الخ قوله جل بيانه بسم انتهي")[1]["prior"] == 7
    assert case("قوله تبارك وتعالي هو انتهي")[0]["words"] == 1


def run(raw, out, split, control_pins):
    self_test()
    count = Counter()
    status_by_pin = defaultdict(Counter)
    families = set()
    with out.open("x", encoding="utf8") as sink:
        for pin, family, tokens in records(raw, split, control_pins):
            control = pin in control_pins
            if not control:
                count["dev_records"] += 1
                count["dev_with_text"] += bool(tokens)
            for row in boundaries(tokens):
                close = row["close"]
                row["stop_form"] = None if close is None else tokens[close].norm
                row["stop_inline"] = bool(close is not None and close+1 < len(tokens)
                                          and tokens[close+1].paragraph == tokens[close].paragraph)
                for field in ("cue", "start", "close"):
                    row[field+"_coord"] = coordinates(tokens, row.get(field))
                if not control:
                    count[row["status"]] += 1
                    if row["status"] == "complete":
                        count["under60"] += row["words"] < 60
                        count["under30"] += row["words"] < 30
                        count["has_nested"] += bool(row["nested_cues"])
                        count["inline_open"] += tokens[row["cue"]].paragraph == tokens[row["start"]].paragraph
                        c = row["close"]
                        count["inline_close"] += c+1 < len(tokens) and tokens[c+1].paragraph == tokens[c].paragraph
                        count["host_edge"] += row["cue"] < 30 or len(tokens)-c-1 < 30
                    status_by_pin[pin][row["status"]] += 1
                    if row["status"] == "complete":
                        families.add(family)
                print(json.dumps(dict(pin=pin, family=family, **row), ensure_ascii=False), file=sink)
    print(json.dumps(dict(count, complete_hosts=sum(v["complete"] > 0 for v in status_by_pin.values()),
                          complete_families=len(families),
                          multispan_hosts=sum(v["complete"] >= 2 for v in status_by_pin.values())), indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("raw", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--split", type=int, default=0, choices=range(4))
    parser.add_argument("--control", action="append", default=[], metavar="PIN",
                        help="Known positive control, omitted from dev aggregates")
    args = parser.parse_args()
    run(args.raw, args.out, args.split, args.control)


if __name__ == "__main__":
    main()
