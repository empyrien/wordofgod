# Does an unrepeated verb keep a prayer's request open?

This plan was written before its code. I have seen no text or counts from the collection. Development used the four files in this folder and general Arabic grammar. I may have met published prayers by these authors in training, so my word rules are not blind to the genre.

## The question

أسألك برحمتك وبجودك أن تغفر لي

"I ask Thee by Thy mercy and by Thy bounty to forgive me."

Nothing says what is asked until **أن تغفر**. The second by-phrase, **وبجودك**, leans on the first verb. The writer could instead repeat the verb: **وأسألك بجودك**. Does that choice tell a reader whether the opening words are still waiting for a clause further on?

The supplied examples show why this needs a test. In `six.md` a long series repeats اسالك, yet one petition in the manuscript reportedly goes without it. In `the-third-clause.md` parallel wording predicted missing words correctly in one passage and wrongly in another. Parallel form alone does not prove a grammatical link.

## Four hypotheses

| | Idea | Prediction |
|---|---|---|
| **1. Open sentence** (chosen) | A by-phrase without a verb keeps the first request open. Repeating the verb usually starts a new request after the last is complete. | At equal distance from the first verb, unrepeated joins are open and later completed much more often than repeated ones. |
| 2. Reminder | The verb returns because many words have passed, and picks up the same unfinished request. | While a request is open, repetition grows commoner with distance and is completed just as often. |
| 3. Refrain | Repetition is the habit of a particular prayer. | The difference disappears inside single works. |
| 4. Nearest phrase | وبـ attaches to any nearby by-phrase, with or without an asking verb. | By-phrase pairs with no asking verb behave the same way. |

## What counts

- **Asking verb:** أسألك or نسألك in any spelling, with or without و، ف، ل. Negated and relative uses are left out.
- **By-phrase:** a word with the preposition بـ. An added one must have the shape "by Thy…", "by the…", "by this…", "by Him who…" or "by the … of Thy…". A fixed list removes words whose ب belongs to the root, such as بهاء and بعد.
- **Request clause:** أن or بأن followed by a second-person verb, with or without لا. It does not count after words that govern it themselves, such as قبل or إلى.
- **Unit:** one asking verb with a by-phrase within 8 words. I take the next join within 64 words of the verb, in the same paragraph. It is **carried** if a by-phrase is added with only و or ثم. It is **repeated** if the asking verb returns with its own by-phrase. A verb that returns without one is reported apart.
- **Outcome:** a join is **held open** if no request clause came before it and one starts within 64 words after it.

Each verb gives one unit, so a long list cannot count many times. A passage whose first 30 words repeat an earlier one by the same author counts once. Only main records are used. The six works discussed in the examples are set aside. Language codes are reported but do not select anything.

## Grammatical link or parallel form?

These sentences are mine, not quotations. The script must read all of them correctly before it opens the collection.

| Constructed example | Reading |
|---|---|
| أسألك برحمتك وبجودك أن تغفر لي | carried, held open |
| أسألك برحمتك أن تغفر لي وأسألك بجودك أن ترزقني | repeated, already complete |
| أسألك برحمتك وأسألك بجودك أن تغفر لي | repeated, held open |
| أسألك برحمتك أن تؤيدني بنصرك وبعنايتك | looks carried, but وبعنايتك follows بنصرك. It counts **against** my idea. |
| أسألك باسمك الذي به خلقت وبه رزقت أن تغفر لي | وبه belongs to the relative clause and is not a join |
| اللهم آمنت بآياتك وبرسلك | parallel form with no asking verb |
| أسألك أن تغفر لي برحمتك وبجودك | the other natural order, request first. Counted apart. |

## Comparisons

All are made within each author, in four bands of distance from the opening (1–8, 9–16, 17–32, 33–64 words).

1. **Main test:** carried minus repeated.
2. **Parallel form:** carried minus by-phrase pairs in paragraphs that contain a call such as اللهم but no asking verb.
3. **The verb by itself:** carried, and repeated, minus the same distance after an asking verb where no join has come yet (sampled at 5, 12, 24 and 48 words). This shows which of the two forms carries information.
4. **Other orders:** the clauses of each passage are shuffled 200 times and the main difference is measured again.
5. **Rivals 2 and 3:** the share of repeats by distance while a request is open, and the main difference inside single works.

The main difference for the Báb is then compared with that for Bahá'u'lláh, and each with ‘Abdu'l-Bahá. If his Arabic shows the same pattern, it is ordinary usage and not particular to the other two.

These are reported as checks and do not decide the result: windows of 32 and 128 words, requests that come before another asking verb, joins still open, joins with no nearer by-phrase, paragraphs with at least 64 words left, and whether the two by-phrases have the same shape.

## What decides it

For each author, with 1,000 resamplings of whole works for the 95% interval:

- **For the idea:** comparisons 1 and 2 are each at least 15 percentage points with intervals above zero, and at most 5% of shuffles reach the real difference in comparison 1.
- **Against it:** the main difference is zero or negative, or its whole interval lies below 15 points.
- **Too few:** under 30 joins or 10 works for either carried or repeated.
- **Undecided:** anything else.

The general idea needs both the Báb and Bahá'u'lláh. If only one passes, I will say so.

## Kept for a later test

This run reads splits 0–2. The words of splits 3 and 4 are not examined. Once I have studied the first results and written a prediction, `study.py RAW NEW_OUT --reserved` applies the same rules to them, once.

## Reading cards

There are at most 24 cases, four per author and form, chosen by hash and not by hand. Each case has three sequences, and each sequence has an opening, a join and a request clause:

- one passage with at least 8 words left out between its parts
- the same opening and join with a **competing** request from another work
- an **intact** passage with nothing left out

The cards name no work, author or type. The key is in a separate folder. Readers say after which part they know what is asked, and what is missing before that. The competing request may read just as well. That would mean grammar tells a reader to expect a request, but not which request belongs there.

## Limits

The rules read spelling, not meaning. A request completed by an imperative or a noun looks unfinished here. Paragraph breaks are the inventory's own. The `unknown` column is not used. Results describe these transcriptions. They will not be offered as discoveries or as readings of doctrine.
