# When the same words stand alone

The [first search](../manuscript-units/README.md) found nine texts copied separately. **Four more** survived the same check in nineteen further volumes. All four already have catalogue entries. One report gives two works in the opposite order to the collection that preserves them. This matters if we want to read across documents. Being neighbours on the shelf gives no assurance that two passages follow one another in the author's presentation.

## The test

[Plan fixed before opening these transcriptions](plan.md) · [All queries](screen/queries.csv) · [Every close alignment](screen/matches.csv) · [Counts](screen/summary.json) · [Parallel works](copies/overlaps.csv)

From a longer report, start after an introduction containing *qawlihi* and stop just before *intahá*. The [original rule](../manuscript-units/selection.md) gave 780 candidates from 289 families. We ran the same candidates in full, along with both displacements of each by 30 words. All 19 transcriptions were available. The first example from Sháhrúd in volume 15 was the control only.

| Screen of the predictions at their actual positions | 16 volumes chosen for extracts | 3 volumes chosen for reports |
|---|---:|---:|
| Close alignments within the cost budget | 80 | 109 |
| Also contain the surrounding report on both sides | 79 | 103 |
| Isolated by the automatic check | 1 | 6 |
| Separate items on inspection | 0 | 4 |

The seven flags concern five different quoted passages. One was a quotation repeated three times. No displacement passed the screen. Each column had fewer than ten discordant families before inspecting the images. The two screens have different inclusion rules. They should not be combined for a significance claim. These are comparisons with transcriptions and associated images. They cannot date the composition or establish the independence of the witnesses.

### Four separate items

| In the reporting letter | Words | In the manuscript | In the inventory |
|---|---:|---|---|
| BH01751 ¶¶29–30 | 200 | [27 pp. 446–447](https://afnanlibrary.org/d/inba-v027/?page=224). Begins midway down the right leaf after another item, concludes on the left. | BH04561. Identical across 724 normalized letters in the two prepared records. One edit to the transcription. |
| BH00010 ¶¶65–66 | 179 | [27 p. 458](https://afnanlibrary.org/d/inba-v027/?page=230). The invocation, complete address and close occupy the right leaf. | BH04965 |
| BH00013 ¶¶30–35 | 319 | [28 p. 364](https://afnanlibrary.org/d/inba_v028/?page=193) to [p. 366](https://afnanlibrary.org/d/inba_v028/?page=194). Address to Muḥammad-Hádí, son of Riḍá. | BH02690 |
| BH00013 ¶¶46–50 | 471 | [28 p. 251](https://afnanlibrary.org/d/inba_v028/?page=137) to [p. 253](https://afnanlibrary.org/d/inba_v028/?page=138). The heading names Ghulám-‘Alí. | BH01879 |

In **BH00013** the order is Muḥammad-Hádí, then Ghulám-‘Alí. In **volume 28** the latter comes 113 manuscript pages earlier. Two other items of BH00013, ¶¶84–86 and ¶¶123–125, also occur in reverse order in volume 41. The [earlier table](../manuscript-units/README.md#every-new-location-that-passed-the-screen) shows a similar case in BH00022. These pairs were noticed after examining the copies. They cannot confirm a general rule of reversal.

### One quotation, three false positives

BH00411 ¶13 occurs at [7 pp. 230–231](https://afnanlibrary.org/d/inba_v007/?page=118), [22 pp. 126–127](https://afnanlibrary.org/d/inba_v022/?page=64) and [27 pp. 347–348](https://afnanlibrary.org/d/inba-v027/?page=174). Turn one spread in each. It is inside a longer quotation in another work, BH00074. The same text is also found in the Báb's BB00078. The shorter excerpt stops at the declaration of belief. These copies keep going. The surroundings differ from BH00411, exactly what the automatic check asks for. **Only the longer context tells us that the text has not ended.** A paragraph label in a Word file can be a page behind a break in a scan. Use the number on the leaf.

## How much more is there?

We also looked between exact blocks of at least 24 normalized letters for a continuous addition of twelve words. Among the [original locations](first-variants/totals.csv) and [additional locations](later-variants/totals.csv), there were two distinct [intervals](first-variants/candidates.csv) touching that many words in the copies. One in BH00043 had a span of 13 words opposite 16 in the report. One in BH00013 had 34 opposite 32. Both were versions of the same clauses. Neither supplied a twelve-word addition. This check depends on close matches at both ends and can miss a long insertion, a divergent opening or a longer ending.

[Why the last thousand words depend on the edition](counts.md) · [Source files and checksums](sources.tsv)

## Replay

Use the same prepared texts, catalogue and public collection as in [the first study](../epistle-context/README.md#reproduce). Run these commands from this folder with `R`, `D`, `PI`, and `WORK` as defined there. Keep the earlier documents in the same directory. The legacy documents require conversion. The text checks use the converted letters, so the modification time of a converted file is immaterial.

```sh
python3 -B - "$D" <<'PY'
import csv,hashlib,pathlib,sys,urllib.request
for row in csv.DictReader(open("sources.tsv"),delimiter="\t"):
    p = pathlib.Path(sys.argv[1])/row['name']
    data = p.read_bytes() if p.exists() else urllib.request.urlopen(row['url'],timeout=120).read()
    assert hashlib.sha256(data).hexdigest()==row['sha256']
    if not p.exists():
        p.write_bytes(data)
PY
for n in 44 45 47 49 66 81 83 84
do
  if test -f "$D/typed$n.doc"
  then
    textutil -convert docx -output "$D/typed$n.docx" "$D/typed$n.doc"
  fi
done
python3 -B extend.py "$R" "$D" "$WORK/additional"
python3 -B variants.py "$R" "$D" ../manuscript-units/screen "$WORK/first-variants"
python3 -B variants.py "$R" "$D" "$WORK/additional/screen" "$WORK/later-variants"
python3 -B count.py "$PI" "$R" "$D" "$WORK/length"
```

Compare the results with the tables in this directory. A replay reproduces the screen. Assessing a physical separation still requires reading the images.
