# Plan for the second batch: which volumes have headings, and what do they say?

Written on 21 December 2026, before any page of this batch was opened. Work and wording by a language model, Claude Opus 5.6. No person has checked it.

## Why a second batch

The [first batch](README.md) read one whole volume, INBA 92. It found a naming heading over 1 of 112 tablets with no recipient in the catalogue, and over only 2 of 51 with a known one. That volume hardly has headings at all. So this batch first tests each volume on a few tablets whose recipient is known, and then reads only volumes where the scribe did write headings.

## What I had seen before writing this

- The plan, report, readings and scripts of the first batch, and the reader's instructions of the [earlier study](../recipient-clues/README.md). That study found headings over controls in INBA 15, 23, 36, 42 and 51.
- For each volume: how many silent and known tablets are linked, on how many pages, and some shelfmarks. The pilot list was drawn by [`places2.py`](places2.py) before this was committed. I have seen its counts and the six places of INBA 71, not the names of any recipient.
- No page of these volumes, and no key.

"Silent" means that the catalogue gives no recipient. "Known" means that it gives one.

## Step 1: the pilot

- **Volumes.** Every volume with at least 15 silent linked tablets that have not been read. Those read in the first batch or in the earlier study do not count. This gives 21 volumes: INBA 71, 34, 51, 73, 36, 19, 38, 23, 32, 41, 48, 49, 35, 65, 15, 26, 61, 30, 84, 27 and 18, in this order, from 67 silent tablets down to 15.
- **Tablets.** Six known tablets in each, drawn with the fixed seed 20261221: two on each of three pages. Pages with at least two known tablets and a silent one come first, then other pages with two known tablets, then pages with one. Within each group the order is random.
- **Left out of the draw:** shelfmarks that end in x. I take the x to mark an excerpt, which has no heading of its own. The repository does not explain it.
- **What is recorded.** For each pilot tablet, only whether it has a heading that names someone: yes, no or not found. "Names someone" means the class person, letters or group.
- **Pages with a silent tablet** are read in full while they are open, by the rules of step 2, so that they need not be opened twice. These readings count whatever becomes of the volume, and are reported by volume.
- **Dropping early.** If none of the first four tablets (the first two pages) has such a heading, the volume is dropped.
- **Pilot share.** Yes among those found.

## Step 2: reading the chosen volumes

- **Which volumes.** Those with a pilot share of at least one in three. The highest share comes first. If shares are equal, the volume with more unread silent tablets comes first.
- **Which places.** Every unread silent tablet on its linked page, in the order of the pages, and every unread known tablet linked on the same pages. A tablet is read once in this batch, in the first volume where it comes up. Tablets of the first batch and of the earlier study are skipped.
- **Stopping rule.** Stop at the end of the page on which the 150th silent tablet of this batch is reached, or at 220 page views with the pilot, whichever comes first. The volume being read at that point stays unfinished, and the report says up to which page it was read.
- **A page view** is one scan opened. The viewer page and the picture of the same scan, one after the other, are one view. Zooming is not a new view. Going back to a scan is a new view.

## Reading

As in the [first plan](plan.md), with its addenda:

1. The kit gives the place, the link, the shelfmark and the first 14 words of the typed text, with names hidden. For step 2 it does not say which places are silent.
2. Go to the linked scan. If the opening is not there, use the leaf number in the shelfmark, or else look one scan before and one after. Then stop and write **not found**.
3. Copy the heading in the original script, exactly as written, with ؟ after a doubtful letter and […] for an illegible part. An invocation such as «هو الله» belongs to the text. Never complete a name from what is expected.
4. Give the class (person, letters, group, occasion, other, none) and the certainty (clear, likely, guess). A heading is **naming** if its class is person, letters, group or occasion.
5. A heading that the typed copy also has is marked `in_typed`.
6. If a text begins at the top of a scan, the end of the scan before is looked at only if the text begins without an invocation, or if the volume often puts headings at the foot of a page.

All readings are saved in `readings-2.json` and committed before `key-2.json` is opened. The catalogue's recipients and titles are written to that file by the script and are not printed.

## Scoring, after the readings are committed

1. **Naming share** for silent tablets and for controls, together and by volume, with 95% intervals (Wilson). Pilot tablets are a separate line, because the volumes were chosen by them.
2. **Agreement at controls**, as in the first batch: by program with the name table, against the names dealt out again at random (10,000 rounds, seed 20261221), and by my own reading with the key open (same, partly, different, cannot compare).
3. **How good is a heading as evidence?** Agreement is the number of controls with *same* or *partly* among those with *same*, *partly* or *different*, with an exact 95% interval. The lower end of that interval is what I will claim for a heading over a silent tablet, with one warning: the catalogue may have taken some recipients from these very headings. Agreement then shows that I read the heading rightly and that it belongs to this tablet. It does not show independently that the scribe was right.
4. **Silent against control.** The difference in the naming share, with the labels shuffled within each page, 10,000 rounds, same seed, two-sided. One test.
5. **The rest of the 768.** For each unread silent tablet, take the best of its linked volumes. If the volume was read in step 2, use the share of naming headings found over its silent tablets. If not, use its pilot share times the ratio of silent to control shares found in step 2. INBA 92 and dropped volumes with a pilot share of zero count as zero. The sum is a rough estimate, not a forecast with a margin.

## Predictions

1. At least 7 of the 21 volumes reach a pilot share of one in three.
2. In step 2, fewer than one in four silent tablets has a naming heading, but at least one in twenty.
3. At least half of the controls in step 2 that were not in the pilot have one.
4. By program, at least four in five comparable controls share a name with the catalogue.
5. The naming share is lower for silent tablets than for controls, with p below 0.05.

If prediction 4 fails, headings over silent tablets are not a safe guide to the recipient, and the report must say so.

## The second blind reader

`kit-3.json` will hold every silent place of this batch with a naming heading (at most 40, by a seeded draw if there are more) and as many silent or control places without one, shuffled. It shows no reading, class or catalogue number, and links the scan where the place was found. The key goes to `kit-3-key.json`.

## What this cannot show

One language model reads each page once. A name in a heading says who the scribe believed the tablet was for. It does not tell which of several people of that name is meant. The volumes are chosen because they have headings, so their share is not the share of the 768.

Later changes go in dated addenda below. Nothing above is rewritten.

## Addendum, 21 December 2026, after the pilot, before the key was opened

**Result of the pilot.** Share of the pilot tablets found with a heading that names someone:

| Volume | Yes | Found | Volume | Yes | Found |
|---|---|---|---|---|---|
| INBA 19 | 5 | 6 | INBA 34 | 0 | 4 |
| INBA 18 | 5 | 6 | INBA 51 | 0 | 4 |
| INBA 36 | 4 | 6 | INBA 73 | 0 | 4 |
| INBA 32 | 4 | 6 | INBA 41 | 0 | 4 |
| INBA 15 | 4 | 6 | INBA 48 | 0 | 4 |
| INBA 26 | 4 | 6 | INBA 49 | 0 | 4 |
| INBA 71 | 3 | 6 | INBA 35 | 0 | 4 |
| INBA 23 | 3 | 6 | INBA 65 | 0 | 4 |
| INBA 84 | 3 | 6 | INBA 61 | 0 | 4 |
| INBA 27 | 3 | 6 | INBA 30 | 0 | 4 |
| INBA 38 | 1 | 6 | | | |

Ten volumes were dropped early. INBA 38 stays below one in three. The order of reading is INBA 19, 18, 36, 32, 15, 26, 71, 23, 84, 27. INBA 15 and 26 are equal in both numbers, so the order of the list above decides.

**Finding the page.**

- Most of these volumes show two leaves on each scan. The places are found by the leaf number, as in the first batch, so one linked page can need two scans.
- A page view is a scan whose picture was looked at. The viewer page of each volume was opened once to read the address of its pictures. That is not counted.
- INBA 34 has 342 leaves on half as many scans. A link to a later page opens the last scan.

**What counts as a heading.**

- In INBA 71, 38 and 84 the scribe often puts the name into a gap in the last line of the text before. This counts as the heading of the text that follows.
- In INBA 36 a heading can be split by the invocation, one half on each side. It is copied with … in the middle.
- «توقیع» (epistle) stands in the margin beside every text seen in INBA 73, and running numbers stand over the texts of INBA 51. Both are **other**.
- «۱۵۲» after a prayer and «مقابله شد» (collated) belong to the text before and are not headings.
- A remark that a deposit arrived, or that the original is in a certain hand, is **other**.

**Pilot tablets on a page without a silent tablet.** The plan asks only for yes or no. The heading was copied all the same where it could be read.

**Two flaws in the script.**

- The draw was to leave out shelfmarks with an x. It missed those with a line number before the x, such as INBA30:117.09x. Two were drawn. One, INBA49:218b.12x, was read and is one of the four that INBA 49 was dropped by. The other was not reached.
- Pilot places that were never opened, because their volume was dropped, would have been skipped in step 2 as if they had been read. [`places2.py`](places2.py) now lets them come up again in another volume.

## Second addendum, 21 December 2026, after the last reading, before the key was opened

**Where the reading stopped.** The list of step 2 was read in full for INBA 19 and INBA 18, and for INBA 36 up to the page linked as 454. The 150th silent tablet of this batch is on that page, so the plan's stopping rule applies. The four places on the last pages of INBA 36 were not read. INBA 32, 15, 26, 71, 23, 84 and 27 were not read beyond their pilot pages. INBA 32 and 26 have no places of their own in the list, because all their unread silent tablets come up in an earlier volume. 200 page views were used, over 189 different scans.

**How some headings were copied and classed.**

- «۹۶۶» stands for بهآء اللّه: ۹ is the number of بهآء and ۶۶ the number of اللّه. «بهآء ۶۶» is used too. Both are copied as numbers.
- A letter alone, such as «ط» or «ش», probably stands for a town. A place alone, such as «کرند», is the same. Both are **other**, because they name nobody.
- At one place the scribe wrote a heading for a person and left the name blank. This is **other**. At another, only the end of the name stands there. This is **person**.
- Notes in the margin that the original is in the hand of Bahá'u'lláh, of 'Abdu'l-Bahá or of the secretary are **other**. If there is a heading as well, the note is only mentioned.
- In INBA 36 some lines above a text say when or on what journey it was written. These are **occasion**. One says to whom or to what place the text was written, but the word is doubtful, so it is **other**.
- A few doubtful headings of INBA 36 and one of INBA 19 were opened a second time as larger pictures. These are counted as new page views. The first readings of two pilot headings, in INBA 19 and INBA 15, were corrected in the way they copy the numbers. Their class did not change.

**Finding the page.**

- INBA 19: links to leaves after 400 are up to three scans too high. Scans 10 and 11 show the same two leaves.
- INBA 36: the leaves between about 432 and 446 are out of order. Leaf 437 is on scan 444 and leaf 440 on scan 435.
- One text of INBA 19 and one excerpt could not be found.

**The volumes repeat each other.** INBA 15 and INBA 26 hold some of the same texts one after the other with the same headings, and so do INBA 19 and INBA 32. Two volumes with the same heading are therefore not two independent witnesses.

**A slip in the pilot.** For INBA 30 I listed which of the places were pilot places when I decided to drop it. All its pages had been looked at by then, except two scans.

## Third addendum, 21 December 2026: the second reader of this batch

A second instance of the same language model read the 18 places of `kit-3.json` without the first readings, the key or this study's other files. It was not told how many places had a heading. It said that the commit titles it was shown at the start told it nothing about them. Its readings are in [`reader-3.json`](reader-3.json).

**Afterwards, and not blind:** the headings of BH01251 and BH02605 were looked at a third time on the enlarged page, with both readings known, because they give an occasion and the catalogue has no closer date for either tablet than “1290 or earlier”. No reading, class or count was changed.
