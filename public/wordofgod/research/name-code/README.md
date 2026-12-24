# Names spelled by called letters

Bahá’u’lláh often writes a person’s name in a kind of open code. “Nabíl before ‘Alí” is Muḥammad-‘Alí. “O Há’ before Shín” is Háshim. This study asks whether one fixed rule reads such names correctly, with the answer taken from somewhere other than the catalogue.

**Result: yes for a small group of tablets, not shown for the rest.**

- **A name spelled across a tablet.** In some tablets he calls single letters, one after another, often each at the head of its own paragraph. Read in order they give a name. A rule fixed before the search found three new cases among the only three untouched texts whose letters could have spelled a name (p = .0046). One of the three is open to doubt. Without it p = .028.
- **The wider list has ten such tablets.** Eight spell a whole name: Báqir three times, Mihdí twice, Ḥasan, Ṣádiq and Muḥammad. Two spell most of one. Only one of the ten was known to this project before.
- **One unnamed recipient can be identified.** BH00254 spells م ه د ي and the catalogue has no recipient. A second tablet to a Mihdí, named openly, greets the same people.
- **The planned test of “before” and “after” found nothing.** On the half of the texts kept back, none of four tests passed. The first half had looked promising.
- **Manuscripts agree where they speak.** At eleven places with a written prediction the scribe names the person three times, and all three fit.

This is an open way of writing a name. The letters are called out loud, and the person who received the tablet knew the name. It recovers no hidden message. It does show that he uses the device the Báb uses, in which [called letters spell a phrase](../order/README.md).

## A name spelled across a tablet

BH01436 is a tablet to the poet ‘Andalíb (عندلیب). Four paragraphs begin like this:

| Paragraph | Opening words | Letter |
| --- | --- | --- |
| 3 | یا ع قد حضر کتابک | ع |
| 4 | یا ن انّ النون یسبح فی بحر البیان و یقول طوبی لک یا عندلیب | ن |
| 5 | یا د علیک بهآء الله مالک الایجاد | د |
| 6 | یا ل یبشّرک الغنیّ المتعال | ل |

The paragraph for ن names him openly. It stops at ل, so the last two letters are not called. In [INBA 51, image 434](https://afnanlibrary.org/d/inba_v051/?page=434) the heading above the tablet is «جناب عندلیب».

[`census.py`](census.py) lists every text by either author in which at least three letters are called in at least three places ([`census.csv`](census.csv)). These are the ones that spell a person’s name.

| Text | Letters, in the order called | Name | Catalogue’s recipient | Checked in a photograph |
| --- | --- | --- | --- | --- |
| [BH03067](https://portlandiator.github.io/PI_browser/?id=BH03067&paragraph=2&lang=original) | ح س ن | Ḥasan | Siyyid Ḥasan of Sírján | [INBA 34, image 108](https://afnanlibrary.org/d/inba_v034/?page=108) |
| [BH04217](https://portlandiator.github.io/PI_browser/?id=BH04217&paragraph=3&lang=original) | ص د ق | Ṣádiq | Mírzá Ṣádiq | no |
| [BH03298](https://portlandiator.github.io/PI_browser/?id=BH03298&paragraph=5&lang=original) | ب ق ر | Báqir, doubtful | “Zayn et al” | no |
| [BH04809](https://portlandiator.github.io/PI_browser/?id=BH04809&paragraph=3&lang=original) | ب · ا · ق before ر | Báqir | Mullá Báqir | no |
| [BH01614](https://portlandiator.github.io/PI_browser/?id=BH01614&paragraph=4&lang=original) | ب · ب · ق before ر | Báqir | Muḥammad-Báqir | no |
| [BH01938](https://portlandiator.github.io/PI_browser/?id=BH01938&paragraph=2&lang=original) | م ح م د | Muḥammad | Mullá Muḥammad of Maḥallát | [INBA 34, images 81–82](https://afnanlibrary.org/d/inba_v034/?page=81) |
| [BH00254](https://portlandiator.github.io/PI_browser/?id=BH00254&paragraph=3&lang=original) | م ه د ي | Mihdí | none | [INBA 84, images 212–213](https://afnanlibrary.org/d/inba_v084/?page=212) |
| [BH03402](https://portlandiator.github.io/PI_browser/?id=BH03402&paragraph=3&lang=original) | م ه د ي | Mihdí | none, known before | [earlier study](../order/README.md) |
| [BH01436](https://portlandiator.github.io/PI_browser/?id=BH01436&paragraph=3&lang=original) | ع ن د ل | ‘Andalíb, last two letters missing | ‘Andalíb | [INBA 51, image 434](https://afnanlibrary.org/d/inba_v051/?page=434) |
| [BH02138](https://portlandiator.github.io/PI_browser/?id=BH02138&paragraph=2&lang=original) | م ح د | Muḥammad, one Mím missing | Muḥammad-Ismá‘íl | no |

An alif inside a name is often left out. In BH03298 the ق stands inside a sentence that he quotes from an earlier tablet, “O Qáf, justice has stayed behind Mount Qáf”, so it may not belong to the row. The other texts by Bahá’u’lláh in the list are the Súriy-i-Haykal, which spells its own title and was known, and BH00022, a very long letter to several people. The two by the Báb are BB00057, which spells his [opening formula](../bab-structure/README.md), and BB00204, which spells nothing I can read.

### The test

I noticed the pattern in BH04809 and BH01614, and BH03402 was known. I then fixed the rule and left those three out ([protocol, first addendum](protocol.md)). Of 11,661 texts ten others have at least three letters called in two or more places. The letters of seven cannot spell a name of the table in any order. The other three, BH03067, BH04217 and BH03298, all spell one in the order in which they stand. Their letters in random order would do so once in six for each text, so p = 1/216 = .0046 ([`across.json`](across.json)).

As a second check made afterwards, three letters drawn at random from those called elsewhere spell a name of the table 3 times in 1,000.

BH01938, BH00254, BH01436 and BH02138 were counted as misses, because the rule skipped «یا حرف الدال» and «یا یا» and asks for a whole name. They were recognised only on reading and carry no p-value.

### Who received BH00254?

The letters say Mihdí, and the text never writes the name. It sends greetings to friends in Fatḥ-Ábád and the villages around it. [BH00365](https://portlandiator.github.io/PI_browser/?id=BH00365&paragraph=3&lang=original) opens with «یا مهدیّ» in plain writing, and the catalogue gives it to Mírzá Mihdí Khán of Fatḥ-Ábád. Both tablets greet Maḥmúd, then Muḥammad-Riḍá, then Muḥammad-Ṣádiq, and later an Abu’l-Qásim and a man who has Bahá’u’lláh’s own name. No other text by Bahá’u’lláh in the collection greets those first three, in any order ([`companion.json`](companion.json)). **BH00254 is therefore very probably to the same Mihdí.** This was noticed afterwards. A copy of BH00254 with a heading could settle it.

## “Before” and “after”

The code has three parts: قبل (before) or بعد (after) gives the order, نبيل stands for محمد because both are 92, and a letter stands for a name that begins with it. Both authors say so in places.

- The Báb calls himself “‘Alí before Nabíl” and “Nabíl after ‘Alí”. He writes to “him whose name equals the name Waḥíd” ([BB00614 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00614&paragraph=3&lang=original)). The catalogue’s recipient is Azal, Yaḥyá. Waḥíd is 28, and so is Yaḥyá if it is written يحي. In the usual spelling يحيى it is 38. *This sentence was corrected on 13 December 2026; it had said 28 without naming the spelling.*
- Bahá’u’lláh writes of one “whose name matches the number of Nabíl” ([BH06472 ¶15](https://portlandiator.github.io/PI_browser/?id=BH06472&paragraph=15&lang=original)).
- In [BH00365 ¶15](https://portlandiator.github.io/PI_browser/?id=BH00365&paragraph=15&lang=original) he gives the code and the answer: “mention him who was named with My name … O Ḥá before Sín and ‘Ayn before Lám”. ح س and ع ل are the beginnings of Ḥusayn and ‘Alí, and Ḥusayn-‘Alí is his own name. [BH11650 ¶4](https://portlandiator.github.io/PI_browser/?id=BH11650&paragraph=4&lang=original) has “the namesake of the Desired One, Ḥá before Sín and Lám after ‘Ayn”, with the order turned by “after”.

That نبيل means Muḥammad here is [well known](https://bahai-library.com/mcglinn_leiden_list).

### A test that did not hold

Letters from Bahá’u’lláh’s secretary often name a person openly and then quote a verse with the coded name. So the decoded name should be found in plain writing in the same text more often than in similar texts. I worked this out on texts with even numbers and tested it once on those with odd numbers.

| Test | Coded names | Found | Expected by chance | p | Adjusted p | First half |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| نبيل with a full name | 30 | 3 | 1.9 | .30 | 1 | 6, expected 3.7 |
| A name with a letter | 21 | 3 | 2.0 | .33 | 1 | 7, expected 2.5 |
| Letters with letters | 33 | 2 | 3.0 | .85 | 1 | 6, expected 2.6 |
| Order of two full names | 51 texts | 42 | 40.2 | .33 | 1 | 42 of 50, expected 38.2 |

The promising figures of the first half did not return. The test is weak. If coded names came back as often as names written in full with قبل do, it would have shown the first three only 41, 22 and 30 times in 100. This says little about the rule, but it gives it no support.

### Eleven manuscripts

For eleven places where a coded name is called with «یا» and a photographed copy exists, I wrote down the name the rule allows ([`predictions.csv`](predictions.csv)). Two readers then copied what stands above the text, without being told the purpose or the prediction.

| Coded name in the text | Prediction | What the scribe wrote above |
| --- | --- | --- |
| BH03530, Nabíl before ‘Alí | Muḥammad-‘Alí | «جناب حاجی میرزا محمد علی», [INBA 35, image 48](https://afnanlibrary.org/d/inba_v035/?page=48) |
| BH09158, Muḥammad before ‘Ayn | Muḥammad-‘Alí | «جناب محمد علی», [INBA 51, image 356](https://afnanlibrary.org/d/inba_v051/?page=356) |
| BH04417, Há’ before Shín | Háshim | «ذکر جناب هاشم بیک … را نمودند», [INBA 41, image 108](https://afnanlibrary.org/d/inba_v041/?page=108) |
| BH00624, Ḥá before Sín | Ḥusayn or Ḥasan | «جناب حا قبل سین», the same code |
| The other seven | | no name |

The two readers agree on all of this. One of them did not find BH02357. **Three named, three right, none wrong.** The protocol asked for three headings with a name. That is met only if the line above BH04417 counts. It is a sentence that introduces the tablet inside a longer letter, and not a separate heading. I checked BH09158 and BH04417 in the photographs myself. About 6% of the two-part names in the collection are Muḥammad-‘Alí, and 0.3% of the single names begin with ه and ش.

The protocol says there are ten such places. There are eleven. I miscounted when writing it, and no place was added or dropped later.

## What this means for the search

- **Follow the letters that are called.** The Báb spells his opening formula this way, and Bahá’u’lláh spells names and the word Haykal. So far this is the one reading rule found in both authors that gives actual words. Every case marks its letters openly.
- **It does not license unmarked letters.** First letters of words or paragraphs were [tested for names](../recipient-names/README.md) and gave nothing.
- **The earlier page needs a small correction.** It found only two texts with a recipient’s name in called letters. It took only the letter directly after «یا», and so missed those with «قبل». The habit is still rare: ten texts in 11,661.

## Limits

- Three texts carry the p-value. They are few, and one is doubtful.
- The catalogue’s compiler may have read some names from the same letters. Family names and places such as Sírján or Maḥallát must come from elsewhere, but I have not traced the source.
- Five of the ten tablets with a spelled name were read only as typed texts.
- All readers were the same language model, Claude Opus 5.5, so their agreement is not that of two people. Two readers copied the letter calls of four tablets from the photographs and give the same letters in the same order.
- For BH09158 and BH01231 the coded or full name is in the first line, so the readers saw it.
- Translations are the model’s. One web search found no earlier list of these tablets. I have not searched the Persian literature, where the device may well be described.

## What to check next

1. **“One whose name equals …”** The Báb often names a person or a substance by another word of the same value, as in “what equals the name المقيت” in the passage on gold in [BB00005 ¶¶1113–1114](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=1113&lang=original). These are number riddles marked as such by the author. *Done since: [the Báb’s number riddles](../number-riddles/README.md).*
2. A copy of BH00254 with a heading, and photographs of BH04217, BH04809, BH01614, BH03298 and BH02138.
3. Two people who read Arabic could check the ten rows.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md).

```sh
python3 code.py COLLECTION dev
python3 code.py COLLECTION test
python3 predict.py COLLECTION
python3 after.py COLLECTION
python3 selfcheck.py COLLECTION
python3 across.py COLLECTION
python3 across_after.py COLLECTION
python3 census.py COLLECTION
python3 companion.py COLLECTION
```

[`dev.csv`](dev.csv) and [`test.csv`](test.csv) have every coded name of the two halves, [`across.csv`](across.csv) the thirteen rows of letters, and [`reader-1.json`](reader-1.json) to [`reader-4.json`](reader-4.json) what the readers copied. [`frozen.sha256`](frozen.sha256) has the hashes as they stood before each step. The protocol has grown by its two addenda since the first.
