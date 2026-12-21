# What the scribes’ headings say above tablets with no recipient

The catalogue of the Partial Inventory gives no recipient for 2,541 tablets of Bahá’u’lláh that have a typed text. 768 of them have a photographed page linked at the Afnan Library. Scribes often wrote above a tablet who it was for. This is the first batch of reading those headings: every silent tablet linked in one volume, INBA 92, and every tablet with a known recipient on the same pages.

**Result: this volume does not say who its silent tablets were for. Of 113 silent tablets, 112 were found, and none has a heading that names a person. One has a title, «مناجات فی العلم الحیّ و القدرة […]», which gives the subject of the prayer. The volume is almost as quiet where the recipient is known: only 2 of 51 such tablets have a heading that names someone. Both headings fit the catalogue in part. So the silence of this volume says nothing about whether a tablet had a recipient.**

All readings are by a language model, Claude Opus 5.6, which read each page once and went back to the doubtful headings. **No person has checked them, and no second reader has seen them yet.**

## The headings

Silent tablet with a naming heading (in the plan’s sense: a person, a group, letters, an occasion or a kind of text):

| Tablet | Page | Heading as written | In English | Confidence |
| --- | --- | --- | --- | --- |
| [BH00916](https://portlandiator.github.io/PI_browser/?id=BH00916&lang=original) | [INBA 92, leaf 20, scan 13](https://afnanlibrary.org/d/inba_v092-dark/?page=13) | «مناجات فی العلم الحیّ و القدرة […] نوره […]» | A prayer on the living Knowledge and the Power […] his light […] | First words likely. The rest is unread. |

It names no recipient. Three slanting lines in the margin seem to go on with it. I could read only single words there: «و اجلال؟ […] و ابهی؟ […]» and «و اضحی؟ […] طلعته؟». A better photograph or a person used to this hand could probably read more.

Tablets with a known recipient and a naming heading:

| Tablet | Page | Heading as written | Catalogue | Confidence |
| --- | --- | --- | --- | --- |
| BH07724, «هذه اختی», this is my sister | [leaf 65, scan 36](https://afnanlibrary.org/d/inba_v092-dark/?page=36) | «عزّت؟ه» | Iziyyih | Guess. The letters fit عزّیه, but the two dots seem to stand above, which gives عزّته. |
| BH08904, «هذه امّی», this is my mother | [leaf 65, scan 36](https://afnanlibrary.org/d/inba_v092-dark/?page=36) | «جناب معظمه بدیعا؟ مکرّمه ا؟ قر؟» | Jinabih-i-Muazamih Mukaramih, mother | Likely, but the third word and the last group are open. The catalogue leaves both out. |

Two silent tablets have only a small margin sign: «۱۷» beside [BH05091](https://afnanlibrary.org/d/inba_v092-dark/?page=55) and «۱ / ئه؟» beside [BH07163](https://afnanlibrary.org/d/inba_v092-dark/?page=58). I do not know what they mean.

## The counts

| | Tablets | Found | Naming heading | Other sign | No heading |
| --- | ---: | ---: | ---: | ---: | ---: |
| No recipient in the catalogue | 113 | 112 | 1 | 2 | 109 |
| Known recipient (controls) | 51 | 51 | 2 | 0 | 49 |

- **Not found:** one, [BH01926](https://afnanlibrary.org/d/inba_v092-dark/?page=30). It is not on the linked scan or on the scans beside it. **Illegible:** none.
- **Page views:** 106 of at most 110, on 87 different scans. The last two only checked that the links open the right scan.
- **Agreement at controls.** By program, nothing could be compared: neither heading contains a name of the [name table](../recipient-names/names.json). By my own reading with the key open, both fit in part ([`compared.json`](compared.json)). Two are too few to judge how safe such headings are.
- **Silent against known.** The share of naming headings is 3.0 points lower for the silent tablets. With the labels shuffled within each page, a difference this large or larger comes up in 34% of 10,000 rounds. That is no evidence of a difference.

| Prediction made before the first page was opened | Outcome |
| --- | --- |
| Fewer than one in four silent tablets has a naming heading | Held: 1 of 112 |
| At least half of the controls have one | **Failed: 2 of 51** |
| At least four in five comparable controls share a name with the catalogue | Too few to judge: none could be compared |

## Why this volume is quiet

**It leaves out names that other copies have.** In four controls the typed copy opens with the person: «للّتی نسبت الی ابابصیر», for her who is related to Abá-Baṣír, before BH10587, and similar words before BH04246, BH06833 and BH11087. In this manuscript those words are missing. The space before BH11087 is blank. I noticed this while reading. It was not a planned test.

**The volume is a collection of prayers.** Its opening page says it is in the hand of Zayn al-Muqarrabín. The note at its end, as I read it, calls this the third copy he made. A collection for use in prayer has less need of the names.

**Something may be lost in the photograph.** A note in the volume says that only a photocopy was available. The leaves were cut close to the writing before they were mounted. A margin note farther out, or a heading in pale or coloured ink, could be lost. I noted a blank space above the text at four places, and all four are controls. I did not look for blank spaces in a systematic way, so this is only a lead. The original would settle it.

**Other volumes are different.** In the [earlier study](../recipient-clues/README.md), 8 of the 11 controls found had a heading with a name or a person’s letters. Only one volume, INBA 92, has now been read as a whole. Its share must not be carried over to the rest of the 768.

## What one reader cannot settle

- Whether a faint heading was missed. 158 of the 163 places found are recorded as having no heading, and a careless look would give the same record.
- The word after «جناب معظمه» and the last group of that heading, and the dots of «عزّت؟ه».
- The rest of the title and the margin note at BH00916.

For this there is a second kit, [`kit-2.json`](kit-2.json): the three naming headings and three other places, shuffled, without any reading. It gives the scan and the leaf where the text was found. The reader follows the [earlier instructions](../recipient-clues/reader-instructions.md) and must not see `readings.json`, `results.csv`, `key.json`, `kit-2-key.json` or this page. Six places test the headings, but they hardly test the empty ones. `python3 kit2.py 20` makes a kit with 20 other places in place of three.

## Second reader of INBA 92

<!-- SECOND READER, INBA 92: START. To be filled in from reader-2.json by whoever adds that file. -->
**Place kept for the second reader's results.** The file `reader-2.json` and a dated note in [`plan.md`](plan.md) will be added separately. Nothing in this report uses them yet.
<!-- SECOND READER, INBA 92: END -->

## How the rest of the 768 could be done

1. **Test each volume first.** Read ten tablets with a known recipient. If fewer than two have a heading, set the volume aside and record why. In INBA 92 this would have saved most of the 106 views.
2. **Begin where headings are known to occur.** The earlier study found headings at controls in INBA 15, 23, 36, 42 and 51. INBA 51 and 36 have 61 and 58 linked silent tablets.
3. **Use the other copies.** 227 of the 768 are linked in more than one volume. That includes 49 of the 113 here, 29 of them in INBA 49. [`elsewhere.csv`](elsewhere.csv) lists the pages. A tablet that is silent here may be named there.
4. **Find the page by the number on the leaf.** The links of INBA 92 are up to four scans off. The number on the leaf agrees with the shelfmark everywhere I looked.
5. **Give every naming heading to a second reader** who has not seen the first reading.

## Departures from the plan

Both addenda in [`plan.md`](plan.md) were written before the key was opened.

- Places were found by the number on the leaf, because the links are off.
- Three texts whose typed copy opens with the person were counted as having no heading, because the manuscript lacks the words. The fourth, BH04246, was noticed in the same way.
- The second addendum says that seven later views went back to a heading, a margin sign or a space. One of the seven went to the closing note of the volume instead.
- The blank spaces, the comparison with other volumes and the list of other copies were not planned.

## Files

[`plan.md`](plan.md) · [`places.py`](places.py) and [`elsewhere.py`](elsewhere.py) need the source collection. [`score.py`](score.py) and [`kit2.py`](kit2.py) run on the files here. · [`places.csv`](places.csv), [`kit.json`](kit.json), [`key.json`](key.json) · [`readings.json`](readings.json), committed before the key was opened, with every page view in order · [`results.csv`](results.csv), one line for each of the 164 places · [`results.json`](results.json) · [`compared.json`](compared.json) · [`elsewhere.csv`](elsewhere.csv) · [`kit-2.json`](kit-2.json), [`kit-2-key.json`](kit-2-key.json)

The photographs belong to the Afnan Library and are linked, not copied. Written on 21 December 2026.
