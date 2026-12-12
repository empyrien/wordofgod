# Counting the Long Healing Prayer across Arabic editions

The [PI text, BH00870](https://portlandiator.github.io/PI_browser/?id=BH00870&paragraph=1&lang=original) gives **744** for the invocations and **775** with the opening and coda. The [Arabic column of the Utterance Project PDF](https://bahai-library.com/pdf/u/utteranceproject_long_healing_prayer_parallel.pdf#page=3) falls one word short. Two other printed editions and the [Ocean of Lights transcription](https://oceanoflights.org/bahaullah-st-025-ar/) contain an extra invocation with its own refrain.

I applied the [comparison plan](healing-plan.md) to the Arabic. The interior starts with بك يا علي and ends immediately before يا قاتل. The wider span adds the opening and continues to the last يا باقي before سبحانك اللهم. The two longer editions begin with a different six-word formula. Their wider count uses that formula in the corresponding position because the literal starting words هو الشافي are absent. No heading, page number or subsequent supplication enters the counts.

| Reading | Full responses | Separate و, interior / wider | Attached و, interior / wider |
|---|---:|---:|---:|
| [Bahá’í Reference Library](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/583990308/1) | 39 | 744 / 775 | 666 / 697 |
| [Nafaḥát-i-Faḍl, vol. 2, pp. 17–21](https://reference.bahai.org/fa/t/c/NF2/nf2-19.html) | 39 | 744 / 775 | 666 / 697 |
| [PI ¶¶1–45](https://portlandiator.github.io/PI_browser/?id=BH00870&paragraph=1&lang=original) | 39 | 744 / 775 | 666 / 697 |
| [Utterance Project, Arabic pp. 1–6](https://bahai-library.com/pdf/u/utteranceproject_long_healing_prayer_parallel.pdf) | 39 | 743 / 774 | 665 / 696 |
| [Adʿiyih-yi Ḥaḍrat-i-Maḥbúb, pp. 183–191](https://reference.bahai.org/fa/t/b/AHM/ahm-183.html) | 40 | 763 / 794 | 683 / 714 |
| [Tasbíḥ va Tahlíl, pp. 207–212](https://reference.bahai.org/fa/t/b/RTT/rtt-206.html) | 40 | 763 / 794 | 683 / 714 |
| [Ocean of Lights](https://oceanoflights.org/bahaullah-st-025-ar/) | 40 | 763 / 794 | 683 / 714 |

The figures for the scans and PDF are readings of the printed words under two explicit conventions. They do not measure physical gaps on the page. The [project normalizer](../blind/predict.py) preserves the PI spacing in the separate column and Ocean of Lights spacing in the attached column. On Ocean of Lights I counted only the prayer body, excluding the title and repeated excerpt outside it. Its 40 responses contain 80 instances of وانت after normalization. Separating each into و and انت adds 80. PI has 78 separate conjunctions in its 39 responses.

## Checking the published Arabic

The [Research Department memorandum of 23 September 2019](https://bahai-library.com/pdf/uhj/uhj_pschaida_long_healing_prayer.pdf) identifies the copy in Zaynu’l-Muqarrabín’s hand as the basis for the authorized English translation and points to *Nafaḥát-i-Faḍl*, vol. 2 (1988). We checked the printed pages. We have not examined that particular handwritten copy.

The distribution of full invocations is 8 on [p. 17](https://reference.bahai.org/fa/t/c/NF2/nf2-19.html), 10 on [p. 18](https://reference.bahai.org/fa/t/c/NF2/nf2-20.html), 10 on [p. 19](https://reference.bahai.org/fa/t/c/NF2/nf2-21.html), 10 on [p. 20](https://reference.bahai.org/fa/t/c/NF2/nf2-22.html) and one on [p. 21](https://reference.bahai.org/fa/t/c/NF2/nf2-23.html). The six opening words, three instances of بك in group 17, three compound names in group 29 and the nine-word final call without بك support the count. Page 21 gives the short closing section and the change to سبحانك اللهم.

In the [machine comparison](healing.json), the PI and Reference Library editions agree on every paragraph length. One normalized word differs in the counted portion (¶37), and three differ in the subsequent supplication. The normalized paragraph texts are compared at matching word positions.

## Where the counts change

**One word inside one invocation.** The [parallel PDF, p. 3](https://bahai-library.com/pdf/u/utteranceproject_long_healing_prayer_parallel.pdf#page=3) prints بك يا نافع بك يا مانع يا صانع in Arabic in group 17. Its transliteration supplies a third *bika*. [PI ¶18](https://portlandiator.github.io/PI_browser/?id=BH00870&paragraph=18&lang=original) has three. I counted two in the printed Arabic. A page-by-page check of the Arabic column gives 21, 24, 23, 24 and 21 occurrences of بك on pages 1–5, totaling 113. The three in the coda on page 6 are additional. [The PDF identifies its source on p. 1](https://bahai-library.com/pdf/u/utteranceproject_long_healing_prayer_parallel.pdf#page=1) as *Nafaḥát-i-Faḍl*, vol. 2, pp. 17–21. This omission is established for the parallel setting alone.

**An extra group.** Compare the transition from وهاب to ثابت in [PI ¶¶37–38](https://portlandiator.github.io/PI_browser/?id=BH00870&paragraph=37&lang=original) and [parallel PDF p. 5](https://bahai-library.com/pdf/u/utteranceproject_long_healing_prayer_parallel.pdf#page=5) with [AHM p. 190](https://reference.bahai.org/fa/t/b/AHM/ahm-190.html), [Tasbíḥ p. 211](https://reference.bahai.org/fa/t/b/RTT/rtt-210.html) and [Ocean of Lights](https://oceanoflights.org/bahaullah-st-025-ar/). The latter three insert a call beginning بك يا تائب and a full response between them. They also have حافظ where the parallel PDF has نافذ. I found three بك in the نافع group in both [AHM p. 186](https://reference.bahai.org/fa/t/b/AHM/ahm-186.html) and [Tasbíḥ p. 209](https://reference.bahai.org/fa/t/b/RTT/rtt-208.html). The printed scans have tight joins and some faint marks. These totals are a manual reading of the recurring groups, not a diplomatic transcription.

**Shared structure.** Each ordinary group has nine words before a ten-word response when و stands alone. Group 29 has three two-word names and adds three words. The last two adjectives change places between [parallel PDF p. 4](https://bahai-library.com/pdf/u/utteranceproject_long_healing_prayer_parallel.pdf#page=4) and [AHM p. 188](https://reference.bahai.org/fa/t/b/AHM/ahm-188.html) or [Tasbíḥ p. 210](https://reference.bahai.org/fa/t/b/RTT/rtt-209.html). The final group begins يا ظاهر مستور يا غائب مشهور يا ناظر منظور. This has nine words without any بك. The coda adds 6 + 5 + 5 + 5 + 4 = 25. See [parallel PDF p. 6](https://bahai-library.com/pdf/u/utteranceproject_long_healing_prayer_parallel.pdf#page=6), [AHM p. 191](https://reference.bahai.org/fa/t/b/AHM/ahm-191.html) and [Tasbíḥ p. 212](https://reference.bahai.org/fa/t/b/RTT/rtt-211.html).

The PDF was checked visually because its extracted Arabic contains damaged character mappings. SHA-256 of the file examined was `64805e9aadc5c6c8b9117f11b6960865dddd4c5cc7b547c50fda47104e28d8f6`. These comparisons concern related settings of the same prayer. They cannot establish an intended word count or independent confirmation of it. [Manuscript comparison](healing-witness.md)
