# Where the two Bayáns can be read gate by gate

The [map](data/gates.csv) gives **143 paired positions**, II.1 through IX.10. Each has a separate Arabic heading in the Persian Bayán, a Persian exposition and a numbered passage in the Arabic Bayán. These are pairings by position. No words were scored in making this map.

The Persian work has nineteen gates in each of its first eight unities and ten in IX. Denis MacEoin’s [Encyclopaedia Iranica article](https://www.iranicaonline.org/articles/bayan-declaration-elucidation-term-applied-to-the-writings-of-the-bab-q/) gives this count and describes nineteen gates in each of the eleven Arabic unities. Stephen Lambden agrees on the [Persian extent](https://hurqalya.ucmerced.edu/node/1171/) and distinguishes the [undivided Arabic opening and Persian synopsis](https://hurqalya.ucmerced.edu/node/1131/) from numbered unities II–XI. We follow this more specific description. [Arabic I](https://oceanoflights.org/bab-bayan-arabic-001-fa/) has no run of gate numbers in the texts checked. Its inventory ¶¶3–11 are Arabic, followed by the Persian synopsis in ¶¶12–15.

In [Persian I](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=24&lang=original) the chapter labels lack the separate substantive Arabic headings seen from II onward. The map keeps those nineteen gates, Arabic I as one record (1, 0), and the 47 Arabic gates from IX.11 onward outside the paired set.

## Why IX.10 needs two cuts

[Persian IX.10](https://oceanoflights.org/bab-bayan-persian-171-fa/) has a single final rubric. In the Arabic inventory [¶180](https://portlandiator.github.io/PI_browser/?id=BB00020&paragraph=180&lang=original) and [¶181](https://portlandiator.github.io/PI_browser/?id=BB00020&paragraph=181&lang=original) **both begin ثم العاشر**. Paragraph 182 announces the eleventh. Counting paragraphs as gates here would shift the rest of IX.

* [Ocean of Lights, Arabic IX](https://oceanoflights.org/bab-bayan-arabic-009-fa/) prints a single tenth and brackets أنتم at the internal transition.
* [INBA 43, written p. 45](https://www.datocms-assets.com/74307/1659043380-inba_v043.pdf#page=47), line 12, has one overlined tenth. Line 14 ends with ثم and line 15 starts with أنفسكم. The eleventh begins on [p. 46](https://www.datocms-assets.com/74307/1659043380-inba_v043.pdf#page=48), lines 3–4.
* [INBA 86, written p. 44](https://www.datocms-assets.com/74307/1659041206-inba_v086.pdf#page=47), lines 3 and 5, appears to read العاشر twice in pale ink after ثم. The first follows لتسرعون and the second lies between تؤمنون and انتم انفسكم. A separate Claude Code reading of the same image, given no proposed ordinal, identified both. That is agreement by two readers on one witness. Some strokes are faint, especially in the word following the first numeral, with extra writing above the line. Neither the original reading of that word nor the hand or date of any intervention is settled here.

The default keeps both passages in order under IX.10 and strips each marker. Their separate spans remain available for a comparison specified in advance. Counting the second as IX.11 would contradict the next explicit numeral. These witnesses alone cannot settle whether the repetition was intentional or which form came first.

## How the boundaries were set

**Persian.** The [loader](gates.py) locates successive labels from ¶24, checking each unity start. It assigns numbers by sequence. Of the shared labels, 26 differ from a strict normalized template, including harmless variants and conflicting numerals. For example, ¶479 names II, ¶694 reads العشر and ¶781 repeats the twelfth. Compare the headings of [III.9](https://oceanoflights.org/bab-bayan-persian-050-fa/), [IV.8](https://oceanoflights.org/bab-bayan-persian-069-fa/) and [IV.18](https://oceanoflights.org/bab-bayan-persian-079-fa/). The flag `nonstandard_label` records this without silently rewriting a label.

The rubric runs from the end of the label to the start of the Persian summary. This includes the prayer in [II.19](https://oceanoflights.org/bab-bayan-persian-040-fa/) and the full heading in [III.3](https://oceanoflights.org/bab-bayan-persian-044-fa/). In 140 gates the summary begins with a form of ملخص این باب. The loader strips the usual آنکه in 136, handles a split cue in II.3 and اینکه in II.5, and retains substantive آنچه in II.4 and III.9. Three gates pass directly to Persian inside one inventory paragraph. The cuts follow the visible change of language in [IV.13](https://oceanoflights.org/bab-bayan-persian-074-fa/) (¶744), [VII.17](https://oceanoflights.org/bab-bayan-persian-138-fa/) (¶1335) and [IX.7](https://oceanoflights.org/bab-bayan-persian-168-fa/) (¶1621). Persian exposition can still contain quoted Arabic.

**Arabic.** The loader verifies the unit headings and ordinals. It excludes separate invocations and takes the text after each opening marker through the start of the next gate or unity. This includes unnumbered continuations such as V.19 ¶¶100–102. In IV and VI–IX the first numeral comes late. There the loader keeps the opening declaration and removes only the later numbering formula, preserving any following words. For an initial numeral it omits everything through the numeral and its unit designation. First gates therefore vary in how much introductory prose they retain.

## Reproduce the map

Use Python 3 and `forms.tsv` from the [inventory preparation](../numbered-copies/README.md#reproduce-the-tables). The [snapshot](../partial-inventory/snapshot.json) identifies the source. The loader checks row counts and hashes for BB00001 and BB00020 and verifies every exported span on reloading the CSV.

```bash
cd research/formula-readings
python3 -B gates.py "$RAW" /tmp/gates.csv
cmp data/gates.csv /tmp/gates.csv
```

```python
import os
import gates

raw = os.environ["RAW"]
pairs = list(gates.load(raw))
# Each tuple holds unit, gate, fa_exposition, fa_arabic_rubric, ar_post_marker.
all_rows = list(gates.load(raw, paired_only=False))  # Absent texts are empty strings.
p, a = gates.sources(raw)
r = next(t for t in gates.coordinates(p, a) if (t["unit"], t["gate"]) == (9, 10))
first = gates.cut(a, r["ar_post_marker"], r["ar_cut"])
second = gates.cut(a, r["ar_resume"], r["ar_end"])
```

Coordinates are `paragraph@offset`, one-based PI paragraphs and zero-based Unicode code points into the prepared fields joined with one space. Ends are exclusive. Read the Persian rubric to `fa_cue` or, where absent, `fa_exposition`. Read the exposition to `fa_end`. Read from `ar_post_marker` to `ar_end`, skipping any interval from `ar_cut` to `ar_resume`. Letter folding is confined to locating markers. The loader trims the returned slices and joins paragraphs with one space, reattaching only the interrupted endings at ¶¶182, 823, 859, 905 and 1084. It assigns fused فی at ¶¶286, 426, 591 and 748 to the heading.

The [earlier retrieval protocol](../bayan-gate-retrieval/protocol.md) used INBA 62 and Ocean of Lights for V.4–18 and IX.1–9 and discarded the rubrics. Its [parser](../bayan-gate-retrieval/score.py) also allowed a direct transition at IX.7. Those passages have prior exposure. The other editions here check selected boundaries. Their independence from the inventory has not been established.
