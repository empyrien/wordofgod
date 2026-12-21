# Can the last words of successive phrases carry another thought?

Two short extracts from Bahá’u’lláh's Writings gave two readers substantially the same idea. **Neither thought continued when the next four pairs were uncovered.** Moving the selection one word earlier produced three such openings, one more than the proposed rule. The most promising longer comparison depended on words that change when the same passage is read from a manuscript.

[Fixed plan](plan.md) · [Opening locations](openings.csv) · [Longer samples](continuations.csv) · [Manuscript check](witnesses.md) · [Individual readings](votes/) · [Scores](scores.json)

## What was hidden from the readers

We asked a question about language with **no predicted sentence or subject**. In each original-language work, find its most frequent qualifying two-word refrain. Read the last two words before its return in each of four successive intervals. Preserve the resulting order. Each internal link has to work, even if the beginning or end falls inside a sentence. One more application, using intervals five through eight, tests continuation.

| Within one work | Pairs taken from four different places |
|---|---|
| Between returns of the same phrase | … a b c · … d e f · … g h i · … j k l |
| Proposed ending | b c · e f · h i · k l |
| Shift one word back | a b · d e · g h · j k |
| Preserve the pairs and change their order | h i · b c · k l · e f |

A further sixteen examples were continuous prose from other works attributed to the same author. All 112 items appeared in the same format. Two panels of three AI readers each gave every item one vote. Each reader saw a single version of a given family and had to gloss every word and explain all three joins. A separate, masked assessor compared their readings of **every** item both had accepted. No recognition was reported on the first pass.

## The two openings

These are experimental combinations, **never quotations**. Spelling here follows the test normalization. Dots mark joins across different places on the page. The English is a short account of what the readers proposed, with no claim that the grammar is secure.

**[BH00150, ¶¶5–17](https://portlandiator.github.io/PI_browser/?id=BH00150&paragraph=5&lang=original)** uses the words immediately before الذي به.

> برهانه بشر · بنور امرك · والسماء وبسلطانك · بهذا الامر

Both readers proposed that His proof gave glad tidings by the light of the command and heaven, and by His authority, concerning this matter. Here is what came next.

> مكلم الطور · بهذا الذكر · هذا الامر · عرفتني امرك

Neither continuation reader could connect “the Speaker of Sinai” to the preceding words and account for the remaining phrases. In the original, the proof belongs to an introductory formula. The proposed reading gives it a new role. The selected text is Arabic even though the catalogue labels the work Persian.

**[BH00182, ¶¶6–13](https://portlandiator.github.io/PI_browser/?id=BH00182&paragraph=6&lang=original)** uses the words immediately before را از.

> ان نفوس · اثار وقلوب · ناسوت انشاء · نمودند وخود

The two readers took those souls as bringing forth works and hearts of the earthly realm. The last word leaves room for a continuation about the souls themselves.

> فقير محتاج · واين ذليل · يكتا رحمتت · ارض جرزه

Both readers lost the construction. In the source, the Persian object marker را follows “those souls”. Removing the boundary makes it possible to treat that object as a subject. This is an example of how a plausible short reading can arise. [The source checks](witnesses.md) distinguish the handwritten evidence from the digital edition.

## What the controls showed

| Eight words | Both called it connected | Compatible interpretations | First half | Reserve | List or formula votes |
|---|---:|---:|---:|---:|---:|
| End | 3/32 | **2/32** | 1/16 | 1/16 | 11/64 |
| One earlier | 5/32 | **3/32** | 1/16 | 2/16 | 9/64 |
| Same pairs reordered | 1/32 | 0/32 | 0/16 | 0/16 | 13/64 |
| Continuous prose | 11/16 | 7/16 | — | — | 1/32 |

The 32 works were selected by fixed ranks among 129 eligible families. Both halves used the same procedure. All 32 triples were distinguishable. Across 224 votes, readers marked 138 disconnected, 34 lists or formulas, 37 fragments and 15 complete clauses. Endings beat earlier pairs in two families, lost in three and tied in 27. The one-sided paired sign probability is .8125. Against rearrangement the count was two wins, no losses and 30 ties, p = .25. Neither comparison met the specified requirement.

The stricter problem is calibration. The agreement criterion passed **5/8** genuine passages from Arabic-labelled works and **2/8** from Persian-labelled works. We required 6/8 per group. This experiment cannot reliably exclude connected eight-word fragments in either group. The work labels also overstate how cleanly the languages separate. Ten votes on Persian-labelled material identified the excerpt as Arabic and 25 as mixed.

## Did the next eight words help?

The [continuation plan](continuation-plan.md) included even the third joint target, [BH00648](witnesses.md#the-princeton-page), which failed the opening agreement check as a string of nouns. Two additional readers saw the three targets, their six matched comparisons and all sixteen continuous passages. The sealed second halves were used unchanged.

| Sixteen words | Reader T1 | Reader T2 | Both | Compatible interpretations in a secondary check |
|---|---:|---:|---:|---:|
| End | 0/3 | 0/3 | 0/3 | 0/3 |
| One earlier | 1/3 | 1/3 | 1/3 | 0/3 |
| Same pairs reordered | 0/3 | 1/3 | 0/3 | 0/3 |
| Continuous prose | 16/16 | 16/16 | 16/16 | 13/16 |

The readers recognized that some material recurred, flagging nine and thirteen items respectively. All versions appeared in the same follow-up packets. The [secondary assessment](follow-up.md) of the 17 joint positives found eight compatible readings in the Arabic-labelled controls and five in the Persian-labelled ones. For the one earlier extraction the readers agreed on “a banner of bounty” but disagreed on what the next nouns were doing. [See their full readings](witnesses.md#what-changed).

These are **selected** follow-ups. We did not continue every successful comparison from the original 32 works. The two lengths had different readers and selection. These counts cannot establish how much a longer sample improves accuracy. They do justify asking for longer, independently glossed samples before putting weight on a striking fragment.

## How to reproduce this

Run from this directory with Python 3.12, assertions on, and the public [PI Browser collection at c6ce6b9](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection) locally available.

```sh
python3 -B verify.py /path/to/PI_browser/data/collection
```

The verifier reads the pinned archives, checks the earlier interval coordinates for every chosen work, reconstructs each packet and both halves, and replays the saved assessments and [witness windows](windows.csv). It compares the derived files byte for byte. New machine or human judgments are separate replications. The original judgments came from independent GPT-6.2 Sol sessions in a single model family. The coordinator reviewed the sources and kept the first scores fixed.

| Stage | Record |
|---|---|
| Before interpretation | [Plan](https://github.com/empyrien/wordofgod/commit/c696b29) · [Cohort](families.csv) · [Assignment and both halves sealed](https://github.com/empyrien/wordofgod/commit/146b63f) |
| Initial readings | [Panel one](https://github.com/empyrien/wordofgod/commit/a0a5575) · [Panel two](https://github.com/empyrien/wordofgod/commit/cd274d4) · [Agreement](agreement.csv) · [Scored items](results.csv) |
| Continuation | [Packet rule](https://github.com/empyrien/wordofgod/commit/62c6edd) · [Selection](https://github.com/empyrien/wordofgod/commit/87e5636) · [T1 and T2](scores16.csv) · [Subsequent adjudication](agreement16.csv) |
| Textual controls | [Contiguous matches](reuse.csv) · [Witness replay](replays.csv) · [Six further readers](replay-scores.csv) |

The inventory locations count normalized words in each paragraph starting at one, before a standalone و is joined to the next word. A hyphen records the two positions joined in an item. The work's inventory record and paragraph identify the original. Controls preserve coordinates and checksums without duplicating full texts. In [reuse.csv](reuse.csv) zero means no contiguous match of at least three words across a join in the 12,312 pinned BB and BH records. Positions in that file refer to the derived sample. No three-word match spanned any join of the two accepted target openings or their continuations. This limited overlap check cannot exclude paraphrase or allusion.
