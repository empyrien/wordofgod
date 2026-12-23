# Does the earlier poem supply the order?

**Some of the language, yes. The order, no.** The Báb explicitly compares a recital of his lineage to al-Ḥusayn's in [the epistle to Jaʿfar, ¶171](https://portlandiator.github.io/PI_browser/?id=BB00012&paragraph=171&lang=original). [Foad Seddigh, p. 243](https://irfancolloquia.org/pdf/lights20_seddigh_risaliy_jafariyyih.pdf#page=25) already identifies this model. I tested the narrower question of which pairs of adjacent **interior** words recur in that order. Being able to name a source does not let us reconstruct the succession of lines in the response.

[Plan](lineage-plan.md) · [Pair locations](trial/lineage/pairs.csv) · [Tests including every null distribution](trial/lineage/tests.json) · [Collation](verse-key.csv) · [Program](lineage.py)

## A reader can recognize the relationship more readily than the test

In the comparison poem attributed to al-Ḥusayn, the two lines after the rain image speak of the cause of the attack and the speaker's descent. In the epistle the rain image appears much later. Here are some of the correspondences with the 20-couplet reading in the [Biḥār, vol. 45, p. 47](https://alawibook.com/view/6a2c7948b8d6507122fb418b?page=57). Numbers on the right follow the working slots of [the printed epistle, PDF 57–60](https://oceanoflights.org/file/Bab-INBA-098.pdf#page=57).

| Earlier → later | What to look for | What the rule does |
|---|---|---|
| 4 → 5 | أناس رذل, contemptible people | Ends a half-line. Already known from the marginal study, excluded. |
| 7 → 29 | كوكوف الهاطلين, an image of pouring rain, after words about being assailed | Counts only with endings kept. In the earlier text this precedes the parallel below. In the response it follows it by 22 slots. |
| 8 → 7 | كان مني, roughly “came from me” | Interior, only in the longer reading of the epistle. The shorter PI lacks مني. The surrounding parallel is stronger than those two words. |
| 10 → 9 and 13 → 9 | خيرة الله, God's choice, and فاطم الزهراء, Fāṭimah al-Zahrāʾ | **Two earlier lines supply phrases to the two halves of one later line.** Only one may count. In the PI spelling فاطمة the second match is lost. |
| 14 → 55 | عبد الله, in clauses about worshipping God | Interior. A common expression. It does not identify an allusion on its own. |

A revealing **non-match** is the metal image. Compare earlier 11 and later 37. The two nouns **exchange positions**. The earlier verse moves from *silver* to *gold* in its first half, the epistle from *gold* to *silver*. Their second halves both refer to silver and end in the dual of gold. The verbs and connecting words differ. That is a reason to read the two passages together. It is not a license to add a match to the count. [A further line about gold is present in some copies only](like-end.md).

## The order test

For every earlier line, find every later line sharing a two-word pair in one half. Enforce at most one use per line. The statistic is how many can be kept in order. The last two columns ask how often moving the earlier lines, singly or in blocks of three, does at least as well. They include ties. Each movement preserves a whole line. All possible block orders were enumerated. For single lines the same 9,999 shuffles were used for each rendering of a given source.

| Earlier and epistle | Ends of each half | Distinct edges | Most without order | In order | Reverse | Single | Blocks |
|---|---|---:|---:|---:|---:|---:|---:|
| Main × printed | off | 4 | 3 | 3 | 1 | .2515 | .5000 |
| Main × printed | on | 5 | 4 | 3 | 2 | .5305 | .7083 |
| Main × PI | off | 2 | 2 | 2 | 1 | .5001 | .5000 |
| Main × PI | on | 3 | 3 | 2 | 2 | .8320 | .8333 |
| Additional × printed | either | 3 | 2 | 2 | 1 | .5031 | .5000 |
| Additional × PI | either | 2 | 1 | 1 | 1 | 1 | 1 |

**No transfer triggered.** The minimum three pairs in the main printed version passed the count alone. Neither ordered comparison approached the required .025 in both tests. The exact single-line probability for the first row is 1/4. Among the four eligible earlier lines, the line aimed at slot 7 has to precede one of the two aiming at 9, which in turn has to precede the line aimed at 55. Six of the 24 relative orders allow that. The control with whole final words alone gives at most three ordered matches of five possible for the main text in either rendering, one of one in the additions. Common endings such as الحرمين can occur several times. See all choices in the CSV.

## How the readings were fixed

* [Pinned uncompressed OpenITI text](https://raw.githubusercontent.com/OpenITI/1125AH/79224e0b65eeb57a34a2b964f4663b5c61b889b6/data/1111Majlisi/1111Majlisi.BiharAnwar/1111Majlisi.BiharAnwar.Shia001432Vols-ara1), checked against [ET05](../points-and-direction/earlier.json). Five literal occurrences of the opening. Two in other narratives (29:451 and 32:202) and one about arbitration (33:311) do not continue as a poem. The continuous 20 are on **45:47** (the page marker closes the page). At [**45:92**, no. 32](https://ablibrary.net/book_content/b/2026/94?lang=ar), the text cites the opening and says there were additions. It gives twelve lines without saying where each belongs. I kept their local order, with no guessed insertions into the twenty. The other metre starting on the next page after the twenty has a new introduction. Compare the [separately presented report and its qualification about the transmission](https://almojib.com/ar/question/1180259). I do not assume a secure historical attribution, or that this particular book was the Báb's source.
* The [line key](verse-key.csv) relates the PI to the printed version, working from the displayed halves, not a PDF text extractor that can scramble Arabic columns. A slot is a unit of comparison. There are **62** in this working division and **59** matched in the PI. This is not a proposed correction to Seddigh's count of 61. In particular see the wrap between 9 and 10, the dots in 19 and the undivided material at 48. The division of 9 and 10 is clear in [Princeton 14, f. 42r](https://iiif-cloud.princeton.edu/iiif/2/d2%2Fe2%2F02%2Fd2e202b068d04f659c40baad7d87c3ca%2Fintermediate_file/full/full/0/default.jpg). Neither slot 19 nor slot 48 contributes a shared pair even before exclusion. Line 1 of each primary poem and slots 4 and 5 were excluded as planned. The added lines on p. 92 are an excerpt beginning after the quoted cue, so they include the first of the twelve. No pair crosses a half-line. The extra matches in the addition, aside from the name, are forms of **على أرض**, “on earth”, not distinctive content.
* The script retains short intervening words as barriers. See the [key rules](study.py) for the initial wāw convention, followed by the article rule in the plan. In the key, each delta means **one-based key offset, number replaced, new keys**, applied from the end. The two isolated ع after lines 2 and 3 are outside the verse text. Supply any two named empty output directories for the [reproduction commands](like-end.md#reproduction). The slot hashes refer to comparison keys. They do not certify transcriptions.
