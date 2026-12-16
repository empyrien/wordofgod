"""Fixed unit offsets for BB00075, with the Persian Bayán arithmetic control."""

import sys
from collections import Counter

from number_lookup import write
from stage import read
from tawhid import DIRECT, N, profile

TERMS = (
    "الله", "احد", "صمد", "لم يلد", "لم يولد", "ولم يكن له كفوا احد",
)
WRITTEN = (
    "الله", "احد", "الصمد", "لم يلد", "ولم يولد", "ولم يكن له كفوا احد",
)
HEADINGS = WRITTEN[:-1] + ("ولم يكون له كفوا احد",)
MARKERS = {
    "unit_of_collective_form": ("واحدصورتجامعه", "واحدالصورةالجامعة", "واحدالهيكل"),
    "al_bayan_and_95": ("خمسةوتسعين", "خمسهوتسعين", "نودوپنج"),
    "111_feminine": ("مائةواحديعشرة", "ماةواحديعشرة", "مائةاحديعشرة", "ماةاحديعشرة"),
}


def offsets(terms):
    amounts = [profile(t)[0] for t in terms]
    result = {}
    for step in (-1, 0, 1):
        for scope in ("once_for_all", "each_term"):
            adjusted = [i + step for i in amounts] if scope == "each_term" else amounts
            difference = [a - b for a, b in zip(adjusted, N)]
            result[f"{scope}:{step:+}"] = {
                "per_term_differences": difference,
                "per_term_absolute_error": sum(map(abs, difference)),
                "total_difference": sum(difference) + (step if scope == "once_for_all" else 0),
            }
    return {"terms": terms, "amounts": amounts, "offsets": result}


def run(cache):
    positions = {}
    hits = {kind: [] for kind in MARKERS}
    totals = Counter()
    for work, paragraph, text in read(cache):
        compact = "".join(text.split())
        totals[work[:2]] += 1
        if (work, paragraph) in {
            ("BB00001", 575), ("BB00001", 576), ("BB00067", 17)
        } or work == "BB00075" and paragraph in DIRECT:
            positions[work, paragraph] = compact
        for kind, strings in MARKERS.items():
            if kind == "al_bayan_and_95" and "البيان" not in compact:
                continue
            for term in strings:
                if term in compact:
                    hits[kind].append([work, paragraph, term])
    for paragraph, nums in DIRECT.items():
        assert all("".join(n.split()) in positions["BB00075", paragraph] for n in nums)
    assert "عددالبيانباواحدصورتجامعهعدداللهميگردد" in positions["BB00001", 575]
    assert "لله" in positions["BB00001", 576]
    assert "علي" in positions["BB00067", 17] and "اعلي" in positions["BB00067", 17]
    values = {word: profile(word)[0] for word in ("بيان", "البيان", "الله", "لله", "علي", "اعلي")}
    return {
        "paragraphs": totals,
        "reported": list(zip(DIRECT, N)),
        "bayan": {
            "inventory_reading": "الله",
            "after_second_adad_documented_variant": "لله",
            "word_values": values,
            "doubled_lam_in_lillah": values["لله"] + profile("ل")[0],
            "bayan_plus_unit": values["البيان"] + 1,
        },
        "commentary": {
            "interpretive_partition": offsets(TERMS),
            "uniform_written_units": offsets(WRITTEN),
            "with_pi_final_heading": offsets(HEADINGS),
        },
        "literal_marker_hits": hits,
    }


if __name__ == "__main__":
    write(run(sys.argv[1]), sys.argv[2])
