# Directions about the page: ink colour, margin, facing page, interlinear, shape-centre

Written before any run of [`page.py`](page.py). Only the notes in this folder were read; the
corpus and catalogue were **not** available, so this plan states a question, a frozen rule and a
way to check it. It reports no findings and invents no outputs. It makes no claim about religious
authority: the most a positive result could show is that a text gives an explicit instruction
about how words are to be placed on a physical page, which a human must then verify in a
manuscript.

## The question

Do the Writings of the Báb or Bahá’u’lláh contain **explicit, literal** directions to a writer or
reader about the *material layout* of the text itself — as opposed to metaphor? Five kinds:

1. **ink colour** — write/inscribe in red, crimson, gold, etc.;
2. **margin** — write in the margin / gloss / head / foot;
3. **facing page** — place one piece opposite another, recto/verso, two pages;
4. **interlinear** — write between the lines;
5. **shape-centre** — write in the centre (or inside) of a drawn figure (temple/haykal, circle,
   square, talismanic grid, seal, star).

A linear edition prints one running stream of words. Four of the five kinds above encode
*position*, not just appearance. **The lead methodological point of this study is the question
the brief poses:** *what could determine an actual additional sequence of words if a linear edition
omits the visual instruction?* The answer is structural, and it is what we hunt for:

- A direction that names **which words** go in a non-linear place (margin, between the lines, the
  centre of a figure, the opposing page) fixes a word sequence that lives in the manuscript but
  that a one-dimensional print may drop, append elsewhere, or reorder. The direction's own
  grammatical **object** determines that sequence — we never supply it ourselves.
- A **figure with cells** to be filled in a stated traversal fixes a reading *path*; a linear
  edition that reads cells in page order rather than the intended order yields a different, and
  possibly truncated, string.

So the deliverable is a located shortlist pointing verifiers to exactly these spots, **not** a
reconstruction. We do not fit words.

## Scope and exposure

- **Census:** panels **BB** (the Báb) and **BH** (Bahá’u’lláh). This is where the claim lives.
- **Comparison corpus:** panel **AB** (‘Abdu’l-Bahá) is scanned only to report the *base rate* of
  the same trigger vocabulary, as the “ordinary composition” control that [READING.md](../../READING.md)
  asks for. AB results are never placed on the verification shortlist.
- **Prior leads.** The sibling studies here concern *combining* and *moving* whole writings
  ([pair.md](../one-volume/README.md), [delivery.md](../transmission/delivery.md)); `pair.md` also records, as an incidental
  observation, **red headings and a black inline division** in one manuscript. That is a *scribal /
  editorial* convention, not necessarily an authorial instruction, and it is exactly the confound
  this study must hold apart (see “Three things to keep apart”). No corpus passage was read in
  designing the rule; the lexicon below comes from general knowledge of the register, frozen now.

## The rule (frozen)

Units are whitespace-delimited written forms as given in `forms.tsv`, located by `pin`, 1-based
`paragraph`, and 1-based word index within the paragraph. Matching is on a **normalized** replay
(strip harakát, tatwíl and combining hamza; fold alif/yá’/káf variants, tá’-marbúṭa→há’, Persian
yá’/káf→Arabic); the normalized form is recorded only as the search key, the written location is
what is reported. Common proclitics (و ف ب ك ل and ال) are stripped to produce match stems.

A paragraph yields a **candidate** when, inside a window of **radius 10 tokens** around a
**writing word** (an explicit verb/participle of writing or inscribing — *not* the mere noun
“book”), at least one **layout cue** also falls:

| Cue family | What makes it fire | `type` | linear-omission risk |
|---|---|---|---|
| shape-centre | a shape word **and** a centre/inside word in window | `shape_center` | HIGH |
| shape | a shape word in window (no explicit centre) | `shape` | HIGH |
| interlinear | a “between” word **and** a “line(s)” word in window | `interlinear` | HIGH |
| facing | a facing/recto-verso/“two pages” word in window | `facing` | HIGH |
| margin | a **concrete** margin word (margin/gloss/head/foot) | `margin` | HIGH |
| colour | a colour word in window | `color` | MED |

`shape_center` is the clearest encoder of an omittable sequence; `color` is only MED because
colour is appearance, though a whole coloured block can still be dropped.

**Grade** (directive strength):

- **G3** an imperative/jussive or Persian command to write is in the window;
- **G2** a modal (“should/must/is fitting”, *báyad*, etc.) is in the window;
- **G1** neither — a bare description such as “…was written in red”.

**Literal vs metaphor (the required separation).** Concrete writing *materials* near the cue (ink,
pen, inkwell, leaf, paper, Tablet, volume) raise a **literal score**. A colour word sitting beside
a known metaphor companion (wine, cheek, dawn, blood, rose, face, light, sea, cup…) with **no**
material word in the window sets a **metaphor flag**; a `color` candidate that is flagged, with no
material and no command/modal, is marked *excluded* (kept in the full file, dropped from the
shortlist). Position cues (margin/interlinear/shape/facing) are strong literal signals in
themselves and are not excluded by the flag, only down-weighted.

Score (fixed): +2 material in window; +2 if `type` is a HIGH-risk position type; +1 colour **with**
material; +2 imperative; +1 modal; +1 if writing↔cue distance ≤ 4; −3 if metaphor-flagged with no
material. Candidates are deduplicated per `(pin, paragraph, type)` keeping the best score, ranked
by (grade, score, SHA-256 of the coordinates) — the hash only breaks ties.

## Three things to keep apart

1. **Literary dependence / formula.** For every shortlisted candidate the window's 6-word shingles
   are counted across the whole corpus by **family**. A shingle occurring in **more than four
   families** marks the candidate `formula=yes` — a shared invocation or stock phrase, i.e. likely
   convention rather than a fresh instruction. Related copies thereby count as one example.
2. **Editorial / scribal convention.** Rubricated headings and inline dividers (as seen in a
   manuscript in `pair.md`) are the copyist's doing. The rule requires an **authorial writing
   verb**, so a merely coloured heading in a facsimile does not surface unless the *wording itself*
   instructs the colouring; descriptive G1 hits are labelled so a reader will not mistake a report
   for a command.
3. **Novelty.** Left entirely to the blind human readers. The script never judges it.

## Positive and negative controls (run every time)

The script carries **invented** sentences (not corpus text) exercising each path, and asserts the
detector's verdict before any census is reported. If any control fails, the outcome is
`self_check_failed` and the census is not to be trusted.

- **Positives** (must fire, right `type`, literal): red ink + margin + command; inscribe a name in
  the **centre of a circle**; write the sense **between the lines**; write one page **opposite**
  another; inscribe in **gold in the centre of the temple**; a Persian command “write … in red ink
  in the margin”; “write the verses in red ink” (pure `color`).
- **Negatives** (must **not** fire a literal directive): “red wine”, “red dawn”, “white face of
  God” (colour-as-metaphor, no writing word); “wrote the Book in the preserved Tablet” (writing +
  material but **no** layout position); “the centre of the circle is light” (shape + centre but
  **no** writing word); “the red pen” (material + colour but **no** writing verb — proves material
  alone cannot trigger).

These guard against over-firing and demonstrate the literal/metaphor split operationally.

## What would convince us (the register fields)

| Field | Entry |
|---|---|
| Source & motivation | pin, family, panel, lang, paragraph, word span; cue families matched |
| Frozen rule | this file; window 10; grades; literal/metaphor score; formula ≥5 families; 6-shingle |
| Output | `shortlist.tsv` (BB/BH), `all_candidates.tsv`, `spans` coordinates — **no text exported** |
| Blind assessment | readers open the cited location, give a literal reading of the *object*, say whether a sequence is implied, mark metaphor vs. literal, and note if it is a known formula |
| Comparisons | AB base rates; same-vocabulary non-directive hits; formula flag; trial denominators |
| Follow-up | manuscript/facsimile check at the span for words a linear edition may omit |

A result is only `candidates_need_reading`. **Linguistic or structural coherence here would not
establish deliberate design, authorship intent, or any authority** — only that a verifiable
instruction about the page exists at a named spot. Thresholds are fixed now and must not be tuned
to the output; any change to the word-lists after seeing results belongs in a separate, labelled
version.

## Outputs (coordinates only — the text is never written out)

Into a fresh `OUT`:

- `results.json` — inputs (file SHA-256, record/paragraph counts), frozen parameters, lexicon
  sizes, self-check verdict, per-panel/type/grade summary, outcome, limits.
- `shortlist.tsv` — BB/BH candidates for verification: `pin, family, panel, lang, paragraph,
  win_start, win_end, type, grade, linear_risk, literal_score, metaphor_flag, formula_flag, cats,
  check_manuscript`. `check_manuscript=yes` marks the HIGH-risk spans where a linear edition could
  have dropped a sequence.
- `all_candidates.tsv` — every candidate, all panels, including metaphor-excluded ones.
- `base_rates.tsv` — per panel: paragraphs, and paragraphs containing a writing / colour / shape /
  margin word and any candidate (the denominators, for the over-fitting guard).
- `controls.tsv` — each synthetic control, expected vs. observed.
- `glossary.tsv` — the frozen method vocabulary (category → normalized headwords). This is the
  study's own controlled vocabulary, not corpus text.

`results.json.outcome` is one of `self_check_failed`, `candidates_need_reading`,
`no_candidate_under_these_rules`.

## Running it (offline)

```sh
python3 -B page.py RAW OUT
```

`RAW` holds `forms.tsv` and `records.csv` (`records.csv` supplies `pin→family/panel/lang`;
`forms-index.tsv`, `records.tsv`, `catalog.csv` are not used). The supervisor runs this; this plan
contains no results. A terminal-only reading aid that prints the windows for the shortlist and
**saves nothing** is available as:

```sh
python3 -B page.py RAW OUT --read
```

## Limits

- Nearness is not grammar: a writing verb within ten words may govern something else; the span is a
  pointer for a human, not a parse.
- The lexicon is a frozen short list from general knowledge; misses and odd spellings are expected
  and go to a second version, not a live edit.
- `color` is appearance; it implies an omittable sequence only weakly. The position types carry the
  real linear-omission question.
- Formula and metaphor flags are heuristics; the family count can merge genuinely distinct uses.
- The script cannot see manuscripts. Whether a linear edition actually omits anything can only be
  decided at the cited span against a facsimile. An empty shortlist is not proof none exists.
