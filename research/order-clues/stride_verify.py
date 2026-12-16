"""Replay the stride-seven analyses and check held reader data."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
from time import perf_counter


HERE = Path(__file__).resolve().parent


def load(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def equal(got, expected, label):
    if got != expected:
        raise ValueError(f"{label}: expected {expected!r}, got {got!r}")


def run_stage(root, script, *args):
    start = perf_counter()
    run(
        [sys.executable, "-B", str(HERE / (script + ".py")), *map(str, args)],
        check=True,
        cwd=root,
    )
    print(f"{script} passed in {perf_counter() - start:.2f}s", flush=True)


def replay(root, local, ab, hwp):
    def check(script, name, *args):
        target = root / name
        run_stage(root, script, *args, target)
        equal(digest(target), digest(HERE / name), name)
        print(f"byte match {name} {digest(target)}", flush=True)
        return target

    engine = root / "engine"
    plants = root / "plants"
    packet = root / "packet"
    edges = root / "edges"
    ratings = HERE / "stride-ratings.json"
    run_stage(root, "stride_engine", local, ab, engine)
    scores = check("stride_rank", "stride-scores.json", engine)
    controls = check(
        "stride_controls",
        "stride-controls.json",
        local,
        ab,
        engine,
        HERE / "stride-authored.tsv",
        plants,
    )
    pages = check("stride_packet", "stride-packet.json", local, ab, scores, packet)
    run_stage(root, "stride_rates", "--check", packet, pages, ratings)
    audit = check("stride_audit", "stride-audit.json", local, ab, ratings, controls, plants, hwp)
    edges_report = check("edges", "edges-packet.json", local, ratings, edges)
    run_stage(root, "edges", "--check", edges, edges_report, HERE / "edges-ratings.json")
    word_pairs = check("word_pairs", "word-pairs.json", local, ab)
    check_arithmetic(scores, controls, audit, word_pairs, hwp)


def check_arithmetic(scores, controls, audit, word_pairs, hwp):
    score_report = load(scores)
    for label, screen in score_report["screens"].items():
        rows = {r[0]: r for r in screen["route_maxima"]}
        original = rows[0]
        equal(screen["original"], original, label)
        alternatives = [rows[i] for i in range(1, 129) if i in rows]
        equal(sum(r[4] >= original[4] for r in alternatives), screen["alternative_max_ge"], label)
        equal(
            sum(r[8] for r in alternatives), screen["all_families"]["paired_comparisons"], label
        )
        equal(sum(r[9] for r in alternatives), screen["all_families"]["ge"], label)

    comparisons = defaultdict(dict)
    plant = load(controls)
    for label, summary in plant["summary"].items():
        language, origin, change = label.split("/")
        group = [
            row
            for row in plant["rows"]
            if language in ("all", row["language"])
            and origin in ("all", "source" if row["kind"] == "source" else "new")
            and row["change"] == change
        ]
        for mode, filters in summary.items():
            for filter_name, expected in filters.items():
                totals = Counter()
                for row in group:
                    pick = row["picks"][mode][filter_name]
                    flags = {
                        "trials": True,
                        "candidate_eligible": pick.get("gold_eligible", False),
                        "exact": pick.get("exact", False),
                        "exact_unique": pick.get("exact", False) and pick.get("ties") == 1,
                        "truth_top": pick.get("truth_top", False),
                        "at_least_8": pick.get("overlap", 0) >= 8,
                        "beats_all_originals": (pick.get("background") or {}).get("records_ge")
                        == 0,
                    }
                    totals.update({name: int(flag) for name, flag in flags.items()})
                equal(dict(totals), expected, f"{label}/{mode}/{filter_name}")
    for row in plant["rows"]:
        comparisons[row["id"]][row["change"]] = row["picks"]["straight"]["raw"].get(
            "exact", False
        )
    pairs = Counter(f"{int(x['intact'])}{int(x['shuffled'])}" for x in comparisons.values())
    host = load(audit)["host"]
    equal(pairs, host["pairs"], "paired controls")
    equal(sum(pairs.values()), host["cases"], "paired control count")
    n = pairs["01"] + pairs["10"]
    coefficients = [1]
    for _ in range(n):
        coefficients = [a + b for a, b in zip([0] + coefficients, coefficients + [0])]
    tail = sum(coefficients[pairs["10"] :])
    equal(tail / 2**n, host["upper_conditional"], "one-sided sign tail")

    hidden = load(audit)["hidden"]
    first, last = hidden["source_span"]
    offset = hidden["brl_positions"][0] - first
    equal(hidden["brl_positions"][-1] - offset, last, "aligned final word")
    equal(hidden["brl_sha256"], digest(hwp), "secondary source")
    changed = {x[0] for x in hidden["changed"]}
    retained = set(hidden["brl_positions"]) - {p + offset for p in changed}
    equal(len(retained), hidden["identical"], "identical step-seven words")

    for name in ("stride-ratings.json", "edges-ratings.json"):
        ratings = load(HERE / name)
        groups = defaultdict(list)
        for row in ratings["rows"]:
            first, second = (r["rating"] for r in row["readings"])
            equal(row["both_ge2"], first >= 2 and second >= 2, row["uid"])
            groups[row["kind"]].append((first, second))
        for label, readings in groups.items():
            summary = dict(
                items=len(readings),
                both_ge2=sum(a >= 2 and b >= 2 for a, b in readings),
                either_ge2=sum(a >= 2 or b >= 2 for a, b in readings),
                same_score=sum(a == b for a, b in readings),
                counts=Counter(f"{a}{b}" for a, b in readings),
            )
            equal(summary, ratings["summary"][label], f"{name}/{label}")

    check_word_pairs(load(word_pairs))
    print("independent arithmetic passed", flush=True)


def check_word_pairs(report):
    rows = [dict(zip(report["columns"], r)) for r in report["cases"]]
    metrics = report["columns"][-4:]
    subsets = {
        "all": lambda row: True,
        "full_class": lambda row: row["full_class"],
        "different_class": lambda row: not row["full_class"],
        "no_pairs": lambda row: not any(row["pairs"]),
        "pair_evidence": lambda row: any(row["pairs"]),
        "no_triples": lambda row: not any(row["triples"]),
        "triple_evidence": lambda row: any(row["triples"]),
        "unseen_swapped_word": lambda row: row["unseen_swapped_words"],
        "both_swapped_words_seen": lambda row: not row["unseen_swapped_words"],
    }
    group_rows = defaultdict(list)
    for r in rows:
        for unit in (
            (r["set"],),
            (r["set"], r["language"]),
            (r["set"], r["author"]),
            (r["set"], r["author"], r["language"]),
        ):
            group_rows["/".join(unit)].append(r)
    expected = {}
    for unit, cases in group_rows.items():
        expected[unit] = {}
        for label, condition in subsets.items():
            group = [r for r in cases if condition(r)]
            if not group:
                continue
            detail = {"n": len(group)}
            for metric in metrics:
                differences = Counter(a - b for a, b in (r[metric] for r in group))
                ties = differences[0]
                evidence = Counter((a > 0, b > 0) for a, b in (r[metric] for r in group))
                detail[metric] = dict(
                    wins=sum(v for d, v in differences.items() if d > 0),
                    ties=ties,
                    losses=sum(v for d, v in differences.items() if d < 0),
                    abstention_rate=ties / len(group),
                    only_documented=evidence[True, False] if metric in metrics[:2] else None,
                    only_swapped=evidence[False, True] if metric in metrics[:2] else None,
                    evidence_both=evidence[True, True] if metric in metrics[:2] else None,
                    evidence_neither=evidence[False, False] if metric in metrics[:2] else None,
                )
            expected[unit][label] = detail
    equal(expected.keys(), report["summary"].keys(), "word-pair groups")
    for group, summary in expected.items():
        equal(summary, report["summary"][group], f"word-pair summary {group}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("local", "ab", "hwp"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    inputs = tuple(p.resolve() for p in (args.local, args.ab, args.hwp))
    started = perf_counter()
    fixtures = (
        "stride-authored.tsv",
        "distance-prose.tsv",
        "stride-ratings.json",
        "edges-ratings.json",
        "read-ratings.json",
        "read-repeat-ratings.json",
        "distance-cases.json",
        "word-pairs-plan.md",
        "../text-families/components.csv",
        "../fragments/sample.py",
    )
    for path in (*inputs, *(HERE / name for name in fixtures)):
        print(f"input {path.name} {digest(path)}", flush=True)
    with TemporaryDirectory(prefix="stride-verify-") as tmp:
        replay(Path(tmp), *inputs)
    print(f"verified in {perf_counter() - started:.2f}s")


if __name__ == "__main__":
    main()
