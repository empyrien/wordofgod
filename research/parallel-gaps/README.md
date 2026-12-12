# What belongs in the gap?

A search for [dotted and undotted letters](../dotted-verse/README.md) turned up two parallel visitations of the Báb. In [BB00058 ¶24](https://portlandiator.github.io/PI_browser/?id=BB00058&paragraph=24&lang=original), the text breaks off several times. In [BB00663 ¶11](https://portlandiator.github.io/PI_browser/?id=BB00663&paragraph=11&lang=original) the corresponding passage reads continuously. The [initial comparison](plan.md) records three possible readings based on the feminine plural address to the branches. INBA 6007C, PDF page 79, left page 158, shows that address in the second work. Its use in the first remains conjectural. An automatic search at other breaks in BB00058 proposes قدرتك and بابك in ¶¶20 and 23 from this very same companion text. Both fall outside the paragraph that led to the comparison. They await verification in Cambridge F.14.

## Checking proposals against actual sources

The [saved proposals](proposals.json) precede the image checks. A row number below is its one-based position in the file. The four checks were selected for source availability and interest after generating the proposals. They cannot estimate accuracy across the 44 proposals.

- **Persian, row 1132.** [BH00310 ¶10](https://portlandiator.github.io/PI_browser/?id=BH00310&paragraph=10&lang=original) leaves a bracketed gap between چون and حفظش. The sole matched parallel [BH07228 ¶3](https://portlandiator.github.io/PI_browser/?id=BH07228&paragraph=3&lang=original) supplies **جان**. It is visible in [INBA 42, p. 57, line 3](https://www.datocms-assets.com/74307/1659043386-inba_v042.pdf#page=59). An independent image reading without the proposed word agrees on جان, with disagreement over the later verb. The sense is to appreciate the gift and guard it as one’s life. Either side on its own also predicted the noun. This is ordinary Persian idiom.
- **Arabic, row 3709.** In the prayer for Him Whom God shall make manifest, [BB00095 ¶24](https://portlandiator.github.io/PI_browser/?id=BB00095&paragraph=24&lang=original), five other groups suggest **منك اقدمه**. [BB00258 ¶5](https://portlandiator.github.io/PI_browser/?id=BB00258&paragraph=5&lang=original) would insert an extra pair before it. The shorter form appears on [Bayanic prayer collection p. 173, line 14](https://bayanic.com/lib/scan/sacred/Point/Pray/pray173.jpg) and in MKI 4494, PDF image 48, left page, penultimate line. A reader given only the small image initially read the two words differently and flagged uncertainty. Another given an enlargement independently returned the two proposed words. Neither witness shows the additional pair there. The two sides separately predicted one word each. It is a familiar pairing of bounty with antiquity within a litany. The [earlier study](../bab-structure/README.md) already discussed المن الاقدم elsewhere. The surrounding digital wording also differs from the images.
- **Miss, row 778.** The longest proposal, eight words in [BB00071 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00071&paragraph=3&lang=original), would repeat the declaration of divine unity. INBA 6007C, PDF 102, left page 202, lines 4–5 shows only a short join between القيوم and الملك. The proposed second declaration is absent.
- **Unresolved, row 3388.** The seven-word proposal for [BB00048 ¶2](https://portlandiator.github.io/PI_browser/?id=BB00048&paragraph=2&lang=original) cannot be scored from [Asráru’l-Áthár, vol. 1, p. 179](https://bahai-library.com/bahailib/427.pdf#page=95). The printed extract itself uses dots at that position.

The manuscripts are linked in the inventory entries. SHA-256 for INBA 6007C is `59f0f444e12b31721365a81812f9ddb1c1cf9c2a42263d0f881053cf39a5eb72`, for MKI 4494 `d870fa894ac8882a52e0a31c2f938e126e2af99ff7d695cb0b3b9aaf1ec9f200`. These sources are accessible without changing the inventory. The two attested readings supply words already on the page. They are not evidence of encrypted material.

## Testing the rule with known answers

The [fixed rule](plan.md) uses exactly three words on either side of a gap with unknown length. All matches must come from other [record groups](../text-families/README.md). The gap itself is allowed zero to eight words. One vote per reading per group. Only 817 of 1,866 printed omission signs have enough context. Of those, 35 BB and 9 BH gaps have any match. Two proposals are empty.

In a separate challenge we masked one to six words in each eligible continuous paragraph. Comparisons below apply only to issued proposals. A wrong length counts as a miss.

| Records | Gaps made | Proposed | Right length | Exactly right | Left alone | Right alone | Tied modes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BB | 23,421 | 1,866 | 1,432 | 1,027 | 300 | 298 | 333 |
| BH | 64,231 | 3,484 | 2,158 | 1,558 | 559 | 532 | 663 |

Overall, 2,585 of 5,350 proposals match, covering **2.95% of all 87,652 gaps** correctly. Of suggestions of three words or more, 485/1,084 and 578/1,718 match. There are 1,063 such successes, too many for full individual review here. Frequent examples include في السموات ولا في الارض and علي ما تشاء لا اله. Every success has a literal parallel by construction.

The one-sided rules favor short answers because a longer continuation can never have more supporters than its first or last word. In an [additional control](length.json) after scoring, we supplied each of these rivals with the **actual** missing length. The one-sided totals rose to 2,144 and 2,110. For actual gaps of three or more words the corresponding totals are 856 and 844, versus 1,063. These counts are descriptive. Tests share passages and a source phrase can occur in multiple works. No significance or novelty claim follows.

## Reproduce

[Restoration script](restore.py) · [Proposals](proposals.json) · [Scored artificial gaps](evaluation.json) · [Length control](length_control.py). Run with Python 3.9 or later. A gap number of zero marks an artificial gap. Donor entries give reading, record, paragraph, continuous segment and start within segment, all one-based. For artificial gaps the first three donors of the winning reading are retained. All donors are retained for printed gaps.

```
python3 research/parallel-gaps/restore.py ../PI_browser/data/collection --score
python3 research/parallel-gaps/length_control.py ../PI_browser/data/collection
```
