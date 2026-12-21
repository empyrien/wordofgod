"""Locate the forty/eight operands and arithmetic cues in the pinned corpus."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import groupby
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
for directory in ("from-alif-to-ha", "middle-zero"):
    sys.path.insert(0, str(HERE.parent / directory))

from letters import GROUPS, NOUN, WEAK, normalized, units  # noqa: E402
from zero_scan import (  # noqa: E402
    AR_FA_UNITS,
    LARGER,
    PREFIX,
    TENS,
    digit_script,
    joined_after,
    joined_before,
    numbered_texts,
)

LIMITS = (64, 256)
CHANNELS = ("multiplication", "repetition", "product")
PANELS = ("BB", "BH", "AB", "SA", "SK")
POSITION_FIELDS = ("pin", "family", "omitted_from_main", "p", "start", "end_p", "end")
NUMBER_FORMS = {
    "ar320": r"(?:ثلا?ث[هةت]? *م(?:ائ|اي|ئ|ي|ا)[هةت]? *و *عشر[يو]ن|عشر[يو]ن *و *ثلا?ث[هةت]? *م(?:ائ|اي|ئ|ي|ا)[هةت]?)",
    "fa320": r"(?:سيصد|سه *صد) *و *بيست",
    "ar40": r"اربع[يو]ن",
    "fa40": r"چهل",
    "ar8": r"ثمان(?:[يةهت]|ي[ةهتا])?",
    "fa8": r"هشت",
}
NEIGHBOR = {
    kind: re.compile(PREFIX + "(?:" + pattern.pattern + ")")
    for kind, pattern in (("larger", LARGER), ("tens", TENS), ("unit", AR_FA_UNITS))
}
NUMBER_WORDS = re.compile(
    r"(?<!\S)"
    + PREFIX
    + "(?:"
    + "|".join(f"(?P<{key}>{pattern})" for key, pattern in NUMBER_FORMS.items())
    + r")(?!\S)"
)
OPERATIONS = {
    "multiplication": re.compile(
        PREFIX
        + r"(?:ضرب|مضروب|اضرب|يضرب|تضرب|نضرب|ضربت|ضربنا|ضربوا)"
        + r"(?:[هة]|هم|ها|ه[منا]|كم|ي|نا|ان|ين|ات|ون)?$"
    ),
    "repetition": re.compile(
        PREFIX
        + r"(?:تكرار|تكرير|كرر|تكرر|يكرر|مكرر|تثنيه?|تضعيف|اضعاف|ضعف|"
        + r"ضعفين|ضعفان|ضاعف|يضاعف|مضاعف|مرتين|مرتان|مرات|"
        + r"دفعتين|دفعتان|دوبار|دومرتبه|دوبرابر|برابر|چندبرابر|چندباره)"
        + r"(?:[هة]|ها|هم|ه[منا]|نا|ي|ش|د|ات)?$"
    ),
    "addition": re.compile(
        PREFIX
        + r"(?:جمع|مجموع|يجمع|تجمع|اجمع|اضاف[هةت]?|زياد[هةت]|ضم|انضمام|افزودن|افزوده)"
        + r"(?:[هة]|ها|هم|ه[منا]|نا|ي|ش|د|ات)?$"
    ),
}
JOINT = re.compile(PREFIX + "حم$")
GLYPH = re.compile(r"[وف]?([مح])$")
GLYPH_ROLE = {"م": "forty", "ح": "eight"}
VALUES = {40: "forty", 8: "eight", 320: "product"}
INLINE_TIMES = {"في", "در", "بفي", "وبفي", "ضربدر", "بضربدر", "درهمضرب"}
TIMES_SYMBOL = re.compile(r"×|(?<=\d)\s*[*xX]\s*(?=\d)")
CONTEXT_COLUMNS = (
    "forty",
    "eight",
    "multiplication",
    "repetition",
    "product",
    "addition",
)


@dataclass(frozen=True, order=True)
class Hit:
    start: int
    end: int
    kind: str
    form: str
    text: str
    compound: bool = False


def numeric_hits(words, digits):
    for n in digits:
        if n.n in VALUES:
            yield Hit(n.begin, n.end, VALUES[n.n], digit_script(n.literal), n.literal)

    if not any(
        part in word
        for word in words
        for part in ("اربع", "چهل", "ثمان", "هشت", "ثلا", "ثلث", "سيصد", "سه")
    ):
        return
    # Iterate groups of non-space spans once so a joined number keeps both
    # endpoint coordinates when it occupies two or more normalized words.
    text = " ".join(words)
    offsets = []
    pos = 0
    for word in words:
        offsets.append(pos)
        pos += len(word) + 1
    for match in NUMBER_WORDS.finditer(text):
        a = bisect_right(offsets, match.start()) - 1
        b = bisect_right(offsets, match.end() - 1) - 1
        key = match.lastgroup
        n = int(key[2:])
        before = joined_before(words, a)
        after = joined_after(words, b)
        following = words[b + 1] if b + 1 < len(words) else ""
        compound = bool(
            NEIGHBOR["larger"].fullmatch(before)
            or NEIGHBOR["larger"].fullmatch(after)
            or (
                n != 320
                and (
                    NEIGHBOR["tens"].fullmatch(before)
                    or NEIGHBOR["tens"].fullmatch(after)
                )
            )
            or (
                n == 40
                and (
                    NEIGHBOR["unit"].fullmatch(before)
                    or NEIGHBOR["unit"].fullmatch(after)
                )
            )
            or (n == 8 and following in ("عشر", "عشرة", "عشره", "صد", "هزار"))
        )
        yield Hit(a, b, VALUES[n], key[:2], match[0], compound)


@lru_cache(maxsize=200000)
def classify(word):
    items = []
    tag = NOUN.get(word)
    if tag in ("M", "H"):
        items.append(
            (
                "forty" if tag == "M" else "eight",
                "weak_letter_name" if word in WEAK else "letter_name",
            )
        )
    elif match := GLYPH.fullmatch(word):
        items.append((GLYPH_ROLE[match[1]], "glyph"))
    elif JOINT.fullmatch(word):
        items.append(("joined", "joined_letters"))
    for kind, rule in OPERATIONS.items():
        if rule.fullmatch(word):
            items.append((kind, "word"))
    return tuple(items)


def find_hits(words, at, digits, source_rows=()):
    hits = list(numeric_hits(words, digits))
    for i, word in enumerate(words):
        for kind, form in classify(word):
            hits.append(Hit(i, i, kind, form, word))

    ends = defaultdict(list)
    begins = defaultdict(list)
    for hit in hits:
        if hit.kind in ("forty", "eight") and not hit.compound:
            ends[hit.end].append(hit)
            begins[hit.start].append(hit)
    for i in range(1, len(words) - 1):
        if words[i] not in INLINE_TIMES:
            continue
        right = i + 1
        for optional in ({"عدد", "حرف"}, {"ال"}):
            if right < len(words) and words[right] in optional:
                right += 1
        if right == len(words) or at[i - 1][0] != at[right][0]:
            continue
        if any(a.kind != b.kind for a in ends[i - 1] for b in begins[right]):
            hits.append(Hit(i, i, "multiplication", "between_operands", words[i]))
    offsets = {}
    for i, (paragraph, token) in enumerate(at):
        if token == 1:
            offsets[paragraph] = i
    for paragraph, text in source_rows:
        for match in TIMES_SYMBOL.finditer(text):
            if paragraph not in offsets:
                continue
            right = offsets[paragraph] + len(normalized(text[: match.start()]).split())
            if not (0 < right < len(at)) or at[right - 1][0] != at[right][0]:
                continue
            if any(a.kind != b.kind for a in ends[right - 1] for b in begins[right]):
                hits.append(
                    Hit(
                        right - 1,
                        right,
                        "multiplication",
                        "written_sign",
                        match[0].strip(),
                    )
                )
    return sorted(hits)


def intervals(hits, channel):
    """Yield every inclusion-minimal cover of both operands and this cue."""
    required = {"forty", "eight", channel}
    best = {kind: -1 for kind in required}
    previous_start = -1
    for end, ending in groupby(sorted(hits, key=lambda h: h.end), key=lambda h: h.end):
        for h in ending:
            kinds = ("forty", "eight") if h.kind == "joined" else (h.kind,)
            for kind in kinds:
                if kind in required:
                    best[kind] = max(best[kind], h.start)
        start = min(best.values())
        if start > previous_start:
            previous_start = start
            if end - start < LIMITS[-1]:
                yield start, end


def source_link(pin, paragraph):
    if pin[:2] in ("BB", "BH", "AB"):
        return f"https://portlandiator.github.io/PI_browser/?id={pin}&paragraph={paragraph}&lang=original"
    issue = (
        f"shaykh-ahmad-al-ahsai-books-{pin[2:]}"
        if pin[:2] == "SA"
        else f"sayyid-kazim-rashti-{pin[2:]}"
    )
    return f"https://oceanoflights.org/{issue}-ar/"


def position(at, index):
    p, token = at[index]
    return f"{p}.{token}"


def provenance(pin, at, start, end):
    p, pos = at[start]
    end_p, end_pos = at[end]
    family = GROUPS[pin]["main"] if pin in GROUPS else pin
    return dict(
        pin=pin,
        family=family,
        omitted_from_main=int(pin != family),
        p=p,
        start=pos,
        end_p=end_p,
        end=end_pos,
    )


def ledger(hit, at):
    position_text = position(at, hit.start)
    if hit.start != hit.end:
        position_text += "-" + position(at, hit.end)
    qualifier = hit.form + (";possible_compound" if hit.compound else "")
    return f"{position_text} {hit.text} [{qualifier}]"


def overlap_groups(rows):
    group = 0
    last = -1
    for start, end, channel in rows:
        if start > last:
            group += 1
        last = max(last, end)
        yield (start, end, channel), group


def candidates(pin, hits, at):
    starts = [hit.start for hit in hits]
    grouping = sorted(
        (a, b, channel) for channel in CHANNELS for a, b in intervals(hits, channel)
    )
    primary_groups = dict(
        overlap_groups(row for row in grouping if row[1] - row[0] < LIMITS[0])
    )
    for (a, b, channel), group in overlap_groups(grouping):
        used = defaultdict(list)
        for hit in hits[bisect_left(starts, a) : bisect_right(starts, b)]:
            if hit.end > b:
                continue
            for kind in ("forty", "eight") if hit.kind == "joined" else (hit.kind,):
                used[kind].append(ledger(hit, at))
        yield {
            **provenance(pin, at, a, b),
            "overlap_group_256": group,
            "overlap_group_64": primary_groups.get((a, b, channel), ""),
            "width": b - a + 1,
            "primary_64": int(b - a < LIMITS[0]),
            "channel": channel,
            **{kind: " | ".join(used[kind]) for kind in CONTEXT_COLUMNS},
            "source": source_link(pin, at[a][0]),
        }


def summary(corpus, rows, products):
    out = {}
    for panel in PANELS:
        counts = dict(corpus[panel])
        p_rows = [r for r in rows if r["pin"].startswith(panel)]
        p_products = [r for r in products if r["pin"].startswith(panel)]
        counts["standalone_320_forms"] = dict(Counter(r["form"] for r in p_products))
        counts["standalone_320_possible_compounds"] = sum(
            r["possible_compound"] for r in p_products
        )
        for limit in LIMITS:
            limited = [r for r in p_rows if r["width"] <= limit]
            limits = {}
            for channel in (*CHANNELS, "any"):
                selected = [r for r in limited if channel in (r["channel"], "any")]
                limits[channel] = {
                    "windows": len(selected),
                    "records": len({r["pin"] for r in selected}),
                    "groups": len(
                        {(r["pin"], r[f"overlap_group_{limit}"]) for r in selected}
                    ),
                }
            counts[str(limit)] = limits
        out[panel] = counts
    return out


def run(base, school, out):
    from inclusion import write
    from turns import save

    corpus = defaultdict(Counter)
    rows, products = [], []
    seen = set()
    for source_pin, source_rows in units(base, school):
        pin, words, at, digits = next(numbered_texts(((source_pin, source_rows),)))
        assert pin not in seen, pin
        seen.add(pin)
        hit_list = find_hits(words, at, digits, source_rows)
        panel = pin[:2]
        corpus[panel].update(records=1, tokens=len(words))
        rows.extend(candidates(pin, hit_list, at))
        for h in hit_list:
            if h.kind == "product":
                products.append(
                    {
                        **provenance(pin, at, h.start, h.end),
                        "form": h.form,
                        "text": h.text,
                        "possible_compound": int(h.compound),
                        "source": source_link(pin, at[h.start][0]),
                    }
                )
    assert GROUPS.keys() <= seen
    rows.sort(
        key=lambda r: tuple(
            r[key] for key in ("pin", "p", "start", "end_p", "end", "channel")
        )
    )
    products.sort(
        key=lambda r: tuple(r[key] for key in ("pin", "p", "start", "end_p", "end"))
    )
    write(
        out / "operands.csv",
        rows,
        (
            *POSITION_FIELDS,
            "overlap_group_256",
            "overlap_group_64",
            "width",
            "primary_64",
            "channel",
            *CONTEXT_COLUMNS,
            "source",
        ),
    )
    write(
        out / "operands-320.csv",
        products,
        (*POSITION_FIELDS, "form", "text", "possible_compound", "source"),
    )
    save(out / "operands-counts.json", summary(corpus, rows, products))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("school", type=Path)
    args = parser.parse_args()
    run(args.collection, args.school, HERE)
