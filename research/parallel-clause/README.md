# A following clause helped readers agree on the wrong verb

In one of Bahá’u’lláh’s Arabic passages, **two blinded readers identified the subject and supplied the same plausible verb. Both missed the word on the page.** The difference matters for any attempt to move from grammatical fit to a specific reading.

The [earlier five examples](../when-four-hundred/requests/replication/README.md) raised the question. We set all five works aside. This is an internal experiment on previously surveyed originals, with new masked assignments. All readers were separate runs of the same AI model. Their agreement provides no independent human confirmation.

[Plan](plan.md) · [Assignment before readings](https://github.com/empyrien/wordofgod/commit/ecdc003) · [Reference judgements](https://github.com/empyrien/wordofgod/commit/31f941d) · [Two reader panels before scoring](https://github.com/empyrien/wordofgod/commit/4783196)

## The difference a verb makes

At [BH04684 ¶2, word 14](https://portlandiator.github.io/PI_browser/?id=BH04684&paragraph=2&lang=original) the readers saw the equivalent of

<div dir="rtl" lang="ar">

عن العالمين □ كل شيء بغنائه و خضع كل امر لامره المهيمن علي

</div>

The following **خضع كل امر** has the order “submitted, every matter.” Both readers with this continuation took **كل شيء**, “everything,” as the subject of the preceding verb. Both proposed **استغنى**, giving the sense “everything became self-sufficient through His wealth.” The text reads **يشهد**, “everything bears witness to His wealth.” These are working glosses. The experimental substitution is not a quotation.

Both readers who saw only the shorter frame abstained. One reader with a borrowed continuation also proposed استغنى. In [BH06181 ¶2, word 16](https://portlandiator.github.io/PI_browser/?id=BH06181&paragraph=2&lang=original) all six correctly supplied خضع. Those two sites were the entire primary sample. Both had a subject and the suffix ه. Neither tests discrimination of subjects from objects by itself.

## The comparison

The screen found 32 usable sites in 16 pairs of different works. Each of two three-reader panels saw every site in three conditions. A reader got only one version of any passage. For the borrowed condition we exchanged the seven words beginning at a following و between matched sites. The resulting line can be awkward. Only the shorter condition was obvious by length.

Two separate reference readers saw the actual word, with the following phrase removed. Both called 31 of 32 words finite verbs. They agreed on **14 subjects and four objects**. At thirteen more sites at least one reader withheld a role. Both classified the remaining word as nonverbal. A third reader identified seven distinct following finite clauses, two echoes, nineteen nominal links or ellipses and four other or unclear continuations. Only two of the seven finite clauses had an agreed role. The [plan](plan.md) required eight contributing pairs for inference. No significance claim is available.

| Correct judgments | Genuine ending | No ending | Borrowed ending |
|---|---:|---:|---:|
| Role, distinct finite clause and agreed reference | 4/4 | 2/4 | 3/4 |
| Exact word, same sites | 2/4 | 2/4 | 2/4 |
| Role, all agreed finite references | 16/36 | 14/36 | **20/36** |
| Exact word, same sites | 10/36 | 10/36 | 11/36 |
| Role, agreed references with an address marker | 8/22 | 8/22 | 11/22 |
| Exact word, all 32 sites including unclear roles | 17/64 | 14/64 | 13/64 |

Each site contributes two judgements per condition. These denominators are reader decisions. The number of independent passages is smaller. On the 18 agreed sites, the real continuation won two decisions and lost none against the short frame. It won two and lost six against the borrowed ending. Abstentions were 11, 16 and 9 for genuine, short and borrowed. Always answering “subject” would have scored 28/36 on this imbalanced subset. The direction for exact words across all 32 sites is interesting only as a lead. It disappears in the subset where the role is clear.

The six readers matched the intended roles in all 24 constructed practice trials. They reported no passage recognition. Pairing matched suffix and conjunction form exactly. Two pairs differed in the address marker, one in preposition and five in whether كل recurred. One reader got only two pairs with genuine endings and nine with borrowed endings. Differences in willingness to answer affect the results. The [independent recount](recount.txt) gives each panel separately.

## Did the grammar predict the extra 400?

The letter **ت** has abjad value 400. The [Báb's wording](../when-four-hundred/requests/paired.md) motivated a test of final ت when the word after the phrase had the suffix ك and “everything” was the object. An affirmative call was a prediction about a written letter. It did not require the preceding stem to be known.

At the 18 agreed sites just one target ended in ت, **احصيت** in [BH02214 ¶3, word 34](https://portlandiator.github.io/PI_browser/?id=BH02214&paragraph=3&lang=original). Neither panel found that ending in any condition. Supplying the agreed grammatical role by hand recovered it but falsely called ت on **تشهد** in [BH00367 ¶10](https://portlandiator.github.io/PI_browser/?id=BH00367&paragraph=10&lang=original) and **يشهدوا** in [BH02467 ¶4](https://portlandiator.github.io/PI_browser/?id=BH02467&paragraph=4&lang=original).

| Input to the letter rule | Correct | True positive | False positive | Missed positive | Abstention |
|---|---:|---:|---:|---:|---:|
| Suffix only, one count per site | 8/18 | 1 | 10 | 0 | 0 |
| Suffix and agreed role | 16/18 | 1 | 2 | 0 | 0 |
| Never call ت | 17/18 | 0 | 0 | 1 | 0 |
| Suffix and reader role, genuine ending | 21/36 | 0 | 2 | 2 | 11 |
| Suffix and reader role, no ending | 17/36 | 0 | 2 | 2 | 16 |
| Suffix and reader role, borrowed ending | 26/36 | 0 | 0 | 2 | 9 |

Unknown roles count as misses for the reader rule. The missed positive column counts failures to call ت, including abstentions, so those columns can overlap. Frequency explains the high score of never calling ت. We have no reliable switch for adding 400 here. This test concerns known words. A separate reading experiment must allow unknown language.

## Evidence and reproduction

[Coverage and exclusions](screen.csv) · [Conditions and hashes](packets.csv) · [Reader reasons](votes) · [All 192 decisions](results.csv) · [Constructed checks](check-items.csv) · [Scores](scores.json) · [Independent implementation](recount.py)

Recompute the numerical report with Python 3.12, standard library, assertions enabled. Run here.

```sh
python3 -B score.py check
python3 -B recount.py . | diff -u recount.txt -
for file in answers.json check-items.csv results.csv scores.json; do diff -u "$file" "check/$file"; done
```

To regenerate the actual reading packets from the [two pinned PI folders](../when-four-hundred/reproduction.md), use the same base and update as [the preceding study](../paired-petitions/README.md#reproduction). The local packet folder contains source excerpts and the unmasked key. Keep each reader separate from that key and from all other versions. The scoring procedure checks hashes and assignments against the stored versions.

```sh
python3 -B frames.py "$BASE" "$UPDATE"
python3 -B packets.py "$BASE" "$UPDATE" local-packets
python3 -B score.py check local-packets
```

[Selection](frames.py) · [Matching, assignment and practice lines](packets.py) · [Scoring](score.py). The initial coverage pilot omitted the five earlier works. The expanded screen retained their six junctions for duplicate detection only, waiving the minimum contextual length on those six. The remaining 33 candidate frames supplied 16 pairs and one unmatched site. The older [family screen](../text-families/README.md) puts no two selected records in the same main group. The reference and clause assessments were frozen before the panels. We retain the votes because replaying the source code cannot recreate a reader’s judgment.
