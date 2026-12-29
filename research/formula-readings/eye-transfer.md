# Can readers locate a missing passage?

**Both teams found nine of the same sixteen planted omissions within two words. Neither supplied all six missing words in any of those nine.** In the 49 other paragraphs the two digital texts produced **no eligible gap**. There was no way to measure how often readers locate comparable omissions in ordinary transcription.

## First decisions

Each team saw the same 81 numbered passages with sources concealed, one per textual family. The 32 controls originally had 36–110 words each. Readers could flag one break of three or more words or abstain. The [first plan](eye-transfer-plan.md) required at least eight hits within two words and at most four false alarms on intact controls. Both teams passed, each at the limit of four false alarms. The [second plan](eye-second-plan.md) counts a joint call when positions differ by at most two words and scores the first position. Of 20 paired calls, 18 coincided and two differed by two words. The answers were recorded before comparison.

| [Scorecard](data/eye-summary.csv) | Called among 16 cuts | Exact position | Within two, including exact | Flagged among 16 intact | Flagged among 49 comparisons |
|---|---|---|---|---|---|
| First | 13 | 10 | 12 | 4 | 12 |
| Second | 10 | 9 | 9 | 4 | 13 |
| Joint | 10 | 8 | 9 | 2 | 8 |

For each called deletion, place a guess uniformly among the boundaries leaving at least four words on each side. The [available positions](data/eye-locations.csv) give expected hits of 1.37 and 0.96 for the two teams. Treating positions in different paragraphs as independent gives upper-tail probabilities of 6.25 × 10⁻¹² and 2.66 × 10⁻⁹. This measures location against uniform guessing, conditional on making a call. The joint row reuses the second team's set of called cuts. Its tail does not test agreement or independent replication.

## What the readers supplied

The [original answers](data/eye-answers.csv) give the preceding word number and confidence. H means strong, M possible. A dash below means no wording proposed. The [deck](data/eye-deck.csv) gives the actual cuts. The last column quotes the six removed inventory words, retaining their spelling. The last row shows the largest joint miss.

| Passage | Cut | First | Second | Removed from the inventory |
|---|---|---|---|---|
| R08 [BB00053 ¶36](https://portlandiator.github.io/PI_browser/?id=BB00053&paragraph=36&lang=original) | 34 | 34 H · خلقك قبل كل | 34 H · خلقك قبل كل | قد تجلى بک بنفسک قبل کل |
| R16 [BB00408 ¶5](https://portlandiator.github.io/PI_browser/?id=BB00408&paragraph=5&lang=original) | 34 | 34 H · له مسلمون قل كل به ليذكرون | 34 M · — | به لمستقرون قل کل به لمستظهرون |
| R20 [BB00204 ¶6](https://portlandiator.github.io/PI_browser/?id=BB00204&paragraph=6&lang=original) | 43 | 43 H · الباء خفيا و اني | 43 M · الالف مقدرا و اني | البآء بالرّیح الامتناع منزولا و انّی |
| R22 [BB00117 ¶6](https://portlandiator.github.io/PI_browser/?id=BB00117&paragraph=6&lang=original) | 38 | 38 H · وصفتك حق وصفك و | 38 H · — | اثنيت عليك على حقّ ثنائك و |
| R27 [BB00083 ¶13](https://portlandiator.github.io/PI_browser/?id=BB00083&paragraph=13&lang=original) | 66 | 66 H · عندهم من العلم يذكرونه | 66 H · نزل عليه يفتخرون | قد شرع لهم من الدّين يحكمون |
| R41 [BB00444 ¶6](https://portlandiator.github.io/PI_browser/?id=BB00444&paragraph=6&lang=original) | 26 | 28 H · فاسالك اللهم ان تصلي | 26 M · عظمتك فصل بلسان | عزّتک فانزل اللّهم ما ينبعى لجلال |
| R45 [BB00070 ¶24](https://portlandiator.github.io/PI_browser/?id=BB00070&paragraph=24&lang=original) | 85 | 85 H · لتعزن من تشاء و لتذلن من | 85 H · تعز من تشاء وتذل من | لتغفرنّ من تشاء و لتأخذنّ من |
| R60 [BB00388 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00388&paragraph=3&lang=original) | 14 | 14 H · المتعال الذي يدبر | 14 H · المتعالي و هو يدبر | المنتصر المتعالى الرفيع وهو الذى يدبر |
| R76 [BB00020 ¶117](https://portlandiator.github.io/PI_browser/?id=BB00020&paragraph=117&lang=original) | 30 | 30 H · ان يصبرا شهرا لعلكم في | 30 M · — | أن يصير شهرا لعلكم في ظل |
| R04 [BB00355 ¶2](https://portlandiator.github.io/PI_browser/?id=BB00355&paragraph=2&lang=original) | 28 | 12 M · فيه فاتبع حكم ربك | 12 M · فيه فاتق الله | علی كلمة ربّك فی اهلك المسخّر |

In R41 the cut leaves قدس قدس عزتك, with two consecutive instances of قدس. In R76 the first team got شهرا لعلكم في. Its يصبرا has ب in place of ي and an extra final ا. It lacks ظل. In R04 both expected فيه after لا ريب, sixteen words before the cut after كتابا.

The first team alone found R29, R33 and R35. Only [R33, word 17](https://portlandiator.github.io/PI_browser/?id=BB00454&paragraph=3&lang=original) gives a full verbal match. وانه هو حي لا يموت matches و إنه هو حي لا يموت letter for letter after [normalization](unspaced.py) and joining. The conjunction is attached in the guess. Compare the same familiar phrase after “He gives life” in [BB00268 ¶8](https://portlandiator.github.io/PI_browser/?id=BB00268&paragraph=8&lang=original) and [BB00312 ¶4](https://portlandiator.github.io/PI_browser/?id=BB00312&paragraph=4&lang=original). Both teams abstained on R53, R63 and R71.

## Two joint false alarms

“Intact” means we removed nothing. It gives no assurance that the underlying transcription is complete.

| Passage | First | Second | Inventory around the call |
|---|---|---|---|
| R30 [BB00677 ¶21](https://portlandiator.github.io/PI_browser/?id=BB00677&paragraph=21&lang=original) | 5 M · لو كشف الغطاء ما ازددت يقينا | 5 M · لو كشف الغطاء ما ازددت يقينا | عليه السلام ⟦ ⟧ واذا كشف الغطاء عن عينيك |
| R80 [BB00045 ¶52](https://portlandiator.github.io/PI_browser/?id=BB00045&paragraph=52&lang=original) | 6 H · ذكر الله و استر امرك | 6 H · ذكر الله و اعرض | الّا تغفل من ⟦ ⟧ عن النّاس |

The brackets mark the predictions. In R30 the attribution to ʿAlī and the next words give readers clues to a [saying quoted elsewhere](https://portlandiator.github.io/PI_browser/?id=BB00008&paragraph=396&lang=original). The [space in the Berlin copy](veil.md) is separate evidence about the position. It does not establish which saying belongs here. In R80 the readers agree on ذكر الله and propose different verbs. Two other copies suggest a **surplus** at this point. [Princeton 2, f. 52v, right, line 8](https://iiif-cloud.princeton.edu/iiif/2/2b%2Fc9%2Fa6%2F2bc9a67a42b74c55bd0f13b3b1faa292%2Fintermediate_file/full/2950,/0/default.jpg) and [Berlin 3655, f. 104v, lines 6–7](https://content.staatsbibliothek-berlin.de/dc/1737970457-0212/full/full/0/default.jpg) appear to go straight from تغفل to عن الناس. At [INBA 98, p. 47](https://www.datocms-assets.com/74307/1659040812-inba_v098.pdf#page=49) a reader proposed a repeated عن. The inventory has من عن. None gives the predicted continuation. This looks like trouble in the transmission of a preposition.

## What the other transcription can check

Of [55 catalogue numbers](data/eye-coverage.csv), six were excluded for the pilot, a repeated family, a missing record and three short texts. We took one longest paragraph per remaining record and compared it to the **whole** corresponding row of [Brief Writings of the Báb](https://docs.google.com/spreadsheets/d/e/2PACX-1vTlkYO6_Ho7roPV32Nenjuby1Y497gqL9mGXoFA1kC20zpVgkPiszC2Wid0faMJF-5KIgBYos03rGjC/pubhtml). Six [comparison cells](data/eye-compared.csv) supplied no readable words. All six stayed in the 49.

After joining normalized words, the [alignment](eye_differences.py) requires at least 12 extra letters, three complete words, 15 matching letters on each side, half the inventory letters matched and at most three inventory words affected. All 49 [differences](data/eye-differences.csv) of at least 12 extra letters in the test set lacked a matching flank on one or both sides. The planned requirement of three hits in different works with upper tail ≤ .01 could not be tested. Even the [excluded eye prayer](eye.md#what-we-expected-before-opening-the-page), BB00615 ¶2, has only ten matching letters on the left of its 37-letter difference.

These are the eight joint calls among the 49 comparisons. Row numbers follow the comparison file. Ellipses shorten guesses. The inventory and working transcription may derive from the same copy.

| Passage | First | Second | Working transcription at the join |
|---|---|---|---|
| R15 [BB00558 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00558&paragraph=3&lang=original) | 40 M · آنكه اين عبد | 42 M · بعرض ميرساند كه اين بنده | 56 · مفصّل بحكم عدل الان |
| R31 [BB00584 ¶4](https://portlandiator.github.io/PI_browser/?id=BB00584&paragraph=4&lang=original) | 39 H · استطعت عليه وكن | 39 H · تحب لنفسك وكن | 37 · بما **يؤمر ببعض** من المؤمنين |
| R42 [BB00631 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00631&paragraph=3&lang=original) | 14 M · ربك ثم لتنصرنه | 14 M · ربك ولينصرنك الله | 11 · فلتقدس الله يومئذ |
| R54 [BB00606 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00606&paragraph=3&lang=original) | 46 H · توكلت و صلي الله … | 46 M · توكلت والسلام علي | 22 · وعلى الله وعلى ملائكة الله |
| R55 [BB00600 ¶2](https://portlandiator.github.io/PI_browser/?id=BB00600&paragraph=2&lang=original) | 49 M · ثم كل الفاتحين … | 49 H · ثم كل الفاتحين | 27 · وما بينهما تخلق ما تشاء |
| R59 [BB00564 ¶2](https://portlandiator.github.io/PI_browser/?id=BB00564&paragraph=2&lang=original) | 61 H · و احكم كل ما | 61 M · — | 52 · العالمين **طهر** من الضّرب |
| R65 [BB00578 ¶1](https://portlandiator.github.io/PI_browser/?id=BB00578&paragraph=1&lang=original) | 54 H · طعام فاعطاني منه وما ذاق | 54 M · — | 41 · لديه من احد مثل |
| R69 [BB00602 ¶2](https://portlandiator.github.io/PI_browser/?id=BB00602&paragraph=2&lang=original) | 26 M · عن كل ما نزل | 26 H · عما قد كتب | 25 · منهم له [?] الله في البيان |

**R31** has two extra words exactly where both readers pointed, between بما and من المؤمنين. That gives eight of the required twelve letters and two of three words. Neither guess gives those words. **R59** has طهر where the inventory has حصل, a substitution with no net gain.

The [printed text under an image of the letter](https://web.archive.org/web/20240717152941id_/http://bluefin.live/wp-content/uploads/2021/03/AHDA.pdf#page=251) gives the two words at R31. The printed line is much clearer than the photograph. Two separate readings of the handwriting made without the printed text did not secure the intervening words. The [directions about the book](cells.md) occur just **before** this difficulty. [A second comparison](eye-images.md) checks R59 and R15 in manuscript images.

**R69** shows the value of knowing where to look. All 208 normalized inventory letters match the corresponding passage in the table. The [later comparison of two copies](who.md#how-the-line-turned-up) proposes منه مراد الله in place of منهم له [?] الله. The readings were uncertain and neither team supplied the proposed words. [Related clauses](who.md#two-other-passages-to-compare) support the phrasing. The [adjacent letter's written sum](who.md#the-three-letters-in-physical-order) was a further observation. Neither changes the score.

## Other marked places and one miss

* **R54.** The pair وعلى الله وعلى ملائكة الله is visible across lines 4 and 5 of [INBA 78, p. 91](https://www.datocms-assets.com/74307/1659041306-inba_v078.pdf#page=94) and on the third main line of the short prayer on [INBA 86, p. 194](https://www.datocms-assets.com/74307/1659041206-inba_v086.pdf#page=197). Neither of the two proposed endings appears between those phrases.
* **R55.** Both readers expected ثم كل الفاتحين after the mention of the heavens and the earth. They had seen analogous repetitions in this prayer. [Princeton 3, f. 81r](https://iiif-cloud.princeton.edu/iiif/2/9b%2Fab%2Fed%2F9babed041aaa4aecb841109884c547ba%2Fintermediate_file/full/2950,/0/default.jpg) and [Princeton 13, f. 70r](https://iiif-cloud.princeton.edu/iiif/2/08%2F7d%2Ff6%2F087df644abeb44fba0395659fd432ea7%2Fintermediate_file/full/2430,/0/default.jpg) go directly to تخلق, “You create.” One can predict an elegant repetition which neither copy supplies.
* **R65.** The preceding page identifies [the start of the printed report](https://reference.bahai.org/fa/t/c/AK1/images/322.gif). [Page 323](https://reference.bahai.org/fa/t/c/AK1/images/323.gif), lines 4–5, gives the words after وكان لديه with no visible insertion of the proposed food episode.
* **R42.** We lack a second legible image here. The working table alone cannot settle a possible omission in British Library Or 6679.
* **R79.** Both teams abstained. Seven extra normalized letters follow word 48 of [BB00573 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00573&paragraph=3&lang=original) in the other transcription. In [Princeton 13, f. 70v, right, line 3](https://iiif-cloud.princeton.edu/iiif/2/34%2Fee%2F0b%2F34ee0b84f96d4651915006a5c46894c8%2Fintermediate_file/full/2660,/0/default.jpg) **الابدية** appears after المرآت المتعاكسة. It is one word and was outside the prescribed trial. A short variation can be quite real without drawing either reader's attention.

No post-comparison check changes an experimental score. Readers used the same underlying passages, and the two columns of the table may draw on the same manuscript.

[Passage selection and reader question](eye_deck.py) · [Scoring code](eye_score.py) · [Inventory snapshot](../partial-inventory/snapshot.json)
