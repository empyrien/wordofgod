"""Independent recount. Give a local collection and an output folder for private review extracts."""

import csv
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations
import json
from math import comb
from pathlib import Path
import sys

sys.dont_write_bytecode = True
RESEARCH = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RESEARCH / "partial-inventory"))
from inventory import normalize, paragraphs, records  # noqa: E402

COLLECTION = Path(sys.argv[1])
OUTPUT = Path(sys.argv[2])
OUTPUT.mkdir(parents=True, exist_ok=True)
REALMS = ("لاهوت", "جبروت", "ملكوت", "ناسوت")
MOON = ("افتاب", "شمس", "بدر", "نجم")
SEED = ("افتاب", "شمس", "بذر", "نجم")
FOLLOW = ("تابان", "رخشان", "سطعان", "لمعان")
DISCOVERY = "BH00648"


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return {row["pin"]: row for row in csv.DictReader(stream)}


def build_forms(nouns):
    prefixes = ("", "ال", "ب", "بال", "ك", "كال", "ل", "لل")
    return {
        conjunction + prefix + noun: noun
        for conjunction in ("", "و", "ف")
        for prefix in prefixes
        for noun in nouns
    }


REALM_FORMS = build_forms(REALMS)
IMAGE_FORMS = build_forms(("افتاب", "شمس", "بدر", "بذر", "نجم"))


def examine(pin, family, language, paragraph_number, words):
    marks = [
        (index, REALM_FORMS[word])
        for index, word in enumerate(words)
        if word in REALM_FORMS
    ]
    for start in range(len(marks) - 3):
        window = marks[start : start + 4]
        order = tuple(realm for _, realm in window)
        if len(set(order)) != 4 or window[-1][0] - window[0][0] >= 80:
            continue
        slots = []
        for mark_index, (index, realm) in enumerate(window, start):
            previous = marks[mark_index - 1][0] if mark_index else -1
            lower = max(0, index - 12, previous + 1)
            for candidate in range(index - 1, lower - 1, -1):
                if words[candidate] in IMAGE_FORMS:
                    image_position, image = candidate + 1, IMAGE_FORMS[words[candidate]]
                    break
            else:
                image_position, image = None, None
            slots.append(
                dict(
                    realm=realm,
                    position=index + 1,
                    token=words[index],
                    image=image,
                    image_position=image_position,
                    image_token=words[image_position - 1] if image_position else None,
                    following=words[index + 1] if index + 1 < len(words) else None,
                    previous_realm_position=previous + 1 if previous >= 0 else None,
                )
            )
        lower = max(0, window[0][0] - 12)
        yield dict(
            pin=pin,
            author=pin[:2],
            family=family,
            language=language,
            paragraph=paragraph_number,
            order=order,
            slots=slots,
            context_start=lower + 1,
            context=words[lower : window[-1][0] + 8],
        )


def counts(rows):
    return {
        author: [
            sum(row["order"] == REALMS for row in rows if row["author"] == author),
            sum(row["author"] == author for row in rows),
        ]
        for author in ("BH", "BB")
    }


def fisher(count):
    a, n = count["BH"]
    b, m = count["BB"]
    successes = a + b
    return sum(
        comb(n, k) * comb(m, successes - k) for k in range(a, min(n, successes) + 1)
    ) / comb(n + m, successes)


def order_report(rows):
    count = counts(rows)
    return dict(
        counts=count,
        p=fisher(count),
        orders={
            author: {
                " ".join(order): total
                for order, total in Counter(
                    row["order"] for row in rows if row["author"] == author
                ).most_common()
            }
            for author in count
        },
    )


def image_report(rows):
    image_pairs = Counter(
        (slot["realm"], slot["image"]) for row in rows for slot in row["slots"]
    )
    histograms = {}
    exact = {}
    for key, column, expected in (
        ("moon", "image", MOON),
        ("seed", "image", SEED),
        ("following", "following", FOLLOW),
    ):
        mapping = dict(zip(REALMS, expected))
        scores = [
            (sum(slot[column] == mapping[slot["realm"]] for slot in row["slots"]), row)
            for row in rows
        ]
        histograms[key] = dict(sorted(Counter(score for score, _ in scores).items()))
        exact[key] = [row for score, row in scores if score == 4]
    assignments = {}
    for alternative, images in (("moon", MOON), ("seed", SEED)):
        assignments[alternative] = {
            " ".join(assignment): sum(
                image_pairs[realm, image] for realm, image in zip(REALMS, assignment)
            )
            for assignment in permutations(images)
        }
    return dict(
        histograms=histograms,
        exact=exact,
        assignments=assignments,
        observed_pairs={
            realm: {
                image or "(none)": count
                for (r, image), count in image_pairs.items()
                if r == realm
            }
            for realm in REALMS
        },
    )


def family_any_hit(rows, arabic=False):
    grouped = defaultdict(list)
    for row in rows:
        if not arabic or row["language"] == "Ara":
            grouped[row["family"], row["author"]].append(row)
    return [
        next((row for row in options if row["order"] == REALMS), options[0])
        for options in grouped.values()
    ]


def main():
    components = read_csv(RESEARCH / "text-families" / "components.csv")
    coverage = read_csv(RESEARCH / "partial-inventory" / "coverage.csv")
    family_for = {pin: item["main"] for pin, item in components.items()}
    discovery_family = family_for[DISCOVERY]
    reps = {}
    for pin, family in sorted(family_for.items()):
        if family != discovery_family:
            reps.setdefault((family, pin[:2]), pin)
    representatives = set(reps.values())
    first = []
    corpus_windows = []
    discovery_windows = []
    pins = set()
    for pin, catalog, raw in records(COLLECTION):
        pins.add(pin)
        meta = coverage[pin]
        language = meta["catalogue_language"]
        assert (
            sha256(raw).hexdigest() == meta["original_sha256"]
            and language == catalog["Language"].strip()
        ), pin
        family = family_for[pin]
        windows = []
        for number, paragraph in enumerate(paragraphs(raw), 1):
            words = normalize(paragraph).split()
            windows.extend(examine(pin, family, language, number, words))
        if family == discovery_family:
            discovery_windows.extend(windows)
            continue
        if windows and pin in representatives:
            first.append(windows[0])
        corpus_windows.extend(windows)
    assert pins == set(components) == set(coverage)
    first.sort(key=lambda row: row["pin"])
    corpus_windows.sort(
        key=lambda row: (row["pin"], row["paragraph"], row["slots"][0]["position"])
    )
    arabic = [row for row in first if row["language"] == "Ara"]
    by_pin = Counter(
        row["pin"] for row in corpus_windows if row["pin"] in representatives
    )
    prolific = by_pin.most_common()
    well_sampled = prolific[0][0]
    reuse = defaultdict(set)
    for row in first:
        context = row["context"]
        for index in range(len(context) - 6):
            reuse[" ".join(context[index : index + 7])].add(row["pin"])
    shared_sevens = {
        phrase: sorted(pins) for phrase, pins in reuse.items() if len(pins) >= 2
    }
    summary = dict(
        discovery_family=discovery_family,
        discovery_windows=discovery_windows,
        corpus_records=len(pins),
        representatives=len(representatives),
        first=order_report(first),
        arabic_first=order_report(arabic),
        pooled=order_report(
            [row for row in corpus_windows if row["pin"] in representatives]
        ),
        pooled_excluding_top=order_report(
            [
                row
                for row in corpus_windows
                if row["pin"] in representatives and row["pin"] != well_sampled
            ]
        ),
        family_any_hit=order_report(family_any_hit(corpus_windows)),
        arabic_family_any_hit=order_report(family_any_hit(corpus_windows, arabic=True)),
        prolific=prolific,
        first_excluding_top=order_report(
            [row for row in first if row["pin"] != well_sampled]
        ),
        arabic_first_excluding_top=order_report(
            [row for row in arabic if row["pin"] != well_sampled]
        ),
        leave_one_out={
            row["pin"]: {
                "all": fisher(
                    counts([other for other in first if other["pin"] != row["pin"]])
                ),
                "arabic": fisher(
                    counts([other for other in arabic if other["pin"] != row["pin"]])
                ),
            }
            for row in first
        },
        images=image_report(first),
        all_windows_images=image_report(corpus_windows),
        shared_sevens=shared_sevens,
    )
    for filename, data in (
        ("summary.json", summary),
        ("first.json", first),
        ("all-windows.json", corpus_windows),
    ):
        (OUTPUT / filename).write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()
