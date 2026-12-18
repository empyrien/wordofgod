# The signs keep their places while the text changes

**A reader can match the order of nineteen columns in two different circular designs by looking at the signs.** In one row of six names, *every one* of the nineteen letters changes position or is replaced. The signs are therefore useful for reassembling the writing. The same sign does not always mean the same letter.

This is an experiment on a known visual tradition. The drawings, their attribution questions, the prescriptions and a printed series of signs predate the experiment. Whether anyone has published a similar comparison remains open.

[Seven bands, Cambridge](../geometry/circle/README.md) · [Eight bands, Afnán plate](https://bahai-library.com/bab_haykal_3) · [Folded example and history](https://bahai-library.com/bahaullah_daira_haykal) · [Every sector](sectors.md) · [Numerical tests](numbers.md)

## How to see it

Find the first word of the **outer** line, near twelve o’clock. Move counterclockwise in both designs. Count the bands from the outside. In Cambridge, look at the **fourth** band. In the other drawings, look at the **fifth**. In each sector look for the distinctive line with hooks, ticks and loops. Ignore the little triangle at the **end** of a line.

| Sector | Feature in the middle of the line | Cambridge six names | Eight-band six names |
|---|---|---|---|
| 12 | Tall triangle with two descending strokes | م | ت |
| 13 | Tall triangle with a third stroke | ع | ر |
| 16 | Tall triangle with two descending strokes | ق | د |
| 19 | Three separate descending hooks | س | ي |

Those four features were [written down before reopening the Cambridge image](marks-plan.md). They appear at the expected positions. The three triangles alone line up in only one of 38 rotations and reflections. The fourth feature confirms the same alignment. This is a comparison of **locations**, allowing differences in pen strokes. Both drawings were known to the project, and the four distinctive cases were picked from the eight-band versions.

### The more demanding test

Could someone recover the **other fifteen** positions if the order were hidden? We removed the four landmarks from both sets. Three fresh AI readers received independently shuffled magnifications, with no names, positions or neighboring sectors. Each matched fifteen signs one to one. No reordering by the meaning of the adjacent letters was permitted. A little neighboring ink can remain in some views. [Protocol fixed first](blind-marks-plan.md) · [Views, seed and scoring code](blinds.py) · [Original choices and uncertain matches](assignments.json) · [Decoded assignments](results/marks.json)

| Reader | Compared with Cambridge | Correct among 15 | Only swap | Invocation restored | Six names restored | Verse restored |
|---|---|---:|---|---:|---:|---:|
| Opal | Folded drawing | 13 | 5 ↔ 15 | 19/19 | 17/19 | 17/19 |
| Sage | Folded drawing | 15 | None | 19/19 | 19/19 | 19/19 |
| Ochre | Afnán plate | 13 | 8 ↔ 11 | 17/19 | 17/19 | 17/19 |

For the last three columns, attach the **previously transcribed** letters to the target signs, follow the matches, then put the four known landmarks back. Among the fifteen masked positions the scores are respectively 15/13/13, 15/15/15 and 13/13/13 out of 15 per line. Opal’s first swap happened to exchange two lāms. The exact and damaged strings are in [the reassembly record](results/placements.json). This is a way of putting known letters back in sequence. No one inferred an unseen letter from the marks.

Randomly pairing two unrelated sets would give one correct place on average. Of 15! assignments, 106 get at least 13 correct (identity or one exchange), only one gets all 15. Exact one-sided probabilities are 8.11 × 10⁻¹¹ and 7.65 × 10⁻¹³. The largest Holm-adjusted value for the three readers is 1.63 × 10⁻¹⁰ rounded up. The probability concerns **random pairings**. Drawings copied from a common design should agree strongly. The readers used the same model family, two read the same views in different orders, and the two images need not depict independent objects. Do not multiply their scores or interpret this comparison as evidence about the presence of a message.

## What stays fixed?

| Function | Cambridge, seven bands | Eight-band drawings |
|---|---|---|
| Outer text | 1 · Throne Verse | 1 · Different prayer beginning لله ملكوت |
| Names | 2 · Earlier series | 2 · 19 names introduced by هو |
| Repeated graphic | 3 · Star-flanked group | 4 · Similar repeated group |
| Varying signs | 4 · Nineteen positions | 5 · Same order |
| Opening invocation | 5 · بسم الله الرحمن الرحيم | 6 · بسم الله الاقدس الاعلي |
| Six names | 6 · فرد حي قيوم حكم عدل قدوس | 7 · واحد احد فرد وتر صمد علي |
| Variable text | 7 · No full, unambiguous series read in this print | 8 · اهدنا الصراط المستقيم |

There is a further graphic band at position **3** in the eight-band version. I initially treated the current fourth as the possible insertion. Comparing the repeated groups favors the third. The alignment describes two layouts, without dating a change or identifying who made it. [Lambden identifies the Cambridge recurring group](https://hurqalya.ucmerced.edu/node/2621/). That identification is distinct from the interpretation of the nineteen *different* signs.

The opening invocations agree at **11/19** places, helped by their shared opening. The name sequences agree at **0/19**, even though both contain **فرد**. It starts at 1 in one and 8 in the other. No rotation or reversal gives more than six matches. The two design-specific sums at every position differ, including after reduction modulo 19. Three positions even have the **same** two-letter sum in the second design. [Arithmetic and checks against the other bands](numbers.md)

## Why connect the pictures at all?

1. A [search for repeated passages](passages.md) brought together the opening prayer in the inventory entries [BB00381](https://portlandiator.github.io/PI_browser/?id=BB00381&paragraph=1&lang=original) and [BH04458](https://portlandiator.github.io/PI_browser/?id=BH04458&paragraph=1&lang=original). The similarity was already known. The [folded example’s notes](https://bahai-library.com/bahaullah_daira_haykal) report Behrooz Behbodi’s identification and a change of attribution in 2021. Compare [Ad‘iyih, vol. I, pp. 69–71](https://bahai-library.com/bahailib/557.pdf#page=69) and [Muḥáḍirát I, pp. 415–417](https://bahai-library.com/bahailib/284.pdf#page=432). The handwriting, provenance, text in the centre, surrounding inscriptions, printed caption and inventory labels raise different questions. A shared design alone cannot settle authorship.
2. In the first record, three runs of single letters each spell exactly the joined words after them. We [called a shared radial layout](rows-plan.md) before examining the source image. The [Afnán illustration](https://bahai-library.com/bab_haykal_3) and the book *‘Ahd-i A‘lá*, p. 471, show that layout. In the catalogue transcription the joined forms expand the separated letters in square brackets. The object does **not** carry two copies of each line. The omitted ¶7 contains an editorial indication of graphic bands 3–5, so the idea of nineteen numerals there was inapplicable.
3. The [second drawing test](second-circle-plan.md) anticipated the names and wording before inspection. A **guided** comparison supports them. [Sector table](sectors.md) flags 2, 8 and 4 positions respectively on the three inner tracks that should not be used as independently secure letter readings. Among 19 names, 4 are flagged too. The terminal row is consistent with Q 1.6. Neither the graphic reading nor the site's title establishes a second independent Persian inscription corresponding to the book’s caption.
4. The [Báb’s instructions](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=65&lang=original) distinguish a repeating figure and a row of letters, with **حروف الكونية** at ¶68. [MacEoin, Appendix III, p. 101](https://bahai-library.com/pdf/m/maceoin_rituals_babism_bahaism_ch-2_larger.pdf#page=50) already prints a nineteen-sign series. Read the short lines right to left, 7 + 7 + 5. The landmarks line up. Details at 2 and 9 are less secure, especially the short ticks. The printed series removes any basis for treating the existence or sequence of the signs as new.

I looked for a drawn key at this point in [Asrár IV, printed p. 116](https://bahai-library.com/bahailib/430.pdf#page=60), [INBA 14, p. 33](https://www.datocms-assets.com/74307/1659038144-inba_v014.pdf#page=18), [INBA 69, p. 148](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=150) and [Berlin Ms. or. oct. 3655, image 148](https://content.staatsbibliothek-berlin.de/dc/1737970457-0148/full/full/0/default.jpg). No equivalent list was visible **at the prescribed passage** in these views. They cannot independently verify the predicted shapes. This does not establish absence elsewhere or an interpolation.

## What the adjacent texts can tell us

- [Three related instructions](../index-table/circle.md) describe reading the outer line, names, then the central prayer, and mention changes in a first field. [BH11677 ¶6](https://portlandiator.github.io/PI_browser/?id=BH11677&paragraph=6&lang=original) gives the expected nineteen repetitions, but that was already in the project and the suffix was visible. **None of the four literal sections forecast from the image** occurs in this letter under the [specified test](circle-plan.md). The instructions do not uniquely identify either pictured object. The similar four epithets in BH00197 and BH11677 helped locate them and are not counted as a forecast.
- The eight-band rim is unequal in words, letters and sums. The [nineteen intervals](sectors.md) give 91 space-separated units or 77 with the detached conjunction joined, 356 letters total. The counts range from 1 to 8 words and 3 to 37 letters. No five-words-per-sector rule. The proposed grid number **1031** equals the sum of هو الحافظ, but two masked readings favored **1021** on the left. These are difficult repeated cells. On the right, **1114** is plausible and that number appears explicitly in [the Báb’s separate instruction at ¶77](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=77&lang=original). No secure two-grid explanation follows.
- In the corpus the sequence of 19 names, the rim and the new six names in full occur here alone under the specified spelling. The opening invocation also occurs 49 times under BH. [BH05267 ¶3](https://portlandiator.github.io/PI_browser/?id=BH05267&paragraph=3&lang=original) contains names 5–8 together without the repeated هو. The only other complete expansion of a run of five or more individually written letters in the three collections is [AB03527 ¶9](https://portlandiator.github.io/PI_browser/?id=AB03527&paragraph=9&lang=original), where ‘Abdu’l-Bahá’s written name **precedes** its nine letters. No one-letter near misses. [Locations, totals and exceptions](results/rows.json)
- The [fixed-order search](fixed-order-plan.md) recovered the older six names in the Báb’s [six prayers](../letter-streams/six.md). In ¶73 of the commentary a stream looking only for و misses the initial position. The older names occur explicitly in three BB records. No new six-name sequence appeared within two substitutions under the marker rules, in BB, BH or AB. Eight BH records have the **first three** as a verbal sequence. None has all six. Taking initials or final letters of the second ring fails too. [Every match](results/streams.json)

**What would advance this?** A manuscript identifying a sign with a *particular operation*, or a third design with independently established provenance and a new inscription. Keep the start fixed by the outer words. Hide the varying signs and the interior separately. First recover positions, then require an independent rule for which letters go there. The current result completes only the first task.

**Follow-up.** A related design in a [Tehran medical book](savuj.md) passed the test on the fifteen less conspicuous signs, despite differences at two of the four landmarks. [Initials of the names](names.md), [the proposed quotation](an-am.md) and [the centre squares](centres.md) test different parts of the drawings. Only the order of certain graphic signs transfers cleanly here.
