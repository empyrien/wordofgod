#!/usr/bin/env python3
"""Derive INBA84 Part I physical-unit boundaries in the document token stream."""
import argparse
import csv
import re
from pathlib import Path

from boundaries84 import PAGE, letters, paras

def get_layout(path):
    starts, pages, texts, tokens, anchors, page_starts = [], [], [], [], [], {}
    page = offset = 0
    for i, p in enumerate(paras(path)):
        m = PAGE.match(p)
        if m:
            page = int(m.group(1) or m.group(2))
            p = p[m.end():]
            page_starts.setdefault(page, offset)
        word_spans = [t for t in re.finditer(r"\S+", p) if letters(t.group())]
        starts.append(offset)
        pages.append(page)
        texts.append(p)
        tokens.append(word_spans)
        if word_spans:
            anchors.append((offset, page, i))
            offset += len(word_spans)
    starts.append(offset)
    return starts, pages, texts, tokens, anchors, page_starts

# Manually surveyed physical units, including uncertain cuts. Each group
# has independent order labels. The two numeral fields contain literal observed
# marginal and heading numerals. They are not assumed to be catalogue indices.
READINGS = Path(__file__).with_name("data") / "part-one-readings.csv"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--docx", type=Path, required=True)
    ap.add_argument("--coordinates", type=Path, required=True)
    ap.add_argument("--readings", type=Path, default=READINGS)
    ap.add_argument("--witness", default="84", help="Witness label in the coordinate TSV")
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()

    starts, coordinate_pages, texts, tokens, anchors, page_starts = get_layout(args.docx)
    assert starts[-1] == 85492, "Unexpected document word count"
    with args.coordinates.open(newline="", encoding="utf-8") as handle:
        expected = [(int(r["word_offset"]), int(r["page"]), int(r["paragraph"]))
                    for r in csv.DictReader(handle, delimiter="\t")
                    if r["witness"] == args.witness]
    assert anchors == expected, "Coordinate anchors differ from input TSV"
    # Four printed page markers omit the ص prefix. The supplied coordinate
    # stream intentionally preserves its original page attribution; physical
    # page numbers are corrected independently after inspecting those leaves.
    physical_pages = coordinate_pages.copy()
    missing_page_markers = {1278: 61, 1388: 67, 1605: 79, 2231: 111}
    for para, page in missing_page_markers.items():
        assert texts[para].strip().isdigit() and int(texts[para].strip()) == page
        preceding_page = coordinate_pages[para]
        i = para
        while i < len(physical_pages) and coordinate_pages[i] == preceding_page:
            physical_pages[i] = page
            i += 1

    def word_offset(para, word):
        para = int(para)
        word = int(word)
        assert 0 <= word <= len(tokens[para]), (para, word, len(tokens[para]))
        return starts[para] + word

    with args.readings.open(encoding="utf-8", newline="") as handle:
        readings = list(csv.DictReader(handle))
    groups = {"1": (1, 57), "2": (58, 117)}
    # These headings delimit physically marked short inscriptions or
    # explicitly linked passages. Keep their genre/grouping visible for use
    # in an independence-sensitive census.
    seal_blocks = {1005, 1009, 1011, 1013, 1015, 1016, 2146, 2149,
                   2154, 2156, 2159, 2161, 2162}
    associated_passages = {951, 956, 964, 2094, 2101, 2105}
    result = []
    for group, (first_page, last_page) in groups.items():
        group_rows = [r for r in readings if r["group"] == group]
        group_end = page_starts[last_page + 1]
        group_start = page_starts[first_page]
        assert group_rows and word_offset(group_rows[0]["hpara"], group_rows[0]["hword"]) == group_start
        for idx, raw in enumerate(group_rows):
            hp, bp = int(raw["hpara"]), int(raw["bpara"])
            heading_start = word_offset(hp, raw["hword"])
            start = word_offset(bp, raw["bword"])
            next_heading = (word_offset(group_rows[idx+1]["hpara"], group_rows[idx+1]["hword"])
                            if idx + 1 < len(group_rows) else group_end)
            end = word_offset(raw["epara"], raw["eword"]) if raw["epara"] else next_heading
            assert group_start <= heading_start <= start < end <= next_heading <= group_end, raw
            end_para = next(para for offset, page, para in reversed(anchors) if offset < end)
            assert first_page <= physical_pages[hp] <= physical_pages[end_para] <= last_page, raw
            if hp in seal_blocks:
                unit_kind = "seal_cluster"
            elif hp in associated_passages:
                unit_kind = "associated_passage"
            elif hp == 2392:
                unit_kind = "terminal_fragment"
            else:
                unit_kind = "tablet_candidate"
            end_confidence = group_rows[idx+1]["confidence"] if idx + 1 < len(group_rows) else "A"
            embedded_ranges = {198: "[1161,1163)", 2346: "[20833,20854)"}
            result.append(dict(
                witness=args.witness, volume_part=1, copy_group=group,
                unit=f"I{group}-{idx+1:03}", unit_order=idx+1, unit_kind=unit_kind,
                manuscript_index="", marginal_number=raw["margin"],
                header_number=raw["header_number"], page=physical_pages[hp],
                body_page=physical_pages[bp], coordinate_page=coordinate_pages[hp],
                coordinate_body_page=coordinate_pages[bp], end_page=physical_pages[end_para],
                heading_start=heading_start, heading_end=start, start=start, end=end, unit_end=next_heading,
                heading_paragraph=hp, heading_word_in_paragraph=raw["hword"],
                body_paragraph=bp, body_word_in_paragraph=raw["bword"],
                boundary_confidence=raw["confidence"], end_boundary_confidence=end_confidence,
                uncertain=int(raw["confidence"] != "A" or end_confidence != "A" or "?" in raw["margin"]),
                embedded_ancillary_range=embedded_ranges.get(hp, ""),
                basis="photo+typed", note=raw["note"],
            ))
    with args.output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(result[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(result)
    counts = {group: sum(r["copy_group"] == group for r in result) for group in groups}
    print(f"Exported {counts} and verified {len(anchors)} anchors.")


if __name__ == "__main__":
    main()
