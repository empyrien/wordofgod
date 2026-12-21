# How the shortlist was checked

[Shortlist](README.md) · [All series](map.md) · [Register before the review](https://github.com/empyrien/wordofgod/blob/f672dca5dccfb683a51639ac46b491eee35140de/public/wordofgod/test-register.json)

## Scope of the later register update

The [42 additional study folders](https://github.com/empyrien/wordofgod/compare/36bdae29cf5b019ca491ebde5585dd0a822a6d53...7f5bc945d5792004966aeae9b8a71387384ab5a8) contributed 179 entries. We also separated the [dāl petition](../bab-structure/README.md) from the stronger prediction in the [original plan](../continuation/petition-plan.md). They share the same two readings. The earlier failed prediction remains in the register. These are indexing changes. The computational checks below apply only to their named studies and revisions.

## 18 December 2026

The starting register contained 571 rows in 52 series. Each series has a reviewed summary. The shortlist is ordered by how closely the evidence bears on recovering a sequence of language. Within that task, a reading with specified boundaries and outside confirmation ranks above a fitted numerical coincidence. Several entries concern the same work and cannot be counted as independent discoveries.

The computational checks below used an unmodified archive of [f672dca](https://github.com/empyrien/wordofgod/commit/f672dca5dccfb683a51639ac46b491eee35140de). They check whether earlier calculations reproduce. They reuse the original observations, including recorded manuscript readings. This review did not independently re-transcribe the photographs or repeat the searches blind.

| What was rechecked | Result |
|---|---|
| Six headings and paired subjects | The frozen initials and all six word divisions reproduced. Both odd and even **subjects** work. Counting only the written verbs loses one letter on the second pass. |
| Four addresses commemorating Mírzá Mihdí | The saved result reproduced byte for byte against the current [Reference Library Arabic](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668453/1). |
| Figure five | Both endpoint calculations, the intersection at five and the comparison with the seven amounts reproduced. |
| Recovering the figures | Matching files for the base comparison and both joint fits, including both optimal permutations in each transcription. |
| Unit VI | All saved comparisons for the short key, matrix and joins reproduced. |
| Tablet of the Bell | The recorded order search reproduced. The page supplies a possible route. No inference about an editor’s decision follows. |
| Friday prayers | Both totals reproduced. The prayer for the eve has 26 matching initials and 17 matching words. |
| Additional checks | The seven weekday scripts and the ordered lists reproduced. The healing-prayer comparison across 703 pairs was unchanged. The collection file hash differs from the earlier copy. |

For reproduction, use the [pinned PI Browser data](../partial-inventory/README.md), the [BRL Additional Tablets XHTML](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/additional-tablets-bahaullah.xhtml) and the Arabic page above. The XHTML used in the review has SHA-256 `238d6921bfea1b8dcb44626b4908c01a976bc715fb76b197002f0410e08fb9d7`. The earlier healing comparison used `50ece4fe0e82dbf2d02984384b5d60f4ed1b87b4935df9c338f1360c3d64ec2c`. Every field other than the collection hash agreed.

Run in the **research directory of a disposable checkout**, with the input paths set to the local collection directory, the Arabic page and the XHTML. The inverse scripts write into their own directory. Use NumPy and the OR-Tools version specified in the [inverse study](../machine/inverse.md). The cache can be rebuilt from the pinned files.

```sh
set -e
out=$(mktemp -d)
for script in letter-streams/six last-gate/key last-gate/matrix last-gate/joins bell/orders nineteen/mirror weekday/matching weekday/domains weekday/pairs weekday/stations weekday/useroles weekday/chiasm weekday/reply
do
  python3 -B "$script.py" "$collection"
done
python3 -B order/lists.py "$collection" "$out/lists.json"
cmp order/lists.json "$out/lists.json"
python3 -B order/mahdi.py "$collection" "$arabic" "$out/mahdi.json"
cmp order/mahdi.json "$out/mahdi.json"
python3 -B order-clues/stage.py "$collection" "$out/original.tsv"
python3 -B machine/fifth.py "$collection" "$out/original.tsv" "$out"
cmp machine/fifth.json "$out/fifth.json"
python3 -B sequence-echo/official.py "$xhtml" "$out/healing.json"
diff -I collection_sha256 sequence-echo/official-results.json "$out/healing.json"
python3 -B machine/inverse_order.py
python3 -B machine/inverse_joint.py
git diff --exit-code -- machine/inverse-order.json machine/inverse-joint-ocean.json machine/inverse-joint-pi.json
```

## Additions since the starting snapshot

Before the fourth review the [alignment studies](../alignments/README.md) contributed 206 entries across 27 series. The first six added 70. Nine further series added 44. The last twelve added 92. With the starting register, that gave 777 entries in 79 series. Some are controls, variants, and eligibility questions about the same example. There are 13 items on the ranked shortlist.

The [replay guide](../alignments/replay.md) gives a small offline check and the full source-based rebuild. The offline checks agreed under Python 3.9 and 3.12. The expanded source check reproduced 82 saved files, including one archived matrix that was separately regenerated from the source images, and re-extracted all 361 index entries from the inventory transcription. The replay uses the recorded judgments. It cannot independently evaluate a reading of the handwriting. The [separate grid enumeration](../alignments/chart_audit.py) agrees on the 50,986 connected groups with unique addresses.

The second review elevated the known [question and answer](../order/anagram.md) because the target itself had been checked against thirteen concrete approaches to order. The [two calculations for Fāṭima](../alignments/remainder.md) help identify a particular letter. The signs in the drawings move down because a [related medical illustration](../alignments/savuj.md) also preserves their order. The comparison squares remain outside the ranked list of results in the Writings.

The third review added [six titles](../alignments/six-titles.md) in fifth place. The numbered index selects a complete group of visible names that can be checked in related texts. Its value for discovering language is limited by the retrospective choice of operations and the [unsolved placement of one title](../alignments/title-order.md). The [Persian parallel](../alignments/witr.md) clarifies an arithmetic operation but leaves an identification unresolved. The [short alif rule](../alignments/openings.md) gave a next word in one other family and did not extend to prose. The project ranking favors the examples with stronger evidence for a source-given order or operation.

The [study-plan index](plans.md) also covers plans that are not explicitly linked from a register entry. Related files are shown for review. A filename cannot settle whether a proposed test ran.

The fourth review keeps the six at rank five. [Gate nine and the calendar](../alignments/gate-month.md) now place the repeated word after we choose which tip comes first. A separate enumeration reproduced the group and both winning orders. [Further comparisons](../alignments/calendar-evidence.md) found the same six in two more lists and failed to supply a second correct full order. The 28 additional checks bring the alignment studies to 234 entries in 31 series and the register to **805 entries in 83 series**.

The [calendar follow-up](../calendar-turn/README.md) keeps the six at rank five. An advance prediction recovered the next indexed title on a new manuscript page, a continuation already favored by the local phrase. The independent position rule missed. The exact third-month fork had no new instance in the 27 volumes. The [review guide](../calendar-turn/review.md) starts with the pages and separates image checks from replay of the saved counts. These 20 entries bring the register to **825 entries in 86 series**.

## Related work on other branches

These are reports on parallel branches as of this review. Some revisit existing entries. They are linked for comparison and excluded from the totals above.

- [Changed words in the commentary on Joseph](https://github.com/empyrien/wordofgod/blob/research/changed-word-reading/research/changed-word-reading/README.md) reports 28 replacement words on the 54 remaining chapters and no sustained sentence.
- [Book of Talismans source note](https://github.com/empyrien/wordofgod/blob/codex/book-of-talismans-source-note/research/book-of-talismans.md) compares the 693 of the distinct opening letters with 662 for a title before adding the article worth 31.
- [Word-value decoy audit](https://github.com/empyrien/wordofgod/blob/codex/word-bag-decoy-correction/research/word-bags/protocol.md) reports that re-sorting changed the order in 12 of 19 decoys. Pooled value frequencies survive but the distribution at each rank changes.
- [Root-recurrence benchmark](https://github.com/empyrien/wordofgod/blob/codex/synthetic-root-recurrence/research/standing-orders/reproductions/word-bank-root-recurrence-benchmark.md) tests generated material. It can check a method without making a finding about the Writings.
