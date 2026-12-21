"""Display selected original words without changing the search positions or their order."""

import argparse
from pathlib import Path
import re

from collect import c
from original import forms


def read_spans(paragraphs, spans):
    excerpts = []
    for span in spans:
        match = re.fullmatch(r"([1-9][0-9]*)\.([1-9][0-9]*)-([1-9][0-9]*)", span)
        if match is None:
            raise ValueError(f"Use paragraph.first-last for each span, found {span!r}")
        para, first, last = map(int, match.groups())
        if para > len(paragraphs):
            raise ValueError(f"Missing paragraph {para}")
        words = forms(paragraphs[para - 1])
        if first > last or last > len(words):
            raise ValueError(f"Invalid range {span} for {len(words)} words")
        excerpts.append((span, words, first - 1, last))
    return excerpts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path, help="Pinned PI_browser collection")
    parser.add_argument("pin", help="Inventory ID, e.g. BH00286")
    parser.add_argument(
        "spans", nargs="+", help="1-based inclusive paragraph.first-last"
    )
    parser.add_argument(
        "--reveal",
        action="store_true",
        help="Show search forms and adjacent words for review",
    )
    args = parser.parse_args()
    if not c.inv.PIN.fullmatch(args.pin):
        parser.error("Expected BB or BH followed by five digits")
    try:
        passages = [
            c.inv.paragraphs(raw)
            for k, _, raw in c.inv.records(args.collection, args.pin)
            if k == args.pin
        ]
        if not passages:
            parser.error(f"No public text found for {args.pin}")
        excerpts = read_spans(passages[0], args.spans)
    except (ValueError, OSError) as err:
        parser.error(str(err))
    line = " ".join(w for _, words, a, b in excerpts for w in words[a:b])
    print(line)
    if args.reveal:
        print(c.inv.normalize(line))
        for span, words, a, b in excerpts:
            print(
                args.pin,
                span,
                *words[max(0, a - 3) : a],
                "[",
                *words[a:b],
                "]",
                *words[b : b + 3],
            )


if __name__ == "__main__":
    main()
