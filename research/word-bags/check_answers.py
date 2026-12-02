"""Check published numerical-retrieval predictions against the unsealed answers."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from make_challenge import LENGTH, OFFSET, PAGES, load_score

TRUTH = "9cd2f120c70b3a0d40c54f45c8e8b0de1e5141778122bc3d7dd7c66bd7ef6177"
PREDICTIONS = "8d7c53c1ec34a0ea2ed84aa4d139ed0a48d0a776d5cb7ae4700b4caae9bba3fb"
INBA_PDF = "https://www.datocms-assets.com/74307/1659043036-inba_v049.pdf"
ADDITIONAL = "https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/date-added"


def load_committed(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"{path.name} differs from its commitment")
    return json.loads(data)


def outcome(proposal, answer):
    if proposal is None:
        return "abstain"
    return "correct" if proposal == answer else "wrong"


def score_corpus(corpus, answers):
    metric_names = ("ordered", "first", "ordered_given_first")
    metrics = {name: Counter(correct=0, wrong=0, abstain=0) for name in metric_names}
    rows = []
    for prediction in corpus["real"]:
        row_id = prediction["id"]
        words = answers[row_id]["words"]
        actual = " ".join(words)
        with_first = [phrase for phrase in prediction["alternatives"]
                      if phrase.split()[0] == words[0]]
        proposal = with_first[0] if len(with_first) == 1 else None
        statuses = dict(ordered=outcome(prediction["ordered"], actual),
                        first=outcome(prediction["first"], words[0]),
                        ordered_given_first=outcome(proposal, actual))
        for key, status in statuses.items():
            metrics[key][status] += 1
        rows.append(dict(id=row_id, **statuses, candidates=len(prediction["alternatives"]),
                         candidates_given_first=len(with_first),
                         truth_available=actual in prediction["alternatives"]))
    decoys = corpus["decoys"]
    return dict(
        **metrics,
        has_truth=sum(row["truth_available"] for row in rows),
        has_candidates=sum(bool(row["candidates"]) for row in rows),
        decoys=dict(total=len(decoys),
                    has_candidates=sum(bool(row["alternatives"]) for row in decoys),
                    first_calls=sum(row["first"] is not None for row in decoys),
                    ordered_calls=sum(row["ordered"] is not None for row in decoys)),
        rows=rows,
    )


def examples(corpora, answers):
    example_id = 8
    details = {"source_answer": answers[example_id]}
    for name in ("full", "additional"):
        row, = [item for item in corpora[name]["real"] if item["id"] == example_id]
        details[name] = row
    details["facsimile"] = f"{INBA_PDF}#page={answers[example_id]['page'] + 2}"
    return dict(ambiguous_rotations=details,
                additional_source=ADDITIONAL,
                matching_additional_decoys=[row for row in corpora["additional"]["decoys"]
                                            if row["alternatives"]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("answers", type=Path)
    parser.add_argument("predictions", type=Path)
    args = parser.parse_args()
    answers = load_committed(args.answers, TRUTH)
    predictions = load_committed(args.predictions, PREDICTIONS)
    truth = {row["id"]: row for row in answers["answers"]}
    corpora = predictions["results"]

    value = load_score("book-pointers").value
    for row_id, page in enumerate(PAGES, 1):
        row = truth[row_id]
        values = sorted(map(value, row["words"]))
        if row["page"] != page or row["offset"] != OFFSET or len(values) != LENGTH:
            raise ValueError(f"Unexpected answer window at row {row_id}")
        for corpus in corpora.values():
            if corpus["real"][row_id - 1]["values"] != values:
                raise ValueError(f"Committed answers and predictions disagree on bag {row_id}")

    result = dict(answer_sha256=TRUTH, prediction_sha256=PREDICTIONS, total=len(truth),
                  decoys_overlapping_real=predictions["decoys_overlapping_real"],
                  results={name: score_corpus(corpus, truth) for name, corpus in corpora.items()},
                  examples=examples(corpora, truth))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
