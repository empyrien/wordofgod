# Does either author tell a reader to take letters out of a text?

**Manuscript follow-up.** [Two copies confirm the written 228. A second passage may have a singular mirror](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/witnesses.md). The original checks below retain their original readings. A separate [comparison of the instruction to make the first last](https://github.com/empyrien/wordofgod/blob/473aa46c9d6e18baae0b49c6b86762c7d41dfead/research/reading-checks/README.md) gives a worked example of changing the order of one list.

The [study of hidden things](../hidden-claims/README.md) found that the Báb and Bahá’u’lláh often say that their words hold mysteries, and almost never that these are found by letters or numbers. It asked for a wider search. This one collects places where a reader is told, invited or shown how to *do* something with letters: take, count, add, drop, multiply or reorder them.

**Result: the Báb does this often and openly. None of the instructions found gives a usable rule for drawing new words out of an ordinary passage.**

- **51 instructions by both readers’ judgment, 49 of them by the Báb.** They stand in 26 of his texts. Bahá’u’lláh’s two are both in one text, his commentary on the separate letters of the Qur’an.
- **Usually he gives the answer himself.** In 31 of his 49 both readers find the result stated. The commonest kind, 22, works on one word that he names.
- **One instruction was coded as a general rule for a text by both readers.** It is for reading the Bayán, and it yields no words. It tells the reader to see the First Unity mirrored in everything.
- **The sums mostly come out.** Of 22 steps that I could carry out, 21 give the stated result.
- **One sum corrects a typed text.** The typed copy has the meaningless «طرب». The sum requires «ضرب», and the manuscript has it.

No trial on Bahá’u’lláh’s sentences was run, since no rule qualified.

## The tests

The [protocol](protocol.md) was fixed before any place was read. A script found 263 places, and four model readers, two for each half, judged them without being told the author or the tests ([instructions](reader-instructions.md)). On whether a place is an instruction they agree on 98.5% (kappa .95). [`instructions.csv`](instructions.csv) lists the 55 that at least one accepts.

| Planned | Result |
| --- | --- |
| 1. Texts with an instruction, among the texts in the sample | The Báb 26 of 83, Bahá’u’lláh 1 of 34, p = .0005 |
| 2. Does the stated sum come out? | 21 of 22 steps |
| 3. Trial of a general rule on 39 sentences with known answers | Not run. No rule qualified |

**What test 1 does not show.** The Báb wrote more works about letters, and the sample holds texts by what words they use. The result says that the device is his. It says nothing about intentions.

## What the instructions are like

Codes on which the two readers agree, for the Báb’s 49.

| Letters are taken from | | Result | | Reach | |
| --- | ---: | --- | ---: | --- | ---: |
| a word he names | 22 | stated | 31 | this case only | 34 |
| the alphabet or numbers | 14 | hinted | 8 | general | 11 |
| a verse or text | 9 | left open | 4 | readers differ | 4 |
| a person’s name | 1 | readers differ | 6 | | |
| readers differ | 3 | | | | |

The purpose is to show a meaning in 30. The others are dates, talismans, shares, names and calculations.

## The one general rule for a text

It is in the Book of Names, [BB00003 ¶1733](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=1733&lang=original). My translation:

> We shall give thee a mighty rule for knowing the Bayán and what is sent down in it. Set out the letters of the exalted ones in it, one by one, and then the numbers of those letters, one by one, until they cannot be counted. Make the first Unity a mirror, and all besides it appearances of it. Then make the first Unity the number of Váḥid, and then make the Living the mirrors of the Váḥid. Then thou hast known the secret of the Bayán.

The typed text has «مرابت» at one point, which I read as «مرايا», “mirrors”. It needs a manuscript.

**The rule has no output.** There is no step that selects or orders letters to be read. It says how to see all the book’s letters and numbers: as reflections of one. The next paragraph speaks of the “letters of the exalted” as people who accept the Promised One. That fits the *Persian Bayán* II.2, where the [earlier study](../hidden-claims/README.md) found the same phrase and the same direction: refer the words to the persons they concern.

Four other places were coded as general rules for a text by one reader only. One is a design for a talisman (BB00032 ¶68), one counts meanings for each letter of a saying (BB00061 ¶13), one is on the letters that open the suras (BB00005 ¶1421), and one is a calculation “if you want the fruit of the knowledge” (BB00175 ¶15).

**That last one comes closest to a procedure.** It takes the letters “of what you want to know”, adds and subtracts by tens, keeps the units, and “the judgment comes out”. With BB00421 ¶1 it has been [studied before](../groups-of-ten/README.md). Neither says how the remainder becomes words, and neither has a worked example. In BB00005 ¶996 the Báb gives a similar step and then warns against it: “do not bring it into the religion of God”. He says there that the proof is the revealed verses.

**Bahá’u’lláh’s is left unfinished on purpose.** In [BH00020 ¶56](https://portlandiator.github.io/PI_browser/?id=BH00020&paragraph=56&lang=original) the reader is to draw the letters hidden in Alif from four stations, turn them into numbers and letters, divide them by four, and let them rise, descend, be lifted or stay level. Then he would know of the “comprehensive *jafr*”. The next paragraph says that he has given only a measured amount, so that no tyrant may learn it. [Earlier work](../fourteen/transfer.md) noted the passage. It concerns one letter and no running text.

## Do the sums come out?

[`sums.py`](sums.py) carries out the steps, and [`sums.json`](sums.json) has them all. Some examples:

| Text | Step | Result |
| --- | --- | --- |
| [BB00001 ¶1277](https://portlandiator.github.io/PI_browser/?id=BB00001&paragraph=1277&lang=original) | مستغاث against 19 times اللهم | 2001 is 13 short of 2014, and 13 is احد. With the article, 2032 is 18 over, and 18 is حي. As he says |
| [BB00005 ¶1530](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1530&lang=original) | The letters that open the suras, each once | 693, the number of المتكبر |
| [BB00045 ¶23](https://portlandiator.github.io/PI_browser/?id=BB00045&paragraph=23&lang=original) | Letters in the spoken names of the same openings | 103, as stated. This is a traditional solution that he quotes |
| [BB00067 ¶19](https://portlandiator.github.io/PI_browser/?id=BB00067&paragraph=19&lang=original) | Add the digits of محمد, 92, and حسين, 128 | 11 and 11, the number of هو. For حسن, 118, it is 10, and he says so |
| [BB00061 ¶13](https://portlandiator.github.io/PI_browser/?id=BB00061&paragraph=13&lang=original) | Seven stations, four worlds, eight chains, multiplied | **224, but the typed text says 228** |

The last may be a slip of the typist or the copyist. It can be checked in Princeton 7, ff. 32–36, or Cambridge F.21.

I chose how to read each step, knowing the result. So 21 of 22 shows that the passages are sound and were understood. It is not a test with a chance level. Other instructions were too brief or obscure to follow, and I left them out.

## A typed word corrected by its number

In [BB00289 ¶7](https://portlandiator.github.io/PI_browser/?id=BB00289&paragraph=7&lang=original) the Báb quotes Qur’an 57:13, “a wall shall be set up between them”, «ضرب بينهم بسور». He goes on: look at the number of بسور, for it is “God, Lord”, and at the number of … , for it is the sura of Unity.

| Word | Number | Said to equal | Number |
| --- | ---: | --- | ---: |
| بسور, “by a wall” | 268 | الله رب | 66 + 202 = 268 |
| طرب, as typed | 211 | the whole sura of Unity | 1002 |
| ضرب, “was set up” | 1002 | the whole sura of Unity | 1002 |

So the sum says that the word must be «ضرب». I worked this out before looking at a photograph. The [manuscript, INBA 98, image 177](https://afnanlibrary.org/d/inba_v098/?page=177), line 10, has «ضرب». Two model readers who were not told the question read ض, at 75 and 80%, and neither considered ط ([`readings.md`](readings.md)). The manuscript also has the small figure ١٠٠٢, 1002, over the name of the sura.

**This is the clearest case found of the Báb counting the words of an ordinary verse.** Both words stand side by side, and their numbers are those of God’s name and of the chapter on His oneness. But he says it himself, and the meaning is the one his text is about. The verse names no letters, so the reader needs him to know which words to count and what to compare them with. Any word can be matched with some phrase of equal number.

## An answer made from its own question

In [BB00506 ¶11](https://portlandiator.github.io/PI_browser/?id=BB00506&paragraph=11&lang=original) the Báb answers a question about a death with the letters of the question, rearranged. An [earlier study](../order/anagram.md) covers it and tested it on Bahá’u’lláh. It left the name and the date open. I can add two things, both noticed afterwards.

- **The name.** The separated letters «ا ق اس ی» spell اقاسی. I take this to be Ḥájí Mírzá Áqásí, the Sháh’s chief minister and the Báb’s opponent. The question is then “When will the death of Áqásí be?”
- **The number.** The Báb says to count from the word “day” to the letter Tá’ and to compare it with the time from the question to the death. The count is 698. Áqásí died on 1 August 1849 according to [Quinn’s encyclopedia article](https://bahai-library.com/pdf/q/quinn_bahai_encyclopedia_haji_aqasi.pdf). I have this from a search summary, which also reports a page with a date in November, and I have not opened either. If the unit is days, the question was asked about **3 September 1847**.

That is a prediction and no confirmation. The Báb’s mission began 1,896 days before that death, so any number up to about 1,900 would give a possible date. What would test it is an independent record of when one of the first Letters asked him.

## What this means for the search

- **The authors do not teach a general way to draw out a hidden text**, as far as this search reaches. The instruction that comes nearest to a rule for a whole book yields no words.
- **Use the Báb’s sums as checks.** Where he states a result, the number can correct a copy, as it does here.
- **A new rule needs its own signal.** It cannot rest on a general permission from the Báb to count letters.

## Limits

- **The search misses much.** Of 46 paragraphs that three earlier studies cite, 12 are in the sample or next to it ([`recall.json`](recall.json)). Not all of the others are instructions, but many of his statements about numbers use no command. So “none found” is not “none exists”.
- **Persian is weaker.** Its commands take many forms, and the list has the common ones. This may lower Bahá’u’lláh’s count.
- **Model readers.** Readers and investigator are the same model, Claude Opus 5.5. No person has checked the codes, translations or readings.
- **One photograph.** Only BB00289 was checked in a manuscript, in a small image. A Berlin copy of the same text (Ms. or. oct. 3655, ff. 116–117) could not be opened.
- **Figures in the typed texts.** The project’s reading text drops numerals. The figures over the words in BB00289 were seen only in the full file. Other copies may have such notes.

## What to check next

1. BB00061 ¶13 for 224 or 228, and BB00003 ¶1733 for “mirrors”, in manuscripts.
2. The typed texts for small figures over words, which say what a scribe or the Báb counted.
3. A dated record of the question about Áqásí.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md), and `QURAN_JSON` a file of the Qur’an by sura and verse.

```sh
python3 extract.py COLLECTION
python3 recall.py
python3 score.py
python3 sums.py QURAN_JSON COLLECTION
```

[`places.csv`](places.csv) has every place, the four `read-*.jsonl` files the readers’ codes, and [`result.json`](result.json) the counts. [`frozen.sha256`](frozen.sha256) has the hashes from before any code was seen. `sums.py` was written after the codes were read.
