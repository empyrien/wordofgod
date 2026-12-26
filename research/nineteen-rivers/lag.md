# A one-place displacement across nineteen places

The [full Paris transcription](list/paris.txt) led to [a specific question](lag-plan.md). The prayer and the Summary lose step for precisely nineteen places. Does one preserve a lost chapter title? Here is what checking the pages actually allows.

| Position, counting Sulṭán as one | Paris, first member | Summary, third form | Evidence |
|---|---|---|---|
| 9 | كبير | جميل | [534 right 9](https://gallica.bnf.fr/ark:/12148/btv1b100320868/f534.image). The prayer already has كبير here. |
| 80 | فريق | فويق | [535 right 11](https://gallica.bnf.fr/ark:/12148/btv1b100320868/f535.image). A difference of shape. |
| 168 | هويل | فليق | [536 left 9](https://gallica.bnf.fr/ark:/12148/btv1b100320868/f536.image), هويل الهولاء. |
| 169–171 | فليق رتيق فتيق | رتيق فتيق سبيق | Read the next pair and line 10. The Summary's first of these three starts at 168. |
| 178 | حييط | مقيت | [537 right 2](https://gallica.bnf.fr/ark:/12148/btv1b100320868/f537.image). One more apparent ي than in the preceding Summary place. |
| 186 | ازيل | كبير | [537 right 5](https://gallica.bnf.fr/ark:/12148/btv1b100320868/f537.image). |
| 187 | بذيخ | بذيخ | The two come back into step immediately. |

At 169–186, **17 of 18** match the entry **one place earlier**. Inserting هويل and leaving out كبير here accounts for the net shift. The comparison cannot say which text was changed, or by whom. The total of nineteen emerged in a comparison across the entire book. It has no independent significance test. [Princeton 212 right](https://iiif-cloud.princeton.edu/iiif/2/e3%2Fe4%2Ff5%2Fe3e4f5545edc43d38fc73a47b12a2963%2Fintermediate_file/full/full/0/default.jpg) also has corrections. At line 18 I tentatively read a form resembling بقى البقياء, possibly material from near 224. I see no secure insert of كبير here.

## The longer work can decide only part of this

* At **IX.16** look at [D 599 right 6 and left 2](https://bayanic.com/lib/scan/sacred/Point/Asma/three/ASMA-D-599.jpg), or [scan 199, lines 4 and 8](https://archive.org/download/Kitabul-Asma/kitabiasma_manuscript.pdf#page=199). [The electronic §3885](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=3885&lang=original) gives فلاقا فالقا فليقا, without the regular كان. This agrees with the Summary's **168**.
* We asked for **الارتق** with **رتاقا راتقا رتيقا** at a numbered **IX.17**. I could not locate such an opening. There is a detailed [personal response](derive.md). The [close and heading in D 609 left](https://bayanic.com/lib/scan/sacred/Point/Asma/three/ASMA-D-609.jpg) lead to [D 610 right 3](https://bayanic.com/lib/scan/sacred/Point/Asma/three/ASMA-D-610.jpg), headed **IX.18**, افتق with فتاقا فاتقا فتيقا. Compare [scan 205, lines 14–17](https://archive.org/download/Kitabul-Asma/kitabiasma_manuscript.pdf#page=205) and [INBA 29, p. 283, lower right](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=143), which goes into افتق without the same gate numeral. The two lists both have رتيق. No missing section has been recovered.
* **X.15**, place 186, is decisive here. [Scan 295, first four lines](https://archive.org/download/Kitabul-Asma/kitabiasma_manuscript.pdf#page=295) supports **اكبر كبارا كابرا كبيرا**, as in the [electronic §4383](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=4383&lang=original). [Scan 300, last three lines](https://archive.org/download/Kitabul-Asma/kitabiasma_manuscript.pdf#page=300) gives the transition to ابذخ. The Summary is the better guide in these instances. Elsewhere [the prayer can be better](host.md).

## Does the same sequence recur in other works?

[The search](sequences.py) tested both directions for three or more **distinct** names using either list. We retained the complete words or allowed و, ال, وال before them and skipped isolated و. The three rules were consecutive, alternate (one word in between), and the next recognized member anywhere in the record. The [ledger](usage/sequences.csv) gives every participating position. The rules can find the target. There are 68 alternate hits under the various settings **within** BB00003. The broader rule also recognizes a six-name run at [BB00005 §603](https://portlandiator.github.io/PI_browser/?id=BB00005&paragraph=603&lang=original) and another at [BB00335 §8](https://portlandiator.github.io/PI_browser/?id=BB00335&paragraph=8&lang=original).

Outside BB00003 and BB00016, across the inventory and the extra typed volumes, there were **zero** three-name matches at alternate words. With no prefix allowance there were **zero** consecutive triples. Allowing the prefixes gives five consecutive matches, all forward, all from the **first thirteen** places of the Paris list. These are precisely the places where one would worry about common series of attributes.

| Inventory passage | Words in the record | Triple |
|---|---:|---|
| [BH00598 §16](https://portlandiator.github.io/PI_browser/?id=BH00598&paragraph=16&lang=original) | 1,272–1,274 | العزيز العليم الحكيم |
| [BH03455 §7](https://portlandiator.github.io/PI_browser/?id=BH03455&paragraph=7&lang=original) | 239–241 | العزيز العليم الحكيم |
| [BH11743 §2](https://portlandiator.github.io/PI_browser/?id=BH11743&paragraph=2&lang=original) | 82–84 | العلي العزيز العليم |

The other two, in companions 74 and 81, repeat the first triple. Allowing arbitrary intervening words gives 932 overlapping matches outside the two books. **No** match in another work of the Báb or Bahá’u’lláh involves any position after 33. Four later matches across both settings go back to two texts of ‘Abdu’l-Bahá, [AB00518 §§1–2](https://portlandiator.github.io/PI_browser/?id=AB00518&paragraph=1&lang=original) and [AB02157 §4](https://portlandiator.github.io/PI_browser/?id=AB02157&paragraph=4&lang=original), including a companion. The latter has **دليل كل غني من أهل الهدى**. Take only the three list members and it becomes 90–92. The intervening words are an ordinary part of this phrase. There is no way here to align a long run of independent new words in other Tablets by the unusual later names, including the displaced group.
