# Does the Báb’s calendar predict the wording of Rashḥ-i-‘Amá?

The proposed alignment needs nineteen positions. The official Persian *Call of the Divine Beloved* numbers twenty couplets. The *Additional Tablets* edition likewise has forty hemistichs. We kept all twenty and marked the official text ineligible. Lambden documents variation in published and manuscript versions. [Official Persian text, couplets 1–20](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/call-divine-beloved/3) · [Lambden’s edition history](https://hurqalya.ucmerced.edu/node/79)

For a separate exploratory check, we applied the same rules to the nineteen numbered couplets transcribed on Lambden’s manuscript-study page. He describes that transcription as a work in progress. We scored the displayed Persian text, including its spellings, and did not use it as a certified diplomatic transcription of the pictured manuscript. [Nineteen-couplet text](https://hurqalya.ucmerced.edu/node/392/) · [Original protocol](protocol.md)

* **Month names.** None of the nineteen couplets contains the name assigned to its position. Bahá occurs in couplets 8 and 18, and ‘Alá in 11. The proposed positions for those names are 1 and 19. A constructed list in month order scored 19/19.
* **Vocabulary changes.** The Báb’s month groups predict boundaries after 3, 7 and 13. Of 816 possible sets of three boundaries, 226 had at least as large a change in the words shared by neighboring couplets. The one-sided comparison gives *p* = .277, or .554 after adjusting for both tests.

These tests found no support for this use of the calendar as a key to the poem. The vocabulary test measures repeated words. It does not score literary or spiritual meaning. The Báb’s calendar scheme and the existence of textual variants were documented before this study. [Persian Bayán V.3 in Browne](https://bahai-library.com/browne_abdul-baha_travellers_narrative&chapter=27) · [Mihrshahi’s study of the four groups](https://bahai-library.com/pdf/m/mihrshahi_wondrous_new_day.pdf#page=65)

To reproduce, copy the Persian hemistichs for entries [1] through [19] on Lambden’s linked page into a UTF-8 file, one hemistich per line. Omit translations and headings. The normalized word-set checksum in the results verifies the input despite differences in whitespace. Download the official original-language *Additional Tablets* XHTML to check the edition count. [Results](results.json) · [Official XHTML](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/additional-tablets-bahaullah.xhtml)

```sh
python3 research/calendar-poem/check.py additional-tablets-bahaullah.xhtml hemistichs.txt calendar-results.json
```
