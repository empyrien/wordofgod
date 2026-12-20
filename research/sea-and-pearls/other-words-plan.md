# Does another exchange point to a month or a following word?

The pearl pair is already known, including the agreement in the inventory’s dating. Eleven records in the exact frame have unqualified months under [the date filter](exchange.py). Of their 55 possible pairs this is the only one with a common month. The two also have the same exact first word after the seven, then different forms of a verb. Both leads need tests with other words. The ordering and the month data are new comparisons on exposed records. They do not create an untouched corpus.

## Before enumerating the other phrases

Exclude **all of inventory volume 68**, plus any other BH record assigned the unqualified month 1299-09. Work in the same pinned inventory of BH originals, with the same word normalization. In one paragraph take seven consecutive words

    A B C D X E Y

where X and Y are different words of at least three letters each and neither equals E. The mate in another record must be

    A B C D Y E X

Do not strip articles, stem, apply a new spelling correction, or join fragments. This intentionally requires a shared E even though the two motivating inventory strings need spelling normalization of the plural. Remove any window containing بحر or البحر or a plural-of-pearl token recognized by [the original comparison](compare.py). Keep the first position per record per exact seven-word string. Exclude identical record text and comparisons with a direct shared paragraph of at least 20 words in a stricter sensitivity check. Also exclude shared British Library volume numbers or INBA volumes and matching nonempty recipient strings in that check. These are imperfect proxies for dependence.

### 1 · Dates

Is there an excess of the same catalogue month between records that exchange X and Y? Use only the unqualified dates defined earlier. Unit is an **unordered record pair**, irrespective of repeated phrases. Within-year pairs can contribute to the test. The statistic is their count with the same month. Compare to 9,999 random assignments, seed 20261220, preserving the date distribution within each year, language label, date precision (month or day) and length class (below 200, 200–499, 500 or more normalized words). Use all eligible records in those strata, including records without any exchange. Ties count against the proposed excess. Report a plus-one right tail. Show matches in the same month after removing near sources as above. Where the two texts already contain an identical 7-word sequence, show that separately.

If at least ten within-year pairs and at least five different months with a matching pair remain, examine whether the exchange itself does better than copying all seven words. For every starting seven-word occurrence with at least one distinct record of **each** type in the same year, subtract the fraction in the same month among identical mates from that among exchanged mates. Omit mates qualifying for both. Average first per starting record and then across records. If no such origins, or fewer than ten, the specificity question is unresolved. Ordinary shared wording among contemporary letters is a live alternative.

### 2 · Continuation

Does the mate predict the **very next word** better than using only the last word in the target? For every ordered record pair choose the first qualifying exchange by start position in the target then in the source. Keep only pairs with two following words available in each record, allowing a paragraph boundary afterwards. Compare copying the first word after the mate with the most frequent follower of the target’s final word, omitting all occurrences in the two records, breaking ties by Unicode order. If no model counts are available, report the omission. Score exact two-word continuations descriptively as well. Weight each target equally, averaging its available mates. Randomize the sign of the difference in target scores by unordered connected component of the mate graph to avoid treating symmetric pairs or a large formula family as independent. Enumerate at most 16 components exactly, otherwise use 9,999 random assignments, seed 20261221 with the plus-one correction. Report actual lines for the first success, first failure and any rare recurring continuation. Distinguish repeated language from a newly assembled sentence.

Treat the two questions as a family with an exploratory cutoff of .025 each. Require at least ten contributing components and improvement after the sensitivity exclusions for a language result. Require at least ten within-year record pairs, five matching months and a positive contrast with unchanged phrasing to attribute a date effect to exchange. Report denominators regardless. Shared syntax, preservation, copying and editorial dating can account for an association. No computation on word totals can distinguish X Y from Y X by addition alone.
