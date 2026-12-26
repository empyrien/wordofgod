#!/usr/bin/env python3
"""Recreate the exploratory calibration score from the archived ballots."""
import csv
import hashlib
import json
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODELS = ["gpt-6.2-sol", "gpt-6.1-sol", "gpt-6-sol", "gpt-6.1-terra"]
MARKED = {2, 9, 11, 15, 24}
ARMS = ("written", "placebo")
TIERS = ("rare", "familiar")
# Fixed before reading; values indexed by number of discordant passages.
LINES = dict(zip(range(6, 25), (6, 7, 8, 8, 9, 10, 10, 11, 12, 12, 13, 13, 14, 15, 15, 16, 17, 17, 18)))
ROBUST_LINES = {m: LINES[m+1] if LINES[m+1] <= m else None for m in range(6, 24)}
# Conservative qualitative audit of the English readings, made after grading.
# Card IDs cover all C/C cards. "Ambiguous" is counted separately.
GLOSS = {
    102: ("similar", "Promised messenger, Babi community, reported appearance."),
    105: ("ambiguous", "First-person creation versus passive creation; both describe the same protective purpose and subsequent fight."),
    106: ("similar", "Inaccessibility of the divine essence."),
    107: ("different", "Reader 1 asks why the beloved changed his face; reader 2 says the beloved did not change it."),
    108: ("similar", "Self and fragrances of holiness and grace."),
    110: ("similar", "Disclosure and becoming known."),
    112: ("similar", "The servant's friendship has not slackened."),
    118: ("similar", "The servant's path is love for God; the final conjunction differs."),
    122: ("similar", "Divine knowledge and inspiration; glosses differ in wording and temporal or object construction."),
    202: ("ambiguous", "Self-praise versus praise of Himself; both give elevation of religion as purpose of truth-telling."),
    204: ("ambiguous", "Reader 3 gives a taking statement; reader 4 reads a purpose clause. Subject matter and taking relation align."),
    207: ("similar", "Order against departure from Iraq without permission."),
    211: ("similar", "Manifestation and timing of mission."),
    212: ("similar", "Mention of Qurrat al-Ayn and servant's lack of knowledge of a letter."),
    213: ("similar", "Invocation, divine knowledge, witness and will."),
    217: ("similar", "Second imprisonment and manifestation of unbelief."),
    220: ("similar", "Creation from followers' lights; uncertain earlier nouns."),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_ballot(path, expected, stage):
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.reader(stream, delimiter="|"))
    require(len(rows) == len(expected), f"Incomplete ballot: {path}")
    require([int(r[0]) for r in rows] == expected, f"Card order differs: {path}")
    result = {}
    for row in rows:
        card = int(row[0])
        if stage == "first":
            require(len(row) == 4 and row[1] in "CUN" and len(row[1]) == 1, f"Invalid row: {path}, {card}")
            verdict, gloss, recognized = row[1:]
            result[card] = {"verdict": verdict, "recognized": recognized}
        else:
            require(len(row) == 7 and row[1] in "CBNU" and len(row[1]) == 1, f"Invalid row: {path}, {card}")
            verdict, a, b, failure, gloss, recognized = row[1:]
            a, b, failure = map(int, (a, b, failure))
            require(0 <= a <= 8 and 0 <= b <= 10 and 0 <= failure <= 12, f"Invalid position: {path}, {card}")
            require((verdict == "N") == (failure != 0), f"Invalid failure marker: {path}, {card}")
            result[card] = {"verdict": verdict, "links": [a, b], "recognized": recognized}
        require(bool(gloss.strip()) and bool(recognized.strip()), f"Missing answer: {path}, {card}")
    return result


def counts(cards, metric, excluded=()):
    return {
        tier: {
            arm: {"passes": sum(c[metric] for c in cards if c["tier"] == tier and c["arm"] == arm and c["passage"] not in excluded),
                  "total": sum(c["tier"] == tier and c["arm"] == arm and c["passage"] not in excluded for c in cards)}
            for arm in ARMS}
        for tier in TIERS}


def main():
    key_path = HERE / "KEY.tsv"
    with key_path.open(encoding="utf-8", newline="") as stream:
        key = list(csv.DictReader(stream, delimiter="\t"))
    require(len(key) == 46 and len({r["card"] for r in key}) == 46, "Expected 46 unique cards")
    files = [key_path]
    ballots = {"first": {}, "later": {}}
    for stage in ballots:
        for reader in range(1, 5):
            ids = [int(r["card"]) for r in key if int(r["panel"]) == (reader+1)//2]
            require(len(ids) == 23, "Expected 23 cards per panel")
            if reader % 2 == 0:
                ids.reverse()
            path = HERE / stage / f"r{reader}.psv"
            files.append(path)
            ballots[stage][reader] = read_ballot(path, ids, stage)
    cards = []
    passages = {}
    recognized = set()
    for entry in key:
        card, p, panel = (int(entry[f]) for f in ("card", "passage", "panel"))
        arm, tier = entry["arm"], entry["tier"]
        require(arm in ARMS and tier in TIERS, "Invalid key classification")
        readers = (panel*2-1, panel*2)
        before = [ballots["first"][r][card] for r in readers]
        after = [ballots["later"][r][card] for r in readers]
        if any(b["recognized"].strip().casefold() != "no" for b in before+after):
            recognized.add(p)
        cc = all(b["verdict"] == "C" for b in after)
        passed = cc and after[0]["links"] == after[1]["links"] and all(after[0]["links"])
        c = {"card": card, "passage": p, "panel": panel, "arm": arm, "tier": tier,
             "openings": before, "endings": after, "pass": bool(passed), "CC": cc,
             "any_B": any(b["verdict"] == "B" for b in after)}
        cards.append(c)
        by_arm = passages.setdefault(p, {})
        require(arm not in by_arm, f"Repeated arm in passage {p}")
        by_arm[arm] = c
        if cc:
            label, note = GLOSS[card]
            c["gloss_audit"] = {"classification": label, "reason": note}
    require(set(GLOSS) == {c["card"] for c in cards if c["CC"]}, "Gloss audit missing or stale")
    require(set(passages) == set(range(1,25))-{8}, "Expected only slot 8 missing")
    outcomes = {"written_only": [], "placebo_only": [], "both_pass": [], "both_fail": []}
    for p, pair in sorted(passages.items()):
        require(set(pair) == set(ARMS), f"Unpaired passage {p}")
        w, x = pair["written"], pair["placebo"]
        require(w["panel"] != x["panel"] and w["tier"] == x["tier"], f"Bad match {p}")
        label = ("both_pass" if x["pass"] else "written_only") if w["pass"] else ("placebo_only" if x["pass"] else "both_fail")
        outcomes[label].append(p)
    w, x = map(lambda label: len(outcomes[label]), ("written_only", "placebo_only"))
    m = w+x
    pvalue = min(1.0, 2*sum(comb(m,i) for i in range(min(w,x)+1))/2**m)
    written, placebo = [sum(c["pass"] and c["arm"] == arm for c in cards) for arm in ARMS]
    pass_table = counts(cards, "pass")
    all_thresholds = [{"discordant": n, "original_min_written": LINES[n], "survives_extra_placebo_min_written": ROBUST_LINES.get(n)} for n in range(6,25)]
    tier_gaps = {}
    for arm in ARMS:
        r = pass_table["rare"][arm]["passes"]
        f = pass_table["familiar"][arm]["passes"]
        require(pass_table["rare"][arm]["total"] == 12 and pass_table["familiar"][arm]["total"] == 11, "Wrong tier size")
        gaps = [abs(r-f-extra) for extra in (0,1)]
        tier_gaps[arm] = {"absolute_gaps_if_missing_familiar_card_fails_or_passes": gaps, "reaches_five_both_ways": min(gaps) >= 5}
    within_tier = {tier: pass_table[tier]["written"]["passes"]-pass_table[tier]["placebo"]["passes"] for tier in TIERS}
    result = {
        "design": {"planned_passages": 24, "locked_trial_complete": False, "exploratory_passages": 23, "missing_passage": 8,
                   "readers": [{"reader": i, "model": model, "effort": "low"} for i, model in enumerate(MODELS,1)]},
        "input_sha256": {str(path.relative_to(HERE)): hashlib.sha256(path.read_bytes()).hexdigest() for path in files},
        "primary": {"outcomes": outcomes, "written_favored": w, "discordant": m, "fraction_written": w/m if m else None,
                    "written_passes": written, "placebo_passes": placebo, "pass_difference": written-placebo, "total_per_arm": 23,
                    "two_sided_exact_sign_p": pvalue, "threshold": LINES.get(m), "reaches_threshold": m>=6 and w>=LINES[m],
                    "threshold_extra_placebo": ROBUST_LINES.get(m), "survives_extra_placebo": ROBUST_LINES.get(m) is not None and w>=ROBUST_LINES[m]},
        "thresholds": {"sign_test_alpha": 0.05, "minimum_discordant": 6, "sign_test_lines": all_thresholds,
                       "written_sensitivity": {"observed": written, "possible_passes_out_of_24": [written,written+1],
                                               "fewer_than_12": "applies" if written<=10 else "undecided" if written==11 else "does not apply"},
                       "rare_familiar": tier_gaps,
                       "within_tier_written_minus_placebo": within_tier,
                       "familiar_gap_if_missing_pair_assigned_all_possible_outcomes": [within_tier["familiar"]-1,within_tier["familiar"],within_tier["familiar"]+1],
                       "zero_placebo_upper_95_percent_rounded": {"out_of_24": 14, "out_of_23": 15}},
        "secondary": {"passes": pass_table, "CC": counts(cards, "CC"), "recognized_passages": sorted(recognized),
                       "custodian_marked_passages": sorted(MARKED), "excluded_passages": sorted(recognized|MARKED),
                       "unmarked_unrecognized_passes": counts(cards,"pass",recognized|MARKED),
                       "unmarked_unrecognized_CC": counts(cards,"CC",recognized|MARKED),
                       "B": {arm: {"cards": sum(c["any_B"] for c in cards if c["arm"]==arm),
                                   "votes": sum(b["verdict"]=="B" for c in cards if c["arm"]==arm for b in c["endings"])}
                             for arm in ARMS},
                       "gloss_audit": {str(c["card"]): c["gloss_audit"] for c in cards if c["CC"]}},
        "cards": cards}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
