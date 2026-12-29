# Are the written numerals numbers?

Protocol and preliminary findings for `audit.py`. Written before any run; **nothing here has been executed**. Counts below were worked out by hand from `summary.json`, `coordinates.json`, `method.json`, `plan.md` and `map.md`. The folder contains no source text, so no passage has been read. Competing word senses come from general knowledge of Arabic and Persian.

## 1. Short answer

* The plan steps by **listed word forms**. It has not shown that they are numbers. Of the 98 steps behind the seven fielded sources, 63 come from forms the plan itself calls homographs, 15 from forms I consider ambiguous, and 20 from forms with no obvious rival reading.
* **Catalogue order did not affect the fielded cards.** Every value and letter path ends inside its own source.
* **Long works did.** Choosing the records with the most numerals favours length. Six fielded sources are by the Báb, one by ‘Abdu’l-Bahá and none by Bahá’u’lláh.
* The folder holds **no original-language instruction by the Báb to count forward through words**. Section 5 says what it does hold.

## 2. What the supplied coordinates show

Subtracting successive positions in `coordinates.json` gives each step's value and letter-sum. Together these identify the word. Value 1 with sum 13 can only be احد, and value 9 with sum 55 can only be نه. Three sums leave a choice: 19 (واحد, or و + احد), 50 (الواحد or والاحد) and 30 (یک or وواحدة). None changes the classes below.

"Homograph" means the plan's own list. "Gaps" counts the joins in the eight-word FACE opening that skip at least one word.

| Source | Homograph | Also ambiguous | Clear | Steps of one | Gaps | Value span | Letter span | Source length at least |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| AB00002 | 8 | 2 | 4 | 0 | 7 | 2,083 | 951 | 3,996 |
| BB00002 | 11 | 1 | 2 | 8 | 2 | 1,048 | 3,434 | 88,953 |
| BB00003 | 11 | 1 | 2 | 10 | 1 | 1,033 | 1,674 | 4,477 |
| BB00007 | 12 | 1 | 1 | 12 | 0 | 1,018 | 732 | 34,103 |
| BB00008 | 4 | 4 | 6 | 4 | 7 | 2,060 | 2,688 | 2,852 |
| BB00016 | 5 | 5 | 4 | 5 | 4 | 5,042 | 2,720 | 13,418 |
| BB00020 | 12 | 1 | 1 | 12 | 1 | 38 | 674 | 9,991 |
| **All** | **63** | **15** | **20** | **51** | | | | |

Source length is a lower bound from the PLAIN start, which the plan places inside the source.

1. **The BB00007 opening is ordinary prose.** Its first eight steps are all احد, so the FACE card shows the first eight words of the work in order. A good reading there says nothing about the method.
2. **Three openings cannot meet the plan's own standard** of two non-adjacent joins: BB00003, BB00007 and BB00020.
3. **Homographs affect the comparison, not only the census.** The arms do share the same sites. But if نه means "no", neither 9 nor 55 is the author's number, and the contrast is between two ways of counting by a word form.
4. **Distance is not matched for ABJAD**, although the plan says it is. The letter path is shorter in three sources, and 64 of its 98 steps are below 100.
5. **The source positions of the numerals were not saved**, nor were the step values the plan promised. Adjacent numerals therefore cannot be identified from the file.

## 3. Long works and coverage

* One record holds 2,384 of the 24,081 detected forms (9.9%). The largest seven hold 4,350 (18.1%). The 165 records with at least 14 hold 10,461 (43.4%).
* Removing the plan's homographs leaves 8,855 forms (36.8%), and 65 records with at least 14.
* The 5,299,875 eligible words are about 64% of the 8.26 million supplied. `map.md` series 267 records a cost of using one record per family: it had omitted a known explanation of eight in the Kitáb-i-Badí‘.
* All four PLANT cards come from Bahá’u’lláh and none of the path cards do, so author and card type are confounded.

## 4. Ambiguous forms and segmentation

| Form | Counted as | Other common reading |
|---|---:|---|
| احد, احدی | 1 | anyone, no one; الاحد is also a divine name and Sunday |
| واحد, واحدة, یک | 1 | single, the same; "each" or "none" in Persian phrases; possibly a division label |
| نه | 9 | Persian "no", "nor" |
| الف, الالف | 1,000 | the letter alif; a verb, "joined" or "composed" |
| الست | 6 | "am I not", read by the prefix rule as ال + ست |
| صد, ستون, هزار | 100, 60, 1,000 | "turned away"; pillar; nightingale |
| میتین, عشرة, خمس, سبع, اثنین | 200, 10, 5, 7, 2 | the dead; companionship; a fifth; a beast of prey; Monday |

The plan's strict list omits الف, احدی, صد, ستون and the last row.

* **Compounds.** "Nineteen" as 9 then 10 reaches the right place but adds a landing. "Two thousand" as 2 then 1,000 reaches 1,002. الاف is a plural, not the number 1,000.
* **Twelve.** اثنا and اثنی are missing from the lexicon, so "twelve" counts as ten.
* **Case and spelling.** احد is counted but the accusative احدا is not; likewise خمسا and الفا. Forms such as اربعه, ثلثة, پانصد and بسبعة are also missed.
* **Word division.** `map.md` series 72 reports one couplet's placement changing 37 of the next 38 word positions.

## 5. Instructions for counting

"Forty nights" states a quantity of nights. Stepping forty **words** supplies a unit, a start and a direction that the phrase does not give. The plan's claim that the author fixed the unit is an analogy, not evidence.

These are one-line summaries in `map.md`, not quotations:

| Series | What it reports | Bearing |
|---|---|---|
| 67 | A Persian text says to count the name witr and deduct dāl | Explicit, but counts letter values. The row does not name the author |
| 104 | 21 of 22 specified numerical steps for taking letters out of a text worked | Explicit, concerns letters. Author not named |
| 258 | The Báb gives eight series of seven stations as 56 | Numbers used as numbers, in a statement |
| 105 | 2 of 66 figures fitted the number of adjacent words | Closest direct test; no general rule |
| 264 | None of 459 other cues repeated a seven-before, fourteen-after pattern | Against a general word count |

I have not supplied an example from memory. The audit searches for candidates and gives works by the Báb the largest share of those cards.

## 6. Protocol

**Population.** Main records (`pin == family`) tagged `ar` or `fa`. Main records without a language tag are counted separately; other records only by size. Tags are compared with the density of Persian words and letters.

**Detection.** The 91 forms and prefix order of `method.json`, unchanged. The script checks its totals against `summary.json` and its first 14 sites per fielded source against Section 2.

**Automatic labels.** Fixed context rules give NUMBER, NOT_NUMBER, CONFLICT or UNDECIDED.

* For a number: part of a multiword number, or beside a listed counted noun.
* Against: احد after a negator, paired نه, الف beside a letter name, الست with a written hamza or before بربکم, and doubled صدّ or الّف.

UNDECIDED means no rule applied. The labels are lower bounds, not a classification of the corpus.

**Order and length.** The script counts landings outside the source, since only those can depend on catalogue order. It also reports concentration by author and split, and how many fielded sources survive four other selection rules.

**Cards.** At most 46: 34 candidates and 12 controls, one per record, chosen and shuffled by SHA-256.

| Stratum | Báb | Bahá’u’lláh | ‘Abdu’l-Bahá |
|---|---:|---:|---:|
| Fielded sources, one of the first 14 sites | 6 | 0 | 1 |
| Plan homographs | 2 | 3 | 1 |
| Also ambiguous | 2 | 3 | 1 |
| Clear forms | 2 | 3 | 1 |
| Counting verb, or reciting verb with letters, words or verses | 3 | 2 | 1 |
| Reciting or counting verb with "times" | 2 | 1 | 0 |
| Control: teens | 2 | 2 | 2 |
| Control: الست بربکم or نه تنها | 2 | 2 | 2 |

Apart from the fielded row, cards avoid split 4, the eleven sources in the existing decks and windows under eight words. Shortfalls are recorded, not filled. A card shows up to ten words before the numeral and eight after, within one paragraph. Up to eight more are withheld.

**Reading.** At least two people who read both languages work separately from `cards.json` alone, then open `continuation.json`. Keep the other outputs from them: `summary.json` names the fielded sources. Use different readers from those judging the study's decks.

**Decisions, fixed now.**

1. If a total or fielded sequence disagrees with the supplied files, resolve that before interpreting anything.
2. Set aside a reader with more than two control errors.
3. Call the fielded steps "the author's numbers" only if both readers mark all seven fielded cards as a quantity or part of a number. Even seven of seven gives a one-sided 95% lower bound of only 65%.
4. If readers contradict more than one automatic NUMBER or NOT_NUMBER label, do not use the label totals.
5. An instruction needs a verb directed at someone, a number and a counted thing, agreed by both readers. To support this plan the counted thing must be words of a text, with a start and direction. "Say this N times" is a real counting instruction but not one of that kind.
6. If fewer than five fielded sources remain when only clear forms are ranked, report that the selection depends on ambiguous words.

## 7. Recommendation

Hold the existing decks as a test of "the author's own number". A revised plan would need clear forms only, compounds evaluated as whole numbers, quotas by author and a saved source position for every step. It should be a new version, not a repair of this one.

## 8. Limits

* The word lists are short and partly a matter of judgement. Some verbs and nouns in them are ambiguous too.
* Cards sample records, not occurrences, and each stratum is small. They can expose errors but cannot estimate corpus rates closely.
* The eight-word minimum under-represents headings, where division labels may occur.
* Different families can share text. The script rejects only identical nine-word contexts.
* No outcome here bears on hidden meaning, intent or religious authority.

Run with `python3 -B audit.py RAW OUT`. OUT must be absent or empty. The script tests itself on constructed phrases first and stops if a check fails.
