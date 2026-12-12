# Do the letters work again at later occurrences?

The [first test](protocol.md) gave 29 near matches and 34 far matches. Only one nearby selection had two positive language scores. It read علي ما نحب after السميع in BH00098 and crossed a paragraph boundary. We then located the three words together in BH00027. We checked other first occurrences of السميع for these same words, including the group used to train the scorer. Those checks were exploratory.

## Before counting later occurrences

Use only BH records outside the training group. Exclude every word in the 190-word spans of the original eligible first occurrences across **all** labels and the opening formula, before deduplication. For each of the 54 fixed labels in a record, ignore its first occurrence. Consider later occurrences in order. Use only the first one that has its marker and next 190 words entirely outside the excluded spans, has 190 words available and passes the original language screen. Keep only the first sorted record for duplicate label and window-pair combinations. As before, different labels can share words within this new comparison. These are new windows in a familiar corpus. They are not independent manuscripts.

Count the same two outcomes on these paired windows. Use the original record-level sign test, with a one-sided .025 threshold for each of two comparisons. Report, descriptively, whether the same words علي ما نحب recur under the rule after السميع, and the number of opportunities. No changing the fragment or the name to score a recurrence.

For context also count how often **all** numerically eligible choices in the first and later samples, with and without the letters, are attested verbatim in the same order as three consecutive normalized words in a paragraph of a different BH inventory number. This check follows the observation and has no significance claim. An unknown fragment need never have occurred as a phrase.
