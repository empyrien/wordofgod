# When can two witnesses locate a join?

Only one of **20,837** eligible inventory paragraphs passed the [two-source screen](source-shift-plan.md). It was the paragraph that prompted the question, [a letter to a physician](physician.md). It depends on another member of its own textual family. Removing that family leaves no hits. This is a good demonstration and a poor basis for estimating how often it happens.

Claude Code asked whether the method might report **two sources for an authentic text when its best witness is missing**. We removed the catalogued counterparts and close copies of 876 published documents, then tried the same comparison. Three paragraphs passed. All three had ordinary explanations. In one we could even explain the error down to the section where attached conjunctions split differently.

## Scores and controls

The scan compared 11,658 nonempty inventory records of Bahá’u’lláh with 876 Persian or Arabic items in the official collection. Catalog references to that series identified a single inventory record for 828. The other 48 had no such link in this index. A published text can reproduce an inventory work without a link.

An exact run of 12 normalized words counts when it appears in at most eight documents. For each ordered pair require at least 40 words uniquely supported by the first before the cut and 40 by the second after it, no more than ten the wrong way on either side, at most 15 intervening words, and at least 30 more words covered than the best single comparison. Score the smaller unique count. Ties within the chosen pair remain ties. See [full rules](source-shift-plan.md), [code](source_shift.py), [counts](data/shift-counts.csv) and [all cases](data/shift-cases.csv).

| Question | Paragraphs | Documents | Cases |
|---|---:|---:|---:|
| Inventory, allowing relatives but excluding near copies | 20,837 | 5,904 | 1 |
| Inventory, also excluding the target family and same-family pairs | 20,837 | 5,904 | 0 |
| Published, excluding catalog counterparts, their families and near copies | 3,869 | 789 | 3 |

Near copy means at least 80% of the whole target covered by 12-word matches with that record before the frequency filter. A requested query needs at least 80 words in one paragraph. The underlying index counts matches either within or across paragraphs on the **comparison** side, within one document. Distinct inventory works in a family are excluded or allowed as indicated, never combined to create a longer match.

### Known joins

For 200 artificial paragraphs from pairs of separate published documents, we know the first 100 words and last 74 words have different origins. We sampled 400 documents without replacement from 696 with long paragraphs and at least 75% coverage by a unique catalogued counterpart. Each pair came from different inventory families. We used only inventory comparisons in this control, which strongly favors recovery. We did not select on fluency.

* **193/200** returned both known families in order and at least one optimum within three words. Seven returned no result. The exact boundary was among the best cuts in **192**, but only **149** identified it uniquely. There were **24** ranges wider than six words.
* **0/533** intact 174-word stretches returned any result with their corresponding families and near copies removed. These came from different published documents, one random stretch per eligible document, potentially reusing documents from the other checks.
* The full paragraphs above gave three examples even though the short controls gave none. More space to find parallels, differences between transcriptions and genuine quotation can all matter. [Every control](data/shift-controls.csv). These are diagnostics for a comparison tool, not probabilities of concealed writing.

## Rechecking the four apparent joins

We fixed [a second check](shift-check-plan.md) after finding that a published excerpt extended across a reported boundary. It compares each stretch with a single continuous passage anywhere in the candidate, allowing letter insertions, deletions and substitutions. We ignored spaces and U+0674 in addition to the ordinary normalization. Smaller is closer. A single passage requiring at most 10 changes per 100 query letters counts as a plausible continuous witness. We checked both extremes of each proposed interval.

| Paragraph | First scan, cut after | Best continuous match to whole paragraph, including restored copies | What is happening |
|---|---:|---|---|
| [BH00219 ¶18](https://portlandiator.github.io/PI_browser/?id=BH00219&paragraph=18&lang=original) | 100–105 | 205 changes in 634 letters, 32.3% | The two pieces separately match exactly at 100. The correspondence changes there. |
| [The persecuted believers](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/605372719/1#720935756) | 145–147 | BH00703, 24 in 1,189, 2.0% | A short published extract and a differently spaced witness of the longer letter |
| [Lawḥ-i-Istintáq](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/357941668/1#803760917) | 58–70 | Restored BH00015, 27 in 1,762, 1.5% | Earlier words quoted again, with a stated omission |
| [Lawḥ-i-Mubáhilih](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668755/1#119537335) | 210–215 | Restored BH00457, 1 in 2,042, 0.05% | Two records reporting parts of the same discourse |

The restored catalog reference in the first row is the **partial** parallel to the first 100 words. The strongest unsuppressed single witness in each of the last two rows required more than 35% edits. These checks cannot recover an unknown witness or one sharing fewer than 30 positions on the initial screen unless separately catalogued. [Exact positions](data/shift-positions.csv) · [Candidates](data/shift-support.csv) · [All alignments](data/shift-edits.csv) · [Alternative spellings](data/shift-spelling.csv).

### Where a true change survives

For the physician, cutting at word 100 gives the following edit counts. Each piece was compared to **all** substrings in each peer. The published letter and BH00200 are the only qualifying parallels.

| Query words | [Published text](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/129409934/1#973380569) | [BH00200](https://portlandiator.github.io/PI_browser/?id=BH00200&paragraph=3&lang=original) |
|---|---:|---:|
| 1–100 | **0 / 359** | 254 / 359 |
| 101–174 | 174 / 275 | **0 / 275** |
| Whole | 205 / 634 | 268 / 634 |

Exact runs of 8, 12 or 16 words give the same six possible positions. Runs of 32, 48 or 64 letters, with either setting for the feminine ending, all recover **only word 100**. These six settings use the same evidence. They test sensitivity to spelling. The [reader’s decision before seeing the key](physician.md) is a different kind of evidence.

### How one work mimics two

[The anthology *Nár va Núr*, selection 5](https://www.bahai.org/r/423929594) matches the first **159 of 320** words in [the long Persian paragraph](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/605372719/1#720935756) exactly, even retaining vowel marks, after dealing with whitespace and invisible join controls. The anthology starts at the turn to Persian and stops at the doxology. Claude’s fresh reading also identified the ensuing oath as a natural change of discourse. The excerpt itself is catalogued as [BH06088](https://portlandiator.github.io/PI_browser/?id=BH06088&lang=original). The longer witness [BH00703 ¶¶17–21](https://portlandiator.github.io/PI_browser/?id=BH00703&paragraph=17&lang=original) has both the doxology and the oath. Its catalog incipit agrees with the full published letter. The manuscript Or 15693.138 was not examined.

The two inventory records agree poorly in exact words in the first part of the paragraph. For example, several conjunctions separated in one text are joined to the following word in [the other](https://portlandiator.github.io/PI_browser/?id=BH00703&paragraph=20&lang=original). The inventory does not link the longer record to this published item in our index. Exact 12-word runs cover just 321 of 1,070 words of the full published document in BH00703, which therefore survived the near-copy exclusion. All six compact-letter checks reject the apparent switch. Once the spacing is taken out of the way, the *whole paragraph* has a close parallel in BH00703. An archive built out of both individual works and selections would overcount independent testimony here.

### Where genuine quotation matters

* [BH00015 ¶77](https://portlandiator.github.io/PI_browser/?id=BH00015&paragraph=77&lang=original) quotes the Tablet of Fu’ád. The text explicitly says that several verses intervene and then continues with سوف نعزّل. Compare [BH01494 ¶13](https://portlandiator.github.io/PI_browser/?id=BH01494&paragraph=13&lang=original) and the named quotation in [BH00008 ¶¶254–255](https://portlandiator.github.io/PI_browser/?id=BH00008&paragraph=254&lang=original). Part of the right-side match comes much later from an address to the king of Paris, also explicitly quoted in [BH00008 ¶¶55–60](https://portlandiator.github.io/PI_browser/?id=BH00008&paragraph=55&lang=original). The formula separating excerpts of Fu’ád survives all nine settings. It is evidence for selective quotation. It does not make BH00008 the source of the work that quotes this passage.
* [BH00008 ¶204](https://portlandiator.github.io/PI_browser/?id=BH00008&paragraph=204&lang=original) names the Sūrih of Mubáhilih and says it is giving portions of it. [BH03710 ¶¶4–9](https://portlandiator.github.io/PI_browser/?id=BH03710&paragraph=4&lang=original) is a Persian narrative with parts of the same address in Arabic, including an omission. [Cole’s parallel texts and notes](https://bahai-library.com/bahaullah_cole_divine_test) distinguish several accounts. The change of parallel survives three of the nine settings. In the official passage the discourse continues across the supposed break. Both comparison texts appear to quote parts of it.

**Practical rule.** When a procedure puts a passage together from several texts, try to reconstruct it with one existing passage while allowing plausible orthographic variation. Also inspect the intervening words. A change of parallel alone cannot establish how a passage was composed.

## Reproduce

Use [the same inputs as the physician study](physician.md#coverage-and-reproduction), NumPy and Python 3.12. For the optional direct anthology comparison, save [the Bahá’u’lláh section](https://www.bahai.org/fa/library/authoritative-texts/compilations/nar-va-nur/2#423929594) as NAR. Its normalized excerpt has SHA-256 `3d3ddc8fb493cd69ad048a94ca5f8ab906850f5f5afb5c27f1eb2c33aeec28ec`. Omitting the last argument to shift_audit.py skips only that live-edition check.

```bash
D=research/formula-readings
OUT=$(mktemp -d)
python3 -B "$D/source_shift.py" "$COLLECTION" "$RAW" "$BRL" "$OUT"
python3 -B "$D/shift_audit.py" "$COLLECTION" "$BRL" "$OUT" "$NAR"
python3 -B "$D/shift_check.py" "$COLLECTION" "$RAW" "$BRL" "$OUT"
for f in "$OUT"/shift-*.csv
do
    cmp "$f" "$D/data/$(basename "$f")" || exit 1
done
```
