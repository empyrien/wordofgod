# Do four numerical addresses give a readable continuation?

**The direct reading failed.** Four words selected in order from the four sections of a gate make no more ordinary Arabic word pairs than shuffled selections. When the selections and decoys were mixed with intact prose, the only two rows judged connected were intact prose. One exploratory result at the join between gates remains unconfirmed.

## The proposed reading

In the [source study](../letter-recipes/README.md) the Báb relates four amounts to four letters of a name. The [worked example](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=195&lang=original) was excluded. Treating those amounts as *word numbers* is our hypothesis. The [plan](plan.md) fixed the order and comparisons before extraction.

Start with the [112 complete, nonempty gates](../voice-order/README.md) of BB00003. Require an explicit name in the opening, remove one initial definite article and require four valued letters. Take each letter's full abjad value as the one-based word position in the corresponding section. No wrapping, interpolation or second choices. For instance [II.10](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=3&lang=original) gives رفيع. Its four positions are 200, 80, 10 and 70 in the respective sections. The normalized words are الارض, الفضال, الله and جلال. The [ledger](ledger.json) gives the source form, paragraph and word for every pick, including the unpromising ones.

| Screen | Gates lost |
|---|---:|
| Example used to formulate the rule | 1 |
| No explicit name before the first section | 61 |
| Fails the four-letter rule | 8 |
| At least one position beyond the available words | 5 |
| **Gates remaining** | **37** |

### Ordered language without guessing the sentence

We allowed unfinished phrases. Count how many of the 111 adjacent pairs inside the 37 selections also occur together, in that order, in 6,252 Arabic non-extract BH originals (351,446 distinct pairs). The reference set supplies evidence of local usage. It cannot certify the meaning of a passage. In particular, new words or uncommon combinations may be absent.

The [result](result.json) was **35/111**. In 19,999 draws, shuffling the four words within each gate gave a mean of 35.27 (one-sided p = 0.5903). Substituting nearby words from the same sections within 19 positions gave 39.46 (p = 0.80795). The plan required beating both controls.

For a separate qualitative check, use the first three nonoverlapping adjacent gate pairs. Put each eight-word selection among five alternatives including an intact passage. A single AI reader recorded [judgments](reading.md) against the [masked rows](masked.tsv) before opening the [key](key.json). R01 and R15 were judged connected, both intact prose. R13 was also prose and was missed. R02, R11 and R17 were the numerical selections. None sustained a thought across the join. This small screen has no independent human reader.

## One reason to keep the data

Only after seeing the result did we isolate the pair straddling each gate boundary. **10 of 17** such pairs occur in the same language reference. Reversing the selected words or reversing the gates gives 6 each. Permuting first words among the joins in the same váḥid gives an expectation of 7.43. The [sampled comparison](joins.json) gives p = 0.02522. An [exact enumeration](replication.json) gives 92,664 / 3,628,800 = 0.02554. This is a selected comparison with shared gates and several possible alternatives. It is **not a confirmed result**. The [join plan](joins-plan.md) explicitly records what had already been seen.

We tried to obtain a separate set twice. Neither attempt qualified.

1. **Use the Báb’s shorter index to restore missing first and last letters.** The [calibration rule](replicate-plan.md) required at least eight controls outside the known displacement in VI and at least 80% agreement. With no adjustments, the index recovered both endpoints in 19/32 available controls, or 19/26 outside VI (73%). [Stopped before testing new selections](replication.json).
2. **Read the missing titles in another copy.** We fixed [53 manuscript readings](rubrics.md) from VIII–XI before any extraction. Of 53, 22 were unclear, one had a gap, one failed the four-letter rule and fourteen gave indices outside the text. Fifteen usable gates left **three** consecutive joins, two in IX and one in X. The [minimum](headings-plan.md) was ten joins and at least two joins in each of two units. The [eligibility check](headings.json) stopped before picking any words.

The unresolved question is whether clearer independent headings could supply enough consecutive gates under the same rule. A near miss is a reason to consult another witness. It is not permission to choose a different word.

## Reproduction

From this directory with the [pinned PI collection](../partial-inventory/README.md) and Python 3.12, keep the original reading and rubrics unchanged. The scripts reproduce the selection, comparison, exact enumeration and two stops. They cannot independently repeat the masked judgment or the visual reading.

```sh
python3 read.py "$COLLECTION"
python3 joins.py "$COLLECTION"
python3 replicate.py "$COLLECTION"
python3 headings.py "$COLLECTION"
```
