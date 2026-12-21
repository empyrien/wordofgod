# Plan: what do the scribes' headings say above the tablets with no recipient?

Written on 21 December 2026, before any manuscript page was opened. Work and wording by a language model, Claude Opus 5.6. No person has checked it.

## The question

The catalogue of the Partial Inventory gives no recipient for 2,541 tablets of Bahá’u’lláh that have a typed text. 768 of them have a linked photograph in the Afnan Library's viewer. Scribes often wrote above a tablet who it was for. What do those headings say? The aim in the long run is all 768. This is the first batch.

## Earlier work

[Reading the recipient's name from the tablet](../recipient-clues/README.md) had two blind readers copy the headings at 34 places. 3 of 22 silent tablets had a heading that names someone. At the 12 controls, all 6 named headings shared a name with the catalogue. Its 22 silent tablets were chosen because the text calls someone by name, so they do not give the share for the rest. Its places are left out here, by catalogue number. Its instructions, name table and scoring functions are used again.

What is new: whole runs of pages in one volume, silent tablets not chosen by their words, and every tablet on the same pages as a control.

## What I had seen before writing this

- Base commit `442c7985`, source revision as pinned in [`snapshot.json`](../partial-inventory/snapshot.json).
- The number of linked and silent tablets in each volume, the page numbers and the shelfmarks.
- The results of the earlier study, including its headings. None of them is in the volume that comes first here.
- No page, no recipient and no title of any tablet in these volumes. The script writes recipients and titles to `key.json` and prints only counts.

## Volumes and pages

Counted from the catalogue, each tablet once per volume:

| Order | Volume | Linked | Silent | Pages with a silent tablet | Tablets on those pages |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | inba_v092-dark | 296 | 113 | 65 | 164 |
| 2 | inba_v071 | 265 | 77 | 65 | 97 |
| 3 | inba_v049 | 165 | 60 | 56 | 67 |
| 4 | inba_v051 | 613 | 61 | 54 | 92 |
| 5 | inba_v034 | 237 | 60 | 58 | 74 |
| 6 | inba_v036 | 223 | 58 | 47 | 76 |

- **Volumes** in this order, by silent tablets (inba_v051 and inba_v034 are ordered by their link counts, 62 and 60, after inba_v049 with 64).
- **Pages** of a volume in ascending order. Only pages with at least one silent tablet are opened. Every linked tablet on such a page is read, silent or not.
- **Stopping rule.** Stop at the end of the page on which the 100th silent tablet is reached, or after 110 page views, whichever comes first. One exception: if 15 or fewer silent tablets of the volume are left at that point, finish the volume within the 110 views. If the first volume is legible, the batch is therefore all 65 pages of it.
- **A page view** is one page opened in the browser. Zooming into a page already open is not a new view. Going back to a page is a new view.
- **Abandoning a volume.** If on 8 of its first 10 pages the headings or the opening words cannot be read, the volume is given up, its readings are kept and reported, and the next volume starts.

A batch from one volume shows the habits of one copyist or one compiler. It does not give the share for all 768.

## Reading

The rules of the [earlier instructions](../recipient-clues/reader-instructions.md) hold. For each place:

1. The kit gives the place number, the page and the first 14 words of the typed text. Names are hidden as ▢ in the same way as before. The kit does not say which places are silent.
2. Find the opening words on the page. If they are not there, look one page before and one page after, then stop and write **not found**.
3. **Heading:** what the scribe wrote above or directly before the beginning, or in the margin beside its first line, and that is not part of the text. An invocation such as «هو الله» belongs to the text. Copy it in the original script exactly as written. Mark a doubtful letter with ؟ after it and an illegible part with […]. Write **none** if there is nothing.
4. Never complete a name from what is expected. Zoom in on every heading that names someone.
5. Record the certainty (clear, likely, guess) and the class, before the key is opened:

| Class | Meaning |
| --- | --- |
| person | names or describes one or more people |
| letters | a person given only by separate letters, such as «ع ل» |
| group | a group or a town's believers |
| occasion | an event, a kind of text or a use, such as a prayer for the dead |
| other | anything else, such as a number or a remark on copying |
| none | no heading |

A heading is **naming** if its class is person, letters, group or occasion. If a heading has both a person and an occasion, the class is person.

A tablet is **illegible** if its opening is found but the space where the heading stands cannot be read.

The readings are saved in `readings.json` and committed before `key.json` is opened.

## Scoring, after the readings are committed

1. **Naming share.** Naming headings among the tablets found, for silent tablets and for controls.
2. **Agreement at controls.**
   - *By program:* the heading and the catalogue's Recipient field share a name of the [name table](../recipient-names/names.json), with the functions `tokens` and `names` of [`check.py`](../recipient-clues/check.py) and `recipient` of [`common.py`](../recipient-names/common.py). Counted among controls where both give at least one name. For comparison the catalogue's names are dealt out again at random among the same controls, 10,000 times, seed 20261221.
   - *By reading:* I compare each naming control heading with the full Recipient field and write **same**, **partly** (a shorter or longer form, a title or letters that fit), **different** or **cannot compare**. This is done with the key open and is marked as such.
3. **Silent against control.** The difference in the naming share. The labels silent and control are shuffled within each page, 10,000 times, same seed. One test, two-sided.

## Predictions

1. Fewer than one in four silent tablets has a naming heading.
2. At least half of the controls have one.
3. By program, at least four in five comparable controls share a name with the catalogue. With fewer than five comparable controls this is too few to judge.

If prediction 3 fails, the headings of the silent tablets in this volume are not a safe guide to a recipient, and the report must say so.

## What this cannot show

One language model reads each page once. A name in a heading says who the scribe believed the tablet was for. It does not identify the person among others of the same name. A second blind reader is needed for every naming heading: `kit-2.json` will hold those places and as many others, shuffled, without any reading.

Later changes go in dated addenda below. Nothing above is rewritten.

## Addendum, 21 December 2026, after 67 of the 164 places, before the key was opened

- **Finding the place by the leaf number.** INBA 92 photographs two manuscript leaves on each scan, and each leaf has its number written above it. The catalogue's shelfmark gives the same number: INBA92:127a is the first text on leaf 127. The linked scan holds that leaf or is one short of it up to leaf 146. From about leaf 176 the links are two scans too high. I therefore go to the scan with the leaf number of the shelfmark. If the opening is not there, I look one scan before and one after it, as planned.
- **Heading that the typed copy also has.** A few typed texts begin with a line about the person, such as «للّتی نسبت الی ابابصیر». By the rule above that is part of the text. If the manuscript has it, I copy it, give it a class and mark it `in_typed`. The results give the count with and without these.
- **Blank space.** In at least two places the scribe left a line empty above the text. This is recorded in the note. It counts as **none**.
- **End marks.** The number ۱۵۲ after the last word of many prayers belongs to the prayer before and is not a heading. The end of a long word that the scribe wrote above the end of the first line is not a heading either.
- **Text that begins at the top of a scan.** The end of the scan before is looked at only if the text begins without an invocation.

## Second addendum, 21 December 2026, after all places were read, before the key was opened

- **A second shift in the links.** From leaf 311 on the linked scan is four too high. The scan is (leaf − 1) ÷ 2, rounded down. The number written on the leaf was read on every scan used, so this changes no reading.
- **Doubtful headings.** Seven of the views went back to a page to zoom in on a heading or a margin sign, or on the space where the typed copy has a line about the person. The marks were read before the key was opened.
- **The leaves are cut out.** A thin line around the writing shows that the leaves were cut close to the text and mounted before they were photographed. In a few places the cut leaves a tab around a margin sign. A note farther out in the margin could be lost without trace.
- **Three typed texts begin with a line about the person that this manuscript lacks:** 092-052, 092-141 and 092-149. So no heading is marked `in_typed`. The key may show who they are for, but they count as **none**.

## Third addendum, 21 December 2026: the second reader of this batch

A second instance of the same language model read the 23 places of `kit-2.json` without the first readings, the key or this study's other files. Its readings are in [`reader-2.json`](reader-2.json).

**A leak.** The kit was committed under the title “Make the second reader's kit larger: 3 places with a heading and 20 without” (`af041644`). The reader was shown recent commit titles at the start and reported that it had seen this one. So it knew how many places had a heading, but not which ones. The agreement is weaker evidence than a fully blind reading. For the second batch no title says how many there are.
