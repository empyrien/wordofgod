# Does Bahá’u’lláh quote words of the Báb that no known text has?

Bahá’u’lláh often says that the Báb “said” something and gives the words. An [earlier study](../bab-quoted/README.md) read the quotations that match a text of the Báb’s in this collection, and left open the ones that match none. Are those pieces of works that are lost, or only a free wording of texts we have?

**Result: nearly all are free wording. Six short Arabic pieces are left whose wording has no source here.**

- **The planned test passes, but it does not show what it was meant to show.** Of the words he ascribes to the Báb, 39% were not found in the Báb’s texts. For the Qur’an it was 3% (p = .0001).
- **Most of that gap is paraphrase.** The words not found come down to 46 sayings. For 41 of them two blind readers accepted a passage by the Báb with the same thought, and for 17 of these the same words or a close translation. They accepted one of 105 decoys.
- **Some are not quotations at all.** In 16 places he lets the Báb speak *now*, from the next world, to the people of the *Bayán*.
- **Six Arabic pieces keep a fixed wording in two to nine of his texts** and were not found in any text searched. They are known from his works. What is new is that their place in the Báb’s writings is missing here, and where to look for one of them.

None of the six gives a rule for reading letters or numbers, and no hidden words were found.

## The planned test

The [protocol](protocol.md) was fixed before any passage was read. A script found 454 places where Bahá’u’lláh names the Báb by a personal title with a word of saying, and 479 such places for the Qur’an. At 102 and 50 of them, eight words in a row stand in the right source. Of the rest, 260 and 120 were drawn, and two model readers marked where the quoted words begin and end ([instructions](reader-instructions.md)). They agreed on the speaker in 97% of places and on the kind of quotation in 94%. A second script then looked for the most similar passage and compared its score with chance.

| | The Báb | The Qur’an |
| --- | ---: | ---: |
| Stretches marked by both readers | 108 | 23 |
| Found | 16 | 21 |
| Unclear | 21 | 1 |
| Not found | 71 | 1 |
| Share not found, with the places of the first step | 39% | 3% |

Kinds dealt again among texts: p = .0001. Of the 71 stretches, 21 also stand in another of his texts, and the one of the Qur’an does not.

**Why this does not show that works are missing.** I saw two faults in the comparison only when I read the stretches. The Qur’an is nearly always quoted in Arabic, and its one miss is a Persian translation. Most of the Báb’s misses are Persian. And the script looks for words in the same order, so it cannot see a passage that is summed up or translated. The rest of this page was done [after the result was known](addendum.md).

I also found that the word splitter cut words at the Persian letters پ چ ژ گ. With that repaired, the counts for the Báb are 22 found, 15 unclear and 71 not found ([`after.json`](after.json)).

## What the words not found really are

Two new readers then read the 92 places that had not been drawn. All stretches not found or unclear, 112 from 80 texts, were judged by two more readers as an earlier saying or a speech given to the Báb now. They agreed on every one ([`kind-1.csv`](kind-1.csv), [`kind-2.csv`](kind-2.csv)).

I grouped the earlier sayings into 46. Two agents searched the Báb’s texts for a source of each, and knew what they were looking for. So their proposals went, mixed with decoys, to two fresh readers who were not told which was which ([instructions](source-instructions.md)).

| Passage shown | Both say it has the saying | One says so | Neither |
| --- | ---: | ---: | ---: |
| Proposed source (79) | 65 | 4 | 10 |
| Decoy (105) | 1 | 1 | 103 |

| Source in the Báb’s texts | Sayings | Places |
| --- | ---: | ---: |
| The same words, or a close translation | 17 | 38 |
| The same thought in other words | 24 | 55 |
| Accepted by one reader only | 1 | 1 |
| None | 4 | 5 |

The [full list](sayings.csv) can serve later studies, since it shows how Bahá’u’lláh restates the Báb. Some examples:

| He says that the Báb said | The Báb’s text |
| --- | --- |
| “The one-year-old germ of the day of his appearance is stronger than the whole *Bayán*” (10 places) | Nearly the same sentence in [BB00551 ¶8](https://portlandiator.github.io/PI_browser/?id=BB00551&paragraph=8&lang=original) |
| “See him with his own eye. If you look with the eye of another you will never know him” | An Arabic sentence in [BB00078 ¶18](https://portlandiator.github.io/PI_browser/?id=BB00078&paragraph=18&lang=original) |
| “If I knew that you would not believe on that day, I would judge you an unbeliever now” | Arabic, clause by clause, in [BB00078 ¶22](https://portlandiator.github.io/PI_browser/?id=BB00078&paragraph=22&lang=original) |
| “In the year nineteen, all in the *Bayán* should write one another a book in proof of him” | [BB00020 ¶129](https://portlandiator.github.io/PI_browser/?id=BB00020&paragraph=129&lang=original), which says “in every Váḥid” and does not name a year |

So a Persian sentence that he gives as the Báb’s should not be counted word by word or letter by letter. It is usually his own wording of an Arabic or Persian original.

## Six Arabic pieces whose wording has no source

A fair comparison has Arabic on both sides and no speeches. Then 8 of the Báb’s 27 stretches are not found, and none of the Qur’an’s 22 (p = .005, after the fact). One of the eight is Persian that the language rule took for Arabic. Some of the others have a source with the same thought. I collated what remains, with two pieces from a [wider search](shared.csv) for passages that several of his texts share ([`fragments.csv`](fragments.csv)). Translations are mine.

| Piece | His texts | Nearest passage by the Báb |
| --- | ---: | --- |
| **Until nine.** “From the beginning of that Cause until before nine are complete, the beings of creation have not appeared. All that you have seen is from the drop to where We clothed it with flesh. Be patient, then, until you see another creation.” | 4 | The same thought in [BB00005 ¶855](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=855&lang=original), to ‘Aẓím |
| **None higher.** “It is lawful for him whom God shall make manifest to reject one than whom none on earth is higher, for that one is a creature in his grasp.” | 5 | The same thought in [BB00003 ¶5059](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=5059&lang=original) |
| **A tiding.** “Say: It is a tiding that no one but God has encompassed in knowledge, but on that day you do not know.” | 2 | None |
| **Suns of the mirrors.** “You are all like fish that move in the water of the sea, and are veiled from the water, and ask about that by which you subsist.” | 4 | None |
| **Mirror of generosity.** “I shall complain to you, O mirror of my generosity, about all the mirrors. Each looks at me through its own colours.” | 4 | None |
| **The year nine.** “In the year nine you shall be given the meeting with God.” | 9 | “In the year nine you shall attain all good”, [BB00020 ¶120](https://portlandiator.github.io/PI_browser/?id=BB00020&paragraph=120&lang=original) |

The last one had already been [looked for and not found](../two-counts/readings.md). As a check, two sentences with a known source were put through the same collation, and both were found, with scores of .9 and 1.0.

**How strong is this?** The wording is steady, and the pieces are introduced with “His word, exalted be He”. But the first five stand mostly in the same four long works of controversy, BH00004, BH00005, BH00006 and BH00008. These repeat each other, so they are closer to one witness than to four. The collection also lacks much of the Báb. Its text of the Book of Names has about 304,000 words where the catalogue counts 700,000. That is the first place where “until nine” and “none higher” could be.

Two sayings in Persian also have no source: that the bodies of the new Letters stand where the spirits of the old ones stood, and that he would not have spoken of the Will but for the weak among the people.

## Where to look for the “mirror of generosity”

In the *Epistle to the Son of the Wolf* ([BH00005 ¶234](https://portlandiator.github.io/PI_browser/?id=BH00005&paragraph=234&lang=original)) and the *Lawḥ-i-Sarráj* ([BH00006 ¶70](https://portlandiator.github.io/PI_browser/?id=BH00006&paragraph=70&lang=original)) Bahá’u’lláh says that this sentence was addressed to Siyyid Javád-i-Karbilá’í. A text of the Báb’s supports him. In the book that he wrote for this man, [BB00107 ¶12](https://portlandiator.github.io/PI_browser/?id=BB00107&paragraph=12&lang=original), the Báb plays on *Javád*, “generous”, and *júd*, “generosity”, and says: “We have made you the mirror of that Name, a generosity (*júd*) from Us.” So “mirror of my generosity” is a title that the Báb himself gave him. It is an open play on a name, like those in the [study of recipients](../recipient-names/README.md).

The sentence is not in that book, nor in the two other letters to him that the collection has, [BB00242](https://portlandiator.github.io/PI_browser/?id=BB00242&paragraph=1&lang=original) and [BB00089](https://portlandiator.github.io/PI_browser/?id=BB00089&paragraph=1&lang=original). In BH00008 ¶240 it follows the piece on the suns of the mirrors, joined by “to the end of my word”.

**A prediction for a manuscript.** The sentence stands in a letter to Siyyid Javád from the Báb’s last years, in Chihríq, and not from 1845. It will have a form of the root *j-w-d* in its opening. The catalogue also lists a letter to a Siyyid Javád without a text, BB00641, but places it in the Shíráz period, so I do not expect it there. Finding the sentence in a letter to someone else would count against this.

## One word in the promise to ‘Aẓím

“This is what We promised you before the moment when We *answered* you (اجبناك). Be patient until nine have passed from the *Bayán*.” So Bahá’u’lláh quotes it in four texts. The typed text of BB00005 ¶855 has “when We *loved* you” (احببناك), and goes on with “and We loved you before”. In Arabic script the two differ by one letter and the dots. A photograph of the Book of Five Modes at this place would settle what that copy has.

## Limits

- **The grouping into sayings is mine**, and it was made after reading. Another reader might make 40 or 50.
- **“The same thought” is a loose standard.** Sayings on accepting the Promised One resemble many passages of the Báb’s. The decoys show that the readers did not accept just anything, but they were not as close as the proposals.
- **A source with the same thought may not be the source.** Bahá’u’lláh may have had another passage before him that is lost.
- **Only the first quotation at each place** was marked, and only where a personal title stands near a word of saying.
- **Model readers.** All readers, the two searchers and the investigator are the same model, Claude Opus 5.5. No person has checked the codes or translations.
- **Literature.** Two short web searches found no printed source for the mirror sentence. That is not a survey.

## Changes from the addendum

- The word آن was left out of the Persian list, since without its sign it looks like the Arabic ان. One Persian saying, on the whole *Bayán* and one verse, was therefore counted as Arabic.
- Four stretches that the repair moved to “found” were still read with their groups.
- A saying with one proposed source got three decoys, so that every saying had four passages.

## What to check next

1. Other letters to Siyyid Javád in manuscript, for the two pieces on the mirrors.
2. The parts of the Book of Names that the typed text lacks, for “until nine” and “none higher”.
3. A photograph of BB00005 ¶855, for «اجبناك» or «احببناك». A [printed edition of the *Kitáb-i-Badí‘*](../badi-print/README.md) has «أجبنا» at BH00004 ¶224, with the jím but without the kāf, and cites the printed Book of Five Modes, p. 255.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md), and `QURAN_JSON` the file used in the [changed-word study](../changed-word-reading/README.md).

```sh
python3 extract.py COLLECTION QURAN_JSON
python3 match.py COLLECTION QURAN_JSON --chance
python3 match.py COLLECTION QURAN_JSON
python3 rest.py COLLECTION QURAN_JSON
python3 after.py COLLECTION QURAN_JSON
python3 sources.py COLLECTION
python3 summary.py
python3 shared.py COLLECTION QURAN_JSON
python3 fragments.py COLLECTION OTHER_TYPED_TEXTS
```

[`frozen.sha256`](frozen.sha256) has the hashes from before each reading. The typed texts given to `others.py` and `fragments.py` are INBA 1 (its part of the Book of Five Modes), 3, 29, 53, 62, 67, 69, 82, 86 and 91, as listed in an [earlier coverage table](../ya-source/coverage.csv).

*Added 18 December 2026.*

- **The order of the typed texts matters.** The search looks closely at only the 60 most promising places, and near ties depend on the order. [`fragments.json`](fragments.json) comes out exactly with the ten volumes in this order: INBA 29, 3, 62, 69, 53, 67, 82, 86, 91, 1. In the order of their numbers one score differs, .23 in place of .27 for “suns of the mirrors”. Neither is near a match.
- **`others.py` was given two more texts**, the printed *Selections from the Writings of the Báb* and the *Tablet of Letters*, as [`others.csv`](others.csv) shows. Their order was not recorded and could not be found again. In the order above, with these two last, 22 of its 94 rows have another score or another nearest text. No number on this page comes from that file.
- **`list-1.txt` and `list-2.txt`** in `frozen.sha256` are the sheets the first two readers were given. They hold long passages of the texts and are not kept here. `python3 extract.py COLLECTION QURAN_JSON --write FOLDER` makes them again with the same hashes.
- `sources.py` now writes one list in a fixed order. No value changed.
