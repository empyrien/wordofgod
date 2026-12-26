# Which words and which order?

Some of the most promising results come from the **same writing in two orders**. This gives a way to test a proposed rule while holding its vocabulary nearly constant. Other apparent gaps come from a skipped phrase, an excerpt, a duplicate or a different voice on the page. Each deserves a different test.

[Interactive reading guide](pages.html) · Download the HTML file and open it locally. It works offline. The links to manuscripts and research notes need a connection. [Check its data](illustrate.py) with `python3 -B research/witness-additions/illustrate.py`. No website is changed by the guide.

## The strongest observations in this study

| Observation | What can be checked | What remains open |
|---|---|---|
| [The two Arabic sequences](hidden-words.md) | Two copies of the *Hidden Words* begin with justice. Both have the same 68 bodies, lacking exactly the three with plural addresses. A forecast from one copy put 55 of 59 unviewed starts in the right places in the other. Two adjoining pairs trade places. | The missing set was noticed in the first copy. The complete order failed its strict forecast. The relationship between copies remains unknown. |
| [A contrast between languages](persian.md) | For the same two collections, INBA 36 and Columbia, keep only items occurring exactly once in both. Persian preserves 63 of 66 directed joins. Arabic preserves five of 66. The introduction about the first line moves with the text that **follows** it. | Items can move as units. Persian and Arabic may have quite separate copying histories even in a single volume. |
| [Words and numerical values](words-in-order.md) | Today's Arabic order places more bodies with shared words together than three manuscript orders. An order comparison corrected for four follow-ups gives p = .00063. The difference for distinct words of equal length and abjad value is inconclusive. | A literary arrangement could explain the word effect. No fixed extraction produced sustained new language above controls. |
| [Twenty short Tablets](packet.md) | Two runs share all twenty in order. A third groups nineteen very differently. A nearby report explains why the names belong together. | The report does not fix their reading order. One name was missed in a typed run. |
| [A parallel to the Book of the Covenant](covenant.md) | One address in that group spans two parts of a passage introduced in the Book as a previous utterance. The address ends just where the Book turns to another audience. A difference in wording is visible in Persian. | This gives a concrete candidate for comparison. The direction of transmission, date, exact first recipient and prior scholarship need further work. |
| [A second order of counsels](counsel.md) | A 233-token apparent addition contains familiar clauses from elsewhere in the same Tablet. There are six preserved joins and dozens of inversions within individual pages. | A printed excerpt supports eight clauses of one order. Neither the verbal nor numerical features reliably reconstruct the alternative. |
| [Facing pages](twins.md) | Two closely related addresses are written one after the other. Only the second has a paragraph of 49 typed words about the stranger and the distant one. | Both addresses were already catalogued. The paragraph is visible on the page. No claim about priority or independent discovery. |
| [Between refrains](poems.md) | Together two shorter texts put three Arabic intervals back in their verified positions. Two Persian manuscript orders of a poem both give 19 couplets. | All three pieces are already published. Neither order supports the tested calendar correspondence. |
| [Checking the actual gaps](refrains.md) | In 74 of 87 eligible trials, material withheld from each side of a pair was put back between the right neighbors on both sides. All 22 apparent natural gaps have a page check. | The test supplies known words from the companion, and assumes the intervals have been identified. Only six of the 22 are shorter bodies on the page itself. |
| [Before the pearls](short-refrains.md) | On six shorter sequences a fixed cutoff identified the one missing stretch. In the *Lawḥ-i-Quds*, an instruction to reflect carefully fell between two identical invocations. | A length check did as well on these six. Both handwritten copies and the published passage already have the words. |
| [The dervish in the margin](dervish.md) | Putting the line at the edge of the page back with the first dervish address resolves the interruption of a speech to Moses. A published translation has the same 25 units in another order. | Only two directed joins survive the change. Neither group of 19 supplies connected new language. The Istanbul manuscript needs checking. |
| [Comparing copies by value](copyweights.md) | Conventional letter values match 69.4% in a new panel. A control that fixes the weights of just six common changing letters averages 67.6%. Weights learned from letter variation reach 79.3%. | These are near copies. The primary result fails the adjusted comparison. |
| [The Báb on al-Ḥamd](hamd.md) | The longer discussion of the unseen alif occupies 405 tokens in one typed witness. It is visible in two hands. Another 424-token transition survives on pages present in a scan and passed over by its companion. | Neither establishes a universal instruction to omit an alif in calculations. |
| [The fourth entry](series.md) | The name al-Ḥusayn between al-Ḥasan and the Qāʾim was predicted and located in Princeton. Another list agrees through four positions, then differs. | An explicit correspondence within this discussion has limited reach. |
| [Which river?](rivers.md) | The Basmala commentary promises four rivers, but one copy and a provisional English version list three. Three copies distinguish water with oneness from milk with recognition of Muḥammad’s prophethood. Two different partial texts together explain the longer sense. | The related reading in the Cow was already discussed by Lawson. Neither four-drink list in Bahá’u’lláh makes this identification. |
| [Who comes fourth?](lists.md) | One of four copies and a published quotation preserve the jurists in a four-part classification. Two different copies share a separate clause on obedience. | No hand here supplies both. The [prior ordinal rule](ordinals.md) has nine candidates against a minimum of twenty. |
| [Letters at the four elements](ladder.md) | Three images name only ṣád for fire. Three give qáf, ráʾ, shín and táʾ. The reading *abjad* occurs in one hand. | The unbroken alphabet is a restoration. No image checked here gives the predicted letters at air, water and earth. |

The [page review](physical.md) also tests [where the light passage belongs in the Commentary on the Disconnected Letters](margin.md) and [which image continues the Tablet of Job](turns.md).

Further tests cover [quotations in other works](quotations.md), [the ending of a Persian saying](boundary.md), [a distinction before the letter table](before-table.md), [repeated grants and digital duplications](short-copies.md), and [a dropped negative already reflected in translation](limits.md). The order study also builds on a [previous test of the published arrangement](../hidden-words-order/README.md). “New” throughout means new to a particular comparison in this project. A manuscript may already be familiar to scholars, and a manuscript title or a later copy is no guarantee of authorship.

## How the search selected the pages

[Detector and criteria set in advance](plan.md) · [Initial text review](review.csv) · [Image follow-up criteria](review-plan.md) · [Review of all 104 locations](physical.md) · [Direct image ledger](pages.csv)

* Start from **23,211** nonempty records in the three inventory series and 53 typed manuscript volumes. Normalize Arabic-script letters with the [existing reader](../epistle-context/typed.py). Across 245,617,867 anchor pairs the [detector](bridge.cpp) proposes 92,995 intervals. The [first filters](reject.py) remove 651 by size, 68,934 for rival record families and 22,531 for repetition in the volume. This leaves 879. The [gate counts](audit/counts.json) are sequential.
* With the [second filter](novelty.py), 148 intervals meet the discovery criteria. Overlaps reduce these to [104 locations](audit/sites.csv) in 27 volumes, 52 BH, 51 BB and one AB. Four overlap an earlier search, so 100 are new **locations for review**. The [first screen](review.csv) describes the local context of each one. Distinguish checks in that very hand from reports of a close parallel or a nearby passage. The screen is a triage list, never a tally of missing works.
* The [edition comparison](audit/editions.json) checks the original snapshot against [a second revision](https://github.com/portlandiator/PI_browser/commit/3d000ce1471d5a85b8904fcece5e9aa2d7994618). No change in the text or catalogue of the 64 hosts. No new exact match for the intervals in the 18 additional and six changed records. A [second full search with only one copy of the duplicated file](persian.md#one-digital-volume-masquerading-as-two) found the same 104 locations.
* The test favors longer intervals with distinctive flanks. It can miss short, formulaic, repeated or heavily altered material. The 424-token interval, for example, emerged on follow-up. A [separate search](short-copies-plan.md) reduced the minimum size, and found many digital repeats. A perfect match to another document can make a genuine quotation invisible to a novelty filter. The [Book comparison](covenant.md) followed an address beyond the flagged interval.

## Reading the files

[All proposals](audit/leads.tsv.gz) → [filter outcomes](audit/gates.csv.gz) → [surviving intervals](audit/review.tsv) → [locations](audit/sites.csv) → [record paragraphs](audit/contexts.csv). The representative row is selected for the longest uncovered interior, then by core length, cost and input order. A site can have several candidate records. `rep` is the 1-based data row in the surviving-interval file. The private `checks.txt` produced below groups inventory and typed contexts in site order.

Inventory paragraph labels start at 1. Letter and companion word offsets start at 0 and exclude the right endpoint. Companion paragraph numbers use the reader's own zero-based order. The page field can be stale or wrong, including zero. A large matched interior can be an artefact of comparing two **orders** at once. Always follow the written page or the linked image. The [Arabic](starts.csv), [Persian](persian-starts.csv) and [citation](reference-review.csv) judgments are inputs. The [source list](frames.csv) identifies the reproductions and the downloaded official text. [Six further readings](ladder-hands.csv) record the letter list separately.

The reports link dated plans and record what was already visible. No single p-value accounts for the selection of all the topics investigated in this repository. Treat the reported adjustments as local to the stated comparisons. Elsewhere see the [report and reply experiment](../notice-order/README.md), [full quotations](../complete-quotations/README.md), [words following 19](../after-nineteen/README.md), and [value and grammatical role](../roles-and-values/README.md).

## Replay

From the repository root use Bash, a C++17 compiler, Python 3.12 and NumPy (tested with 2.3.5). Set `PI` to the [pinned inventory directory](../../START_HERE.md). Use a private directory with room for the collections, compiler output and scratch texts. The setup below fetches public input files and uses macOS `textutil` for Word 97 documents. For an offline run supply the same files, with legacy files converted alongside originals, and omit the fetch and conversion commands. Keep all copies outside Git.

```bash
set -e
umask 077
W=$(mktemp -d)
D=research/witness-additions
python3 -B research/number-readings/prepare.py "$PI" "$W/raw"
tar -xOf "$PI/metadata.tar" 'metadata - copy/Partial Inventory v6.01.csv' > "$W/raw/catalog.csv"
python3 -B research/reading-followup/inputs.py "$W/new" "$W/docs" "$W/more" --fetch --convert
mkdir "$W/extra"
tail -n +2 "$D/extension.tsv" | while IFS=$'\t' read -r volume name checksum url; do
    curl --fail --location --silent --show-error "$url" -o "$W/extra/$name"
    printf '%s  %s\n' "$checksum" "$W/extra/$name" | shasum -a 256 -c -
    case "$name" in
      *.doc) textutil -convert docx -output "$W/extra/${name}x" "$W/extra/$name" ;;
    esac
done
curl --fail --location --silent --show-error \
  'https://www.bahai.org/fa/library/authoritative-texts/bahaullah/hidden-words/hidden-words.xhtml' \
  -o "$W/extra/abjad-hw-ar.xhtml"
curl --fail --location --silent --show-error \
  'https://www.bahai.org/fa/library/authoritative-texts/bahaullah/call-divine-beloved/call-divine-beloved.xhtml' \
  -o "$W/extra/call.xhtml"
curl --fail --location --silent --show-error \
  'https://www.bahai.org/fa/library/authoritative-texts/bahaullah/days-remembrance/days-remembrance.xhtml' \
  -o "$W/extra/days.xhtml"
bash "$D/replay.sh" "$PI" "$W/new" "$W/raw" "$W/docs" "$W/more" "$W/extra"
```

[Replay script](replay.sh) includes the synthetic fixture, a fresh build of the 53-volume screen, the individual comparisons, the run with the duplicate removed and exact checks against thirteen output directories. It compares compressed results by their contents. It prints the private directory where intermediate files and local texts are kept. It verifies the extra sources with [their manifest](extension.tsv) and checks the four official XHTML texts against their recorded digests. The conversion software, published files and HTML may change. Do not update expected hashes simply to make a run pass. Replaying a table verifies the computation conditional on its recorded readings. Inspect the linked photographs to challenge a reading.

### Recheck the enumerations

Run after the 53-volume replay, setting `SCAN` to the private directory printed at its start. Volume 60 is separate from the original 53, and used for the comparison at one place. [Page references and hashes](list-sources.csv) identify the photographs and printed sources. The [report](rivers.md) links to the provisional English text. Retain temporary reports privately. The [original feasibility study](../stated-lists/plan.md) has a reserved sample and a blinded packet. This replay checks the counts without publishing or examining that packet.

```bash
curl --fail --location --silent --show-error \
  'https://www.datocms-assets.com/74307/1662988960-inba_typed-bwc-060.doc' -o "$W/extra/typed60.doc"
textutil -convert docx -output "$W/extra/typed60.docx" "$W/extra/typed60.doc"
bash "$D/enumerations.sh" "$W/raw" "$SCAN" "$W/extra"
```
