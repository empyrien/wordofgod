# Does "those who" still govern the clause that comes later?

**The test asks whether the number of an opening topic, "the one who" or "those who", helps identify its own later clause when two endings from the same work are exchanged.** `number.py` has not been run. There are no results here, and no text of the corpus was read while writing it.

## Has this been tested?

Not in the files here. The full test register is not in this folder, so it should be searched for الذين and نفوسی before this is called new.

| Closest work | What it covers | What it leaves open |
|---|---|---|
| `study.py` | Gender after الذي and التي in Bahá’u’lláh's Arabic, with a pronoun at most three words after the cut (`study.py:28`) | Number. الذين is only in its list of function words. One four-word run can hold both cues |
| `revised.py` | Gender of فيه or فيها directly after the relative | Number and distance |
| `continuation.md` | Word forms one or two places apart, across a join | Anything farther apart |
| Series 212 and 213 in `map.md` | Singular or plural verbs beside a noun, as in فتح باب and فتحت ابواب | A topic that is resumed later. Persian |

Series 197, 219 and 230 also concern pronouns. Their one-line summaries mention no relative topic.

## The exchange

Take one singular and one plural topic from the same work. Cut each before its later clause and exchange the endings. These sentences are invented:

| Opening | Its own ending | The other ending |
|---|---|---|
| ان الذي فتح باب البيت القديم | فهو من اهل المدينة | فهم من اهل القرية |
| ان الذين دخلوا الى بيت صديقهم | فهم من اهل القرية | فهو من اهل المدينة |
| هر نفسی که کتاب را خواند | از اهل این شهر محسوب است | از اهل این شهر محسوبند |
| نفوسی که کتاب را خواندند | از اهل این شهر محسوبند | از اهل این شهر محسوب است |

The same two openings and two endings appear in both arms. A common opening, a rare word, a paragraph start or a general preference for the singular therefore cannot favor either arm. Each pair scores:

* **right** if the singular topic has a singular ending and the plural topic a plural one
* **wrong** if both are reversed
* **tied** if the two endings have the same number

## Finding the passages

**Arabic.** The topic is الذي or الذين, either directly after ان or اما (also with و or ف) or as the first word of a paragraph. The cut falls before the first resuming word:

| | Singular | Plural |
|---|---|---|
| With ف | فهو، فانه، فذلك، فله | فهم، فانهم، فاولئك، فلهم |
| Without ف | هو، انه | هم، انهم، اولئك |

A word after و or الا is skipped, and so is انه before لا اله. The oath والذي is not used as a topic.

**Persian.** The topic is نفسی, کسی or شخصی, or نفوسی, کسانی or اشخاصی, followed by که. هر, آن or این may come before it. The phrase must begin a paragraph or follow a connective or a finite verb, which leaves out most objects such as به نفسی که. The cut falls after the verb that closes the relative clause. The number is read from the next finite verb on a fixed list in the script.

**Distance.** The two number words are at least four steps apart, so no four-word run contains both. In Persian the later verb is also at least four steps from the verb that closes the relative clause. An exchanged ending keeps this minimum. If the first number word after the cut comes sooner, the passage is dropped. Each search, for the closing verb or for the later word, stops after 25 steps, at the next topic or at the paragraph end.

**Grammar of the exchange.** Both topics in a pair begin a paragraph, or neither does. Both Arabic endings have ف, or neither does. The exchanged ending therefore still begins where a clause can begin. The rules do not check gender, tense or sense.

## Avoiding a circular choice

1. The word lists come from grammar. Nothing is fitted to the texts.
2. A passage needs a later number word, singular or plural. Which one it is plays no part in choosing the pair.
3. A fixed random order picks one pair per work, so long works do not count more.
4. All four joins, written and exchanged, must meet the same condition: no four-word run across the join occurs in another catalogue family. Familiar four-word phrases are then tied by design. This also limits copies under two catalogue numbers.

Every condition treats the written and exchanged versions alike. If the later number has nothing to do with the topic, right and wrong are equally likely.

## The test

| Works by the Báb and Bahá’u’lláh | Use |
|---|---|
| Split 0 | Check the reading rules. A language goes on only if right exceeds wrong |
| Splits 1 to 4 | One test per language on families not used in the check |

Each test is an exact one-sided sign test at 2.5%, leaving out ties. At least ten works must be right or wrong. With exactly ten, nine must be right. ‘Abdu’l-Bahá is reported separately as a further author.

These splits are new to this question. Some of the same works were used in the gender studies.

**A stricter Arabic test.** In الذين كفروا … اولئك, a nearby كفروا already shows the plural. If the main Arabic test passes, it is repeated on pairs whose last three words before the cut have no listed number ending. The Persian distance rule serves the same purpose.

## Two comparisons

* **An earlier number word.** A passage about a group may use plurals throughout. The script reads the nearest number word *before* each topic, at the same least distance. A topic can license only what follows it. If the earlier word fits as well as the later one, shared subject matter is enough to explain the result.
* **Short familiar runs.** The same exchange is judged by counting two- and three-word runs across the join that occur in other families. This shows what ordinary phrasing already recovers.

These rows have intervals and no p-values.

## Reading the result

| Outcome | What may be said |
|---|---|
| A language passes and the interval for `later_minus_earlier` lies above 0.5 | Number helps identify the written ending at a distance, in families outside the check. The earlier word does not explain it |
| It passes, but that interval includes 0.5 | Agreement at a distance is found, but a shared subject may explain it. Dependence on the topic is not shown |
| Arabic passes, but the stricter test does not | Nearby words may carry the number. If the stricter test had too few works, this stays open |
| Arabic passes and Persian does not | The result is about Arabic |
| Too few works | Nothing follows about the authors' grammar |
| Test works not opened | The rules need repair first. The test families remain unused |

**Before any claim**, readers of Arabic and Persian should mark `setup.md`. It has up to 40 passages per language, all from split 0. I suggest requiring yes to both questions on three quarters of them. Below that, describe the result as agreement between distant number words, and do not call it resumption of a topic.

**Evidence** is the count of works in which the written endings agree and the exchanged ones do not. **Analogy** is the step from there to a selection of distant words. Agreement would show that one grammatical link is present. It would not show that the passage has a connected thought or that anyone intended it.

## Limits

* Genuine text can disagree. From memory, Qur’án 39:33 follows a singular الذي with اولئك. A mismatch is no proof of a break.
* هو and انه may refer to God or introduce a new statement. A Persian verb may belong to another subject, or its plural may show respect. Such cases add ties and errors.
* The stricter Arabic test looks only at endings. A bare verb such as فتح can still tell a reader that the subject is singular.
* A Persian copula is often omitted, and unlisted verbs are missed.
* Reworded copies in different families can still count twice.
* The signal says nothing about a passage without a fronted topic and a later number word. It can supplement a local measure of joins.
* The word lists, the distances and the ten-work minimum are judgments made in advance.

## Running it

`python3 -B number.py RAW OUT`

It uses only the Python 3.9 standard library, reads `records.csv` and `forms.tsv`, and first checks itself on invented sentences. `OUT` must be new or empty.

| File | Contents |
|---|---|
| `number.json` | Findings, all tables, settings and file digests |
| `pairs.tsv` | Every chosen pair by record, paragraph and word, with the numbers read. No words of the texts |
| `setup.md` | The reading sheet, with written words from split 0 |

The record's language label is not used, because it is approximate. The words themselves decide whether a passage is Arabic or Persian. Time and memory have not been measured.
