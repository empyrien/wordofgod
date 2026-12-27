# One preposition against a majority

In [item 658](branches.md) in INBA 84, two copies appear to say **أولئك ضلال مبين** where the third has **أولئك في ضلال مبين**, roughly “those are in manifest error.” The word في is short, common and grammatically helpful. The two shorter copies agree in other unusual readings too. Is there support elsewhere for the longer version?

* [The forecast](outside-plan.md) favoured the third reading, including في, in the copy in volume 51. The proposal was fixed before reading that witness at this location. A separate Claude Code reading of the three copies in 84 distinguished the presence of the preposition even though the suffix of the preceding word was difficult.
* Check [INBA 51 p. 80, first line](https://www.datocms-assets.com/74307/1663876254-inba_v051.pdf#page=83). It contains **في**. The same arrangement of words, line endings and marginal writing appears on [KB 620 p. 73](https://bahai-library.com/bahailib/620.pdf#page=73). These are two reproductions of one page. The [printed text on p. 138](https://reference.bahai.org/fa/t/b/LH2/images/138.gif), line 5, also has the preposition. The work is [BH04655](https://portlandiator.github.io/PI_browser/?id=BH04655&lang=original).
* The computer search on the typing of 51 only found this place on the looser comparison. It needed two changes in the left context. Its nine-letter middle was **one** edit from the third version, **four** from the pair. It did not give an exact match to either. The result on the page concerns the presence of a word. It cannot settle every letter or establish priority.

## Could the surrounding language have picked the reading?

Before retrieving the other copies, we [tried both alternatives](forecast.py) in the same phrase, looking in each direction. A character model predicted the following twelve letters, using similar passages from other families for training. The [training summary](data/outside-training.json) reports 16,984,443 letters after exclusions. At 658 it favoured the single copy. In [18 forecasts](data/outside-predictions.csv) it agreed with the third copy's reading **17 times**. This measures agreement between predictions. When the third copy and the majority agree, the choice need not be difficult.

We searched for the twelve letters on each side with **any** intervening text from zero to 100 letters, using a looser search only for listed manuscripts. The [results](data/outside-sites.csv) include unrelated uses of common phrases, matches in the source inventory, and repeated observations of the same page. Filter on `author=MS` and `broad=0` for exact manuscript flanks. The supplemental search uses the inner eight letters of each side with up to two substitutions each. It can return the same occurrence. A match to a different work in a listed book is still a failed identification. See the example of [two Tablets with the same first testimony](identity.md), and [the prayer on p. 193 of volume 19](../formula-readings/prompts.md).

Only four of the ten sites in the [forecast table](data/outside-predictions.csv) with a whole-passage parallel in another volume meet the four-edit minimum (618, 658, 673 and 675). The plan requires ten independently resolved cases. There is **no accuracy estimate**. Where a second witness agrees with one version, even a correct prediction need not identify the earliest wording.

## Replay

Use the [53-volume preparation](../witness-additions/README.md) and the older comparison texts and Qur’án of the [formula study](../formula-readings/README.md). The retrieval script checks its case order against the committed forecasts.

```sh
D=research/ordered-followers
python3 -B "$D/forecast.py" "$RAW" "$PREP" "$OUT"
cmp "$D/data/outside-predictions.csv" "$OUT/outside-predictions.csv"
python3 -B "$D/outside.py" "$RAW" "$PREP" "$OLDER" "$OUT" "$QURAN"
cmp "$D/data/outside-sites.csv" "$OUT/outside-sites.csv"
```
