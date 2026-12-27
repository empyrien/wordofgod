# The alif between two bāʾs

**The number and the spelling agree on باب, “gate.”** The Báb explains the spelling elsewhere. We recovered an existing reading, including a difficulty a simple sum leaves unresolved.

[Prediction before the index](five-plan.md) · [All forms](data/five-forms.csv) · [Summary](data/five-overview.csv) · [All 65 Qur’ánic positions at or below five](data/five-sites.csv)

## What the two texts say

Read the [commentary on Kawthar, ¶192](https://portlandiator.github.io/PI_browser/?id=BB00007&paragraph=192&lang=original) in the sequence on bāʾ. Compare [INBA 53, pp. 239–240](https://www.datocms-assets.com/74307/1659040814-inba_v053.pdf#page=241). The discussion joins two like letters, an upright alif between them, the lightness of a Qur’ánic word, hāʾ, five and the absence of an exact half, third or quarter.

| Constraint | Reading |
|---|---|
| Two bāʾs, an alif between | ب   ا   ب |
| Abjad, in reading order | 2 + 1 + 2 = **5** |
| Letter of the same weight | ه |
| Division by 2, 3 or 4 in whole numbers | None is exact |
| Literal number of written letters | **3**. With the article, الباب has **5** letters and weighs **36** |

The most useful check is [the commentary on Há’, ¶117](https://portlandiator.github.io/PI_browser/?id=BB00021&paragraph=117&lang=original), **الفا فى بين البائين**, “an alif between the two bāʾs.” In [¶118](https://portlandiator.github.io/PI_browser/?id=BB00021&paragraph=118&lang=original) half, third and quarter recur. The two flanking letters are dark, the alif luminous. Compare [INBA 14, pp. 279–280](https://www.datocms-assets.com/74307/1659038144-inba_v014.pdf#page=136). The reference to the fifth assigned to God may recall [Qur’án 8:41](https://quran.com/8/41). A fifth as a share and five as a value are different readings of خمس.

**Previously known.** See Nader Saiedi, [“Phenomenology of Occultation and Prayer,” pp. 209–210](https://user-hrqc9mo.cld.bz/Phenomenology-of-Occultation), and [our earlier discussion](../when-four-hundred/records/gates.md). The index was a check on specificity. Prior familiarity with the other commentary precludes a claim of independent discovery. Claude Code independently suggested the same solution when given the Arabic.

## Does the Qur’ánic vocabulary force that reading?

In 77,429 word tokens, 14,681 spelling types under the primary rules, **باب is the only complete three-letter form with the same consonant on either side of an alif**. It occurs without prefixes at [12:67](https://quran.com/12/67), [13:23](https://quran.com/13/23), [15:44](https://quran.com/15/44) and [57:13](https://quran.com/57/13). Neither that uniqueness nor the value selects one verse. There is a [separate possible allusion](gates.md).

* **Weight alone** gives a tie. جاء, “came,” also weighs five under the primary convention, 57 occurrences. Two forms are lighter. أبا, “father” in context, at [12:78](https://quran.com/12/78) and [33:40](https://quran.com/33/40), and باء, a verb here, at [3:162](https://quran.com/3/162) and [8:16](https://quran.com/8/16), weigh four. Calling باب the lightest requires a further qualification. The count cannot decide the theological meaning of lightness.
* **Five written letters** gives 4,057 types. Of these, 39 contain a repeated letter around an alif. None of the 4,057 weighs five. The wording أحرفه خمسة remains a difficulty for a strictly literal reading.
* **Spelling matters.** Counting shadda twice leaves the primary tie. Ignoring free hamza removes it by reducing جاء to weight four. Removing initial ال mechanically produces spurious short forms. This is a sensitivity check, not a morphological analysis.
* **Elsewhere.** The Báb’s prepared corpus gives 10 spellings weighing five and eight of the form X–alif–X. Bahá’u’lláh’s gives nine and seven respectively. In each, only باب belongs to both sets. In the comparison corpus attributed to ‘Abdu’l-Bahá, پاپ also qualifies, since the table assigns پ the same weight as ب. The [explicit spelling test](enclosed.md) asks whether an author supplies the missing directions for a longer reading.

The two clues are related. For Arabic letters whose numerical values are unique, **2x + 1 = 5 already forces x = 2**. These are neither independent observations nor two probabilities to multiply. The text gives a concrete way to identify one word. It supplies no instruction to select what follows each of its four occurrences.

## Repeat the index

Use the [pinned inventory](../partial-inventory/snapshot.json) prepared as [here](../numbered-copies/README.md#reproduce-the-tables), and [the Qur’án JSON](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json) whose file hash is checked in [five.py](five.py). The Qur’án spelling rules are separate from the prepared inventory spelling rules. In the table, `literal_bab` is an audit count of the exact three letters.

```bash
D=research/formula-readings
OUT=$(mktemp -d)
python3 -B "$D/five.py" .work/quran.json "$RAW" "$OUT"
for f in "$OUT"/five-*.csv
do
    cmp "$f" "$D/data/$(basename "$f")"
done
```
