"""Find prespecified personal clues in the original editions without consulting their notes."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import unicodedata
import xml.etree.ElementTree as ET


EDITIONS = {
    "kitab-i-iqan": ("ed1016c0c08f005658192e6e4a9ea26d63428132b2fa5dbc6001421799c218a3", (1, 2)),
    "epistle-son-wolf": ("505f0e1e5508ca3cf18d9ff64fce2e8cf9d5694b0fc3310be96d0cd87b3b2eee", (1,)),
    "kitab-i-aqdas": ("5ce725c72ffa07947c725cdea956a178917e158bfd3d803bd1f667b353b8c80d", (5,)),
    "tablets-bahaullah": ("9b3d17b2647e96b765ec8ddff158ab6c719ef1557e8e7b4ef4f78b35892eea3b", range(1, 18)),
    "summons-lord-hosts": ("ce7e45be5161e22dd09516e413744b8e632033f0d0b986a5af60d866e6589a07", range(2, 9)),
}
BASE = "https://www.bahai.org/fa/library/authoritative-texts/bahaullah/"
KNOWN = {"208535515", "208535517", "208535519", "189132713", "891907653"}
LETTER_NAMES = (
    "الف باء تاء ثاء جيم حاء خاء دال ذال راء زاء زاي سين شين صاد ضاد طاء ظاء "
    "عين غين فاء قاف كاف لام ميم نون هاء واو ياء"
).split()
COMPONENTS = (
    "علي محمد حسين حسن احمد ابراهيم اسماعيل اسحاق موسي عيسي يوسف مهدي هادي "
    "رضا اكبر اصغر قاسم كاظم صادق باقر تقي نقي جواد جعفر كريم رحيم طاهر "
    "طاهره عباس حيدر صالح جمال جلال محمود امين نبيل عبدالوهاب عبدالرحيم "
    "عبدالكريم عبدالله عبدالبهاء عبدالرحمن فضل نصر"
).split()
GLYPHS = "ابتثجحخدذرزسشصضطظعغفقكلمنهوي"
SPELLINGS = "|".join(LETTER_NAMES + [s[:-1] for s in LETTER_NAMES if s.endswith("اء")])
SIGNS = rf"(?:ال)?(?:{SPELLINGS}|[{GLYPHS}])"
SIGIL = re.compile(rf"(?<!\w)(?:(?:يا|اي|حرف) ({SIGNS})|(الثاء|ثاء))(?!\w)")
OPENING = re.compile(rf"^(?:{SIGNS}) (?:و ?)?(?:{SIGNS})(?!\w)")
FIRST = re.compile(r"(?<!\w)(?:اول من [اآ]من|اول(?:ين)? (?:حرف|حروف) (?:ال)?حي|(?:ال)?حرف (?:ال)?اول (?:من )?(?:حروف )?(?:ال)?حي)(?!\w)")
LAST = re.compile(r"(?<!\w)(?:(?:اخر(?:ين)?|هجدهمين) (?:حرف|حروف) (?:ال)?حي|(?:ال)?حرف (?:ال)?اخر (?:من )?(?:حروف )?(?:ال)?حي)(?!\w)")
GENERIC = re.compile(r"(?<!\w)(?:حرف (?:از |من )?(?:حروف )?(?:ال)?حي|(?:حرفي|احد|يكي) (?:از |من )(?:حروف )?(?:ال)?حي)(?!\w)")
NAMES = "|".join(COMPONENTS)
COMPOUND = re.compile(rf"(?<!\w)({NAMES}) قبل (?:از )?(?:ال)?({NAMES})(?!\w)")
FOLD = str.maketrans("آأإٱیکىۀ", "اااايكيه")


def normalize(text):
    chars = []
    for char in unicodedata.normalize("NFKC", text).translate(FOLD):
        if unicodedata.category(char).startswith("M") or char in "ـ\u200c\u200d":
            continue
        chars.append(char if char.isalpha() and "ARABIC" in unicodedata.name(char, "") else " ")
    return " ".join("".join(chars).split())


def clues(text):
    spans = []
    for regex, label, person in ((FIRST, "first believer", "Mullá Ḥusayn"),
                                 (LAST, "last Letter", "Quddús"),
                                 (GENERIC, "unnumbered Letter", None)):
        for match in regex.finditer(text):
            if not any(a <= match.start() and match.end() <= b for a, b in spans):
                spans.append(match.span())
                yield match.start(), label, match.group(), person, None
    starts = set()
    for match in SIGIL.finditer(text):
        sign = (match[1] or match[2]).removeprefix("ال")
        person = "the Báb" if sign in {"ث", "ثا", "ثاء"} else None
        starts.add(match.start())
        yield match.start(), "alphabet letter", match.group(), person, None
    opening = OPENING.match(text)
    if opening and opening.start() not in starts:
        yield 0, "opening letter pair", opening.group(), None, None
    for match in COMPOUND.finditer(text):
        pair = [match[1], match[2]]
        person = "the Báb" if pair == ["علي", "محمد"] else None
        yield match.start(), "compound name", match.group(), person, pair


def masked_paragraphs(path, expected_hash, section_numbers):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected_hash:
        raise ValueError(f"Unrecognized edition: {path.name}")
    sections = ET.fromstring(data).find("{*}body")[0][1]
    for number in section_numbers:
        for paragraph in sections[number - 1].findall(".//{*}p"):
            anchor = next((a.get("id") for a in paragraph if a.get("class") == "sf"), None)
            # Use anchored scripture paragraphs, excluding display headings, verse numbers and notes.
            style = paragraph.get("class", "").split()
            if not anchor or any(s in style for s in ("kd", "md", "te", "c", "ub", "cd", "if")):
                continue
            chunks = [paragraph.text or ""]
            for child in paragraph:
                if child.tag.rsplit("}", 1)[-1] not in ("sup", "a"):
                    chunks.extend(child.itertext())
                chunks.append(child.tail or "")
            body = normalize("".join(chunks))
            if body:
                yield anchor, body


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("sources", type=Path, help="directory with one SLUG.xhtml per edition")
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    result = {"editions": {}, "predictions": []}
    for slug, (digest, sections) in EDITIONS.items():
        paragraphs = list(masked_paragraphs(args.sources / (slug + ".xhtml"), digest, sections))
        result["editions"][slug] = {"url": f"{BASE}{slug}/{slug}.xhtml",
                                    "sha256": digest, "paragraphs": len(paragraphs)}
        for anchor, body in paragraphs:
            for offset, label, cue, person, pair in sorted(clues(body)):
                result["predictions"].append(dict(work=slug, anchor=anchor, offset=offset,
                    cue=cue, kind=label, person=person, components=pair, previously_studied=anchor in KNOWN))
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
