# Two prayers on one leaf

**A difficult phrase in one prayer is much easier to read in the other.** [Open the photograph](https://iiif-cloud.princeton.edu/iiif/2/94%2Fbe%2Fec%2F94beec9ea505488e8af4a0149dbca5ef%2Fintermediate_file/full/2100,/0/default.jpg). Stay on the right-hand page. Start with the slanted lines and then look at the eight short, level lines tucked underneath. They are two different prayers. Around the point where each asks for something, the words overlap.

| Place in the photograph | Nearby address | Shared call | A request begins |
|---|---|---|---|
| Slanting lines, near the end | يا كهف يا سند | **يا قل هو الله احد** | اسألك بوالد وما ولد |
| Horizontal lines, sixth to seventh | والكهف والسند | **يا قل هو الله احد** | اسألك بوالد وما ولد … |

These are working readings in simplified spelling. The definite article, the junction with والكهف and several dots in the second prayer merit closer inspection. The table shows the proposed reading, including letters missing or unclear in a digital version. No word has been supplied to the search below.

In the first text the bearer asks for a child. In the second the petition concerns the bearer’s eye. The common opening includes the first verse of [Qur’án 112](https://quran.com/112/1) with a vocative before it. The proposed continuation is roughly “I ask Thee by a parent and what he begot.” Compare [Qur’án 90.3](https://quran.com/ar/al-balad/3). The preposition in the prayer differs. The next words in the level lines appear to refer to the House and the city. Reading the last letters as البلد ان, with the start of the petition, gives better syntax than the single word البلدان, “the lands.” That is a proposal for word division. The script is not fully vocalized.

### Evidence for the comparison

* **One physical witness.** [Princeton University Library, Islamic Manuscripts, Third Series 4](https://catalog.princeton.edu/catalog/99131595489306421), item 25, ff. 204b–205a. [Image 211 of the digital sequence](https://figgy.princeton.edu/concern/scanned_resources/8d7c6ce5-fce7-4c75-9257-a6426f6452e8/manifest/canvas/c97a57bb-8b52-42b3-a9e1-01493c02e056). The [catalogue record](https://catalog.princeton.edu/catalog/99131595489306421.json) describes a composite codex mainly of early works by the Báb. It groups prayers and a magic square at this opening. Neither that description nor the juxtaposition establishes an autograph or common authorship.
* **A locator to review.** Compare [BB00514 ¶4, words 25–44](https://portlandiator.github.io/PI_browser/?id=BB00514&paragraph=4&lang=original) and [BB00615 ¶2, words 21–44](https://portlandiator.github.io/PI_browser/?id=BB00615&paragraph=2&lang=original). The inventory we used lists PR04.205r01–205v14 for the former. Its text appears to be on 204v above the second prayer. The facing recto, numbered 205, has two lines of Persian and diagrams. The [next opening](https://iiif-cloud.princeton.edu/iiif/2/ea%2F18%2F65%2Fea186529fed449fc82805b67e516cc6d%2Fintermediate_file/full/1550,/0/default.jpg) begins a different prayer, compare [BB00182](https://portlandiator.github.io/PI_browser/?id=BB00182&paragraph=1&lang=original). Keep the inventory references intact until the local numbering has been independently checked.
* **An existing provisional reading.** [Brief Writings of the Báb](https://docs.google.com/spreadsheets/d/e/2PACX-1vTlkYO6_Ho7roPV32Nenjuby1Y497gqL9mGXoFA1kC20zpVgkPiszC2Wid0faMJF-5KIgBYos03rGjC/pubhtml?widget=false&headers=false&chrome=false), row 14, with the [editor’s caution](https://web.archive.org/web/20211026145946/http://www.kashkul.org/brief-writings-of-the-bab/). Several words following الكهف are marked as uncertain. A longer version of the earlier line was already there. The digital texts and the photograph can derive from the very same exemplar.
* **An independent image reading.** Before seeing the slanting prayer in the inventory, a fresh Claude Code session read the level lines in a crop, then attempted the slanting text separately. It proposed السند and بوالد وما ولد, with doubts over whether a ب intervenes just before الكهف. The crop contained both relevant lines. The parallel was visible, so this reading and the comparison are dependent. I considered the connection with 90.3 while reviewing the earlier table, before reading the independent collation. No claim of priority is made.

### Where the comparison can mislead

The [search](eye_repair.py) used the unaltered inventory, not the readings in the table above. The only two exact occurrences of **يا قل هو الله احد** as five separate words were in these two prayers. The longer ordered phrase through ولد, with ten inventory words, was found only in BB00514. In BB00615 the words after احد appear in the inventory as اسلک بدالدونا و لدی … . That is precisely where the parallel becomes useful.

A search ignoring all spaces finds a third instance of the short call. In [BB00002 ¶731](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=731&lang=original) the letters يا are the end of عليّاً. They are not a separate vocative there. The search included 8,260,110 tokens in 148,700 paragraphs of 23,212 records with text, including the Báb, Bahá’u’lláh and ‘Abdu’l-Bahá. It did not cross paragraphs. Eight metadata records had no words in this table. Word spacing, clitics, source coverage, and the choice of phrase matter. These are [descriptive counts](data/eye-matches.csv) after looking at the page. We neither specified this phrase in advance nor counted all the other phrases one might have chosen.

## What we expected before opening the page

The only inventory passage marked broken in the [90-example context panel](two-tracks.md) was K67, the eye prayer. The reader pointed to an awkward sequence including the word الكهف, “the refuge” or “the cave.” We wrote down [two conjectures](context-hand-plan.md). One was that the preceding noun was صاحبة, a consort. The second proposed replacing الكهف by الكفء, a peer. **The second proposal failed.** The “refuge” makes sense as part of a sequence of epithets farther on.

| Evidence | Reading, simplified |
|---|---|
| Inventory after لنفسه | صاعبته و الكهف و الند |
| Separate session with only the two ends of the gap | صاحبة ولا ولدا |
| Level writing, end of line 4 | صاحبة |
| Line 5, absent from this inventory passage | ولا ولدا انت العدة عند العدد والرجاء والمعتمد |
| Start of line 6, provisional | والكهف والسند |

The separate prediction gave the **first three words**. It appealed to a familiar [Qur’ánic expression](https://quran.ksu.edu.sa/tafseer/katheer/sura72-aya3.html). It did not recover the rest. We had already seen a translated incipit. We gave the separate reader only the flanking Arabic. The longer line separates the denial of consort or offspring from an address to God as hope and refuge. Its presence in the earlier working transcription is enough to rule out a claim that this line was newly discovered here.

### Could we repeat the judgement?

We [tested four versions](eye-repair-plan.md), with the same five genuine and nine rearranged comparison passages per version, in four new sessions with fresh labels. The reader called all five genuine examples coherent and none of the nine changes coherent in every group. **All four versions of the prayer counted as coherent**. Even the original, described by that reader as garbled at the end, was counted as a formula. The original negative decision did not reproduce. The photograph supports the longer line irrespective of this judgement. [Stimuli by ID](data/eye-repair-deck.csv) · [decisions](data/eye-repair-blind.csv) · [totals](data/eye-repair-judge.csv) · [a second test on other texts](eye-transfer.md).

## A number outside a square

The left leaf begins with a Persian note concerning childbirth. The wording این شکل, “this figure,” places the drawing in the context of that note. It is a historical object. We have no evidence that the drawing supplies a rule for reading either prayer.

| Outside | Left | Centre | Right |
|---|---:|---:|---:|
| | 4 | 9 | 2 |
| 5 | 3 | *blank* | 7 |
| | 8 | 1 | 6 |

Read the numbers as drawn. There is a dark mark beside 7 and a second, smaller hatched grid. The four complete lines each total 15. The other four each total 10. Placing 5 in the empty cell **would** bring all eight to 15. The manuscript shows 5 outside the grid and no visible transfer sign. A separate image reader gave the same positions before being told about the sums. We cannot tell whether the position was deliberate, a correction, or another convention.

## Check locally

Use the [same prepared files and context deck](two-tracks.md#reproduce). The search reads the original word forms. The reader test writes four temporary comparison copies only. Source text, page images and reader prompts remain local.

```sh
python3 -B eye_repair.py "$RAW" data "$PRIVATE/inner" search
python3 -B eye_repair.py "$RAW" data "$PRIVATE/inner" deck
python3 -B eye_repair.py "$RAW" data "$PRIVATE/inner" judge
```
