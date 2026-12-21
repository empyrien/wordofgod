"""Search the study register and landscape takeaways from this checkout."""

import argparse
from itertools import islice
import json
import re
from urllib.parse import unquote, urlsplit

from build_register import RESEARCH, SOURCE


PINNED_EVIDENCE = re.compile(r"/empyrien/wordofgod/blob/([0-9a-f]{7,40})/(research/.+)")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def evidence_location(evidence):
    url = urlsplit(evidence)
    path = unquote(url.path)
    revision = ""
    if url.netloc == "github.com":
        match = PINNED_EVIDENCE.fullmatch(path)
        if match:
            sha, path = match.groups()
            revision = f" (pinned at {sha[:12]})"
    if not path.startswith("research/"):
        return evidence
    if path.endswith("/"):
        path = path.rstrip("/") + ".md"
    if not (RESEARCH / path[len("research/") :]).is_file():
        return evidence
    fragment = "#" + url.fragment if url.fragment else ""
    return path + fragment + revision


def search(groups, notes, taxonomy, args):
    terms = [term.casefold() for term in args.terms]
    for series_index, group in enumerate(groups, 1):
        series = group["title"]
        takeaway = notes.get(series, "")
        for test_index, row in enumerate(group["rows"], 1):
            method = row["method"]
            assessment = row["assessment"]
            if args.method and method != args.method:
                continue
            if args.assessment and assessment != args.assessment:
                continue
            label = taxonomy["assessments"][assessment]["label"]
            method_info = taxonomy["methods"][method]
            text = " ".join(
                (
                    series,
                    group.get("note") or "",
                    takeaway,
                    label,
                    method_info["name"],
                    *map(str, row.values()),
                )
            ).casefold()
            if all(term in text for term in terms):
                record = dict(
                    row,
                    series=series,
                    series_index=series_index,
                    test_index=test_index,
                    takeaway=takeaway,
                )
                if args.method:
                    record["retest_when"] = method_info["retest_when"]
                yield record


def main():
    taxonomy = read_json(RESEARCH / "method-families.json")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "terms", nargs="*", help="case-insensitive text; all terms must match"
    )
    parser.add_argument("--method", choices=taxonomy["methods"])
    parser.add_argument("--assessment", choices=taxonomy["assessments"])
    parser.add_argument(
        "--json", action="store_true", help="print full matching records"
    )
    parser.add_argument("--limit", type=int, help="maximum number of records to print")
    args = parser.parse_args()
    if args.limit is not None and args.limit < 0:
        parser.error("--limit must be zero or greater")

    notes = {
        note["series"]: note["takeaway"]
        for note in read_json(RESEARCH / "landscape" / "series.json")
    }
    matches = list(islice(search(read_json(SOURCE), notes, taxonomy, args), args.limit))
    if args.json:
        print(json.dumps(matches, ensure_ascii=False, indent=2))
        return

    if args.method:
        print("When to revisit")
        print(taxonomy["methods"][args.method]["retest_when"])
        print()
    if not matches:
        print("No matching studies.")
    for index, row in enumerate(matches):
        if index:
            print()
        label = taxonomy["assessments"][row["assessment"]]["label"]
        print(f"{row['series_index']}.{row['test_index']} {row['series']}")
        print(f"  [{label}] {row['test']}")
        print(f"  {row['outcome']}")
        print(f"  {evidence_location(row['evidence'])}")


if __name__ == "__main__":
    main()
