# A second test with a tighter grammatical frame

A problem emerged on opening the first sample. The conjunction و can join two nouns and then start a new clause. Some apparent triples therefore crossed a boundary. The general word-frequency model also offered unsuitable forms from Persian prose. To investigate both weaknesses, this follow-up uses a **different group of records** in the same held-out half. We saw aggregate counts, including how often repeated invocations and strings of three definite words occurred. No forecast or outcome from the new cases was inspected when choosing the rules.

## Fixed limits before reading the second answers

- Exclude all twelve reader choices, the prior work list and every record with a qualifying first-screen list, including the discarded duplicates. The second records were also excluded from the first training pool.
- Require three consecutive different words of five or more normalized characters beginning with ال, immediately after هو, انت, لهو, انك, انه, الله or لانت. Exclude a fourth definite form. Require ten prior tokens and apply the same local language, imagery and topic screens as in the first [protocol](protocol.md). This often finds groups of epithets. It is a spelling criterion, not a guarantee of a theological gloss.
- Take the first eligible occurrence per record. There are 783 such records. Use the first occurrence of each distinct unordered set in identifier order as the primary comparison. Also show all records, counts by author, and the subset whose whole word set was absent from training.
- Train on triples in that same grammatical frame from other records, without requiring image or subject markers. Drop training occurrences sharing a ten-word run of preceding context with any test occurrence. There are 1,624 training occurrences after exclusions. A forecast uses no information from the answer other than length, with one explicit exception. The separate order task starts with the true three words in sorted order.

## Arithmetic

The comparison ranks each spelling by frequency in the training triples. The image model ranks by `N × b + 20 × a`, where N is the number of training triples, b counts training triples containing the candidate and sharing at least one preceding image class with this case, and a counts all training triples containing the candidate. Ties go to higher a then Unicode order. Take three distinct words. The abjad arm restricts these rankings to the values of the visible image tokens as in the first test, excluding their own spellings after article removal. Empty slots miss.

For order apply the first test’s pair votes to these training triples. The ordinary comparison gives each triple weight 1. Weight a triple 5 if it shares at least one theological marker in the **preceding context** with the test case, otherwise 1. Check all six orders. Also try ordering the image model’s own three words without help from the answer.

Count exact word recoveries for the image and abjad arms and exact sequences for ordering. Use 9,999 displacements of the corresponding cues among records within author, seeded with 20261212. Require improvement over the ordinary baseline and one-sided p below .05/3 for a positive outcome. Report unique maxima separately from the deterministic tie-breaks. This is a follow-up to the first test, with a changed word rank and a more restricted source population. Keep the results separate.

The [program](epithets.py) and [unopened forecasts](second.json) were saved before scoring. Forecast SHA-256 is `8d184ada1734e61606bcb4d03fedfdf43d7962482a326439d49dab1032118c73`.
