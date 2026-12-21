# One gate, many gates

[The original forecast](gates.md) · [Plan](between-plan.md) · [Before the new answers](https://github.com/empyrien/wordofgod/blob/1939307a0dea34fdb536e3aae626596c5603385d/research/when-four-hundred/records/between-first.md) · [All answers](middle-answers.csv.gz) · [Counts](middle-results.json)

**Two Tablets share a clause in which just two words change. We recovered both verbs. Ordinary Arabic makes the same prediction.**

## Compare directly, reading each cell right to left

| Work, printed inventory | Before | Verb | Noun | After |
|---|---|---|---|---|
| [BH00616 ¶3.20, p. 163](https://bahai-library.com/pdf/p/phelps_inventory_vol_77_Writings-of-Bahaullah-in-Akka-year-1303-A.H.-%281885-1886%29-part-I.pdf#page=178) | الذي به | **فتح** | باب | العلم و العرفان علي |
| [BH05492 ¶2.125, p. 158](https://bahai-library.com/pdf/p/phelps_inventory_vol_88_Writings-of-Bahaullah-in-Akka-year-1306-A.H.-%281888-1889%29-part-I.pdf#page=175) | الذي به | **فتحت** | ابواب | العلم و العرفان علي |

Roughly, “through whom the gate of knowledge and recognition was opened” and “through whom the gates of knowledge and recognition were opened.” The unvocalized forms permit more than one reading. For the **verb** this is a clean gain of 400. For **both changed words**, فتح باب gives 488 + 5 = 493, فتحت ابواب gives 888 + 12 = 900. The clause gains **407**. The inventory readings were checked on the linked pages. They are working transcriptions, not independent diplomatic editions.

The individual verbs were in the [advance file](https://github.com/empyrien/wordofgod/blob/179e08dad466087973f62ca9bddc7944add37ad9/research/when-four-hundred/records/gate-guesses.csv.gz) before scoring. Neither was a previously marked target. Both paragraphs had appeared in earlier searches. We **matched the clauses afterward**. [Every pair](middle-pairs.csv.gz) includes failures. Take the first example in different works with the same word immediately before the verb and the same word after the noun.

| Information supplied | Pairs | Both words right | Both reversed |
|---|---:|---:|---:|
| Only matching surroundings and singular/plural | 79 | 18 | 0 |
| Same, both target positions unmarked | 43 | 8 | 0 |
| Restrict both answers to فتح or فتحت | 24 | 19 | 0 |

The last row constructs its pairs after filtering. It can select different works. The order in the table runs from singular to plural by construction. It says nothing about which Tablet came first.

### Two further parallels

After seeing the first pair, we checked all 25 widths from one to five words on each side. At two preceding and four following words, four of ten pairs worked, including three of nine without earlier target flags. Two of the latter are shown below along with the first pair above. This is an exploratory width, with overlapping phrases. The words in the gap are again **فتح باب** and **فتحت ابواب**.

| Shared words before | Shared words after | Singular | Plural |
|---|---|---|---|
| الذين بهم | العرفان علي من في الامكان | [BH06023 ¶2.43, p. 239](https://bahai-library.com/pdf/p/phelps_inventory_vol_83_Writings-of-Bahaullah-in-Akka-year-1304-A.H.-%281886-1887%29-part-IV.pdf#page=258) | [BH01537 ¶2.53, p. 85](https://bahai-library.com/pdf/p/phelps_inventory_vol_83_Writings-of-Bahaullah-in-Akka-year-1304-A.H.-%281886-1887%29-part-IV.pdf#page=104) |
| الذي به | اللقاء علي من في | [BH07236 ¶3.32, p. 111](https://bahai-library.com/pdf/p/phelps_inventory_vol_61_Writings-of-Bahaullah-in-Akka-year-1297-A.H.-%281880%29-part-II.pdf#page=126) | [BH09843 ¶2.9, p. 380](https://bahai-library.com/pdf/p/phelps_inventory_vol_39_Writings-of-Bahaullah-in-Edirne-year-unknown-%281864-1868%29-part-III.pdf#page=407) |

## A control that explains the result

After **به**, predict فتح before باب and فتحت before ابواب without restricting the word. The result was **83/93** first cases, including 37/42 with unmarked target positions. Always short scores 50, always long 38. Learning the usual word from the noun and word **after** it in other Tablets scores 54.

We then learned from the word **before** the blank and the noun, leaving out the entire Tablet. [This second control](agreement.py) gives **the very same 93 guesses**, including the ten mistakes. It still does so after excluding every matching four-word surrounding context from training. Across all 1,526 first positions that control gets 751 against 303 for the original rule. Trying the longer context first and using shorter matches as needed gets 805.

A nonhuman broken plural can take feminine singular agreement. Compare [the classical discussion of agreement](https://www.ihyaussunnah.co.uk/kutub/sharh-ibn-aqil/29) and [Hanitsch on the variation](https://www.orientalistik.phil.fau.de/files/2024/09/2024.Melanie.Hanitsch_DOT_Masculine_Plural_Personification.pdf#page=2). The pattern can arise in a passive clause. We cannot read vocalization or agency directly from the count. Neither the comparison nor the control needs a special numerical instruction.

## What the three earlier misses taught us

Sometimes the people for whom the doors open come between the verb and the noun. With علي one to three intervening words before باب or ابواب we predicted **يفتح** immediately before علي. That got 154/376, or 140/345 first per work. Allowing الله between the blank and علي yielded 7/11 at that separate position. The other four read ليفتح three times and سيفتح once. See [BH03157 ¶7.32, INBA 41 p. 323](https://www.datocms-assets.com/74307/1659043431-inba_v041.pdf#page=325). The normalized علي can also be a name.

In reverse, predicting ابواب after يفتح, optional الله, علي and one intervening word got 85/182, or 79/173 first. These directions can disclose each other's answers. The sole strict reverse trigger in BH02629 ¶6 gave **ما، يغنيك، عن** at 22–24. None is ابواب. The earlier census of gate nouns makes the absence of earlier marks an adverse selection here.

In the old positions immediately before the gate noun, **115** words worth 888 were فتحت and **five** تفتح. Immediately before علي, **11** were فتحت and **51** تفتح. Moving the blank reverses which spelling predominates without changing the sum. [Can we say which end takes ت?](bounty.md)

## A real subtraction

In the other test [BH05031 ¶4.37–43, p. 216](https://bahai-library.com/pdf/p/phelps_inventory_vol_39_Writings-of-Bahaullah-in-Edirne-year-unknown-%281864-1868%29-part-III.pdf#page=243) reads **تالله إني ما تحركت إلا بأمره كما ما تحرك إلا بذكري وثنائي**. In the contrast between “I” and “He” the final ت drops. **تحركت → تحرك** is 1,028 → 628. The second word had no earlier target flag, but the paragraph was previously searched. Across all 94 parallel ما … إلا positions there were **zero** successes for the initial-alif rule, this **one** for the final-letter alternative, and **three** from simply copying. The successful sentence shows how the change can happen and how rarely that rule suffices.

[Guesses](middle-guesses.csv.gz) · [Source list](middle-sources.json) · [Check the comparisons](../reproduction.md)
