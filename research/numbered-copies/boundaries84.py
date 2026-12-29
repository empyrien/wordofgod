#!/usr/bin/env python3
"""Export the physically numbered INBA84 Part II units in typed-word coordinates."""
from __future__ import annotations

import argparse
import csv
import re
import unicodedata as ud
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

PAGE = re.compile(r"^\s*(?:\[\s*(\d+)\s*\]|[*\s]*ص\s*(\d+)[*\s]*)")

def letters(s):
    return re.sub(r"[^ء-غف-يپچژگ]", "", ud.normalize("NFKD", s).translate(
        str.maketrans("کیىۀہەؤئأإآٱ", "كييهههوياااا")))

def paras(path):
    root = ET.fromstring(ZipFile(path).read("word/document.xml"))
    return ["".join(el.text or "" for el in p.iter() if el.tag.endswith("}t"))
            for p in root.iter() if p.tag.endswith("}p")]

def coordinates(path):
    starts, words, pages, para_rows, page_rows = [], [], [], [], {}
    page = 0
    for i, p in enumerate(paras(path)):
        m = PAGE.match(p)
        if m:
            page = int(m.group(1) or m.group(2))
            p = p[m.end():]
            page_rows[page] = len(words)
        starts.append(len(words))
        pages.append(page)
        tokens = [t for t in p.split() if letters(t)]
        if tokens:
            para_rows.append((len(words), page, i))
            words.extend(tokens)
    starts.append(len(words))
    return starts, pages, para_rows, page_rows

# Sequential slot, physical index, heading start paragraph, first body paragraph,
# intra-paragraph body word skip. All paragraph ids are original DOCX XML positions.
# Source = typed index unless an exception is specified below.
MAP = """
615 615 2408 2409 0
616 616 2417 2418 0
617 617 2431 2432 0
618 618 2443 2443 0
619 619 2449 2450 0
620 620 2465 2466 0
621 621 2478 2479 0
622 622 2489 2490 0
623 623 2501 2502 0
624 624 2513 2514 0
625 625 2519 2519 0
626 626 2523 2525 0
627 627 2534 2535 0
628 628 2549 2557 0
629 629 2574 2575 0
630 630 2581 2582 0
631 631 2593 2594 0
632 632 2609 2610 0
633 633 2623 2624 0
634 634 2634 2636 0
635 635 2660 2662 0
636 636 2672 2674 0
637 637 2697 2697 0
638 638 2709 2710 0
639 639 2735 2737 0
640 640 2754 2755 0
641 641 2768 2769 0
642 642 2781 2782 0
643 643 2795 2796 0
644 644 2810 2811 0
645 645 2823 2825 0
646 646 2840 2841 0
647 647 2861 2863 0
648 648 2876 2877 0
649 649 2915 2916 0
650 650 2932 2933 0
651 651 2949 2950 0
652 652 2962 2962 0
653 653 2973 2974 0
654 654 3000 3001 0
655 655 3020 3021 0
656 656 3033 3034 0
657 657 3052 3053 0
658 658 3061 3062 0
659 659 3082 3082 0
660 660 3097 3098 0
661 661 3111 3113 0
662 662 3146 3146 0
663 663 3161 3161 0
664 664 3173 3174 0
665 665 3188 3189 0
666 666 3202 3203 0
667 667 3218 3220 0
668 668 3229 3230 0
669 669 3242 3243 0
670 670 3256 3257 0
671 671 3267 3268 0
672 672 3285 3286 0
673 673 3311 3312 0
674 674 3334 3336 0
675 675 3351 3353 0
676 676 3385 3386 0
677 677 3407 3408 0
678 678 3434 3435 0
679 679 3468 3469 0
680 680 3485 3486 0
681 681 3499 3500 0
681a - 3527 3528 0
682 682 3534 3534 0
683 683 3538 3538 2
684 684 3546 3547 0
685 685 3552 3553 0
686 686 3559 3560 0
687 687 3567 3567 0
688 688 3576 3576 0
689 689 3586 3587 0
690 690 3612 3613 0
691 691 3632 3633 0
692 692 3649 3650 0
693 693 3709 3709 0
694 694 3720 3720 0
695 695 3739 3740 0
696 696 3750 3751 0
697 697 3771 3771 0
698 698 3785 3787 0
699 699 3805 3806 0
700 700 3824 3824 4
701 701 3841 3844 0
702 702 3860 3861 0
703 703 3872 3873 0
704 704 3888 3889 0
705 705 3897 3898 0
706 705 3912 3914 0
707 707 3926 3927 0
708 708 3935 3936 0
709 709 3952 3953 0
710 710 3964 3965 0
711 711 3979 3980 0
712 712 3993 3994 0
713 713 4022 4023 0
714 714 4051 4053 0
715 715 4084 4086 0
716 716 4101 4103 0
717 717 4111 4113 0
718 718 4124 4126 0
719 719 4142 4143 0
720 720 4152 4154 0
721 721 4168 4169 0
722 722 4181 4183 0
723 723 4194 4195 0
724 724 4207 4207 0
725 725 4232 4232 0
726 726 4251 4251 4
727 727 4262 4266 0
728 728 4526 4527 0
728a - 4710 4711 0
728b - 4763 4764 0
"""

# The PDF samples restore missing and miscopied index numbers and clarify
# where the transcription's linearization makes a clean body slice impossible.
EXCEPTIONS = {
    "615": ("photo", "ordinal omitted in DOCX"),
    "616": ("photo", "ordinal omitted in DOCX"),
    "617": ("photo", "ordinal omitted in DOCX"),
    "618": ("photo", "ordinal and invocation omitted in DOCX"),
    "619": ("photo", "ordinal omitted in DOCX; end of header includes other numerals"),
    "620": ("photo", "ordinal omitted in DOCX"),
    "621": ("photo+typed", ""),
    "622": ("photo+typed", ""),
    "624": ("typed", "no invocation apparent"),
    "628": ("photo+typed", "seal and heading precede invocation; closing seal excluded from body"),
    "632": ("photo", "ordinal omitted in DOCX"),
    "639": ("typed", "no invocation apparent"),
    "651": ("typed", "no invocation apparent; numeric siglum omitted by tokenizer"),
    "652": ("photo", "ordinal omitted in DOCX"),
    "672": ("photo", "DOCX reads 674; physical numeral most likely 672, but difficult final digit"),
    "679": ("typed", "invocation embedded in mixed note; main body starts next line"),
    "680": ("typed", "no invocation apparent"),
    "681a": ("photo", "unnumbered seal inscription; separate physical block"),
    "682": ("photo+typed", "short seal/inscription"),
    "683": ("photo", "DOCX miscopies as 183; heading straddles page break"),
    "684": ("photo+typed", "seal inscription plus following line"),
    "685": ("photo+typed", "seal inscription plus following line"),
    "686": ("photo", "ordinal omitted in DOCX; seal inscription"),
    "687": ("photo+typed", ""),
    "688": ("photo", "ordinal omitted in DOCX"),
    "694": ("photo", "ordinal omitted in DOCX"),
    "695": ("typed", "invocation interleaved with recipient heading; start at first full prose line"),
    "698": ("typed", "invocation interleaved with recipient heading; start at first full prose line"),
    "699": ("typed", "invocation interleaved with recipient heading; start at first full prose line"),
    "704": ("photo", "DOCX miscopies index as 702"),
    "705": ("photo", "ordinal omitted in DOCX"),
    "706": ("photo+typed", "physical margin appears 705 again; sequence slot 706 is distinct"),
    "707": ("photo", "ordinal omitted in DOCX"),
    "718": ("photo", "ordinal omitted in DOCX; marginal numeral above continuation of prior unit"),
    "727": ("typed", "long span across 13 pp.; internal subdivision not ruled out"),
    "728": ("photo+typed", "subsequent p229 heading is unnumbered"),
    "728a": ("photo", "unnumbered heading on p229"),
    "728b": ("photo", "unnumbered heading on p232; end at p238 is corpus cutoff"),
}

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--docx", type=Path, required=True)
    ap.add_argument("--coordinates", type=Path, required=True)
    ap.add_argument("--output", type=Path, default=Path(__file__).with_name("boundaries.csv"))
    args = ap.parse_args()
    starts, pages, para_rows, page_rows = coordinates(args.docx)
    with args.coordinates.open(newline="") as handle:
        expected = [(int(r["word_offset"]), int(r["page"]), int(r["paragraph"]))
                    for r in csv.DictReader(handle, delimiter="\t") if r["witness"] == "84"]
    assert para_rows == expected, "Word coordinate reproduction failed"
    assert starts[-1] == 85492, "Unexpected word count"

    rows = []
    for line in MAP.strip().splitlines():
        slot, ordinal, h, b, skip = line.split()
        h, b, skip = map(int, (h, b, skip))
        hs, bs = starts[h], starts[b] + skip
        source, note = EXCEPTIONS.get(slot, ("typed", ""))
        rows.append(dict(witness="84", volume_part=2, unit=slot,
                         manuscript_index="" if ordinal == "-" else ordinal,
                         page=pages[h], body_page=pages[b], heading_start=hs,
                         heading_end=bs, start=bs, end=None, unit_end=None,
                         end_page=None, heading_paragraph=h, body_paragraph=b,
                         body_word_in_paragraph=skip, uncertain=int(bool(note)), basis=source, note=note))
    # Closing boundary for each body is the next unit's header, including
    # unnumbered but distinct physical blocks at the end and before 682.
    for i, row in enumerate(rows):
        end = rows[i+1]["heading_start"] if i+1 < len(rows) else page_rows[238]
        row["unit_end"] = end
        if row["unit"] == "628":
            end = starts[2569]  # Separate seal after the prose on the next page.
        row["end"] = end
        row["end_page"] = next(page for word_offset, page, para in reversed(para_rows)
                               if word_offset < end)
        assert row["heading_start"] <= row["start"] < end, row
    assert [r["unit"] for r in rows if r["manuscript_index"]] == list(map(str, range(615,729)))
    with args.output.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} unit rows; {sum(bool(r['manuscript_index']) for r in rows)} numbered; all {len(para_rows)} coordinates agree.")

if __name__ == "__main__":
    main()
