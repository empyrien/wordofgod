# Eight words after eight equal numbers

**One five-word opening looked possible. Its three-word continuation failed.** Claude Code and Codex each rejected or expressed uncertainty about every one of the 23 complete sequences. Both recognized 22 of the 23 intact eight-word controls. Both also accepted a five-word opening taken after the same markers in unrelated works. We cannot distinguish these two short openings by how readily a meaning suggests itself.

## A Persian case we can check against the pages

Every marker below totals **100**. The first is **ملیک** (40 + 30 + 10 + 20). Keep the word immediately following it, then do the same after each next word worth 100, without choosing for meaning. In the [*Mathnaví*](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668631/1) this gives the following series. Numbers at left count couplets from the opening of the poem. The Persian display restores familiar letter forms after scoring. The readers saw [normalized words](data/masnavi.csv).

| Couplet | Word worth 100 | Next word | INBA 30 manuscript page and line |
|---:|:---:|:---:|---|
| 11 | ملیک | عرش | [131.11](https://www.datocms-assets.com/74307/1659043615-inba_v030.pdf#page=69) instead has **فضل** |
| 41 | طائف | اندر | [134.5](https://www.datocms-assets.com/74307/1659043615-inba_v030.pdf#page=71) |
| 107 | صبح | آمد | [139.11](https://www.datocms-assets.com/74307/1659043615-inba_v030.pdf#page=73) |
| 113 | نمود | آنگه | [140.5](https://www.datocms-assets.com/74307/1659043615-inba_v030.pdf#page=74), no clear madda |
| 126 | صبح | از | [141.6](https://www.datocms-assets.com/74307/1659043615-inba_v030.pdf#page=74) |
| 167 | کف | تقدیر | [144.11](https://www.datocms-assets.com/74307/1659043615-inba_v030.pdf#page=76) |
| 177 | مانده | این | [145.9](https://www.datocms-assets.com/74307/1659043615-inba_v030.pdf#page=76) |
| 211 | کف | او | [148.7](https://www.datocms-assets.com/74307/1659043615-inba_v030.pdf#page=78), very close spacing |

**Five words.** عرش اندر آمد آنگه از. One reader made the throne the subject of “came in.” The other read movement into the throne. Even their agreement that a fragment was possible concealed a disagreement about what it said. The fifth word is a preposition, *from*.

**Eight words.** Add تقدیر این او. The first new word, *decree*, fits the preposition. Then *this* and *he* have no clear roles together. A separate review considered a break after *by this one’s decree*, making *he* the start of another clause. That could work with a continuation. The ninth and last eligible site is **صبح → روحانی** in couplet 217. It supplies no verb and no clear resolution. All of these are assembled fragments. None is a quotation from Bahá’u’lláh.

**Check the near miss.** At all eight positions [the printed poem, pp. 308–316](https://bahai-library.com/bahailib/205.pdf#page=1), the inventory (BH00108) and the [Reference Library document](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668631/138668631.docx) agree on the two words after normalization. [Recounting every 100](masnavi.py) through the ninth site in the last two sources returns the same nine pairs even though the **absolute positions differ**. In INBA 30 one word changes at the sampled locations. Claude Code independently read **ملیک فضل** from an image detail without the expected alternative. *Grace came in* makes for a plausible opening, but the obstacle is seven words later. We compared the eight handwritten couplets. The manuscript check is not a fresh census of every intervening word in that copy.

## Every attempt and its controls

We [froze the sampling rule](long-plan.md) after inspecting counts and addresses. Within each work, take consecutive occurrences of a given value. Adjacent markers must have different spellings, be at least ten positions apart, and pass the [repetition, letter and comparison filters](coverage-plan.md). No skipping over a failed site. Use all 23 runs with at least eight surviving sites, even when they fail the separate 20-pair coverage test for aggregate direction. Four blinded packets contained one of each run’s four alternatives. Each packet went to both a Codex reader and a Claude Code session. We [archived decisions on the first five words](https://github.com/empyrien/wordofgod/commit/4c56a4072c5b5f59ad0269b5262f70b670ad0129) before presenting the eight to new readers with fresh labels and order.

| Each condition has 23 readings | Both accepted five | Both accepted eight | All four judgments positive | First reading still fits |
|---|---:|---:|---:|---:|
| Consecutive equal values | 1 | 0 | 0 | 0 |
| Identical markers in other works | 1 | 0 | 0 | 0 |
| Same eight words shuffled | 0 | 0 | 0 | 0 |
| Continuous passage from the same work | 21 | 22 | 20 | 18 |

An uncertain answer cannot count as acceptance. The final column is a conservative review of the meanings after unmasking. Two intact passages required at least one model to change the sense of its earlier gloss. In one, **الف** read as the letter alif became *a thousand*. In the other, the person lamenting became the person lamented. The one opening from the alternative locations (T5411) ended with a noun awaiting its dependent. A conjunction immediately followed it. This shows why a convincing opening needs a continuation.

This is a small, dependent sample. Eleven runs come from one work, BH00002, and three more from BH00020. The six Arabic-labelled and seventeen Persian-labelled passages can include both languages. The models could have seen parts of the intact works before, and their linguistic judgments are fallible. The calibration worked well on familiar prose. A different device, spacing, or language register remains open. This comparison cannot answer whether the Writings in general contain additional text.

[Full coordinates and identifiers](data/long-deck.csv) · [Five words](data/first-five.csv) · [Eight words](data/all-eight.csv) · [Changed senses](data/sense-shift.csv) · [Scores by model](data/long-summary.csv)

### Replay

Build the site cache with [coverage.py](coverage.py) and keep the packets local. A global word position counts from one in the concatenated works in the order in the private works.csv. Marker positions count from one within a single work. [The packet builder](long.py) retains the exact reader instructions. The verdicts are model outputs. The program scores the archived decisions.

```sh
python3 -B coverage.py "$RAW" "$OUT" "$PRIVATE"
python3 -B long.py "$RAW" "$PRIVATE" "$OUT"
python3 -B long_score.py data "$OUT"
python3 -B masnavi.py "$RAW" "$MASNAVI_DOCX" "$OUT"
```
