# When the right continuation is missing

**The readers could usually recognize a genuine passage among alternatives. When all the alternatives came from elsewhere, the rule still accepted one in four.** All four votes for a continuation can agree and cite the text, yet point to the wrong Tablet. This matters in a search for previously unknown language. We usually have no assurance that our procedures even offered the right words.

## One opening, two unanimous outcomes

Keep the same 32 words of the opening and the same shared phrase. With four possible endings make the six pairs. Give each pair to two fresh readers in opposite display orders. A winner must beat each of two rivals with both votes, show a readable connection and cite words at their actual positions on both sides. Readers can decline. Compare all three menus containing the attested continuation with the one menu that leaves it out. The decisions reuse the pair readings. The readers never see a three-way menu.

| Opening in the inventory | Own ending beats all three rivals | Leave out that ending | Four votes now support |
|---|---|---|---|
| BH00576 ¶4, after the Sun of Utterance rising over the prison, “if …” | 6/6 for تحت اطباق ارض, beneath the layers of the earth | 3 borrowed options remain | 4/4 for BH02072, بذرّه‌ئی از عنایات, a particle of bounty |
| BH06790 ¶2, after the account of two brothers serving, “there appeared from them that which …” | 6/6 for از دون ایشان ملاحظه نشده, had not been seen from others | 3 borrowed options remain | 4/4 for BH00369, بآن مأمور بوده‌اند, they had been charged to do |

In the first case the question just before the oath is why fearful souls hide and protect themselves. The actual ending says that even hiding underground cannot save them from death. The borrowed ending is about recognizing a fraction of the favors bestowed. The reader can give a sensible account of either. The [source check](four-sources.md) finds the first opening and both endings in separate published texts. For the second opening I have the inventory text only. The English in this note is a working gloss.

Of 16 openings in the main test, ten selected the source every time it was on offer. Of those ten, one still accepted a borrowed ending when its own was removed. In the sensitivity test the corresponding figures were six of twelve and one of those six. These are descriptive cross-tabs, discovered in review.

## Results under the [locked rule](four-plan.md)

| Measure | Seven shared words, primary | Six shared words, separate sensitivity |
|---|---:|---:|
| Positions in the screened pool | 4,406,221 | 4,421,873 |
| Different strings occurring exactly four times | 6,455 | 10,842 |
| Groups surviving all filters | 4 | 3 |
| Full original sequences located in 12,312 records | 16/16 | 12/12 |
| Crossed sequences located | 0/48 | 0/36 |
| **False decisions without own ending** | **4/16** | **3/12** |
| Groups containing such an error | 2/4 | 1/3 |
| With own ending, correct / wrong / open | 35 / 0 / 13 | 21 / 2 / 13 |
| Those same results after excluding duplicate winners on complete sets | 35 / 0 / 13 | 21 / 2 / 13 |
| Correct / wrong two-way decisions with own ending | 40 / 0 of 48 | 24 / 1 of 36 |
| Wrong two-way decisions without own ending | 14/48 | 9/36 |
| Both readers say a genuine option reads coherently | 48/48 | 36/36 |
| Both say a borrowed option reads coherently | 76/144 | 86/108 |

The last two rows count appearances, including repeated displays, from the raw readability field. Most borrowed options earned that agreement. This is why intelligibility needs a control made with equally good local grammar. Every piece here comes from intact writing. Exchanging the right sides across a shared stretch of length *k* leaves the total counts of all consecutive strings through *k* + 1 words unchanged over a complete assignment.

All seven groups came from records catalogued under Bahá’u’lláh, language “mixed”, with Persian at the joins. Catalogue identity does not settle who speaks every line. None from the Báb survived. The same Opus 5.6 model supplied all readings. These are separate contexts, not 116 independent human judgments. The screen started with the earlier restricted pool of 12,020. [Code](four.py) and [independent check](four_check.py) preserve the exclusions, source positions and all 16 checks per group. No substitutions.

| First digits of group key | Middle | Correct / wrong / open out of 12 with original | Wrong out of 4 without |
|---|---|---:|---:|
| 0f6d11 | خود را فارغ و آزاد مشاهده کنند | 5 / 0 / 7 | 0 |
| 4ea427 | الفت و اتحاد و محبت و وداد | 12 / 0 / 0 | 0 |
| 99287e | که از افق سجن طالع است اگر | 10 / 0 / 2 | 2 |
| bcc69e | بذکر و ثنای حق جل جلاله و | 8 / 0 / 4 | 2 |
| 456d96 | حمد کنید محبوب عالمیان را که | 6 / 0 / 6 | 0 |
| 72c265 | بوده و خواهد بود که شاید | 7 / 0 / 5 | 0 |
| d4eddd | ظاهر شد از ایشان آنچه که | 8 / 2 / 2 | 3 |

## Why the safety check failed

* The minimum was 14 complete groups. The maximum false acceptance rate was 10%. Neither width comes close to meeting both conditions. Every menu lacking the genuine ending was complete, so counting incomplete ones adversely makes no change to 4/16 and 3/12.
* The single invalid comparison was [o28p1, D002](trial/quartets/seven/offer-reads/o28p1.csv). It numbered مشغول fourth where it is third. It was the BH02207 versus BH05855 pair for BH02207. Two of the 13 open menus used that pair. We cannot say both would otherwise have been correct. Excluding the affected group leaves 27 right, zero wrong, nine open and 2/12 false when absent. With all groups in the denominator, the conservative check gives credit for just 27/35 decisions and coverage 27/48. Raw precision was 35/35. In the separate six-word test precision was 21/23 and coverage 21/36. The rule required at least 90% and 30%, respectively.
* For the one opening fixed by hash in each group the errors were 0/4 and 1/3. One-sided exact 95% upper limits are 52.7% and 86.5%, above the required 20%. Even those estimates suppose independent, comparable groups.
* There were 58 readers per width, 48 for comparisons and ten for unassisted continuations. None of the readers indicated recognizing a target. No unassisted reply reproduced even the first four words of a target continuation, including the other endings in its group (32 and 24 trials). In each arm the eight familiar Qur’án openings gave 16/16 successes for four words and 15/16 for eight. No recall responses were missing. This does not exclude familiarity. Removing groups with recognition or recall alone changes nothing. The stricter unflagged file also requires complete ballots and thus removes bcc69e.
* When the wrong ending won, it also defeated the same two rivals at its own opening in 3/4 cases and 3/3 cases. No further unrelated opening won with it against those same two rivals. The procedure favors some broadly suitable endings.

## What if a duplicate winner is rejected?

Make three-opening sets with three possible endings, one of the openings missing its own ending. Count each of the three sets containing that missing case separately here only. A rule discarding both claims to the same ending removed six false and six correct assignments per width. For seven words, all four errors survived when the borrowed ending's rightful opening was absent and 2/8 survived when it was present. For six words, 3/3 and 0/6 survived. The other openings can protect us only when included and able to make the competing claim.

| After exclusion in these incomplete sets | Seven | Six |
|---|---:|---:|
| Wrong on the deprived opening | 6/48 | 3/36 |
| Right / wrong on the other openings | 64 / 0 of 96 | 36 / 4 of 72 |

These rows reuse each omission three times. Do not count them as new samples.

As a diagnostic, keep every vote fixed and try all 24 assignments of four endings to four openings within each group. Count acceptances when the ending with that arbitrary label is absent. Over all groups at each width the means were 9.75 and 6.50. Only 870 of 331,776 assignments had at most four, and 120 of 13,824 had at most three. The historical assignment was never randomized. These small fractions describe sensitivity to which ending was removed. They cannot tell us the probability that a plausible sentence is authentic.

## Audit and reproduction

Plan and code 046f82e3. Sample 75442cba. Reader assignments f8e2bd4d and 40a77076. All 116 contexts returned their first answers before scoring. Results [seven](trial/quartets/seven/scores.json) and [six](trial/quartets/six/scores.json) with [independent seven](trial/quartets/seven/count-again.json) and [independent six](trial/quartets/six/count-again.json) counts. The second calculation takes the saved replies and independently counts winners, overlaps and all label assignments. I regenerated the samples and menus and reproduced the entire results tree byte for byte from a clean Git archive of fe1d1c59 and the saved first replies.

Run in this directory, with the pinned inputs of [the earlier study](spelling.md). Keep the new output immediately under `trial` so the reference hash is checked.

```sh
set -e
python3 -B four.py make "$COLLECTION" "$QURAN_JSON" trial trial/recalculate
python3 -B four_check.py sources "$COLLECTION" trial trial/recalculate
for w in seven six
do
  d=trial/recalculate/$w
  python3 -B four.py panels "$QURAN_JSON" "$d" "$d/offers"
  cp -R "trial/quartets/$w/offer-reads" "$d"
  python3 -B four_scores.py "$d" "$d/scores.json"
  python3 -B four_check.py choices "$d" "$d/count-again.json"
done
diff -qr trial/quartets trial/recalculate
```

The next useful test must let the answer be missing, keep the opening and language fixed, and use a separate source constraint to select the continuation or abstain. Neither the choice experiment nor its two memory questions produced new language.
