# When the first becomes last

**The Báb reverses one list and keeps a second in order.** In the
[Commentary on “All Food”, ¶¶66–71](https://portlandiator.github.io/PI_browser/?id=BB00247&paragraph=66&lang=original)
the Báb describes descent, then tells the reader how to ascend. At
the turn He says **فاجعل الأوّل الآخر**, roughly “make the first last”.
The assignment changes for **every** faculty. The order of the four
devotions stays the same. The wording changes from naming acts to
giving phrases to say.

| Devotion, in textual order | Descent, ¶¶66–69 | Ascent, ¶70 | Words on ascent |
|---|---|---|---|
| Glorification | Heart | Body | سبحانك اللهم |
| Praise | Intellect | Soul | الحمد لله |
| Affirming unity | Soul | Intellect | لا إله إلا الله |
| Magnification | Body | Heart | الله أكبر |

Read the two sides of the leaf in Berlin 3655. In [165r, lines 7–19](https://content.staatsbibliothek-berlin.de/dc/1737970457-0333/full/full/0/default.jpg)
the series begins with **فؤادك، عقلك، نفسك، جسمك**. In
[165v, lines 1–9](https://content.staatsbibliothek-berlin.de/dc/1737970457-0334/full/full/0/default.jpg)
the descent ends, the instruction appears, then the **same four words**
occur in the opposite order. The earlier description of the body at ¶69
also uses جسدك. [Positions in the digital text](evidence.json) are
one-based. The translation labels are working glosses. The catalogue
gives Berlin as a source of the text, so this checks the reading
without implying independent transmission.

There are two different questions here. Can we recognize a **rule
of order stated in the text**? Yes. Can we use that rule without the
instruction to find the next words of a separate Tablet? We have no
demonstration of that. This passage has been [used previously](../two-counts/nine.md).
We make no claim of historical priority. The new work here is the
comparison of the two assignments, the checks in other works, and the
record of where following the pattern would give the wrong answer.

## What the comparison led to

1. **Two accounts of the covenant.** A recurring Arabic phrase frames
   the same four faculties in opposite directions. The first three
   theological themes stay in the same places. The fourth is less clear.
   In a four-token gap in the Persian Bayán we got “acknowledgement
   of prophethood” right and the first noun wrong.
   [See each word, image and counterexample](order.md).
2. **Two passages of Bahá’u’lláh.** The only short match for the forward
   list breaks across a change of subject. But the paragraph has a
   striking play on two prepositions. Another Tablet has the same
   alternation with an interruption. The test over other writings did
   not establish an excess of alternation.
   [See the seven clauses and the counts](parallel.md).
3. **A geometric control.** We tested for two four-word columns recurring
   at regular intervals, with just one column reversing. The five apparent
   positives all reuse the same shorter wording. None occurred in the
   sampled BH works. [Compare all 24 orders](paired.md).
4. **The prayer that led here.** Fourteen names follow a prayer on the
   opening formula. A list of four rivers and another of four devotions
   follow in turn. The Báb pairs those rivers with those devotions in
   the commentary above. His color correspondences warn against simply
   matching lists by row number. [Inspect the prayer and its gaps](prayer.md).
5. **The original questions from PR 9.** Two copies keep the awkward
   arithmetic. A likely singular mirror is distinguishable from ranks.
   The Persian Bayán's directions involving sīn and mīm become clearer
   at a line break. [Check the readings](witnesses.md).

## What is and is not a test

The Báb's prayer was located through the inventory. Six of its opening
initials were known when we tested the continuation. The «All Food»
reversal came to light during the comparison of the three lists,
before the [transfer protocol](reversal-plan.md). The opposing
covenant sequences were seen before the [search for further uses](covenant-plan.md).
The [Persian gap](missing-middle-plan.md) and [clause structure](eight-plan.md)
were specified before their missing words were displayed. These are
limited forecasts within previously searched works. The plans and code
were committed locally in sequence and published together. They are
an audit trail, not an independent time-stamping service.

BB and BH are Partial Inventory identifiers for records attributed
to the Báb and Bahá’u’lláh. We used 651 and 11,661 available original
records respectively. They include excerpt material, variant readings
and repetition. The entire corpus of either author is not available
here. Paragraphs and spacing in PI are editorial. Stripping vowel
marks and folding Persian letters can merge distinct forms. Only the
preposition comparison uses a significance test. All other counts
here are diagnostic or descriptive.

## Reproduction

Use Python 3.12 and NumPy for the last script. Point COLLECTION to
data/collection in the [pinned PI Browser tree](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection).
[The reader](../partial-inventory/inventory.py) checks archive digests
and exclusions. From the repository root, run the following.

```sh
cd research/reading-checks
for study in mirrors letters positions streams fours turn covenant comparison alternation paired
do
  python3 -B "$study.py" "$COLLECTION" || exit 1
done
python3 -B fours.py "$COLLECTION" --expand
git diff --exit-code -- .
```

The manuscript readings are visual checks. Running the code checks
transcriptions, coordinates, arithmetic and search results only. No
script silently alters the sources. A repeated substring at an offset
does not establish how to read a passage. For a new claim, keep the
[original-language reading test](../../READING.md) alongside any
structural tests.
