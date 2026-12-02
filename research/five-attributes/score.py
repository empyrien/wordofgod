"""Compare the five attributed names using saved HTML from the cited editions."""

import argparse
from hashlib import sha256
from html import unescape
from itertools import permutations
import json
from pathlib import Path
import re
import unicodedata


NAMES = ("عادل", "فاضل", "سلطان", "عالم", "قادر")
PAIR = NAMES[:2]
EARLIER_DATA = Path(__file__).resolve().parents[1] / "sequence-echo" / "invocations.json"
ARABIC_FORMS = str.maketrans("أإآٱىیک", "ااااييك")


def normalize(text):
    bare = unicodedata.normalize("NFKC", text).translate(ARABIC_FORMS)
    bare = "".join(c for c in bare if not unicodedata.combining(c) and c != "ـ")
    return " ".join(re.findall(r"[ء-ي]+", bare))


def text_only(fragment):
    return unescape(re.sub(r"<[^>]*>", " ", fragment))


def hits(rows, section_key, anchor_key=None):
    results = []
    for number, names, anchor in rows:
        for position, name in enumerate(names, 1):
            if name in NAMES:
                hit = {section_key: number, "slot": position, "name": name}
                if anchor_key:
                    hit[anchor_key] = anchor
                results.append(hit)
    return results


def official_prayer(html):
    records = re.findall(r'<a class="brl-location" id="(\d+)"></a>(.*?)</p>', html, re.S)
    start = next(i for i, (anchor, _) in enumerate(records) if anchor == "115631131")
    rows = []
    all_exact_words = []
    for anchor, fragment in records[start:]:
        text = normalize(text_only(fragment))
        for name in text.split():
            if name in NAMES:
                all_exact_words.append({"anchor": anchor, "word": name})
        prefix, refrain, _ = text.partition("انت الكافي")
        if prefix.startswith("بك يا ") and refrain:
            names = prefix.split("بك يا ")[1:]
            if len(names) == 3:
                rows.append((len(rows) + 1, [name.strip() for name in names], anchor))
    if len(rows) != 38:
        raise ValueError(f"Expected 38 triplets, found {len(rows)}")
    return {"triplets": len(rows), "hits": hits(rows, "invocation", "anchor"),
            "whole_prayer_exact_word_hits": all_exact_words}


def jawshan(html, alternate=False):
    if alternate:
        sections = re.split(r"\(\s*(\d+)\s*\)", text_only(html))[1:]
        records = zip(sections[::2], sections[1::2])
    else:
        records = re.findall(r'<span class="ayah-num">(\d+)</span>(.*?)(?:<br[^>]*>|</p>)',
                             html, re.S)
    rows = []
    phrase_heads = []
    for number, fragment in records:
        text = normalize(text_only(fragment))
        body = text.split("سبحانك يا لا اله", 1)[0]
        addresses = [phrase.strip() for phrase in body.split(" يا ")[1:]]
        if body.startswith("يا "):
            addresses = [body[3:].split(" يا ", 1)[0], *addresses]
        if not addresses:
            raise ValueError(f"No invocations in Jawshan section {number}")
        rows.append((int(number), addresses, None))
        for position, phrase in enumerate(addresses, 1):
            words = phrase.split()
            if len(words) > 1 and words[0] in NAMES:
                phrase_heads.append({"section": int(number), "slot": position,
                                     "name": words[0], "phrase": phrase})
    if [number for number, _, _ in rows] != list(range(1, 101)):
        raise ValueError("Expected Jawshan sections 1 through 100")
    return {"sections": len(rows), "hits": hits(rows, "section"), "phrase_heads": phrase_heads}


def rotations(sequence):
    return {sequence[index:] + sequence[:index] for index in range(len(sequence))}


def order_result(records):
    order = tuple(record["name"] for record in records)
    return {"order": order, "matches_linear": order == NAMES, "matches_any_rotation": order in rotations(NAMES)}


def nulls():
    all_orders = list(permutations(NAMES))
    pair_fixed = list(permutations((PAIR, *((name,) for name in NAMES[2:]))))
    flattened = [tuple(name for block in order for name in block) for order in pair_fixed]
    return {
        label: {"total": len(orders), "linear": sum(order == NAMES for order in orders),
                "rotation": sum(order in rotations(NAMES) for order in orders)}
        for label, orders in [("fair_five", all_orders), ("pair_as_ordered_block", flattened)]
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("official", type=Path)
    parser.add_argument("jawshan", type=Path)
    parser.add_argument("jawshan_alt", type=Path)
    args = parser.parse_args()
    catalogued = json.loads(EARLIER_DATA.read_text(encoding="utf-8"))
    official = official_prayer(args.official.read_text(encoding="utf-8"))
    prayers = {"official": official}
    for key in ("utterance", "tasbih"):
        rows = [(i, [normalize(name) for name in row], None)
                for i, row in enumerate(catalogued[key], 1)]
        prayers[key] = {"triplets": len(rows), "hits": hits(rows, "invocation")}
    controls = {"sadaat": jawshan(args.jawshan.read_text(encoding="utf-8")),
                "islam4u": jawshan(args.jawshan_alt.read_text(encoding="utf-8"), alternate=True)}
    for dataset in [*prayers.values(), *controls.values()]:
        dataset.update(order_result(dataset["hits"]))
    result = {"source_names": NAMES, "prayer_editions": prayers, "jawshan_editions": controls,
              "uniform_reference_orders": nulls(),
              "source_sha256": {key: sha256(path.read_bytes()).hexdigest()
                                for key, path in vars(args).items()}}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
