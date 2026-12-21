# Source inventory and proposed completions

[The third word](README.md) · [Comparing the three gaps](gaps.md) · [Numerical plan](https://github.com/empyrien/wordofgod/blob/28f30b67d1b59a3134a784a72c205a8c68e883e2/research/third-word/plan.md) · [Nūn plan](https://github.com/empyrien/wordofgod/blob/fd04ac0f5f439445cae45fb330bdae8a13e99715/research/third-word/nun-plan.md)

## Independent mentions of the numbers

[Digital coverage](coverage.json) · [All occurrences](numbers.csv) · [Typed numerals in the commentary](commentary.csv) · [Word sums](values.csv)

* The expressions for 328, 329 and 454 gave just the starting 328 in [BB00032 ¶45](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=45&lang=original). No other case explained it. In the same inventory, [BB00242 ¶9](https://portlandiator.github.io/PI_browser/?id=BB00242&paragraph=9&lang=original) prescribes a count of 298 expressly by the number of the name **رحمن**. There the word itself has no article. Importing this value into the other passage would miss by 30.
* Five mentions of 288 were arithmetic sequences in BB00005 (four locations) and a measure of weight in SK145. No hit for 289. Two written instances of 787 are in references to a year in SA004 and SA040. No match to 785 or 786. These are searches for the **stated figures**, not claims about the sum of the basmala.
* For the numerical search [the program](passages.py) retains Arabic, Persian and western digits and checks common written forms in Arabic and Persian. It allows both orders of the hundreds in Arabic. It does not recognize all spellings, abbreviations, a count only implied by a calculation, or a number split across words of digits. Coordinates are one-based. The numerical pass retains digit groups as tokens. Nūn positions below use the usual letter-only normalization, so offsets can differ.

## Does the multiplier in the second word recur?

[Source prompts for the comparisons](products.csv). A single paragraph with plural senses of ضرب can supply several candidate tags. One tag requires a multiplication term, a wāw name and هو. Another requires such a term with six and eleven. Neighboring paragraphs are included separately when the pair supplies a new tag. These broad patterns also catch examples, analogies, ordinary pronouns, dates and quotations. The word “omission” labels a prompt for an alif check in the same file. It is not a finding.

| Later location, one paragraph | Why it passed the screen | Result |
|---|---|---|
| [BB00032 ¶26](gaps.md) | Name of wāw and هو | The known explicit **11 × 6 = 66**. |
| [BB00008 ¶354](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=354&lang=original) | Six hours and the wāw of هو | The wording turns to a self-product and shīn. A simple square of six gives 36, leaving the stated 300 unexplained under that rule. |
| [BH00151 ¶32](https://www.bahai.org/r/113223182) | Both prompts | A quotation speaking of the inverted wāw. The verb occurs in the expression for setting forth similitudes. |

The adjacent checks include the same idiom in BB00007 ¶¶141–143 and BH00135 ¶¶6–7. The AB00004 ¶¶93–95 comparison includes a blow of the sword. No second instance in these groups explicitly directs the second word’s two factors to be multiplied. There is no additional qualifying transfer case. An occurrence of both forms together is a very weak constraint.

In earlier material [SK004 ¶414](https://oceanoflights.org/sayyid-kazim-rashti-004-ar/) discusses multiplying the whole by itself and the name العلي. [SK078 ¶27](https://oceanoflights.org/sayyid-kazim-rashti-078-ar/) and [SK092 ¶56](https://oceanoflights.org/sayyid-kazim-rashti-092-ar/) are examples of [a calculation ending in 110 for any input](../twenty-eight-relations/second-rank.md). The repeated language raises a question about which quantity is taken as the factor. Compare the preceding [al-Bursí example](gaps.md).

The alif check found seven paragraphs in each Author’s group. One genuine parallel is the [Four Pillars quotation](https://portlandiator.github.io/PI_browser/?id=BB00023&paragraph=63&lang=original), and another [the reply on four alifs](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=25&lang=original). Compare [SK012 ¶61](https://oceanoflights.org/sayyid-kazim-rashti-012-ar/) for three concealed alifs giving twenty-two in total, and [SK005 ¶323](https://oceanoflights.org/sayyid-kazim-rashti-005-ar/) for an alif hidden in الرحمن. No reviewed wording orders the subtraction of the **initial** alif for 328. The large earlier paragraphs often trigger on unrelated senses and do not constitute an exhaustive semantic check.

## The last letter

[Letter screen](nun.py) · [Locations with any series or gloss](nun.csv) · [Totals](nun-totals.csv)

The primary screen recognizes ordinary written letter names with specified prefixes. The second form also accepts را and حا. It counts the candidate word among the following twelve words only until another letter name or the paragraph end. An occurrence may have more than one neighboring candidate. For sequences, adjacent letter names are at most 60 positions apart. A plus sign in the series field means a paragraph crossing.

| Group | Nūn tokens, strict form | نور | نار | نعمة | نصر | نفس | نبوة |
|---|---:|---:|---:|---:|---:|---:|---:|
| The Báb | 96 | 20 | 2 | 0 | 0 | 7 | 0 |
| Bahá’u’lláh | 178 | 0 | 1 | 1 | 0 | 0 | 0 |
| ‘Abdu’l-Bahá | 240 | 3 | 4 | 0 | 0 | 1 | 1 |
| Shaykh Aḥmad editions | 128 | 3 | 1 | 1 | 0 | 4 | 0 |
| Siyyid Káẓim editions | 376 | 14 | 0 | 1 | 0 | 2 | 3 |

A token matching the name can be part of a personal name or an ordinary Persian or Arabic word. **Twelve of the twenty** nūn–light proximities in the Báb put light in the very next word. Seven belong to [the commentary on Kawthar, starting with ¶53](https://portlandiator.github.io/PI_browser/?id=BB00007&paragraph=53&lang=original), four to [the commentary on ‘Aṣr, starting with ¶66](https://portlandiator.github.io/PI_browser/?id=BB00010&paragraph=66&lang=original), and one to [the alphabet prayer](https://portlandiator.github.io/PI_browser/?id=BB00504&paragraph=2&lang=original). This is a real interpretive convention with heavy repetition in two works. It is weak evidence for the exact continuation sought here. Some of the more distant matches are positively misleading. [Book of Names ¶291](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=291&lang=original) calls nūn the nūn of **fire** before light occurs in the clause.

No complete final sequence of four named letters was found under either spelling rule. The procedure also misses the three known letter explanations in the starting paragraph. The inventory uses الرا, while الدال in between is a participle meaning “indicating”. A strict name filter reads the latter as the name of dāl.

In an [additional diagnostic](intervening_labels.py), the short spellings and up to two intervening apparent letter names recover that known beginning at words 46, 63 and 98. The [other six alignments](nearby.csv) belong to one passage of [Shaykh Aḥmad, SA003 ¶154](https://oceanoflights.org/shaykh-ahmad-al-ahsai-books-003-ar/), comparing each of the first three letters in رحم with the corresponding letter in رحمن. Neither supplies a named fourth position. A different syntax, longer digression, title or spelling could still escape the test.

## Repeat both searches

Use a full checkout and Python 3.12 with the standard library. The [pinned inventory](../partial-inventory/snapshot.json), [299 editions](../points-and-direction/school-sources.json) and [file preparation](../the-four-birds/reproduction.md) are shared with earlier studies. The Qur’an file is unnecessary for these two checks.

```sh
python3 -B verify.py /path/to/PI_browser/data/collection /path/to/docx
```

[Verification](verify.py) runs the original rule and the follow-up in a temporary directory, compares the nine data files byte for byte and checks selected readings. Verification of handwriting still requires visiting the page images.
