# Does the first question differ from its partners?

A transcription check of three photographed places for the [copy study](praise-plates-plan.md). I have read all the details and the PI. The conjecture at B1 was prompted by the four following clauses and differs from the index. This tests whether the marks are independently readable. It **cannot** establish the original spelling.

| Princeton 30 | Target B | Comparison A |
|---|---|---|
| 1. [Image 237](https://iiif-cloud.princeton.edu/iiif/2/ca%2F11%2F4d%2Fca114d8de130434d8462f1905a5cc7e0%2Fintermediate_file/full/full/0/default.jpg), left, lines 3–4, V.6 | افلا or ا فلا before تسبحون, against انا in PI. I see a speck below and broken strokes. | افلا before توحدون, one line below |
| 2. [Image 313](https://iiif-cloud.princeton.edu/iiif/2/ad%2F9d%2F39%2Fad9d394bf8234cb3b4b5c20864fa95ac%2Fintermediate_file/full/full/0/default.jpg), left, after three replies, VI.11 | لتكبرون as in the index. It may lack ل or have ه at the end. | انا later on the same line |
| 3. [Image 135](https://iiif-cloud.princeton.edu/iiif/2/d8%2F15%2F83%2Fd815833c812842cf8544148f5b1424fb%2Fintermediate_file/full/full/0/default.jpg), left, III.19 | تعظمون at the end of the long clause | يبعثكم a line above |

Use 24 separate Opus 5.6 readers in three groups with the same instructions, random-looking file names, nearest-neighbour enlargement and procedure as [the earlier check](quality-plan.md). Two details per reader, target and comparison from **different** pages, one view per place, no identification, choices, English sense or expected parallelism. No tools except reading the assigned images. Each detail has four narrow readings and four with a few adjacent words. A wider reading may depend on context. Do not confuse repeated sessions with independent experts.

Keep all first replies. Apply the project normalization, fold ة to ه, attach an isolated conjunction and allow an initial و. Require the exact word, allowing only ا فلا as a second spacing of افلا. Keep انا as a rival. For B2 also record تكبرون and each of the two forms with ه separately in the replies. No substitution, counting from the alternatives field or credit from another question on the page. Three of four at both widths of the target **and** its comparison are needed to report local readability. A missing or malformed first response counts against its condition. Check if another detail on the same line or at a cropped edge could have produced a match. No claim about dating, relationships between witnesses or a remarkable number of words.

```sh
python3 -B question.py PLATES NEW_ROOT NEW_MANIFEST.json
python3 -B question_scores.py trial/question NEW.json
```
