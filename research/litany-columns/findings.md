# Litany columns: findings

**Outcomes: initial screen `NOT_SHOWN`; masked continuation test `TOO_WEAK`.** The exploratory [attestation screen](source.md) counted normalized neighbouring words in other texts. It accounted for all 8,260,110 tokens in 23,212 readable records, with eight malformed inventory entries. Its planted check separated 11/15 cases. The [previously disclosed results](status.md) are 7/88 candidate columns passing the local screen on splits 0–3 and 0/26 on split 4. These counts are exploratory and sensitive to implementation limitations listed in the later protocol, including a redundant first-word baseline, a process-dependent random hash and reuse of already exposed split-4 results.

The separate frozen [masked reader protocol](read.md) selected 24 columns (16 from the Báb, 8 from Bahá’u’lláh), across 96 cards including 48 controls. All 24 columns agreed with the original positional selection. Four independent low-setting AI reader sessions from GPT-6.2 Sol and GPT-6.1 each saw one packet, two per packet. The prose-only readout was as follows:

| Prose control | Joint connection | Required |
|---|---:|---:|
| Source order, recognized items excluded | 18/22 (2 excluded) | ≥75% with ≥16 eligible |
| Rearranged | 0/12 | ≤2/12 |
| Intact opening plus a different continuation | 4/12 | ≤2/12 |

The last control failed. The panel accepted foreign continuations too often for the frozen test. As required, the column grades remained unevaluated and the reader holdout remained closed. The AI reading cannot establish whether column order carries on a thought, even if the original attestation screen was negative. The first six and next six words also cannot address connections outside that window; nine selected columns overlap the earlier two-sided slot construction. Human reading and evidence of compositional intent would be separate questions.

## Reproducing and examining the evidence

From this folder, use the original published transcription tables as `RAW` and fresh output directories. `python3 -B source.py RAW OUT` reproduces the exploratory screen, which processes both splits. `python3 -B cards.py RAW CARDS` prepares the frozen reader selection for splits 0–3. To score a masked panel privately with its own key and numerical score sheet, run `python3 -B readers.py KEY SCORES.csv RESULT`; omit `--columns` for the closed gate. The reader check is not a reason to open the holdout. The originally published pass counts are preserved here; no column scores or deck are included.

- [Initial numerical screen](evidence/screen.json) and [reader selection count](evidence/selection.json).
- [Sensitivity gate](evidence/sensitivity.json) and [prose-control scores](evidence/prose-control-scores.csv), with source catalogue pins for these already graded controls. Control and reader codes are anonymous. Only the controls appear in the score table.
