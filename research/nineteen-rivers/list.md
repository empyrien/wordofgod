# How many invocations precede the prayer?

In the Báb’s *Kitáb-i-Asmá’*, [BB00003 §1572](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=1572&lang=original) introduces the second section of the second division under al-A‘wan. Count from **سلطان السلطاء** six words into [§1576](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=1576&lang=original) to the end of §1657. The [prayer with the disputed word](rivers.md) follows immediately.

The [forecast](list-plan.md) was 361 pairs in nineteen discernible groups of nineteen. **The electronic text fails that test.** The [Partial Inventory count](list/inventory.csv) gives 345 starts, 342 pairs and three single words at entries 48, 154 and 177 (§§1586, 1611 and 1616). The 1,029 tokens include 342 separate conjunctions و. Of 82 paragraphs, 75 contain four entries. The manuscript count supports 361, but we have no regular set of nineteen marked divisions.

## Count the starts on the page

Follow the [line counts](list/lines.tsv) down the right page and then the left. A second member carried over to the next line belongs to the preceding start. Ignore catchwords below the writing. These figures describe the main writing and do not establish four independent lines of transmission.

| Reproduction | Where to check | Starts |
|---|---|---:|
| Princeton 30 | 210 left last line, [211](https://iiif-cloud.princeton.edu/iiif/2/2a%2F27%2F43%2F2a27431f3f6f48119a5cd7cf64a4ca07%2Fintermediate_file/full/full/0/default.jpg), [212](https://iiif-cloud.princeton.edu/iiif/2/e3%2Fe4%2Ff5%2Fe3e4f5545edc43d38fc73a47b12a2963%2Fintermediate_file/full/full/0/default.jpg), [213 right](https://iiif-cloud.princeton.edu/iiif/2/e2%2F5b%2F17%2Fe25b17e4377249d49c3ab196e25742fe%2Fintermediate_file/full/full/0/default.jpg) | 4 + 152 + 153 + 52 |
| Paris, BnF Arabe 5806 | [534 right line 6](https://gallica.bnf.fr/ark:/12148/btv1b100320868/f534.image) through [540](https://gallica.bnf.fr/ark:/12148/btv1b100320868/f540.image) | 48 + 313 |
| Bayanic A | [458 left line 6](https://bayanic.com/lib/scan/sacred/Point/Asma/ASMA458.jpg) through [463 left](https://bayanic.com/lib/scan/sacred/Point/Asma/ASMA463.jpg) | 361 |
| Bayanic F | [686 line 2](https://bayanic.com/lib/scan/sacred/Point/Asma/five/ASMA-F-686.jpg) through [696](https://bayanic.com/lib/scan/sacred/Point/Asma/five/ASMA-F-696.jpg) | 361 |

Princeton has four starts on each of 90 lines except for five on 212 right line 1. This includes cancelled positions and excludes marginal additions. For F two readings agree on the total but differ on several page counts. See the [disagreements](list/readings.md).

Paris offered a check after Princeton was known. Images 535–540 gave 313 starts from ḥalīm, inventory entry 49. The [prediction recorded before opening 534](https://github.com/empyrien/wordofgod/commit/4f95229c0d1aa3044ed3cb590090f75dac36b48a) held. There are 17 starts on the right and 31 on the left, including a companion for the inventory’s single word at 48.

The [sixteen additional positions](list/increments.csv) fall after inventory entries 100, 163, 315 and 329, in groups of 7, 1, 4 and 4. Some [word predictions](paris-plan.md) failed. On [535 left, lines 7–10](https://gallica.bnf.fr/ark:/12148/btv1b100320868/f535.image) the last added form reads لقين where يقن was expected. On [536 left](https://gallica.bnf.fr/ark:/12148/btv1b100320868/f536.image) شفيق and رفيق are adjacent on line 8. فتيق comes two lines later between رتيق and سبيق. Check the last two groups on [539 right lines 9–11 and left lines 5–6](https://gallica.bnf.fr/ark:/12148/btv1b100320868/f539.image). Several consonants remain doubtful. Princeton’s uncorrected positions require a different alignment.

## Does the order agree with the Summary?

The [comparison](order-plan.md) takes the first member of each inventory entry and the [third closing name](../two-names/names.csv) in each row of the [Summary, BB00016](https://bahai-library.com/inventory/BB00016/). It uses the electronic Summary. After omitting the familiar first nineteen on each side, 234 names match counting repetitions. **233 can be read in the same order if gaps are allowed**, against five in reverse. The longest uninterrupted match is thirteen. A single shift of eight places recovers only 100. None of 9,999 shuffles of each kind reached 233, whether shuffling individual entries, whole blocks of nineteen or entries within blocks. See the [scores](list/order.csv) and [matched positions](list/paths.csv).

Exact position is a harder test. [Filling only the gaps](list/positions.csv) gives 215 existing and 11 added matches with the Summary. The [provisional Paris reading](list/paris.txt) gives [268 of 361](list/paris.csv), with 28 positions flagged as doubtful across the list. At [149 comparable chapter openings](list/gates.csv) the invoked form matches the Summary at 102 positions, Paris at 85 and the filled inventory at 69. The shared order helps locate passages, but cannot settle a disputed word. See [displacements](lag.md), [the sixth division](sixth.md) and [the short calendar](short.md).

## Replay

From this directory set RAW to the [prepared inventory directory](../witness-additions/README.md#replay) and OUT to a fresh output directory. Use Python 3.12.

```sh
for script in list_count.py order.py positions.py paris.py
do
    python3 -B "$script" "$RAW" "$OUT"
done
```

Compare the CSV files with [list](list/). The scripts use fixed hand readings. [paris.py](paris.py) reads the archived [destinations](list/destinations.csv) produced by [positions.py](positions.py). Recounting the photographs remains a separate check.
