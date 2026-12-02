"""Reproduce the registered experiment and export the browser's numerical model."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import numpy as np

from controls import run_controls
from model_core import histograms, rank_grid, ranks, summary, verify
from questions import read_questions, SECTION_URL

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "book-pointers"))
from score import NUMBERS, normalize
from predict import FOLD

BASE = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
BASE_VALUES = np.array([NUMBERS[c] for c in BASE], dtype=np.int64)
PARENT = {c: list(BASE_VALUES).index(v) for c, v in NUMBERS.items()}


def prayer_words(path):
    body = ET.parse(path).find(".//{*}body")[0][0]
    section, = [s for s in body if s.find(".//{*}a[@id='281762148']") is not None]
    result = []
    for p in section.findall(".//{*}p"):
        words = normalize("".join(p.itertext())).split()
        if result or words[:3] == ["بك", "يا", "علي"]:
            result.extend(words)
        if len(result) >= 209:
            return result[:209]
    raise ValueError("Prayer incipit or enough source words missing")


def word_counts(docs, size):
    return np.stack([np.bincount(doc, minlength=size) for doc in docs])


def cosine_grid(queries, answers, feature_weights):
    def features(counts):
        weighted = counts * feature_weights
        return weighted / np.linalg.norm(weighted, axis=1, keepdims=True)

    return ranks(features(queries) @ features(answers).T)


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("aqdas", "additional_tablets", "results", "browser_model"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    verify()
    pairs = read_questions(args.aqdas)
    all_q = [normalize(p.question).split() for p in pairs]
    all_a = [normalize(p.answer).split() for p in pairs]
    prayer = prayer_words(args.additional_tablets)
    inventory = sorted({w for doc in [*all_q, *all_a, prayer] for w in doc if all(c in PARENT for c in w)})
    ids = {w: i for i, w in enumerate(inventory)}

    def encode(doc):
        return np.array([ids[w] for w in doc if w in ids], dtype=np.int64)

    charcounts = np.zeros((len(ids), len(BASE)), dtype=np.int64)
    for i, word in enumerate(inventory):
        for c in word:
            charcounts[i, PARENT[c]] += 1
    word_values = charcounts @ BASE_VALUES
    qdocs, adocs = list(map(encode, all_q)), list(map(encode, all_a))
    prayer_ids = encode(prayer)
    if len(prayer_ids) != 209:
        raise ValueError("Unmapped letter in a registered source weight")
    qcounts = histograms(qdocs, word_values, 19)
    acounts = histograms(adocs, word_values, 11)
    table = np.array(json.loads((HERE / "table.json").read_text())["rows"], dtype=np.int64)
    weights = {"table": table, "prayer": word_values[prayer_ids].reshape(19, 11)}
    grids = {name: rank_grid(qcounts, matrix, acounts) for name, matrix in weights.items()}
    grids["multiplication"] = rank_grid(qcounts, np.outer(np.arange(1, 20), table[0]), acounts)

    qlex, alex = word_counts(qdocs, len(ids)), word_counts(adocs, len(ids))
    idf = 1 + np.log((len(pairs)+1) / (1 + (alex > 0).sum(axis=0)))
    grids["word_matching"] = cosine_grid(qlex, alex, idf)
    grids["abjad_weighted_word_matching"] = cosine_grid(qlex, alex, idf * np.sqrt(word_values))
    stats = {name: summary(grid) for name, grid in grids.items()}
    controls = run_controls(qdocs, adocs, prayer_ids, table, charcounts, BASE_VALUES,
                            {k: stats[k]["mrr"] for k in weights})
    per_query = []
    for i, pair in enumerate(pairs):
        per_query.append(dict(id=pair.id, question_anchor=pair.anchors[1], answer_anchor=pair.anchors[2],
                              rank={k: float(v[i,i]) for k,v in grids.items()},
                              top={k: [pairs[j].id for j in np.flatnonzero(v[i] == v[i].min())]
                                   for k,v in grids.items()}))
    dropped = {name: dict(Counter(w for doc in docs for w in doc if w not in ids))
               for name, docs in (("questions", all_q), ("answers", all_a))}
    matrices = {k: matrix.tolist() for k, matrix in weights.items()}
    browser = dict(matrices=matrices, letter_values=NUMBERS, fold={chr(k): v for k, v in FOLD.items()},
                   section_url=SECTION_URL, answers=[dict(id=p.id, anchor=p.anchors[2], bins=b.tolist())
                                                      for p,b in zip(pairs, acounts)])
    write_json(args.browser_model, browser)
    write_json(args.results, dict(edition_sha256=[sha256(path.read_bytes()).hexdigest()
                                                  for path in (args.aqdas, args.additional_tablets)],
                                  pairs=len(pairs), dropped=dropped,
                                  mapped_tokens=dict(questions=int(qcounts.sum()), answers=int(acounts.sum())),
                                  synthetic_planted_correct=11, synthetic_tied_midrank=6,
                                  metrics=stats, controls=controls, per_query=per_query))
    print(json.dumps(stats, indent=2))
    print(json.dumps({name: {k: v["p"] for k,v in tests.items()}
                      for name, tests in controls["models"].items()}))


if __name__ == "__main__":
    main()
