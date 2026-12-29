# Directions to combine pieces chosen in different ways

Two separate masked AI readers identified three directions that select pieces of writing in different ways and specify their use together. They occur in **two works**. The Báb's instructions for Friday supply two adjacent passages from a work already investigated. Bahá’u’lláh's marriage instruction supplies a separate example of an ordered recitation. Both concern particular uses of identified works. Neither supplies previously unknown wording or a general method of recovering language.

## Search and blind reading

[Fixed protocol](units.md) · [Automatic census](results.json) · [Reader scores](reader-scores.json)

Claude Code conducted the study using the [pinned inventory](../partial-inventory/snapshot.json). The census included 650 Báb records and 11,658 Bahá’u’lláh records (6,155,545 words total), with one record withheld unread, and excluded the known two-verse notice and its grouped copies from the main results. All 23 invented checks passed and both known-notice sites were found. The screen yielded 26 ordered/joined hits in 24 distinct passages: 15 Báb passages and nine Bahá’u’lláh passages. Twelve of the 24 had different machine-detected selector types. The other groups supplied additional candidates and comparison cards, capped as specified.

Two AI Sol sessions, begun in fresh contexts, with exact versions unrecorded, received the same 115 masked cards in generated order without source IDs or groups. Their separate ratings were saved before joining to the key. These are AI readings, with no independent human judgment. Project exposure to the Friday work and the diagram instructions predates the study. The code and protocol were written before the run, with the known two-verse notice supplying motivation and calibration.

| Cards | Both levels 3–4 | Both levels 3–4 and different selectors | Other cards |
| --- | ---: | ---: | ---: |
| Ordered/joined, 24 | 9 | 3 | 21 |
| Other labels, 91 | 5 | 0 | 91 |
| Total, 115 | 14 | 3 | 112 |

The criterion uses the readers' judgments of selector type, so the three include card 109, which the automatic different-selector flag missed. Requiring the machine flag independently gives two of the three. The three contexts belong to three passage groups and two catalogue families. The other 112 cards did not meet the joint criterion. The purpose-selected comparison cards support no significance test.

## What the whole paragraphs say

English summaries from the full original paragraphs after unmasking. The original levels are retained.

| Card, levels and source | What the speaker directs |
| --- | --- |
| 109, 4/4, [BB00289 ¶11](https://portlandiator.github.io/PI_browser/?id=BB00289&paragraph=11&lang=original) | In the Báb's *Prayer for Friday*, read the Prayer of Qāf, then read the Prayer of Light and stop at “the All-Subduer”, then the Dawn Prayer and stop at “the Everlasting Sovereign.” The first is named without the explicit stop supplied for the other two. The paragraph proceeds to a numerical operation and a reference to the comprehensive form. |
| 13, 4/4, [BB00289 ¶12](https://portlandiator.github.io/PI_browser/?id=BB00289&paragraph=12&lang=original) | Read the Sermon of the Two Gulfs and stop at its quoted description of the speaker to Moses at the tree. Then read the Ghadīr and Friday sermon at the explanation of striking, followed by the Prayer of al-ʿAdīla at its assertion that death is true. This gives named works, a topic and quoted locators. A reference to numerical and calendrical matters follows. |
| 29, 3/4, [BH03116 ¶2](https://portlandiator.github.io/PI_browser/?id=BH03116&paragraph=2&lang=original) | After the consent of both parties and their parents, gather with the righteous and recite the newly revealed wedding sermon mentioned in the letter. The bride and groom then recite the two verses revealed in the Bayán in a separate place; write the two verses, deliver the dowry and seal the document with the witnesses. The direction explicitly permits the two verses alone if people there cannot recite the sermon. |

The Friday paragraph was already cited and investigated in [the sermon study](../friday-counts/sermons.md), [the work on the death clause](../one-and-he/README.md) and the [earlier Friday instruction and counts](../friday-counts/README.md). The adjacent directions now satisfy this census's reader rubric, but the work is an exposed lead. The catalogue lists INBA98 pp. 174–176 and Berlin 3655 ff. 116r–117v. The earlier death-clause study records the relevant text in Berlin f. 117v. Full wording across both paragraphs needs a second-witness check for this result.

BH03116 is a new explicit lead in the prose findings checked. [Another presentation](https://oceanoflights.org/bahaullah-bwc-lib-652-fa/) confirms the prescribed recitation of the two Bayán verses after the sermon, as checked by the custodian. The catalogue lists BLIB Or15722.055x, published excerpts AVK4.157.03x and GHA.172ax. The blind key groups BH03181 with BH03116; card 26 for BH03181 mentions the two Bayán verses alone and did not qualify. It is not an independent attestation of the directions. Check a second witness and its extent before claiming documentary corroboration.

Other examples include a same-selector direction in [BB00007 ¶844](https://portlandiator.github.io/PI_browser/?id=BB00007&paragraph=844&lang=original): make the Sura of Unity the measure and cast the letters of the Sura of Kawthar upon it. [BH00383 ¶6](https://portlandiator.github.io/PI_browser/?id=BH00383&paragraph=6&lang=original) would have two epistles gathered in one volume; both readers classified them as identified in the same way, despite the automated flag. The latter is already documented in [One volume](../one-volume/plan.md).

## Reproduction

From the repository root with the normal offline reading files built at `.work/raw`:

```sh
python3 -B research/ordered-pieces/units.py .work/raw /tmp/ordered-pieces
python3 -B research/ordered-pieces/score.py
```

The first command reproduces the census and private masked packet, including the original-script contexts and full key. The second validates archived card IDs and order in [labels](labels.csv), [first](first.psv) and [second](second.psv), applies the frozen reader test, and emits the retained score JSON. The archived ratings make scoring reproducible. The [coordinates](coordinates.tsv) give the complete screen. Instructions separated by paragraph boundaries and unlisted selectors may have been missed. In particular the 48 unsampled listed-pair passages and capped comparison groups prevent a general claim of absence outside the selected reading packet. No manuscript corroboration is inferred from catalogue listings and no hidden passage was tested.
