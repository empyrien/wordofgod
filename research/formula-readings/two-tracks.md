# How can a short reading sound right when the words are in the wrong order?

A series of reading tests led us to a [specific problem in a prayer of the Báb](eye.md). It also gave us an example where a **known rearrangement** of Bahá’u’lláh’s words changed the apparent meaning in Persian.

## The fire and the seas

Look at [BH03328 ¶1](https://portlandiator.github.io/PI_browser/?id=BH03328&paragraph=1&lang=original). It first mentions someone’s name at the Throne. A second thought begins with “Today”. Our working glosses distinguish the original from a control we made ourselves.

| Reading | Where بنار محبت الهی, “with the fire of divine love,” appears |
|---|---|
| Source | Today you must be so ablaze **with the fire of divine love** that the seas of the world cannot extinguish it. |
| Artificial control T60 | … mentioned your name **with the fire of divine love** at the Throne. Today you must … |

The study moved the last three of twelve consecutive words to positions four to six while preserving their internal order. No one picked those three words for meaning. The artificial form passed the tests against rearranged single words, pairs and triples and a model reader accepted it. The following words were held back from that reader. When a new reader saw them, it singled out exactly the displaced phrase in K31. A recognition of meaning by itself does not authenticate the reading.

## A second reader sees more of the same 90 texts

The first 12-word readings came from three groups, Arabic of the Báb, Arabic of Bahá’u’lláh, and Persian of Bahá’u’lláh, ten real and twenty artificial each. The latter had passed two automatic order comparisons. The reader saw no scores, source labels or quotas. We [then specified](two-tracks-context-plan.md) an extension of up to 12 real words on each side in the same paragraph. We had both sides available in 81 of the 90. We reassigned labels and used new Claude Code sessions. C indicates a connected fragment, including a grammatical formula. D means disordered and U uncertain. Only C counts as readable.

| Cases | Connected in isolation | Connected with context |
|---|---:|---:|
| Inventory order, 30 | 30 | 29 |
| Altered, 60 | 6 | 1 |

No previously rejected item became a positive. Of the six controls initially judged coherent, four changed to D and one to U. That meets the diagnostic goal. Reader variability and familiarity with material are possible confounders. Both sets of judgements came from the same service. The 90 examples were selected after seeing results on other sentences. The comparisons test a way to investigate candidate passages, not what proportion of every possible rearrangement would fool a reader.

* **A change even the extra context did not expose.** In [BH04270 ¶2](https://portlandiator.github.io/PI_browser/?id=BH04270&paragraph=2&lang=original), من قبل (“formerly”) follows قد ذكرناك (“We mentioned you”). Moving it after بلوح لاح can still make sense. It can now describe when a Tablet shone forth. The altered T79 and K30 were judged coherent. [INBA 51 p. 386, item 402](https://www.datocms-assets.com/74307/1663876254-inba_v051.pdf#page=389) clearly gives the first order, after اليوم الموعود and before بلوح. The two words at either end of the 12 were unchanged. A cut at both boundaries alone would miss the problem.
* **A real inventory order that sounded wrong.** K67, [BB00615 ¶2](https://portlandiator.github.io/PI_browser/?id=BB00615&paragraph=2&lang=original), includes a word for “refuge” in an apparently incongruous place. A photograph and a previously published reading show the shorter electronic version is missing text there. We retained this as a failure of the test against the inventory order. [The prediction before reading the page](context-hand-plan.md).
* [All 90 before](data/two-triple-blind.csv) · [pairing and cuts](data/two-context-deck.csv) · [all 90 after](data/two-context-blind.csv) · [all comparisons](data/two-context-judge.csv).

## Why we used these controls

In one handwritten copy a [person’s name interrupts a blessing](inlaid.md). Could we locate a second coherent thought simply by noticing where a sentence starts, ends, and starts making sense again if the middle is lifted out? Claude Code proposed and wrote [this procedure](two_tracks.py). It uses counts of words, pairs and triples trained in separate paragraphs. It tries a contiguous interruption of 4 to 16 words. The two boundaries, the proposed new phrase and the words remaining must all support the reading.

**One flag in 5,737 untouched paragraphs.** At [BH00923 ¶10, words 54–63](https://portlandiator.github.io/PI_browser/?id=BH00923&paragraph=10&lang=original), after يا امائي, the reader encountered لا تحزن من مصائب الدّنیا انّها تفنی و لا تدوم. The sense is roughly “Do not grieve over the troubles of this world. They pass and do not last.” It is followed by an exhortation to rejoice in God’s decree and another explanation. The two imperatives belong together. I have not checked the physical witness listed as BLIB Or.15730.012c. In an [initial test](data/two-tracks-panel.csv) a separate reader correctly identified this item X12 as the only unmodified case besides distinguishing seven real additions and seven shuffles. Some alterations were easy, including a spelling cue. [All 15 decisions](data/two-tracks-first-reader.csv), N native, S inserted, D disordered.

**A boundary test can fail as a test of meaning.** With the cut chosen for a strong bond in the surrounding words, 1,755 of 4,356 Arabic additions were found exactly. The same rule also found 260 of their scrambled counterparts. A uniform cut found just 311 of 4,521 real additions and 47 of their shuffles. In Persian the counts were 318 and 18 at 929 strong cuts, 24 and two at 1,216 uniform cuts. The [original targets](two-tracks-plan.md) for use across arbitrary cuts failed. [Counts and exclusions](data/two-tracks-size.csv) · [breakdown](data/two-tracks-summary.csv) · [flag](data/two-tracks-flags.csv).

**A harder experiment.** We [tested 8–16 words in different paragraphs](two-tracks-transfer-plan.md). No eligible split occurred in the unaltered texts. At 4,444 strong cuts in Bahá’u’lláh’s Arabic, 1,464 intact insertions were found. So were 792 with the interior rearranged but two words preserved at either end, compared with 22 when shuffling everything. In the Báb’s Arabic the counts were 423, 205 and five at 1,934 strong cuts. Repeated insertions of the same paragraph make these counts dependent. [All arms, including uniform cuts](data/two-transfer-summary.csv).

We [required a good interior order](two-tracks-middle-plan.md). The first set of 1,464 positives became 1,460 and the 792 became 61. But the interior test still accepted 155 of the 240 previously located shuffles of **intact pairs**. On a separate [masked set](data/two-middle-deck.csv) of 96 difficult cases from the two authors, Claude readers called all 32 normally ordered passages coherent, plus six of 64 alterations. Five of the six were labelled formulaic. In M40, for example, divine epithets in [BH03162 ¶9](https://portlandiator.github.io/PI_browser/?id=BH03162&paragraph=9&lang=original) still make sense in a different order. [Model results](data/two-middle-summary.csv) · [decisions](data/two-middle-blind.csv) · [totals](data/two-middle-judge.csv).

**When blocks get longer, the test has to change.** We added [an exact comparison of all pair orders](two-tracks-pairs-plan.md), with a separate check on 1,628 fresh 12-word spans. The middle and pair comparisons together accepted 999 of 1,190 real BH Arabic passages but also **729** permutations of four three-word blocks. We [added the requirement](two-tracks-triples-plan.md) to beat all 23 other orders of those four blocks without a tie. This is a correction on the very examples which suggested it.

| Author and language | Real order accepted | Shuffled triples accepted | Whole words | Interior | Pairs |
|---|---:|---:|---:|---:|---:|
| Báb Arabic, 117 per arm | 34 | 4 | 0 | 0 | 3 |
| Bahá’u’lláh Arabic, 1,190 | 602 | 29 | 5 | 3 | 25 |
| Bahá’u’lláh Persian, 321 | 103 | 14 | 2 | 2 | 6 |

Only the second row met the goal of retaining half the originals with ten times fewer accepted examples in every control. The previous pair comparison had treated equality at exactly ten to one too strictly. The table now uses the planned inclusive criterion, which affects the BB reading deck. No jointly required language and numerical test met the targets across all three groups on the subsequent 90-item deck. [Pairs](data/two-pair-summary.csv) · [triples](data/two-triple-summary.csv) · [90-item panel](data/two-triple-judge.csv).

## Reproduce

Use this directory, the [local inventory preparation](../partial-inventory/README.md) and a separate PRIVATE directory. The blind decisions are fixed observations. The tests recreate the order, alternatives and anonymous stimuli. Keep the stimulus files local.

```sh
mkdir -p "$PRIVATE/inner"
python3 -B two_tracks_test.py "$RAW" data "$PRIVATE/two-tracks.csv"
python3 -B two_tracks_blind.py "$RAW" data "$PRIVATE/two-tracks-items.txt"
python3 -B two_tracks_transfer.py "$RAW" data "$PRIVATE/two-transfer.csv"
for step in deck rank judge
do
  python3 -B two_tracks_middle.py "$RAW" data "$PRIVATE/inner" "$step"
done
python3 -B two_tracks_pairs.py "$RAW" data
for step in deck judge
do
  python3 -B two_tracks_triples.py "$RAW" data "$PRIVATE/inner" "$step"
  python3 -B two_tracks_context.py "$RAW" data "$PRIVATE/inner" "$step"
done
```
