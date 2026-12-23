# Spelling and stopping decisions for the reversal test

Read the [design](inverse-plan.md) first. This note precedes the search. It resolves which short forms can win when more than one parsing is possible.

- All results use the continuous pieces in [actions.py](actions.py), retaining a letter form as written after normalization and joining detached و and ف. Position arrays record the zero-based offset within a piece, one-based paragraph and word within the paragraph, and the normalized token. The last two letters of a printed name can resemble a suffix. We preserve such errors. A slot's conjunction is never removed. For the **preceding word only**, strip one initial و or ف even where that may be wrong. Joined وانت in the direct test is literal.
- For the narrow question a bare K slot permits exactly three letters followed by ك or تك. Match the initial three occurrences in any rolling series with 0–1 intervening words, and the first وانت up to 25 places from the third slot. Its very next word must have the definite passive shape. The distance limit of 12 between successive responses is measured from slot to slot. An intervening وانت with the wrong word is already an answer.
- For the two general comparisons, every eligible occurrence of the **introducer** uses up a position, including one with an unsuitable following word. Treat عن كل before optional ما as a single special introducer assigned to the following word, with all other words still in their original positions. Compare distances **between the slots**. Take the first matching pickup of C and separately the first of A at distance 2–25, before considering any new frame or spelling change. Keep a pickup in the original frame apart. Stop an answer run at the first missing or out-of-range slot. A last introducer at the end without its word counts as missing.
- Where a form admits several keys use this priority for general comparisons, XYZ being precisely three characters. المXYوZ, مXYوZ, الXاYZ, XYZك or XYZتك as a single class, الXYZ, XاYZ, XYZ. Use the precise ending at the pickup to forecast both new words. The literal version simply takes an unchanged 3–10 character token. This string procedure cannot settle the morphology of weak verbs or distinguish roots from affixed words. In particular it admits ordinary function words in the literal analysis.
- Omit all initiating and known families in the design and, conservatively, all BB and BH families with **any** paired, ordered or echo occurrence (including nouns and rivals) in [cases.jsonl](trial/praise/cases.jsonl). Expose all cuts in the files. Set aside the observed set of three keys, including where a literal triple yields that set under the spelling rules. Only the earliest eligible pickup for a family at a rule and side is counted before de-duplication by the unordered set. Break ties by the first starting position. Count panels separately. A starting window with no pickup contributes to the admission tallies only. Keys are not compared across rules or authors. Same-frame totals include exposed cases and cannot pass the test.
- The conditional tail compares only complete orders C B A and C A B. Both the coverage threshold and the prediction rate include misses. The A comparison is a description. Cross-group p-values are exploratory even after the adjustment. No search for optimal word length, conjunctions, shifts, languages, paragraphs or closeness.

From this directory use the same inputs as [the previous experiment](praise-method.md). Compare the frozen ledger and checksums before reading the answers. The tests with no arguments operate only on constructed lines and an exclusion list.

```sh
python3 -B inverse.py
python3 -B inverse.py freeze COLLECTION QURAN_JSON PRAYERS OUT
cmp OUT/forecast.jsonl trial/inverse/forecast.jsonl
cmp OUT/seal.json trial/inverse/seal.json
python3 -B inverse.py open COLLECTION QURAN_JSON PRAYERS OUT
diff -qr OUT trial/inverse
```
