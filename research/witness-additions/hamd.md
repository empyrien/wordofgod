# A missing explanation of the first letter

In the [Báb’s commentary on al-Ḥamd, BB00032 ¶20](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=20&lang=original), the words **فلك العماء** run directly into **عن ساحة قدسها**. The [catalogue](https://bahai-library.com/inventory/BB00032/) lists several manuscript sources. At this point two of them contain a substantial discussion. Here is how to find it.

| Read in this order | Where to look |
|---|---|
| Check the discontinuity | In [INBA 14, PDF 8](https://www.datocms-assets.com/74307/1659038144-inba_v014.pdf#page=8) the spread is pp. 13–14. Advance one frame and see pp. 13–14 again. Advance once more to pp. 17–18. The sequence of images skips pp. 15–16. This does not say what is in the physical volume. |
| Find the missing passage | In [INBA 69, pp. 129–131](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=131), begin p. 129 line 14 and continue to p. 131 line 15. Compare **على شجرة الطوبى** just after the first boundary and **قد انقطعت الإشارات** just before the second. The typed companion appears to transpose letters in the last verb. |
| Check it in a different hand | Berlin, [Ms. or. oct. 3655](https://digital.staatsbibliothek-berlin.de/werkansicht/?PPN=PPN1737970457), [64r line 15](https://content.staatsbibliothek-berlin.de/dc/1737970457-0131/full/full/0/default.jpg) → [64v](https://content.staatsbibliothek-berlin.de/dc/1737970457-0132/full/full/0/default.jpg) → [65r line 11](https://content.staatsbibliothek-berlin.de/dc/1737970457-0133/full/full/0/default.jpg). Count lines of the main text from the top. The relationship between exemplars is unknown. |

## What the longer text explains

The Báb describes the Qurʾān as contained in al-Ḥamd and al-Ḥamd in the basmala. He says the basmala has pillars. One pertains to an unseen alif. Compare [Berlin 64v, lines 8–17](https://content.staatsbibliothek-berlin.de/dc/1737970457-0132/full/full/0/default.jpg) with [INBA 69, p. 130 lines 10–16 and p. 131 lines 1–3](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=132).

> لا يدخل في العدد مع أنه أول العدد

*It does not enter into number, although it is the first of number.* Working gloss. The parallel immediately following plays on **العدد** and **المدد**. The discussion concerns more than arithmetic. It gives a subject for the recurring **ركن منها** (“a pillar of it”) in [¶22](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=22&lang=original).

Two readers independently checked the image readings in addition to the investigator. The words here appear to be **بين الألف والسين** (“between alif and sīn”) in both hands. Retain the difficulty. Compare the familiar *bāʾ* and *sīn* in the later [¶25](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=25&lang=original) and [Stephen Lambden’s discussion](https://hurqalya.ucmerced.edu/node/3971). The distinction between reckoning from the Point and from the name is explicit later in [¶61](../third-word/README.md). The [test on other writings](series.md) produced a direct counterexample to always skipping the unseen alif.

## Two other joins in this same text

The companion of volume 14 and the searchable reading agree on all three short forms. These are three observations of a related textual problem. They need not have three independent causes.

| Passage | Evidence | What the check can establish |
|---|---|---|
| [¶15](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=15&lang=original) | After **ظهوراته** and before **وما كان الله ليذر الناس**. [INBA 14, pp. 11–12](https://www.datocms-assets.com/74307/1659038144-inba_v014.pdf#page=7) are visible. The typed file jumps from p. 10 to p. 13. Compare [69, pp. 125–127](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=127) and Berlin [128](https://content.staatsbibliothek-berlin.de/dc/1737970457-0128/full/full/0/default.jpg), [129](https://content.staatsbibliothek-berlin.de/dc/1737970457-0129/full/full/0/default.jpg), [130](https://content.staatsbibliothek-berlin.de/dc/1737970457-0130/full/full/0/default.jpg). | The transition from testimony to an answer, including a reference to a pure leaf, survives. The inventory description itself quotes part. No identification of the person is assumed. This was found on follow-up. Repeated language in the same volume excluded it from the primary screen. |
| [¶¶50–51](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=50&lang=original) | The longer sequence asks for a gift, then for forgiveness for one who has made no plea of his own, then for the speaker’s repentance. [69, p. 143](https://www.datocms-assets.com/74307/1665095314-inba_v069.pdf#page=145) and [Berlin 70r, lines 14–16](https://content.staatsbibliothek-berlin.de/dc/1737970457-0143/full/full/0/default.jpg) include **واغفر اللهم**. [14, p. 27 at the foot on the right](https://www.datocms-assets.com/74307/1659038144-inba_v014.pdf#page=15) goes straight to the last request. | [Forecast](third-gap-plan.md) after seeing the longer typed 69. Both longer readings confirmed in the images. The forecast for handwritten 14 failed. The parallel endings **له إلا أنت** provide a possible occasion for a copying skip. Intent and direction of change remain open. |

## Audit

[Three intervals](number/seams.csv) can be regenerated with [hamd.py](hamd.py). PI references are paragraph numbers. Companion paragraphs and words start at zero, with an exclusive right endpoint. At ¶20 two cuts are equally cheap in the letter alignment. Its common core has 404 words. Taking the full words between the cited boundaries gives **405** tokens under the companion’s spacing. The other intervals contain **424** and **15** tokens. These quantities measure a digital witness, not the author's count. Separately spaced conjunctions matter. The last interval begins *after* the first conjunction and ends *after* the second. The images establish readings, not token totals.

Nothing here establishes priority, authorship of every addition, or a shared exemplar. The online [Partial Inventory](https://github.com/portlandiator/PI_browser) is a finding aid. A passage absent in one searchable version can have been familiar to readers of another copy all along.
