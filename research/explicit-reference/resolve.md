# Does either Tablet send its reader to the other?

**No answer yet.** This is a design and a script. Nothing has been run. RAW and `format.csv` were not in the folder, so the script follows the written description of the files. I have not seen either full text or any manuscript page.

| | A | B |
|---|---|---|
| Catalogue ID, as supplied | BH00085 | BH00018 |
| Persian Additional Tablets | BRL_DA#210 | BRL_DA#221 |
| *Ishraqat*, starting page | 85 | 2 |
| Heading | هو الظاهر الباهر المبین العلیم الخبیر | هو الظاهر الناطق المقتدر العلیم الحکیم |
| First words | یک تجلی از تجلیات اسم کریم | الحمد لله الذی اظهر بسلطانه ما اراد |
| Date, as supplied | about 1889 | about 1889 |

The IDs are matched to the openings in the order given. The script checks this.

## What the question itself already shows

These points use only the words and references above. Translations are mine.

1. **Neither opening needs an earlier text.** A begins "one effulgence of the effulgences of the name Karím". It introduces something and does not point back. B begins "Praise be to God, who by His sovereignty made manifest what He willed", which is a complete clause. The هو in each heading is a usual way to name God, not a loose pronoun.
2. **The headings are alike, not identical.** Words 1, 2 and 5 of six agree. If a manuscript gives both "the same rubric", we need to know whether that means these headings or a separate label by the copyist.
3. **The published orders disagree.** The collection has A before B, with ten item numbers between them. The book has B before A. At least one order is therefore an editor's or copyist's, and neither can be used as evidence of direction.
4. **The shared approximate date gives no order.**

This weighs a little against a sentence running from one into the other. It says nothing about whether one mentions the other further in.

## Five claims to keep apart

| Claim | What would show it | What it would not show |
|---|---|---|
| They were copied together | Neighbouring places in a codex | That the author paired them |
| They were paired by someone | A label covering both, in a known hand | That the author did so, unless the label is his |
| One refers to the other | Words about another writing that fit this one and no rival | An order of reading |
| They are one continuous text | An unfinished sentence completed by the other, with no leaf missing | That other copies are wrong |
| They are to be read in order | An instruction saying so | The order of composition |

A shared phrase shows none of these. It is a place to look.

There is an example of what explicit words can look like. [plan.md](../one-volume/plan.md) quotes BH00383 ¶6, on two epistles that "are one" and "should be gathered in one volume". That is an **analogy** here. Nothing in this folder identifies those epistles with A and B.

## The strongest test: a pointer that has to find its target

If one Tablet speaks of the other, a reader who does not know about the pair should be able to follow its words to the right text, past good rivals. The test can fail at each step.

**1. Find the pointers.** Two readers of Persian and Arabic work separately. Each reads A, B and four other Tablets from the collection *in full*, without titles, IDs or any mention of a pair. No list of words is supplied. They mark every place where the text

- speaks of another writing, or of something "mentioned" or "sent" that is not in the same text;
- explains words that it presents as coming from another writing;
- tells someone to read, copy, join or send writings;
- begins or ends with a sentence that is incomplete.

For each they write down what the text *says* about the other writing: recipient, subject, time, place, wording. If they recognise a Tablet, they say so.

**2. Fix the list.** Keep places marked by both readers with at least two stated details. If there are more than five from A and B together, keep the five with the most details. Do this before anyone looks for targets.

**3. Follow them.** Two new readers get each passage with ten complete Tablets: the partner and nine rivals. They choose one, or "none", or "several", and give the details that decided it. The rivals are fixed by rule:

- the four with the largest `shared_share` for the pointing Tablet in `partners.csv`, leaving out the partner, so that shared wording favours the rivals;
- the five others in the collection closest to the partner in number of words.

Shared wording counts only if the passage itself says it is quoting.

**4. Try the join.** The same readers see the last sentences of A with ten openings, headings removed: B's and the nine rivals'. They choose which one continues it, or "none". Then the same for the end of B.

**5. Check that the readers can do this.** Mix in four cross-references with targets already established in print, chosen by someone else. Also follow the pointers in the four other Tablets in the same way.

### Decision

| Outcome | Rule |
|---|---|
| **Explicit link** | For at least one pointer, both readers choose the partner, name the same two details, and no rival has both |
| **Continuous text** | Both choose the partner's opening, agree on the grammar that joins it, and a manuscript page shows no gap |
| **No explicit link found** | No pointer survives step 2, or none leads to the partner |
| **Cannot tell** | Fewer than three of the four known references are found |

Two readers guessing evenly among ten texts would both pick the partner 1 time in 100. Over five pointers that is at most 1 in 20. Real readers do not guess evenly, which is why the rivals and known cases matter. A continuation needs both readers and the manuscript, not the readers alone.

A link then has to be read in a second copy. An editor can add a cross-reference.

### What gives a direction

| Words in the text | Direction |
|---|---|
| "Previously sent", "in an earlier Tablet" | The other is presented as earlier |
| Quotes the other as a writing and explains it | The quoted text comes first |
| "Read this, then that" | Order of reading, as instructed |
| "These two", "the other Tablet" | A link, with no order |
| Extra sentences in one version | None. An addition read backwards is an omission |

If no words of the first three kinds are found, the direction stays open even when the link is certain.

## What can be learned without choosing words?

Something about edges, and where to look. Not what a sentence refers to. `reference.py` uses no list of significant words. It asks four things.

**Does the join look like the inside of a work?** For other works of Bahá'u'lláh with the same language label, the script compares the 24 words on each side of a middle paragraph break with the 24 at the work's own start and end. The differences are learned, not chosen, and always from the other four `split` groups. It scores A→B and B→A in two ways:

- `join`: does the end look unfinished and the start look like a middle?
- `carry`: do uncommon words from the end return at the start?

The first six words of every start are skipped, because the headings are what drew attention to this pair. Scores with headings are reported but decide nothing.

**Is that unusual here?** The comparison is every ordered pair of works in the *same collection* with the same language label or labels. Pairs eleven items apart, like ours, and pairs of long works are also counted separately. The other end of the scale is works from the collection cut in two at a known place. If the script cannot tell those cuts from ordinary pairs, it says so and stops there.

**Can the method read an order when we know it?** This is the direction study.

| Material | True order known from | Difficulty |
|---|---|---|
| Two halves of one work | The work | Easy: one half has the opening, the other the close |
| Two neighbouring inner stretches | The work | Hard: no opening or close to help |
| Two works sharing passages, dated at least two years apart | The catalogue | Closest to our case, but depends on the dates |

A→B or B→A is reported only if exactly one order passes *and* the measure has recovered known orders in this collection. The third row asks whether the later work spreads the shared passages out more. If not, longer or shorter versions tell us nothing about which came first.

**Where should readers look?** `runs.csv` lists runs of five or more words that A and B share and that occur in no more than three families in the whole corpus. `partners.csv` shows how much each shares with every other Tablet in the collection.

## Rules fixed in advance

These are judgements, not fitted to data.

| Rule | Value |
|---|---|
| Usable break | At least 60 words from the next one used and from the ends of the record |
| Threshold | .0125, for two measures and two orders |
| Enough data | 20 known cuts and 80 ordered pairs. Known order: 20 works not tied |
| Cuts told from ordinary pairs | At least 80% of the time |
| Known order recovered | At least 60%, ties counted as half, and past the threshold |
| Dated pairs | 20 shared words, two or more runs in the same order, each work used once, two-sided .05 |

## Reading `result.json`

Look first at `usable` and `problems`. They cover the invented cases worked by hand, malformed records, both openings, both item numbers, and whether the two text files give the same coordinates. If `usable` is false, use none of the results. Compare `inventory` with the stated totals, and see how many `references` were not read.

| Result | What may be said |
|---|---|
| `NO_DATA` | Too few comparable works |
| `CANNOT_TELL` | The measure is too blunt, or the score falls between the two kinds |
| `LOOKS_SEPARATE` | The edges are unlike a work cut in two. One could still mention the other |
| `LOOKS_JOINED` | The edges resemble a cut work. Read them, and look for a manuscript with the join |
| `direction_from_edges: NOT_READ` | No order. This is the default |
| `lean_from_dated_pairs` | A lead about versions, never an order of reading |
| `explicit_link: NOT_TESTED_HERE` | Always. Only the reading test can change it |

`copying` and `heading` are descriptions. The pair was noticed through its place and heading, so neither can be used again as a test. They do show how common such neighbours and headings are in the same collection, and how often other pairs change order between sources.

## Limits

- Two complete letters meant to be read together may have ordinary openings and closings. The edge test would call them separate. Only their words can show the instruction.
- The comparison treats our pair as if drawn at random from the collection. It was not.
- A catalogue record may be an extract, so its end may not be the Tablet's end. Paragraphs may be modern.
- `lang` is approximate, and these texts can mix Persian and Arabic.
- Related works in different families can appear in both the learning and the test groups.
- Catalogue dates may have been inferred from the texts, sometimes from the very references we want to test.
- I read `INBA98:174.06` as page and line, and `116r` as a leaf and side. A trailing `x` is kept in `sources.csv` without interpretation. The inventory's own key should settle these.
- Paraphrase and allusion are invisible to the script. The full reading is there for them.

## Running it

`python3 -B reference.py RAW OUT`

It uses `catalog.csv`, `records.csv`, `records.tsv` and `forms.tsv`, and will not overwrite its own output. Time and memory have not been measured. OUT contains no source wording.

| File | Contents |
|---|---|
| `result.json` | Checks, answers, settings and input hashes |
| `sources.csv` | Every source listing both, with positions, order and records between. Positions are page or item, side (1 is verso or b), line (0 if not given) |
| `pairs.csv` | Scores of the pairs eleven items apart |
| `trials.csv` | Known-order trials in the collection |
| `runs.csv` | Coordinates of wording shared by A and B |
| `partners.csv` | Shared wording with each other Tablet, for choosing rivals |
| `dated.csv` | Dated pairs used in the third direction trial |

**Next step:** run the script to confirm the identifications and lengths, then have the two Tablets read in full.
