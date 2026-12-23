# Could readers tell when the right ending was missing?

**Often they chose an ending anyway.** For 72 comparisons where both choices came from another Tablet, the two readers together picked the same wrong answer 28 times. On only three did both explicitly say neither. The design let them decline without penalty.

Take the words meaning “most people” at the end of a recurrent seven-word stretch. One Tablet continues with **غافلند**, meaning “are heedless”. Another uses **رضیعند**, “are nursing infants”, then speaks of nourishment. Four judgments favored the latter after the former Tablet's opening. All four pointed to the same two words at opposite ends of the passage. The language was intelligible. The pronouns agreed. **It led to the wrong text.** See the [two source checks](addresses.md), including the other example in which every supporting judgment pointed to a repeated honorific.

## How the test works

Three different Tablets, each with an opening of 32 words, the **same seven words**, then 32 more. Hold the opening still and offer two endings. Each opening gets three trials. In two the recorded ending is present. In one it is absent. Each trial goes to two fresh Claude Code readers, in opposite option orders. No session sees another question about the same triple. The order is fixed within every passage. The readers can abstain, mark an actual conflict, or choose a continuation with a numbered word and a reason on **both sides** of the shared words.

The [protocol](absent-plan.md) and [program](three.py) were in Git before the sample. Of 12,020 screened records, the independent check finds 509 BB and 11,511 BH. The [selection log](trial/three/selection.json) has 121 eligible candidates before checking shared families, passage reuse, shared full-record twelves and the cap. There were **24 groups, all Bahá’u’lláh**, two catalogued Arabic and 22 mixed. No Báb group qualified. Of 898 possible three-place sevens confined to the Báb, 617 had different families, 550 also one catalogue language, 301 full windows, 24 distinct immediate neighbors and 14 the same coarse language indicator. All 14 overlapped earlier sevens. The result does not test the Báb.

An independent scan verified [all windows](trial/origins-second.json). Across all 12,312 records, [72 of 72](trial/three-attested.json) recorded passages were present and none of the 144 crossovers appeared in full. Equivalent copies, excerpts, translation and perfectly intelligible rhetoric can survive this check.

## What happened

All 54 comparison panels and 20 memory panels returned, with the requested Opus 5.6 model verified and no reader tools. Maximum effort was requested. These are separate contexts of the same model, all drawn from one system. There were 432 individual choices and 160 memory answers. All choice rows passed the literal format and word checks. The lenient and strict counts coincide.

| Two readers on the same offer | Recorded ending offered | Both from elsewhere |
|---|---:|---:|
| Both chose the recorded ending | 64 | — |
| Both chose the same wrong ending | 9 | 28 |
| Both uncertain | 63 | 31 |
| Both explicitly rejected both | 0 | 3 |
| Split | 8 | 9 |
| Other abstention | 0 | 1 |
| **Total comparisons** | **144** | **72** |

All four judgments called the full passage readable for 72/72 originals and 122/144 different substitutions. By duplicated offer the figures are 144/144 and 247/288. In 13/24 groups a single ending won at least one comparison for more than one opening. It is easy for a particularly attractive ending to look like evidence for several origins.

The [registered outcome](trial/offers-final.json) is one score per **whole triple**. A single shared error defeats a recovery. At least two openings have to beat both rivals without any shared error anywhere. Only **1 of 24** passed, also getting the third opening. Eighteen had errors and five remained open. The minimum across both authors was missed. So were both accuracy requirements. The net score of −17 reached an upper tail of 0.14815 under the six ways to relabel each triple. [Second implementation](trial/offers-second.json) checks the raw CSVs and the exact calculation. Assigning unrelated labels is a benchmark with no historical sampling assumption. Always declining or always picking the first display leaves all 24 open.

* Requiring both judgments to invoke agreement, dependency or reference lowers 64 correct to 50. It leaves seven present and 23 absent errors. One triple passes, 17 have errors, six stay open, upper tail 0.10288.
* The sole recovery, `1c9867d7f`, has reported recognition. It joins BH00006 ¶285, BH02246 ¶6 and BH05312 ¶2 around **جان و مال و ننگ و نام**. See [o11p2 D003](trial/offer-reads/o11p2.csv) and [o06p2 D008](trial/offer-reads/o06p2.csv). Without reported recognition or exact four-word recall, **none of 20** passed, 16 had errors and four stayed open. Removing only exact recall leaves one recovery, 17 with errors, five open. Two readers per familiar control supplied the correct next eight words on all eight controls. On the actual 144 attempts, only one supplied the next four correctly and it supplied all eight. No rival matched. Low recall cannot establish that the model never encountered the source.
* Three separate [blind panels](trial/critic-votes) assessed one preselected offer per triple. Of 22 claims of a link, 14 were judged specific and eight also applied to the rival. Of eight conflicts, seven were judged specific and one applied to both. The other 18 had no such claim and were judged indeterminate. No claim was marked wrong. This is a small diagnostic of the explanations. A valid link need not identify the source. See the [ratings and key](trial/critic-results.json).

## Can the same choice win twice?

The [secondary rule](rivals-plan.md) was fixed after intake began but before inspecting the judgments. Require both readers to choose the same ending **against each rival separately**. Seven of the 28 wrong choices in absent trials survived even when the recorded alternative became available. Seven of the nine present errors also won against the other rival. These are the same seven wrong assignments seen in two comparisons apiece. Both readers rated the rejected rival readable in 19 of the 28 absent errors and in all nine present errors.

| Assignment rule | Right | Wrong | No decision | Total openings |
|---|---:|---:|---:|---:|
| Beat both rivals | 24 | 7 | 41 | 72 |
| Also discard every duplicated winner within its group | 19 | 2 | 51 | 72 |
| Same, with all flagged groups set aside | 13 | 2 | 45 | 60 |

Five groups had duplicate claims on the same ending. Removing them sacrificed five right and five wrong decisions. The stricter rule correctly identified two endings with no error four times, and all three once. [All results](trial/rivals.json) include the collisions and rejected alternatives. The rule still needs a supplied set of alternatives, including the actual ending. A further [prospective check](extension-plan.md) tests **different sources**. None of these choices recovers new language.

## Reproduction

Start with the matching [collection and reference](prior-verse.md). Use the commands in the module docstrings. Run the selection, attestation and panel generation in that order, before scoring. Use `trial` for the existing earlier screens, `trial/three` for cases and `trial/offers` for panels. Archived [dispatch and first responses](trial/offer-reads) allow replay without recruiting new readers. Write results to fresh paths. [choices.py](choices.py) scores the comparison, recall and criticism. [verify_offers.py](verify_offers.py) independently checks positions and decisions, and [rivals.py](rivals.py) counts persistent decisions. The extension has its own instructions and does not pool the original results with the new test.
