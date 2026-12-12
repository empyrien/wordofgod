# Does an address predict the ending of the first definite word?

I developed this rule by inspecting Bahá’u’lláh inventory IDs ending 0–6, including tests of longer spans, direct repeats, invocation words, specific names and frames, and record length. IDs ending 7–9 were set aside from this exploration. The partition is by record, not independent recipient, date, work, or witness. Other projects have used this corpus. This is a local plan, not an externally timestamped preregistration.

## Primary prediction

Among eligible 7–9 rows, the first definite word more often has the final two written letters of the address **with a different stem** than expected by permuting addresses within each formula. “Stem” here only removes the article. This tests spelling, without inferring pronounced rhyme or shared root. Require a one-sided Monte Carlo tail ≤ .01 and at least five distinct address–target pairs satisfying the rule. Count one opportunity per record, including misses.

Use the pinned Partial Inventory BH originals and existing blind normalization. Read the first يا if among the first 14 tokens, requiring 34 further tokens for a later comparison. Take the following token, or the third following if the second is قبل or بعد. Strip one initial عبد then one ال, require at least three letters. This is an address label and can include titles or common nouns. After the selected token, skip one optional ان. Require one of seven formula classes beginning there.

* اسمع نداء or استمع نداء together
* عليك بهاء
* عليك سلام
* يذكرك
* ذكرك
* يناديك
* قد اتي

Take the first token beginning ال with length at least five among positions 1–8 counting from the start of the formula. Omit rows with no such token, reporting the count. Remove exactly the initial ال. Do not remove other prefixes, choose synonyms, or skip an inconvenient target. The result is a spelling filter and can include false positives. Shuffle labels within the seven classes 19,999 times, seed 71203. Include ties and add one in numerator and denominator. Report exact random expectation including all labels in each class.

## Secondary checks, descriptive only

* Count direct repeats separately. Repeat the main comparison after keeping the lowest ID per label and on labels absent from training. Count distinct matches absent as pairs in training. Within the same record use the first qualifying definite word in positions 9–30 as a later control. Compare both on the same complete pairs. Also condition shuffles on the entire formula up to but excluding the target, giving identical preceding words.
* For each address seen in training, predict the entire target by its most frequent training outcome, breaking ties by Unicode order. Compare to the training modes for other labels sharing its last two letters and for the same formula. Give head-to-head results on shared coverage, and separately restrict training for both name and ending to the same formula. No use of the target ending to select cases. A sparse comparison cannot establish a general dictionary.
* Use 0–6 as training throughout. No changes in response to 7–9 results.
