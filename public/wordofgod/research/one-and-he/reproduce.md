# Reproduce the comparisons

Use the [published PI Browser collection](https://github.com/portlandiator/PI_browser) at the [pinned revision](../partial-inventory/snapshot.json). The reader checks its archive hashes. The inventory supplies 651 BB and 11,661 BH records with original files including empty texts. Repeated and related works, editorial notes and alternate readings are present. The [evidence log](../continuation/log.md) identifies previous exposures. No part of the source collection was changed.

```sh
python3 -B research/one-and-he/between.py ../PI_browser/data/collection
python3 -B research/one-and-he/shapes.py ../PI_browser/data/collection
python3 -B research/one-and-he/prayers.py ../PI_browser/data/collection
python3 -B research/one-and-he/orders.py ../PI_browser/data/collection
python3 -B research/one-and-he/gates.py ../PI_browser/data/collection
```

The programs require Python 3.9 or later. Each verifies its saved comparison. Positions start at one for paragraphs and words, zero for indices of rules or pairs. Word counts follow [the inventory normalizer](../blind/predict.py), preserving common differences such as ة and ه. The number search splits off and retains decimal digits separately. It accepts a single prefixed conjunction and article on many forms. Short ها, يا, با admit false matches. Ordinary meanings of words, joined and split spellings and the absence of a comprehensive morphological analysis limit coverage.

| Study | Program and results | How to read the data |
| --- | --- | --- |
| [Name and letter predictions](before.md) · [image forecasts](readings.md) | [Program](between.py) · [Pair counts](between.json) | Each hit gives inventory ID, paragraph, pair number, position of each member, flags and the full condition. All pair totals are retained. A pair can generate more than one flag. Only these first searches exclude ¶¶5376–5377. |
| [Shapes and lengths](shapes.md) | [Program](shapes.py) · [Results](shapes.json) | Candidate references and endpoints. Arabic and Persian word lists are finite. The change vocabulary extends four positions beyond either letter, allowing the letters to be twelve apart. The word spans omit digits. The interval from death to resurrection includes both endpoints. |
| [Ordered prayers](prayers.md) | [Program](prayers.py) · [Results](prayers.json) | Sets 0–2 are the two Persian readings and its six. Sets 3–4 were added descriptively after reading the Arabic version. The letters are matched as suffixes for joined words. Wāw with hamza is retained. Clusters are consecutive hits on the union of the primary endings in a span of 25, with overlaps. Complete ordered matches allow intervening hits. The wider endpoints deliberately include possible substrings. Only the pointer at ¶3956 is excluded from interval counts. |
| [The named prayer](adila.md) · [eight forecasts](second-unit.md) · [transfer](other-orders.md) · [four follow-ups](candidates.md) | [Program](orders.py) · [Results](orders.json) | Each window gives ID, coverage of distinct topics, longest common subsequence lengths for the gate, prayer and shorter orders, then locations and topic indices. The grave and its questioning are separate indices even in a single prayer clause. Full matches are searched independently of window selection. The opening-trio count uses consecutive hits among the extended endings. Counts of six allow skips. |
| [Second promise](second-promise.md) · [date](balance.md) · [addresses](eleventh.md) | [Program](gates.py) · [Results](gates.json) | Uses [the heading table](../last-gate/key.json) from the unchanged earlier release. Each reference gives paragraph, nearest preceding digital address, position and flags. Any two paired terms for balance and reckoning are allowed, including substrings, in the same paragraph. For year controls the same limited vocabulary applies in both directions. |

## A separate prediction about a break at V.3

The previous [gap in VI](../last-gate/README.md) prompted a forecast that the lack of V.3 would be associated with a jump in two numbering systems. An independent reader checked all 337 labels and distinct image IDs of [Princeton 30](https://figgy.princeton.edu/concern/scanned_resources/05cde9f6-c73c-4724-907b-68598e19ad2b/manifest). The numbering in both systems remains consecutive on images 221–228. The pencil sequence is 212–219, the ink sequence 230–237. Some numbers have overwriting.

- [Image 221](https://iiif-cloud.princeton.edu/iiif/2/71%2F18%2F44%2F7118441adc0847c69fe7654ba91f022c%2Fintermediate_file/full/full/0/default.jpg), left near foot, opens V.2 with الأوفى. The second and third modes begin on images 223 and 224. [Image 225](https://iiif-cloud.princeton.edu/iiif/2/40%2F8b%2F46%2F408b46d9935e46bb9c0633aeae2e75c4%2Fintermediate_file/full/full/0/default.jpg) gives the fourth and closes partway down the left page.
- [226](https://iiif-cloud.princeton.edu/iiif/2/ac%2Fcc%2Fb3%2Facccb37bf0c74bdbae93bac52a45607b%2Fintermediate_file/full/full/0/default.jpg) and [227](https://iiif-cloud.princeton.edu/iiif/2/6b%2F3c%2Fa7%2F6b3ca7ac5f8a4d69b33766b1b3b278cf%2Fintermediate_file/full/full/0/default.jpg) have no body text. [228](https://iiif-cloud.princeton.edu/iiif/2/0b%2F64%2Fd4%2F0b64d4fd618c46e5b40d93b881c2d898%2Fintermediate_file/full/full/0/default.jpg) has a small mark on the right and V.4 on the left, with الفارق and a reading of الافرق. The five faces without body text agree with [the inventory note](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=1772&lang=original). Neither a numbering gap nor an intervening افضل section was found.
- [The second-copy predictions](blank.md) are untested. Both [A](https://bayanic.com/lib/scan/sacred/Point/Asma/ASMA000.jpg) and [F](https://bayanic.com/lib/scan/sacred/Point/Asma/five/ASMA-F-000.jpg) have the same cover image ending at IV.18. No cause or responsibility for a gap is inferred.

## Evidentiary limits

[Image fingerprints](images.csv) identify specific scans, with hashes for entire PDFs where indicated. The browser inventory and an associated print or image are often related. Different pages of a digital collection or multiple readings by agents cannot establish independent transmission. The tests rely on repeated, selected subjects and phrases. This is a search for sources, with no claim of a statistically significant discovery or of a deciphered message.

The prior-art check used Arabic searches combining the two names, letter names and numerical writing, the opening words of the named prayer and eleven, Persian searches for the prayer with the Bayán, Báb and resurrection, and English combinations of Azghandí, the Book of Names, eleven years, the stages and the prayer. [MacEoin describes the eschatological topics](https://bahai-library.com/pdf/m/maceoin_rituals_babism_bahaism_ch-2_larger.pdf#page=11) and the two sets of invocations. [Lambden surveys relevant manuscripts](https://hurqalya.ucmerced.edu/node/3681/). The particular cluster of page references here was not located in that search. Neither priority nor the absence of an earlier interpretation is established.

[Main finding](README.md) · [Ordering test](stages.md) · [The two spellings](names.md) · [Known oral formulas](recitations.md)
