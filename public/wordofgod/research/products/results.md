# Reproducing the comparisons

[The two ring contexts](README.md) · [The readings](readings.md) · [Five gates](five.md) · [Thirteen shared passages](route.md) · [Initial searches](earlier.md)

## What was fixed and when

The identifiers are local Git commits. The protocols stay as written, including incorrect expectations. Individual experiments withheld specific continuations. That is narrower than withholding entire books, which have already been used in other studies.

| Commit and proposal | Known then | Outcome |
| --- | --- | --- |
| 2e2ad97 [Word products](plan.md) | Earlier pair study | Largest product recovers a familiar list |
| e196f90 [Nineteen endings](ant.md) | Two series of sixteen and openings | Both candidate words coexist. The exact list fails. |
| 16ee98d [Realm](sacrifice.md), 34ae196 [source](tree.md) | Pairings after an identified quotation | Neither gap contains the predicted missing member or its projected model |
| 308d7ee [Mirrors and tree](mirrors.md) | Tree and complaint context | One exact quotation and one spelling difference. Following profession fails. Two witnesses support the long pronoun. |
| 58e344d [Letter](jawad.md), 423f3a1 [triples](chain.md) | Two mirror passages, variants and hinge locations | Named letter fails. One compressed quartet. Print contradicts the PI short form at the covenant in the Kitáb-i-Badíʿ. |
| 75efcda [Order](order.md), e7da90d [openings](between.md) | Thirteen shared stops and earlier quotation index | 114 reversals in the full pair. Four of eleven exact openings. Separate ending fails. |
| 5d3f656 [Ring](ring.md) | Locations of the core ring phrase and turning | Second source assigned correctly. Full literal forecast fails. |
| e8506b5 [Earlier paragraphs](leaves.md) | Third paragraph located, first opening known | Both at the predicted location in order. Several manuscript readings uncertain. |
| b17ca98 [Earlier argument](other.md) | Earlier turning and the two catalogue neighbours | Persian gap and same-order forecast fail. Both physical successors correct, different heading placement. |
| ea1b56d [Gate pair](gates.md) | First two ascending numbers and first descending number | Five sums of twenty. No gate 19 or repetition in the other pair. |
| 0a0fd66 [General visitation](all.md) | Third record with five gates | All five labels and counts miss |
| 225e78d [Four, four, four, four, three](realms.md) | General visitation in PI and photograph | No independent repetition. Two different routines use five nineteens. |

## Repeat the searches

Use Python 3.9 or later in the full repository. Obtain the [PI Browser collection at c6ce6b9](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection) alongside it. The [reader](../attestations/quotations.py) checks the [archive hashes](../partial-inventory/snapshot.json), uses the regular catalogue IDs with listed sources and skips withheld records. Counts are 651 BB and 11,661 BH, including Arabic, Persian and mixed texts. Record boundaries are catalogue boundaries. The counts include related editions and quotations.

```sh
for study in products ant tree chain order rings other distance realms
do
  python3 "research/products/$study.py" ../PI_browser/data/collection || exit 1
done
```

The default checks stored results byte for byte. The optional `--write` replaces the corresponding file. The order check also reads the fixed 36-letter result from chain.json and the forecast table in between.md.

| Script | Output and interpretation |
| --- | --- |
| [products.py](products.py) | [products.json](products.json), record, spelling mode, product type, number of edges, span, first and last word, connector and two vocabularies. A listed graph can occur more than once. The shortest cover per key is retained. |
| [ant.py](ant.py) | [ant.json](ant.json), ordered ending indices starting at one, every sequence and scores, 80-word windows |
| [tree.py](tree.py) | [tree.json](tree.json), four-pair and tree checks, literal and space-free probes |
| [chain.py](chain.py) | [chain.json](chain.json), 12 triple comparisons, probe variants and competing partial sources |
| [order.py](order.py) | [order.json](order.json), 24, 36 and 48 letter comparisons, withheld starts, brackets, forecast scores and ring markers |
| [rings.py](rings.py) | [rings.json](rings.json), distinct 12-letter windows, spelling differences, both orders of qualifications, broad ring controls |
| [other.py](other.py) | [other.json](other.json), separate boundaries, pre-ring counts, earlier tablet, source order and five markers |
| [distance.py](distance.py) | [distance.json](distance.json), independent searcher’s method for continuous and ordered substring distances |
| [realms.py](realms.py) | [realms.json](realms.json), dictionary of repeated counts defined in the script, matches and explicit controls |

Most start triples give a **zero-based letter offset, one-based word and one-based paragraph**. Stops are exclusive for letter spans. Whole-word searches preserve word boundaries. The main exact string tests use project Arabic normalization and remove spaces. The looser passage comparison also equates several hamza and tāʾ marbūṭa forms. Its anchor count includes consecutive overlapping starts. The independent implementation drops standalone hamza and folds additional shapes. It uses a suffix automaton for exact runs and bit-parallel edit distance, checked against dynamic programming on 250 small generated cases. For the two citations in order it minimizes the sum across all nonoverlapping placements in one paragraph with a free gap. The independent reader initially included two extra BBU records. Repeating on the regular records gave the same leading matches. For the 1,000-word test the start is clamped to the start of the document. A negative slice in a preliminary run improperly wrapped within the short work and was corrected.

[The 23 physical inputs](witnesses.csv) list the catalogue URLs, pages and SHA-256 digests. Scans are not redistributed. INBA 6007C was read from a previously retrieved local copy. The catalogue host was unreliable on fresh access. The direct Bayanic links and the print of Máʾidiy-i-Ásmání allow most of the decisive comparison without that host. A scan, a PI reading of it and a second person reading the same scan do not represent three manuscripts.

## Evidential status

The meeting of two different ring contexts in a single document is a source identification. The five-gate relationship is an observation about written directions. We have no evidence that either yields previously unavailable words by a general operation. The literature checks cannot certify priority. There is no valid discovery probability here. The many searches, grammatical patterns, shared quotations and common manuscript ancestry defeat simple independence models. The [research standard](../continuation/README.md) remains unchanged.
