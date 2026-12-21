# Rising and setting trade places

The Báb uses an unusually close pair of expressions. In each prayer the speaker says that God has made him a place where divine attributes appear. The first attribute stays the same. The second stays the same. **Only their rising and setting places switch.**

![Rising goes with holiness in the first passage and self-subsistence in the second. The two attributes keep their order.](opposites.svg)

Read [the Arabic and the wider context](two-names.md) or [compare the manuscripts](witnesses.md). Both lines were already in print. We found no source discussing this precise comparison in the literature we checked. Priority is open. We have not recovered any additional sentence.

## Why these two words?

The Báb’s [third prayer in BB00038](https://portlandiator.github.io/PI_browser/?id=BB00038&paragraph=27&lang=original) contains an arrangement of nineteen attributes. Taking the letter after the preposition **بـ** in each group gives a leading reading of [six prayer headings](../letter-streams/six.md). Three initials are disputed in [the image comparison](../paired-petitions/manuscript.md). Two particularly clear letters are both **ق**, qāf.

| Group begins at | Heading being spelled | Word that supplies the qāf | Attribute |
|---|---|---|---|
| 6 | قيوم · Qayyúm | بقدوسيتك | holiness, from Quddús |
| 16 | قدوس · Quddús | بقيوميتك | self-subsistence, from Qayyúm |

The two names have four letters each. Each begins with an attribute derived from the other. The acrostic would also work if those two words traded places. We asked whether the full words carry further information about order.

## What the comparisons ruled out

**Does each word identify a prayer?** The fifth word, based on ruby, supplies the yā of the second heading. A form of the same word occurs only in the second prayer outside the list. We noticed this before counting, so we set ruby aside. Of the other 18, only **3** occurred in the expected prayer, and **none** occurred exclusively there. Moving the words to every position with the same initial gives 48 ties and 48 better scores. Of 720 ways to assign the six groups to the six prayers, 602 do at least as well. Omitting the whole exposed paragraph makes no difference. Substituting عقل for the disputed حق gives two hits. [Positions](sections.csv) · [All eight comparisons](internal.json)

**Does the order recur in another work?** We kept one representative per [text family](../text-families/README.md), counted only those with searchable words and set the source family aside. We allowed the same [limited set of spellings](plan.md) everywhere. These are surface matches. For example, حق may have more than one sense.

| Outside the source family | Báb | Bahá’u’lláh |
|---|---:|---:|
| Representatives searched | 616 | 11,414 |
| At least six different attributes | 38 | 3 |
| Most different attributes in one work | 17 | 9 |
| Longest match allowing omissions | 14 | 6 |
| All 19 in order | 0 | 0 |
| At least two consecutive whole groups covering six or more attributes, with no skipped matches | 0 | 0 |

The fourteen in the [Book of Five Modes](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=35&lang=original) come from 499 matches. One realization stretches from paragraph 35 to paragraph 892. The six in [the sermon](https://portlandiator.github.io/PI_browser/?id=BH00181&paragraph=5&lang=original) draw from 34 matches and span paragraphs 5–20. Neither is a continuous sentence. **All 192 orders preserving the initials scored at least as well** when given the same books. For the Báb, 128 tied at 14 and 64 reached 15. For Bahá’u’lláh all tied at 6. When the six groups moved as units, 612 and 600 of 720 orders respectively did at least as well. The apparent long matches provide no reason to prefer the original order. [Concordance](concordance.csv) · [All orders](orders.csv) · [Summary](ranks.json)

## The limits of the finding

The more useful comparison is local. The same phrase **جعلتني** (“Thou hast made me”) identifies both rising and setting passages under a [specified comparison](opposites-plan.md). It leaves both orders possible. In two other prayers catalogued under Bahá’u’lláh, the same attributes occur with the sun and moon. One letter differs between transcriptions. Another [four-word parallel](four-words.md) also depends on a difficult reading. These are literary comparisons made after seeing the examples. We assign no statistical significance to them.

[Next question about firstness and lastness](https://github.com/empyrien/wordofgod/blob/8cd2a5a35ea50404dce54e176c1d3cf0b27d885f/research/first-and-last/plan.md)

## Reproduce

Use Python 3.12 and the two PI Browser collection directories at the revisions in [the first manifest](../partial-inventory/snapshot.json) and [its update](../sea-and-pearls/new-inventory.json). From this folder run

```sh
python3 -B verify.py /path/to/first/data/collection /path/to/later/data/collection
```

The verifier checks archive hashes, regenerates all 23 CSV and JSON files in a temporary folder and compares their bytes. The second search program shares the original inventory reader and normalizer. It independently constructs the vocabulary and sequences, checks both population counts and compares every coordinate and maximum length for all 41 eligible works. A separate count also checked the three pairs of images. The image readings require inspection of the linked pages.

The decision trail preserves [the initial question](plan.md), [the order controls](repeat-plan.md), [the attribute comparison](two-names-plan.md), [the four words](four-words-plan.md), [solar imagery](sky-plan.md) and [the broader controls](opposites-plan.md). Each records which examples had already been seen.
