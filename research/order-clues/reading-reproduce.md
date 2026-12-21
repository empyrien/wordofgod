# Repeating the open reading trial

[Results](reading.md) · [Protocol](reading-plan.md) · [Follow-up](joins-plan.md) · [Prior use of the corpus](reproduction.md)

Use the [pinned PI collection](https://github.com/portlandiator/PI_browser/tree/c6ce6b98de1e26023a5470980303ed132289d5c9/data/collection) and the Simple Clean text from [Tanzil](https://tanzil.net/download/), text with verse numbers separated by vertical bars. [The source parser](circle_text.py) checks the hash of the 6,236 verse lines. Run the following in this directory with Python 3.9.6 and NumPy 1.26.4. Use a new private output directory.

~~~sh
collection=/path/to/PI_browser/data/collection
simple=/path/to/simple.txt
out=$(mktemp -d)
python3 stage.py "$collection" "$out/original.tsv"
python3 commentary.py "$collection" "$out/commentary.tsv"
python3 read_verify.py "$out/original.tsv" "$out/commentary.tsv" "$simple"
~~~

The [replay](read_verify.py) checks small examples, rebuilds the scores and masked packets, compares file bytes, checks that every rating points to the prescribed words and recomputes rating counts. Assessments made by readers are observations. Only the materials and numerical summaries can be reproduced exactly. For private sheets use the paths above.

~~~sh
python3 read_packet.py "$out/original.tsv" "$out/commentary.tsv" read-scores.json explore read-scores.json "$out/one" "$out/first.json"
python3 read_packet.py "$out/original.tsv" "$out/commentary.tsv" read-repeat.json repeat read-scores.json "$out/two" "$out/second.json"
python3 read_joins.py "$out/original.tsv" "$out/commentary.tsv" "$simple" "$out/three" "$out/joins.json"
~~~

Give each new reader only a single page. Keep the local key and scores separate until all assessments are returned. Each page had two separate sessions with gpt-6.2-sol, low effort, without project context. The two readers of a page saw the same order. We asked for an independent reading of every item in order, allowing open edges, normalizing spelling and supplying no additional words. Give the score 0–3 from the [plan](reading-plan.md), a literal gloss with grammatical grounds, unresolved words and any recognizable source. The third packet specifically asked for any claim beyond praise. The glosses in the data are unedited AI responses. They can contain errors. Human readers should work independently of these results.

## How to check a particular reading

In [read_streams.py](read_streams.py), the function `all_docs` yields normalized paragraphs with the detached conjunction joined. Within a record, concatenate those paragraphs for word numbering, keeping the original boundaries to check markers. In a rating row, take the word at each listed one-based position **in the listed order**. SHA-256 of these words separated by a single space, UTF-8 without a newline, must equal `sequence`. Use `generate` in [read_screen.py](read_screen.py) to obtain all eligible windows, even those that never went to readers. Each window has a record, group, marker, positions, terms, continuation and comparisons. Its internal offsets begin at zero. The [coverage file](read-counts.json) counts 7,599 eligible Arabic or Persian region windows after excluding ambiguous-language regions and highly repetitive windows. [Repeat coverage](read-repeat.json) uses the identical rules. The summaries include a digest over all eligible positions, including mixed regions.

The language model uses [the previous calculation](../fragments/learn.py). For two words x,y let a and b count their occurrences on the left and right of a training pair. Let c count x followed by y, and N be the total number of training pairs. The contribution in bits is log₂((cN + 20b) / ((a + 20)b)), clipped between −6 and 6 and rounded to a millionth. If a or b is below five, it contributes zero. The ranking takes the sum across all joins, divided by their number. A zero can outrank a negative score despite being uninformative. The reports include support and observed pair counts.

The order control chooses a common permutation for all windows of the same length on a trial. It recomputes the maximum over the same eligible windows. It is a comparison with alternative orders of the extracted words. It does not simulate rewriting the underlying prayers. The ten shifts preserve spacing and move the words through the original passages. For the additional same-marker comparison the first two methods take alternate occurrences over thirteen positions where available. For first, last, middle the comparison moves both ends inward one word. These latter comparisons were implementation choices for the general matched alternative in the plan. A shift can be almost all repeated markers, so do not rely on this comparison alone.

| Evidence | Discovery | Repeat |
|---|---|---|
| All screen summaries and positions of winners | [scores](read-scores.json) | [scores](read-repeat.json) |
| Masked reader sheet hashes | [two sheets](read-packet.json) | [two sheets](read-repeat-packet.json) |
| Both readings of every item and position keys | [58 entries](read-ratings.json) | [52 entries](read-repeat-ratings.json) |

[Grammar alternatives and Qur’án comparison](read-joins.json) · [Nine additional paired readings](read-grammar.json) · [Source image hashes](reading-sources.json) · [Packet generator](read_packet.py) · [Rating aggregation](read_ratings.py) · [Alternative choices](read_joins.py) · [Grammar ratings](read_grammar.py)

The grammar comparison uses only training, discovery and related materials for its n-gram search. The study sources BB00038 and BB00342 and their family groups stay excluded. The separate check of Qur’án 59:23 uses all records after the second test is complete. Some n-grams can occur in several parts of the same long work. The 384 grammatical constructions are related in a direct way and should never be counted as 384 independent observations.
