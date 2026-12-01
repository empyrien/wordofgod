# Testing the Qayyúm key on the endings of the Súriy-i-Haykal

**Neither prediction held.** We took the last written letter of each of Bahá’u’lláh’s first 71 Arabic *Súriy-i-Haykal* paragraphs and decoded the sequence with the repeating key قيوم (*Qayyúm*). Across 9,999 shuffles of those endings, 9,824 produced decoded sequences that scored at least as highly for ordinary Arabic letter order. The comparison key يوسف (*Yúsuf*) also scored higher than *Qayyúm*. Both keys come from the Báb’s commentary on Joseph and both have an abjad value of 156. The proposed decoding uses their individual letter positions in the Eastern alphabet. [Protocol fixed before the run](haykal-protocol.md) · [Arabic Súriy-i-Haykal](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/summons-lord-hosts/3)

| Registered one-sided prediction | Observed score or difference | Shuffles at least as high | Raw p | Holm-adjusted p |
|---|---:|---:|---:|---:|
| The Qayyúm output scores unusually high | −7.2627 | 9,824 / 9,999 | 0.9825 | 1.000 |
| Qayyúm’s advantage over Yúsuf is unusually large | −0.1658 | 8,918 / 9,999 | 0.8919 | 1.000 |

The score is the mean log₂ probability of 70 adjacent letter pairs under a model trained on paragraphs 1–150 of the Arabic *Kitáb-i-Aqdas*. Higher scores indicate more typical letter order. *Yúsuf* scored −7.0969. The 39 ordinary 71-letter Arabic excerpts from held-out *Aqdas* paragraphs scored between **−4.1729 and −3.2700**, with a median of **−3.7005**. Both proposed readings fell below this range. Each shuffle supplied the same reordered source to both keys. The registered seed was 271191. [Pilot and control design](protocol.md) · [All 39 individual scores and shuffle results for the predictions](haykal_results.json)

## The complete source and outputs

Each row continues directly into the next. The groups of ten indicate positions, without imposing word boundaries.

| Paragraph positions | Ending letters | Qayyúm output | Yúsuf output |
|---|---|---|---|
| 1–10 | نرنممنندنن | خكطاثهطرخه | هسغذدطغعهط |
| 11–20 | نننننسددند | طبخهطجنثطر | غضهطغظثظغع |
| 21–30 | نمننننندنن | خدطبخهطرخه | هحغضهطغعهط |
| 31–40 | نندرننملبن | طبنكطبثجذب | غضثسغضدزعض |
| 41–50 | نبنهنلمطنن | خشطشخجحذخه | هذغفهزظشهط |
| 51–60 | نننررنننمن | طبخكسبخهحب | غضهسوضهطظض |
| 61–70 | مرنننندنمم | ثكطبخهظبثد | دسغضهطصضدح |
| 71 | ن | ط | غ |

This follow-up gives no support for reading these paragraph endings with this key. The scoring method measures adjacent letter order. A claim to have recovered guidance would also require a grammatical reading of the complete output.

## Reproduce

Save the cited Arabic *Súriy-i-Haykal* HTML and *Kitáb-i-Aqdas* XHTML. From the repository root, run the command below. The script checks both files against the editions’ recorded SHA-256 values and writes the source stream, candidates, statistics and controls to `research/plaintext/haykal_results.json`. [Arabic Kitáb-i-Aqdas XHTML](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/kitab-i-aqdas.xhtml) · [Analysis script](haykal_check.py)

```sh
python3 research/plaintext/haykal_check.py --haykal HAYKAL.html --aqdas AQDAS.xhtml
```
