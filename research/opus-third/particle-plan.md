# Three clauses and one possible omission

For BB00038 ¶42, this is a **reading of a known image**. I have seen the indexed text and the [photograph, Princeton 3, image 203, left](https://iiif-cloud.princeton.edu/iiif/2/65%2F63%2Fd8%2F6563d8f04cd34b7fa1c64c433d57de44%2Fintermediate_file/full/full/0/default.jpg). The repeated clauses suggest a possible missing ما in the middle of the transcription. I think I see it on this leaf. Checking this is separate from checking the order of three stems. The latter test admits the two spellings and has to work elsewhere.

| Detail | Position on left page | Proposed letters | Read against |
|---|---|---|---|
| B1 | Middle clause | كل ما وصفتك | كل وصفتك in the index |
| B2 | First clause | كل ما ذكرتك | ذكرك without ت |
| B3 | Last clause | كل ما عرفك | عرفتك with ت |
| A1 | Four lines above | كل عبادك | added ما |
| A2 | Three lines above | كل شيء after من | added ما |
| A3 | Two lines above | كل شيء before ان | added ما |

Use the same [procedure](question-plan.md), 24 new Opus 5.6 sessions. Two separate fragments in each, a B and one A from the same hand. Nobody gets two B details. There are four narrow and four wider exposures for each, with no answer choices. Preserve every first response and any unreadable detail. Use the project's letter folding with final ء optional in شيء and allow attached conjunctions. For this comparison ignore spacing. The primary outcome is a visible كلما or كل ما at each B position. Require 3/4 at **each** width and no more than 1/4 false appearances at **each** width in each A detail. Require 3/4 reads of each A phrase at each width for a clear comparison. Report the whole clauses independently at the same threshold, and report whether ت appears in the last two words under comparison. An uncertain reply does not get a second attempt. These readers share one model and the strips of any single detail share an image. This cannot settle the identity of a speaker, priority of a manuscript or intent.

```sh
python3 -B particle.py PLATES NEW_ROOT NEW_MANIFEST.json
python3 -B particle_scores.py trial/particle NEW.json
```
