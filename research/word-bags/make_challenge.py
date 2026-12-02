"""Produce the public numerical challenges and a separate answer key."""

import argparse
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
RESEARCH = Path(__file__).resolve().parents[1]
PAGES = range(140, 231, 5)
OFFSET = 20
LENGTH = 4


def load_score(folder):
    spec = importlib.util.spec_from_file_location(folder, RESEARCH / folder / "score.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_json(path, data):
    with path.open("x", encoding="utf-8", newline="\n") as output:
        output.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("witness", type=Path)
    parser.add_argument("--challenge", type=Path, required=True)
    parser.add_argument("--truth", type=Path, required=True)
    args = parser.parse_args()
    if args.challenge.resolve() == args.truth.resolve():
        parser.error("The challenge and truth paths must be distinct")
    if args.challenge.exists() or args.truth.exists():
        parser.error("The challenge and truth paths must be new")

    page_words = dict(load_score("healing-key").pages(args.witness))
    value = load_score("book-pointers").value
    challenges = []
    answers = []
    for row, page in enumerate(PAGES, 1):
        words = page_words[page][OFFSET - 1:OFFSET - 1 + LENGTH]
        if len(words) != LENGTH:
            raise ValueError(f"Page {page} has fewer than {OFFSET + LENGTH - 1} words")
        values = list(map(value, words))
        if any(number is None for number in values):
            raise ValueError(f"Page {page} includes a token without a registered value")
        challenges.append({"id": row, "values": sorted(values)})
        answers.append({"id": row, "page": page, "offset": OFFSET, "words": words})

    truth = {"witness_sha256": sha256(args.witness.read_bytes()).hexdigest(),
             "answers": answers}
    write_json(args.truth, truth)
    write_json(args.challenge, challenges)
    print(sha256(args.truth.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
