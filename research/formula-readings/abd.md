# When the Báb gives the same word two readings

**The Báb twice explains عبد, “servant”, by its three letters in the same commentary.** At first they mean knowledge, distance and nearness. Later they mean knowledge, splendor and permanence. In the second passage He also locates the middle idea in words, after the first and before the last. The letters give a check on an interpretation already on the page. Knowing the letters alone does not tell us which interpretation to use.

[Original phrase selection rule](letters-pairs-plan.md) · [Test of “after” and “before”](abd-plan.md) · [The six time expressions](#when-does-before-actually-determine-order) · [Numbers for the two tests](data/pair-results.csv)

## Read the word twice

| Letter | [First explanation, ¶61](https://portlandiator.github.io/PI_browser/?id=BB00027&paragraph=61&lang=original) | [Second explanation, ¶86](https://portlandiator.github.io/PI_browser/?id=BB00027&paragraph=86&lang=original) |
|---|---|---|
| ع · ʿayn | **علمه بالله** · his knowledge of God | **علمه بالله** · his knowledge of God |
| ب · bāʾ | distance from creation | **بهائه من الله** · his splendor from God |
| د · dāl | **دنوه بالخالق** · his nearness to the Creator | **دوامه من ذات الله** · his permanence from the Essence of God |

These are provisional glosses. In the first passage the Báb cites ‘Alí and applies the saying to recognition of Him Whom God shall make manifest. The word for distance is difficult. The inventory has **نبوه**. Two fresh readings of [the reproduced page 18, lines 2–5](https://bayanic.com/lib/scan/sacred/Point/Din/Tafsir/TFS18.jpg) favored an initial bāʾ, with an uncertain consonant order. Compare **بونه** in the traditional reading and [Stephen Lambden’s discussion](https://hurqalya.ucmerced.edu/node/4061) of [the Báb’s answer to Mullá Asadu’lláh, ¶6](https://portlandiator.github.io/PI_browser/?id=BB00154&paragraph=6&lang=original). There is also an [earlier printed text of that answer](https://oceanoflights.org/file/zuhur-haqq-3_fa.pdf#page=39). The contrast of distance and nearness is clear in context. The scoring below keeps the inventory spelling.

The second passage is a commentary on [*Haykal al-Dīn* I.2](https://portlandiator.github.io/PI_browser/?id=BB00035&paragraph=4&lang=original). The earlier and future Manifestations are described in the singular as His servant and His proof. The Báb [quotes this wording](https://portlandiator.github.io/PI_browser/?id=BB00027&paragraph=77&lang=original), gives the example of the sun rising on different days and [explains the singular](https://portlandiator.github.io/PI_browser/?id=BB00027&paragraph=84&lang=original). He comments on “servant” and then on [the letters of “proof”](https://portlandiator.github.io/PI_browser/?id=BB00027&paragraph=87&lang=original). There is no need to suppose a reader must choose a personal name.

At [p. 24, lines 8–10](https://bayanic.com/lib/scan/sacred/Point/Din/Tafsir/TFS24.jpg), after explaining the three letters, the Báb describes this being in relation to divine splendor **بعد علمه وقبل دوامه** — “after his knowledge and before his permanence.” Thus **the middle letter has both a place in a spelling and a place in a sentence**. The wording supports the splendor reading even though one word in the small image is difficult. **بهاء الله** in this clause can be read as the splendor of God. It does not establish that a personal name is being indicated.

The [inventory record](https://bahai-library.com/inventory/BB00027/) distinguishes the commentary from the work on which it comments. [Cambridge F.23](https://www.fihrist.org.uk/catalog/manuscript_592), [Browne’s description, piece 24](https://bahai-library.com/pdf/b/browne_1892_baron_rosen_27_babi_manuscripts.pdf#page=232), and [the later catalog](https://bahai-library.com/pdf/b/browne_catalogue_oriental_manuscripts.pdf#page=83) locate another possible witness. We could not verify its wording from a photograph. Independent readers of the same scan do not count as independent copies.

## Could initials find phrases on their own?

Claude Code suggested taking a name in order. For each letter take the first word beginning with that letter **and its next word**, move on past them, and stop on a miss. We tested the idea first on the places where two earlier readers agreed on how the author had already explained the letters. We gave the rule the sequence of labels, removed explicit letter labels where possible and kept the true word pairs intact. The rule had the advantage of short, already identified passages.

For ¶86, it finds **علمه بالله** then **بهائه من** then **دوامه من**. Each starts at exactly the right place. The last two end on the preposition “from”. Even a perfect score on these six tokens does not recover the original syntax, much less a new sentence.

| Cases | Pairs correctly located | Mean after shuffling letter order | Upper rank in 10,000 | Exact conditional tail | Complete passages |
|---|---:|---:|---:|---:|---:|
| All 20 passages, 15 works | 11 / 68 | 3.85 | 1 | 1 / 2,916 | 1 |
| One preselected passage per work | 6 / 53 | 2.16 | 185 | 1 / 54 | 1 |

Two criteria failed. We had specified a rank at most 100 for **both** comparisons, with complete recovery in at least **three works**. All nine target pairs in the three Bahá’u’lláh excerpts missed. The only complete run among the Báb’s seventeen excerpts was ¶86, already in the [earlier key](../letter-meanings/bab-key.csv) as L0016. There is no basis here for applying the procedure to a new unlabelled Tablet.

* Of **385** agreed letter and head-word associations, 166 have the corresponding initial by the stated stripping rule. We lose 86 cases too short, 35 repeated, 31 with different phrases, seven without an exact two-token match and two overlapping. Of the remaining **224**, the letter starts the first word 84 times, the second 23 times. [Every selection](data/pair-labels.csv) · [Qualifying runs](data/pair-runs.csv). The positions in the latter table are one-based **after** label removal.
* **Why the small number in the first row?** Six explanations of عبد account for eight of the eleven hits. Removing them after the fact leaves 3/50 over all remaining passages and 0/41 in what remains of the preselected one-per-work sample. [Every permutation within each passage](data/pair-exact.csv) · [Exact tails](data/pair-probability.csv). We combined the distributions of the numbers of hits by convolution, counting ties and permutations of identical letters. The calculation concerns only placement under that shuffling rule. A traditional explanation repeated in related works can give a small tail without independent discoveries.
* **Could an address study be run separately?** A [conservative capacity check](addresses.py) reserves 150 initial words to find a written name of four or more letters agreeing with the catalog, leaving at least 500. Across 549 qualifying long candidates, the [address screen](data/addresses.csv) returned just 21 different name spellings, 16 in dated works. A [split at 1297 AH](data/addresses-counts.csv) has four earlier dated families and 56 later. No earlier family here has even a full catalog day. A date or vocative in this mechanical check is provisional. We did not extract anything from the bodies. The initial goal of 60 distinct names per set was out of reach.

## When does “before” actually determine order?

In the known example, look backward from “after his knowledge and before his permanence.” Find the latest occurrences of both terms in the preceding 64 words in the same paragraph. Keep only a pair ordered knowledge then permanence. Does a distinctive word *between* those occurrences return in the eight words immediately before the time phrase?

The exact repeated words are **من** and **الله**. Neither picks out the middle gloss uniquely. The proposed three-letter sensitivity check finds **بها** shared by **بهائه** at position 6,632 and **بهاالله** at 6,646 of the normalized work. The two forms differ, and the three-letter check was suggested by this very example. The syntax and the explicit letters identify the meaningful middle. An exact string search by itself would mislead here.

| Corpus | Before/after frames with a conjunction | Same endpoint | One or both absent earlier | Both in reverse order | Both in requested order |
|---|---:|---:|---:|---:|---:|
| Báb | 233 | 225 | 4 | 1 | 3 |
| Bahá’u’lláh | 42 | 32 | 8 | 2 | 0 |
| ‘Abdu’l-Bahá | 3 | 3 | 0 | 0 | 0 |

The same six instances have both endpoints after permitting a paragraph break, folding a prefix or doing both. Of the three in the predicted order, one is ¶86. [BB00066 ¶11](https://portlandiator.github.io/PI_browser/?id=BB00066&paragraph=11&lang=original) concerns prophets before Moses and after Jesus. The earlier words happen to mention Jesus before Moses. Nothing uses a letter to select a unique middle word. In [BB00003 ¶3808](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=3808&lang=original) one apparent endpoint is literally the conjunction **و**. The reverse cases are [the hours for hospitality outside a fast](https://portlandiator.github.io/PI_browser/?id=BB00020&paragraph=165&lang=original) and [two](https://portlandiator.github.io/PI_browser/?id=BH00079&paragraph=41&lang=original) [expressions](https://portlandiator.github.io/PI_browser/?id=BH00054&paragraph=36&lang=original) repeating before and after. **No second worked instance.**

Of 973 detected frames, 695 lack the required conjunction, including seven across paragraphs. Ninety-five of those have two earlier, different terms in the same paragraph. In 90 of the 95 at least one is **و** or **ومن**. Even including the other windows and stripped forms there are only seven remaining distinct frames, P0283, P0382, P0556, P0648, P0826, P0831 and P0845. They concern such expressions as deeds in a later revelation or the ends and beginnings of adjacent clauses. None demonstrates a second explanation by letters. [All frames](data/abd-frames.csv) · [Positions, alternatives and checks](data/abd-repeats.csv) · [Independent endpoint check](data/time-counts.csv).

### The third time phrase changes the question

One of the twelve with missing earlier endpoints is [a salutation in BB00113 ¶15](https://portlandiator.github.io/PI_browser/?id=BB00113&paragraph=15&lang=original). Our [proposed recitation order failed](four-praises.md). In a subsequent comparison we checked every qualifying frame followed by **و حين** (“and at the time of”). Six have that continuation. Their lines are worth reading as wholes.

| Work | Before | After | At the time of |
|---|---|---|---|
| [BH00004 ¶454](https://portlandiator.github.io/PI_browser/?id=BH00004&paragraph=454&lang=original) | a time | a time | a time |
| [BH02461 ¶5](https://portlandiator.github.io/PI_browser/?id=BH02461&paragraph=5&lang=original) | ascent | ascent | ascent |
| [BH11630 ¶2](https://portlandiator.github.io/PI_browser/?id=BH11630&paragraph=2&lang=original) | imprisonment | imprisonment | the throne being established in prison |
| [BH00011 ¶83](https://portlandiator.github.io/PI_browser/?id=BH00011&paragraph=83&lang=original) | His manifestation | His manifestation | His manifestation |
| [BH01073 ¶7](https://portlandiator.github.io/PI_browser/?id=BH01073&paragraph=7&lang=original) | a sign’s appearance | its setting or disappearance | the shining of its beauty |
| [BB00113 ¶15](https://portlandiator.github.io/PI_browser/?id=BB00113&paragraph=15&lang=original) | glorification | the declaration of unity | magnification |

The [six continuations](data/time-frames.csv) include a particularly good counterexample. Bahá’u’lláh affirms faith before a sign appears, after it has gone, and when its light shines. If we turn that sentence into a rule that the shining is **after the setting and before the appearance**, we invert the very phenomenon that the sentence describes. The order of mentioning the occasions expresses the reach of faith across them.

Check [INBA 92 p. 34, lines 14–16](https://www.datocms-assets.com/74307/1659040813-inba_v092-dark.pdf#page=20). The typed versions read **غروبها**. A Claude image reading raised **عزوبها**, a possible disappearance, because the dot may be over the second letter. We leave that word open. The Tablet of the Sun of Truth has the same three phases of manifestation in [INBA 66 p. 166, line 3](https://www.datocms-assets.com/74307/1659042228-inba_v066.pdf#page=169) and [INBA 38 p. 224](https://www.datocms-assets.com/74307/1659043383-inba_v038.pdf#page=226). In the second hand a final pronoun is faint.

Two fresh Claude sessions given ten excerpts in different orders favored attaching the three occasions to the **greeting**, while retaining the rival attachment to praise. A separate Codex reader also allowed both. The earlier isolated reading favored the nearest noun. Five comparisons in different contexts cannot settle the Báb's meaning. They do show why the words alone give no universal command to put an item in the middle.

Another apparent counterexample [actually gives a command involving hāʾ](https://portlandiator.github.io/PI_browser/?id=BB00006&paragraph=76&lang=original). [Separate question about its force](ha-reading-plan.md).

## Reproduce

Use Python 3.12 and the [prepared RAW originals](README.md#replay) from the repository root. The pair and endpoint counts use distinct units of analysis. The address counts use the name list already in the project. The manuscript judgments and translations are editorial.

```bash
D=research/formula-readings
O=$(mktemp -d)
python3 -B "$D/letters_pairs.py" "$O"
python3 -B "$D/pairs_exact.py" "$O"
python3 -B "$D/addresses.py" "$RAW" "$O"
python3 -B "$D/abd.py" "$RAW" "$O" "$O/private"
python3 -B "$D/letter_time.py" "$RAW" "$O"
for f in pair-exact pair-labels pair-probability pair-results pair-runs addresses addresses-counts abd-frames abd-repeats time-frames time-counts
do
    cmp "$D/data/$f.csv" "$O/$f.csv"
done
```
