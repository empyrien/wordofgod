# Could a reader supply the missing name?

Two lines of the [Fast prayer, INBA 49, p. 151](https://afnanlibrary.org/d/inba_v049/?page=153) differ from [INBA 48, p. 1](https://afnanlibrary.org/d/inba_v048/?page=3). We had already read both. We [asked new readers](supplying-name-plan.md) to work from the shorter one, without the longer text or a list of options. They were separate Claude Code Opus 5.6 sessions. A model can recognize familiar texts and can repeat the same mistake across sessions.

## A word that fits, a gap that needn't exist

In line 10 the shorter text reads باسمك الذي به ظهرت مظاهر علمك بين بريّتك. The longer copy has **العليم** following باسمك. There is nothing ungrammatical about either.

| Reader's instruction | With علمك, “Thy knowledge” | With that noun covered |
|---|---|---|
|Does grammar require a name here? |No|No|
|Supply one name|العليم|الظاهر|

It is possible to infer *the All-Knowing* from knowledge if told to supply a word. Remove the knowledge and the other echo, ظهرت مظاهر, points to a different name. We changed the prompt as well as the text, so the contrast illustrates ambiguity. It does not estimate the effect of a single noun. The [responses](data/name-gaps-readers.csv) record exactly which question was asked in each condition.

In lines 5–6 the shorter manuscript joins الكافي الذي به directly to استغنت مشارق إلهامك. The intervening text in the longer witness runs

> استكفت مظاهر وحيك و باسمك المغني الذي به

Three readings recovered the first verb. Two identified where the apparent jump occurred without being given the location. The third already knew the location. All three proposed **الغني** instead of **المغني**. Two left a gap and one supplied مطالع for مظاهر. None recovered the span. The [nine parallel clauses](first-fast.md) help locate the break more precisely than they determine the lost words.

## A test outside the opening

We searched for باسمك or وباسمك followed by الذي به with either zero or one intervening word. Of **433** unnamed openings with six words of context, 427 were from Bahá’u’lláh, five from the Báb and one from ‘Abdu’l-Bahá. One more was too short. Across the named and unnamed passages just [one pair](data/supply-pairs.csv) shared the next six words. Having seen the count, we [predicted four more](six-more-plan.md) before reading either example.

| Opening | Shared first six words | Next four | Following words |
|---|---|---|---|
|[BH01346 ¶3](https://portlandiator.github.io/PI_browser/?id=BH01346&paragraph=3&lang=original) باسمك الذي به|ماج بحر كرمك و هاج عرف|جودك **بين بريتك** بأن|تؤيّد أفنانك|
|[BH00643 ¶3](https://portlandiator.github.io/PI_browser/?id=BH00643&paragraph=3&lang=original) باسمك **الوهّاب** الذي به|ماج بحر كرمك و هاج عرف|جودك **في بلادك** بأن|تؤيّد أولياءك|

Exactly **seven** consecutive tokens match after به. The [four positions](data/supply-next.csv) scored 1, 0, 0, 1. The overlap to the left stopped at باسمك. Each prayer continues with its own petition. These are different inventory families sharing a formula.

The shorter passage went into a [panel of ten unqualified openings](data/name-controls.csv), including the manuscript example and eight other controls. Asked which *required* a name, the reader answered none. Asked which would fit, or which to restore, three readings chose **الكريم** in BH01346. It echoes كرمك elegantly but differs from the **الوهّاب** actually used in the other work. The [three readings](data/name-controls-readers.csv) also agreed on العليم in the Fast prayer. Votes in the review notes follow the public table order. This makes the comparison reproducible without labeling any of the controls corrupt.

## What the next six words can tell us

Hide the intervening word where it is written. Exclude the entire family of the target. Find examples in the same grammatical construction with the longest identical beginning from the six ensuing words. Use the most frequent choice among those examples, breaking any tie by Unicode order. If no word matches, fall back to the most frequent word. The [full table](data/supply-check.csv) records ties. The baseline for these Bahá’u’lláh cases is always الأعظم.

| Bahá’u’lláh test | Works | Families | Openings | Frequency only | Using the context | Gained / lost |
|---|---:|---:|---:|---:|---:|---:|
|الذي به, outside the nine|84|83|85|51|60|12 / 3|
|Same, even excluding four-word parallels|84|83|85|51|58|10 / 3|
|الذي **without** به, new test|40|38|40|24|21|0 / 3|

All twelve gains in the first row were القيّوم (eight) or الأبهى (four). The three losses displaced الأعظم. A separate [literal stem screen](data/supply-counts.csv) requiring four shared letters after stripping an article and final ك scored zero. Many Arabic roots are shorter. This was never a full morphological analysis. The [family and context checks](data/supply-tallies.csv) retain the same direction after keeping one occurrence per family or per six-word context. Restricting training to the same author, an extra check, changes neither main score. The model trained on the second construction only for the new test.

No work had more than [six usable unqualified openings](data/supply-series.csv). The proposed reading of a twelve-word sequence could not run. A nearby sentence can suggest a missing meaning. Even a unanimous choice between possible words needs a check against an actual manuscript.

## Check the result

Use Python 3.12 with the [prepared inventory](README.md#replay) in `RAW`. The output directory includes private excerpts for checking against the sources. Keep these local.

```bash
D=research/formula-readings
O=$(mktemp -d)
python3 -B "$D/supply_name.py" "$RAW" "$O" "$O/private"
python3 -B "$D/supply_check.py" "$RAW" "$O" "$O/private"
for f in supply-results supply-counts supply-pairs supply-series supply-incomplete supply-tallies supply-check supply-next
do
    cmp "$D/data/$f.csv" "$O/$f.csv"
done
```
