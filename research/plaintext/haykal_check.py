"""Run the two predictions fixed in haykal-protocol.md on Haykal paragraphs 1–71."""

import argparse
import hashlib
import html
import io
import json
from pathlib import Path
import re
import statistics
import sys

sys.dont_write_bytecode = True
import test_endings as pilot

HERE = Path(__file__).resolve().parent
SEED = 271191
COMPARISON_KEY = "يوسف"
NUMBERED = re.compile(
    r'<p\b[^>]*>\s*<a class="brl-pnum brl-transient brl-unnumbered">(\d+)</a>(.*?)</p>',
    re.S,
)


def source_endings(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("Haykal source differs from the edition recorded in transfer_results.json")
    paragraphs = NUMBERED.findall(data.decode("utf-8"))
    if [int(n) for n, _ in paragraphs] != list(range(1, 102)):
        raise ValueError("Expected Haykal paragraphs 1–101 in edition order")
    endings = []
    for _, fragment in paragraphs[:71]:
        body = re.sub(r"<sup\b[^>]*>.*?</sup>", "", fragment, flags=re.S)
        body = html.unescape(re.sub(r"<[^>]+>", "", body))
        endings.append(pilot.normalize(body)[-1])
    return "".join(endings)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--haykal", type=Path, required=True, help="official Arabic Haykal HTML page 3")
    parser.add_argument("--aqdas", type=Path, required=True, help="official Arabic Aqdas XHTML")
    args = parser.parse_args()
    transfer = json.loads((HERE.parent / "aqdas" / "transfer_results.json").read_text())
    source = source_endings(args.haykal, transfer["sha256"])
    aqdas_data = pilot.read_source("aqdas", args.aqdas)
    paragraphs = [pilot.normalize(p) for p in pilot.aqdas.paragraphs(io.BytesIO(aqdas_data))]
    model = pilot.transition_scores(paragraphs[:150])
    yusuf_shifts = [pilot.EASTERN.index(ch) for ch in COMPARISON_KEY]
    yusuf_tables = [str.maketrans(pilot.EASTERN, pilot.EASTERN[-s:] + pilot.EASTERN[:-s]) for s in yusuf_shifts]
    qayyum = pilot.keyed(source, pilot.DECODING)
    yusuf = pilot.keyed(source, yusuf_tables)
    qayyum_score = pilot.score(qayyum, model)
    yusuf_score = pilot.score(yusuf, model)

    qayyum_null = []
    difference_null = []
    for permuted in pilot.shuffled(source, pilot.TARGET_SHUFFLES, SEED):
        q_score = pilot.score(pilot.keyed(permuted, pilot.DECODING), model)
        y_score = pilot.score(pilot.keyed(permuted, yusuf_tables), model)
        qayyum_null.append(q_score)
        difference_null.append(q_score - y_score)
    tests = {
        "qayyum": pilot.comparison(qayyum_score, qayyum_null),
        "qayyum_minus_yusuf": pilot.comparison(qayyum_score - yusuf_score, difference_null),
    }
    for test, adjusted in zip(tests.values(), pilot.aqdas.holm([v["p_upper"] for v in tests.values()])):
        test["p_holm"] = adjusted

    controls = [{"paragraph": n, "bits_per_transition": pilot.score(text[:71], model)}
                for n, text in enumerate(paragraphs[150:], 151) if len(text) >= 71]
    saved = json.loads((HERE / "results.json").read_text())["positive_controls"]
    if [(c["paragraph"], c["bits_per_transition"]) for c in controls] != [
            (c["paragraph"], c["bits_per_transition"]) for c in saved]:
        raise ValueError("Held-out control scores differ from the published pilot")
    scores = [c["bits_per_transition"] for c in controls]
    aqdas_url, aqdas_hash = pilot.SOURCES["aqdas"]
    results = {
        "protocol_commit": "5a4a2934d9e8fa9033441de711f177d3e425ef7b",
        "sources": {"haykal": {"url": transfer["source"], "sha256": transfer["sha256"]},
                    "aqdas": {"url": aqdas_url, "sha256": aqdas_hash}},
        "target_paragraphs": [1, 71], "training_paragraphs": [1, 150],
        "seed": SEED, "paired_source_shuffles": pilot.TARGET_SHUFFLES,
        "source_letter_stream": source, "observed_transitions": len(source) - 1,
        "candidates": {
            "qayyum": {"key": pilot.KEY, "ordinal_shifts": pilot.KEY_SHIFTS, "stream": qayyum,
                       "bits_per_transition": qayyum_score},
            "yusuf": {"key": COMPARISON_KEY, "ordinal_shifts": yusuf_shifts, "stream": yusuf,
                      "bits_per_transition": yusuf_score},
        },
        "tests": tests, "control_count": len(controls),
        "control_min_median_max": [min(scores), statistics.median(scores), max(scores)],
        "controls": controls,
    }
    (HERE / "haykal_results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n",
                                               encoding="utf-8")
    print(json.dumps({k: results[k] for k in ("candidates", "tests", "control_min_median_max")},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
