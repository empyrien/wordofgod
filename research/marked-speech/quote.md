# Where does set-apart text begin and end?

**No answer yet.** The rules and `frame.py` are written, but nothing has been run. RAW and `format.csv` were not in this folder, so the input layout follows the written description. There are no corpus findings here.

## Question

Does **قل** or **فقل** ("say", "then say") mark the start of text that also survives on its own? If so, does any word mark the end equally well?

**What is known.** One example, reported to me and not checked: about 120 words after قل in one of BB00554 and BH00011 match the other. It suggested the question, so it cannot help answer it. The script reports it separately and leaves it out of every test, along with any copies it can link to it.

**What is only analogy.** Modern quotation marks come in pairs. That is no reason to expect a closing word here. A set-apart prayer may simply end on a familiar phrase, or have no marker at all.

## The idea: let the other copy show the edge

If we look for speech by looking for قل, we will find that قل marks speech. So the edge has to come from somewhere else.

1. Find a passage in one work (the **host**) that also appears in a record from another family (the **witness**).
2. See where the *witness* begins or ends. That gives the edge in the host, with no cue consulted.
3. Hold the word on one side of the edge fixed and test the word on the other side.

An invented example:

| Host | Witness | Edge |
|---|---|---|
| … فاعرف ذلك قل ‖ يا رب افتح لي بابا … | يا رب افتح لي بابا … | before يا |

The comparison is with other places in the same host where يا occurs. Is قل before it more often at the edge than elsewhere? For endings, everything is mirrored.

The script also counts whether قل **stays** in the host or **travels** with the passage. If the separate copy itself begins with قل, the word belongs to the text and is not a frame around it.

## Rules fixed in advance

These are judgements. None was fitted to data.

| Rule | Value |
|---|---|
| Works | Báb (BB) and Bahá'u'lláh (BH). 'Abdu'l-Bahá's texts count only towards how common a phrase is |
| Passage | At least 15 matched words, found from 5 consecutive equal words near the edge |
| Near copy | Up to two words may differ at a time if the texts then agree again. The first two words at the edge must match |
| Formula | A 5-word run in more than 12 families, or at more than 60 places, locates nothing |
| Edge of the witness | Start or end of a record or paragraph. A heading of up to 12 words, or an opening بسم الله phrase of four words, may come first |
| Not an edge | The two texts also share wording within 60 words outside it, or the host begins or ends there too |
| Version, not quotation | The passage fills more than half the host |
| Copies | All linked copies of a passage count once. The one used is chosen without looking at the cue |
| Comparison places | The 3 nearest in the same work with the same held word, the same paragraph position and the same language on each side, away from known shared text |
| Persian | 2 or more common Persian words among the nearest 10. The approximate `lang` label is not used |

## Four deciding tests

Each uses a threshold of .05/4 = .0125.

| Test | Compared with |
|---|---|
| قل or فقل before an opening | Three other places in the host with the same first word |
| A start at or just after قل or فقل | A start at or just after a nearby non-speech transition, such as ثم, فلما, كذلك or لكن, in the same host |
| The word **after** an ending | Three other places with the same last word |
| The **last word** of the passage | Three other places followed by the same word |

The closing words are not chosen by me. They are learned from other works and then tested.

**Out of sample.** Host families are divided by `split`. Each fifth is scored with weights learned from the other four. A test host never appears in the fitting, either as host or as witness.

**Score.** Choosing the edge from four places is worth at most 2 bits. Guessing scores 0, and misleading cues score below 0. Each host family counts once. Probabilities for the first, third and fourth tests come from 399 runs in which the edge changes places with its comparisons and the weights are learned again. The second uses a sign test over families.

**Equally informative** means that the 97.5% interval for closing minus opening lies wholly within ±0.2 bits. It is calculated only if the opening cue passes. A failure to find a difference is not equality.

**No data.** Any test with fewer than 8 host families says `NO_DATA` and gives no score. For the second test, only families where the two kinds of word differ count towards the 8. A fit needs at least 20 edges.

## Reading the result

Check these in `frame.json` first:

1. `usable` is true. This covers a small invented case worked out by hand and any malformed records.
2. The known example has `found: true` with roughly 120 words, and `cue_just_before` is true in one record. If not, the matching or the spelling needs attention before anything else is read.
3. `words_unknown` is a small share of `words`.

| Result | What may be said |
|---|---|
| `NO_DATA` | Too few independent examples. Nothing about the cue |
| `NOT_SHOWN` | No reliable advantage under these rules |
| First test passes, second does not | قل is commoner at known openings, but finding قل does not locate one better than an ordinary transition does |
| First two pass | قل helps to locate openings in these works |
| A closing test passes | The learned words in `cues.csv` carry information about endings. Compare the interval before saying "equally" |
| Only the last-word test passes | Passages end in characteristic words. That is a feature of the text, not a frame around it |

Then look at the described rows in `measures.csv`. They have no probabilities and cannot rescue a failed test.

- **Exact and near copies**, and a **strict** set: the edge of a whole record, 40 or more words, no more than 4 families.
- **Within a host paragraph** and **at a paragraph break**. A break already shows the edge, but it may be an editor's.
- **Language changes** at the edge, or not. If the bits come only from changes, the language is doing the work.
- **Fitted on one author, tested on the other.**
- **Linked families** counted once, and fitting that shares **no witness family** with the test.

`frame.json` also gives the second test for other speech words (قال, يقول, قوله and similar). If they do as well, the result concerns speech words in general.

## Ask readers too

The comparison places are not proven to be non-speech. They are only places where no separate copy was found. `reading.tsv` mixes edges with comparison places, unlabelled and in the original spelling. Two readers should each mark whether set-apart speech begins or ends at ‖, and name any quotation they recognize. Open `reading-key.csv` only after both are finished. A word in [brackets] is the search spelling, used where the written row did not line up.

## Other explanations

- **The extractor followed the cue.** Someone making a separate copy may have cut the text just after قل *because* of قل. The edge is then real, but it is not independent of the word.
- **A third source.** Both works may quote scripture, a tradition or a known prayer. None of these is in the corpus. "Set apart" does not mean "composed separately".
- **Direction.** A match does not show which text came first or who used whom.
- **Paragraphs** may be modern. The strict set uses record edges for this reason.

## Limits

- Paraphrase, passages under 15 words and very popular prayers (more than 12 families) are missed.
- Speech with no surviving separate copy is invisible. The result describes portable passages, not all speech.
- وقل does not count as the cue. Forms with other attached letters do not either.
- Only one word on each side is tested. A closing sign spread over a phrase, or a change of address from God to the reader, would be missed.
- An edge with fewer than three matching places in its host is not scored. The number is reported.
- All five splits are used, so a rule revised after seeing the result needs new material.
- [Series 263](../landscape/map.md) found shared vocabulary near quotation edges in seven of ten panels, but no reliable direction for single words. That study is not in this folder, so I could not check for overlap.

## Running it

`python3 -B frame.py RAW OUT`

It will not overwrite its own earlier output. Time and memory have not been measured.

| File | Contents |
|---|---|
| `frame.json` | Answers, checks, counts, settings and input hashes |
| `measures.csv` | Every score, by test and sample |
| `edges.csv` | Each passage edge once, with positions in both works and no source words |
| `cues.csv` | Learned words, from all scored places together. For reading only, since the test uses held-out weights |
| `reading.tsv`, `reading-key.csv` | The packet for readers and its key |
