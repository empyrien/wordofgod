# Where does the quotation in the Seven Valleys end?

The most useful result came from the sole control in which the predicted words appeared **before** the source phrase. The two parts of [Qur’án 16:69](https://quran.com/16/69) are reversed in the [preamble of the Seven Valleys, §4](https://www.bahai.org/library/authoritative-texts/bahaullah/call-divine-beloved/4). That reversal is already in the text Bahá’u’lláh is quoting. We can point to a specific passage in **the third of the Fifteen Letters attributed to ‘Abdu’l-Qádir-i-Gílání**. After the quotation ends, four related images appear in the reverse order in the published text. One manuscript lacks a crucial word.

## How to find the passage

Start at [the Arabic in the Persian edition](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/call-divine-beloved/4). The sequence moves from a tablet of the heart through the flight of a bird to the gathering of fruit. It incorporates part of [2:282](https://quran.com/2/282), the command to travel the paths of the Lord, then the command to eat of the fruits. In the verse about the bee the command to eat comes first.

- [The published English notes 14 and 15](https://www.bahai.org/library/authoritative-texts/bahaullah/call-divine-beloved/10) and [Persian note 10](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/call-divine-beloved/10) already give the attribution to the *Risáliy-i-Ghawthíyyih*. [Stephen Lambden](https://hurqalya.ucmerced.edu/node/384) labels the parts of the verse b then a. He distinguishes the dialogue generally known under that title and leaves the exact source open.
- In [this Arabic collection](https://aslamattusi.wordpress.com/2010/05/24/رسائل-الغوث-الجيلاني/), find المكتوب الثالث, then رقوم. Compare [a second transcription of Letter III](https://www.nafahat-tarik.com/2019/07/Rasail-Cheikh-Abdul-Qader-Jilani-3.html). Both include the intervening non-scriptural prose and all three quotations in the same order. The second preserves لوح before قلبك, agreeing with the edition of the Seven Valleys where the first has only قلبك. The two online texts may share a source.
- [Louay Fatoohi’s introduction, pp. 13–16](https://www.academia.edu/8382582/Fifteen_Letters_Khamsata_%CA%BFAshara_Makt%C5%ABban_) identifies three Arabic manuscript sources, including [Michigan Isl. Ms. 257](https://hdl.handle.net/2027/mdp.39015079126762), ff. 11r–32v, in a volume compiled in Baghdad in 1257 AH. The prefaces differ on the translator. The other two are Oxford MS. Arab. c. 84, ff. 6r–8r, and King Saud 218/خ ج. We have not checked Letter III on those leaves. The published descriptions do not identify Bahá’u’lláh’s exemplar.

## What comes next

Look immediately after the last cited word, الثمرات. In Letter III the continuation describes a mirror, lights of manifestations and the greening of a garden. In the Seven Valleys the voice changes to direct address, with green ears of grain, the manifestation of the lights of the Essence and the mirrors of names and attributes. The following table numbers the **selected** word families in Letter III order. Read the first column down and the second up.

| Letter III | Seven Valleys, §5 | Connection |
| --- | --- | --- |
| 1 · مرآة | 4 · خضر | The responses start at opposite ends |
| 2 · أنوار | 3 · تجلّي | Lights and manifestation |
| 3 · التجلّيات | 2 · انوار | Singular and plural forms differ |
| 4 · تخضر | 1 · مرايا | The mirror becomes plural |

There is a natural literary explanation. Fruit invites an agricultural image. Arabic possessive phrases readily put the two middle words in opposite orders. The two authors describe different relations among the images. Other words such as the light flashes and inner secret were left out of this comparison. The later reference to flashes of light gives another possible position for the same motif. No fixed extraction identifies these four terms.

**How unusual is the cluster?** In [the inventory](../partial-inventory/snapshot.json), only BH00047 has all four selected families within 40 consecutive words, even when singular light is admitted. The four positions are 351, 360, 361 and 364 in the normalized text. Three of the four, leaving out greenness, occur within 40 words in 13 BB and 31 BH records. A first literal substring search even misread part of ثمرات as a possible mirror. [Broader controls](broad.json) restrict mirror prefixes. This is a description of 6,155,977 tokens after selecting the terms from this passage. Neither the words nor the window were chosen independently. No probability of a deliberate reversal follows.

## The source check breaks the sequence

We saw one short version and [forecast the reading in two other copies](copies.md) before consulting them.

| Witness | What is on the page |
| --- | --- |
| [INBA 35 p. 293, PDF 150](https://www.datocms-assets.com/74307/1659043003-inba_v035.pdf#page=150) | After the blessing, the text goes straight into the Persian account of the stages. The address, quotation and response are absent here. |
| [INBA 33 p. 102, PDF 104](https://www.datocms-assets.com/74307/1659043536-inba_v033.pdf#page=104) | The address and quotation are present. The four words appear in the expected order in the lower lines, including انوار between تجلّي and الذات. |
| [Princeton 19, image 31](https://iiif-cloud.princeton.edu/iiif/2/b6%2Fff%2F79%2Fb6ff7914480e47eabea96610fee743a8%2Fintermediate_file/full/full/0/default.jpg) | Both commands appear on the left, f. 25a, lines 4–5. Line 6 reads عند تجلي الذات في مرايا. The word انوار is missing there. The later بوارق الانوار follows the mirrors and cannot repair the prediction. |

The exact sequence therefore **failed** in one of the two forecast copies. The copies cannot by themselves establish priority. The [Princeton manifest](https://figgy.princeton.edu/iiif/lookup/ark:/88435/cf95jg60t) numbers canvases from one. SHA-256 values in table order are `e8879b4d18f744d42aacaa8cc5ab319d7b0ae9541463ebda4ea48c7610635715`, `e3e8ee7e944af28e4c4e7d929496c0fab9a5e15fc0d0114340981d97ce780330` and `54bacb437588e1cacda1ab724dd96e7b892d37990e5cb886c2f0c17188f590a5`.

## Two failed language tests

The [Joseph forecast](garden-plan.md) looked later in Letter III and predicted a specific Arabic sequence from Q 12:94 followed by a second four-word quotation before the Valley of Love. None of the six specified extracts gives even one exact four-word window anywhere in the Seven Valleys. [The transition to Love](https://portlandiator.github.io/PI_browser/?id=BH00047&paragraph=16&lang=original) has Persian imagery of the scent of Joseph. That familiar allusion was anticipated as an alternative.

The original [plan](plan.md) and [rules](rules.md) tested whether the two rarest eligible words in a verse continuation occur in order after an interruption. A unique last four words and a mismatch define a break. Skip eight words and examine the next 48. Exclude any member of an adjacent word pair present in the verse for the stricter reading.

| Data | Breaks | Predictions | In order | Reversed | In preceding window | In order after exclusions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development, 6,594 records | 11,929 | 10,648 | 53 | 6 | 22 | 5 |
| Reserved BH, 5,718 records | 2,482 | 2,261 | 2 | 0 | 1 | 0 |

The two unfiltered successes were [BH00346 ¶9](https://www.bahai.org/r/886583734), continuous quotation of [4:60](https://quran.com/4/60) interrupted only by the spelling of آمنوا, and [BH00436 ¶14](https://portlandiator.github.io/PI_browser/?id=BH00436&paragraph=14&lang=original), [6:103](https://quran.com/6/103) repeated in full after Persian commentary. None of the 14 development or four reserved abbreviations yielded a delayed match. Of 2,261, requiring equal windows removed 1,012, exposed verses removed 1,183, and repeated pairs, groups or surahs removed another 33. The 33 remaining trials had no successes under any rival or the primary rule. All three comparisons tie. Seven successes were required.

## Reproduction

Use [Qur’án 3.1.2](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json) and the pinned records. From the repository root run

```
python3 research/unfinished-verses/tails.py ../PI_browser/data/collection quran.json development
python3 research/unfinished-verses/tails.py ../PI_browser/data/collection quran.json forecast
python3 research/unfinished-verses/check.py ../PI_browser/data/collection quran.json
python3 research/unfinished-verses/garden.py ../PI_browser/data/collection quran.json
python3 research/unfinished-verses/broad.py ../PI_browser/data/collection
```

[Locations](tails.py) · [Development](development.json) · [Forecasts](forecast.json) · [Comparison code](check.py) · [Scores](scores.json) · [Joseph and initial concordance](garden.py) · [Counts](garden.json) · [Spelling controls](broad.py). Location fields are record, number of words before break, paragraph, surah, verse, number of source words through the four-word anchor, span length, abbreviation flag and pair. The six score fields after the one-based forecast row are forward, reverse, before, isolated forward, isolated reverse and equal windows. The retained table instead gives isolated forward, reverse, before and alternate pair.
