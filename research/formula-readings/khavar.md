# Two texts linked to one photograph

**We located a circular prayer. We failed to identify it from the accompanying English.** Keep these two results separate. The picture and the English could both belong to the same recipient. We have no authority to identify the hand or settle the provenance.

The [plan](khavar-plan.md) predates both our reading and the [five-word forecast](khavar-forecast.md). The fixed detector ranked the photograph [first among 344 pages](data/khavar-pages.csv) at 74.69141. We already knew a reader had found a circular image in the book. This checks retrieval on a new source, without estimating how many circles the detector missed.

## Check the association

* Compare the [book photograph on PDF page 5](https://bahai-library.com/bahailib/459.pdf#page=5) with the [family history photograph](https://nayriz.org/images/tablets/tablx166.jpg). Both show the same corner decoration, central discolouration and separate writing below the ring. The book's caption identifies Khāvar Sulṭān.
* The English accompanying [Tablet 166](https://nayriz.org/template.php?pageName=tablx166) begins with an address to a handmaiden and a leaf. Compare the [published English](https://reference.bahai.org/en/t/b/TB/tb-32.html) and [Persian](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/tablets-bahaullah/18). In the latter, [BH00234 ¶72](https://portlandiator.github.io/PI_browser/?id=BH00234&paragraph=72&lang=original) opens یا امتی و یا ورقتی حمد کن. The speaker tells the recipient to give thanks.
* On the photograph, the ring appears to begin between twelve and one o'clock, about 14° clockwise from the top, running counterclockwise. It invokes God and speaks of a woman in the third person. The reading near the join is **خير الآخرة والأولى**, with the lower text apparently continuing **وتكتب لها**. The inward field has **no visible horizontal words**. The horizontal lines are **below** the circle. The shared terms for a handmaiden and a leaf could easily mislead a reader. We cannot verify the English as a translation of the photographed text.

The two isolated Opus transcriptions (1568 and 1571) and an independent reader agree on much of the beginning and the end of the ring. They disagree over the exact invocation and some letters. Opus 1570 placed the join. Review 1569 exceeded the output limit and is excluded. Repeated readings of this one photograph do not provide another manuscript witness.

## Score what was promised

The layout prediction failed. The forecast after 92 words used a different work and has no legitimate numerical error on this photograph. A reader tentatively placed اسئلك near 244°–232°, away from the diametrically opposite point near 194°. Too much remains illegible to claim a precise count, a definite first petition or the 152-letter test. The multiple-ring test does not apply.

On the [four prior prayers](data/capacity-known.csv), the model based on circumference and area missed by 26, 11, 12 and 10 joined words, respectively. In the corresponding comparison sets, 13/21, 18/28, 20/24 and 5/17 of ordinary breaks came at least as close. Retire this version. A transcription with an exact physical join would be necessary before evaluating another rule. There is **no new sentence** established here.

## Reproduce

Use the same RAW, OLDER and PM as [the earlier measurement](diameter.md), COLLECTION from the [Partial Inventory workflow](../partial-inventory/README.md), and a local copy of the [2014 volume](https://bahai-library.com/bahailib/459.pdf) named `nariz.pdf` under BOOK. Check the digest in the plan. The page table retains the best fit on every page, including blanks. Minor platform differences in PDF rendering may change rounded scores.

```bash
D=research/formula-readings
O=$(mktemp -d)
python3 -B "$D/capacity.py" "$RAW" "$OLDER" "$PM" "$O" "$O/private" "$COLLECTION"
cmp "$D/data/capacity-known.csv" "$O/capacity-known.csv"
cmp "$D/data/capacity-forecast.csv" "$O/capacity-forecast.csv"
python3 -B "$D/ring_pages.py" "$BOOK" "$O" 1 nariz.pdf
c++ -O3 -std=c++17 "$D/ring_seek.cpp" -o "$O/seek"
"$O/seek" "$O/nariz.pdf.gray" | awk -F, 'NR==1 || $5==1' > "$O/pages.csv"
cmp "$D/data/khavar-pages.csv" "$O/pages.csv"
```
