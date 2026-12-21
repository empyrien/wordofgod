# Does the rule travel?

[The instruction and the two orders](README.md) · [Plan](reversal-plan.md) · [All candidates](faculties.csv)

## The same construction in two Arabic texts

The Báb repeatedly uses ذرّ, associated here with the primordial
covenant, before a term for a human faculty or aspect. With the order
of those terms reversed, compare what comes **after** each one.
These are working glosses. The table represents positions in the text,
without assigning the two writings a direction that they do not name.

| Place | Commentary on the Cow, Q 2.27 | Reply, BB00026 | Comparison |
|---|---|---|---|
| 1 | ذرّ الأفئدة · hearts | ذرّ الأجساد · bodies | Divine unity in both |
| 2 | ذرّ العقول · intellects | ذرّ النفوس · souls | Muḥammad, explicitly His prophethood in the reply |
| 3 | ذرّ النفوس · souls | ذرّ العقول · intellects | Imamate, authority of Muḥammad’s successors |
| 4 | ذرّ الأجسام · bodies | ذرّ الأفئدة · hearts | Love of the Shí‘a in the first. The second refers to what was intended in creation and a first speaker. No exact identification assumed |

* [BB00008 ¶207](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=207&lang=original)
  begins at the foot of [INBA 69, p. 220](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=222)
  and continues at the top of [p. 221](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=223).
  The first term occurs just before the page turn.
* [BB00026 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00026&paragraph=3&lang=original)
  is on [INBA 98, p. 122, last four lines](https://www.datocms-assets.com/74307/1659040812-inba_v098.pdf#page=124).
  The sequence is also chronological, beginning with Adam, the mission
  of Muḥammad and Ghadír. The two words for bodies **differ**. This
  is a semantic reversal. A literal reversal of all four words fails.
* In the [Treatise on the Four Pillars, BB00023 ¶66](https://portlandiator.github.io/PI_browser/?id=BB00023&paragraph=66&lang=original)
  the Báb cites earlier authorities, speaks of body, soul and intellect
  as preliminaries to the appearance of the heart, and also gives the
  terms in that reverse order. The wider tradition matters. These are
  not three statistically independent random orders.

The wording in “All Food” expressly changes the direction. Does that
also explain these two lists? The [direction check](directions.csv)
found no matching direction label within 250 words on either side
of any of the three examples. Only 36 words precede BB00026 ¶3. The
single root hit at ¶7 concerns what befell the speaker, not a change
of order. The analogy is real enough to examine. It cannot decide
the direction by itself.

## Trying to fill the gap

[Fixed before opening the four words](missing-middle-plan.md) · [Persian Bayán VI.19, ¶1192](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=1192&lang=original)

The [index of ذر](dharr.csv) returned hearts, selves and bodies with
the second place missing. We had already seen the first, third and
fourth topics. We predicted the second one from the Arabic list in
the same direction. The exact four-token reading in the transcription
was the test.

| ¶1192 | 39 | 40 | 41 | 42 |
|---|---|---|---|---|
| Main prediction | عقول | اقرار | بنبوت | ودر |
| PI | ارواح | اقرار | بنبوت | در |
| Match | No | Yes | Yes | No |

**Two of four tokens.** The middle two say “acknowledgement of
prophethood”. The first is **spirits**, the alternative we had recorded.
They remain distinct from intellects. At [INBA 62, p. 237, near the
foot](https://www.datocms-assets.com/74307/1741865146-inba_v062-full-doc.pdf#page=241)
I read ارواح and a wāw before the next در. That would support the
conjunction. It cannot restore the predicted noun. The whole unspaced
string fails as well. The immediate surroundings strongly constrain
the grammatical form. This is a prediction of a familiar doctrine,
without a probability assigned.

Adding روح and ارواح to the search returned exactly this one
additional place. No new four-term series appeared. The [other
literal hits](dharr.csv) include the two endpoints in BB00001 ¶1280
and BB00046 ¶7 and a single ambiguous نفسه in BB00009 ¶428. The
Persian list ends with acknowledgement of the Gate. This helps
explain why terms and fourth members should not be interchanged by
hand. No matching ذر construction with a tested faculty followed
in the BH inventory.

## How selective is the reversal?

[Program](turn.py) · [Candidate first and last expressions](first-last.csv) · [Verification](comparison.py)

We counted consecutive different faculty labels, reducing runs of
the same label to one and using the shortest outer span. The
broad word forms catch ordinary pronouns and unrelated words.
A cue is a stem in the preceding 75 tokens. “Descend” is especially
common in language about revelation. These are overlapping windows.
The two accuracy columns below count mechanical agreement with the
latest cue, **before** checking subject or meaning. BB00247 is excluded.

| Maximum words | Vocabulary | BB windows | BB correct / cued | BH windows | BH correct / cued |
|---|---|---:|---:|---:|---:|
| 180 | fuʾād for heart | 19 | 1/4 | 12 | 1/5 |
| 500 | same | 38 | 1/7 | 38 | 1/9 |
| 180 | also qalb | 19 | 1/4 | 21 | 1/9 |
| 500 | also qalb | 41 | 1/7 | 63 | 2/15 |

The four words at [BB00247 ¶66](https://portlandiator.github.io/PI_browser/?id=BB00247&paragraph=66&lang=original)
occur **before** the descent label. The later ascent has both labels,
with ascent last. The text gives a much better instruction than the
75-token proxy. The preceding-cue test would not identify both sides
even in the teaching example.

* The two 180-word descending matches are [BB00011 ¶211](https://portlandiator.github.io/PI_browser/?id=BB00011&paragraph=211&lang=original)
  and [BH01697 ¶2](parallel.md). Only the first gives four parallel
  assignments. The nearby stem is not a direction instruction.
  [BB00007 ¶188](https://portlandiator.github.io/PI_browser/?id=BB00007&paragraph=188&lang=original)
  includes spirits as an additional member between souls and bodies,
  and fails the direction prediction.
* No second disjoint reversed pair of complete windows occurred
  within a work using the main vocabulary, even at 500. Two forward
  repetitions occur in BB00008 and BB00011. Adding qalb and allowing
  500 gives two long reversal candidates, BB00014 ¶¶41–44 vs 67–72
  and BH00020 ¶¶56–59 vs 77–80. Neither is the predicted order or
  a repeat of the four devotional assignments. The latter crosses
  separate paragraphs and includes ordinary uses of نفس.
* Of 122 broad first/last hits, the explicit contiguous expression
  فاجعل الاول الاخر occurs at the original site alone. Compare
  [BH00766 ¶2](https://portlandiator.github.io/PI_browser/?id=BH00766&paragraph=2&lang=original)
  where the Last is made sovereign over the First, without a list to
  rearrange. The screen is limited to the implemented word forms.
* [BB00247 ¶71](https://portlandiator.github.io/PI_browser/?id=BB00247&paragraph=71&lang=original)
  calls the four words one and discusses points and abjad. A natural
  reading of one and one with three points is 1 and 1000, consistent
  with the [place-value examples](../machine/README.md). This remains
  an interpretation of the analogy. It supplies no text address,
  selection interval or new sentence. The first/last association need
  not imply temporal priority.

The clean result is a local operation of assignment. Reversing a
whole string, reversing one column and reversing the order of clauses
are different hypotheses.
