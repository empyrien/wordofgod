# Isolated extra words in parallel paragraphs

The opportunity screen found **zero eligible pairs** under the [study plan](plan.md). Across all four author and language groups, neither split half contained a different-family pair with twelve dispersed six-neighbor matches, even with the length ratio relaxed. No alignment or reading followed.

## Planned comparisons

The denominators include unequal-length paragraph pairs with at least 106 tokens on the longer side and 94 on the shorter. The 85% coverage requirement also means the shorter side must have at least 85% as many tokens as the longer side. Each pair appears in just one direction.

| Author | Language | Half | Pairs without ratio | Maximum sites | Pairs with ratio | Maximum sites |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Báb | Arabic | 0 | 2,905,299 | 6 | 1,235,215 | 6 |
| Báb | Arabic | 1 | 744,630 | 6 | 269,794 | 4 |
| Báb | Persian | 0 | 6,597 | 0 | 2,272 | 0 |
| Báb | Persian | 1 | 998 | 0 | 417 | 0 |
| Bahá’u’lláh | Arabic | 0 | 1,685,686 | 1 | 658,995 | 1 |
| Bahá’u’lláh | Arabic | 1 | 1,223,405 | 1 | 506,083 | 1 |
| Bahá’u’lláh | Persian | 0 | 171,740 | 1 | 66,964 | 1 |
| Bahá’u’lláh | Persian | 1 | 71,709 | 1 | 29,204 | 1 |

## Exploratory pooling

Removing the split and family restrictions and pooling both authors and languages gave seven pairs at twelve sites or more among 41,742,943 pairs. Five were comparisons within BB00003. The remaining two were an Arabic comparison across the Báb’s two halves and an Arabic comparison across authors. All seven had too few tokens on the shorter side to meet 85% coverage. After applying the ratio, the pooled maximum was seven sites among 17,240,254 pairs.

| Unsplit exploratory scope | Maximum without ratio | Pairs at twelve or more without ratio | Maximum with ratio |
| --- | ---: | ---: | ---: |
| Báb, Arabic | 28 | 6 | 7 |
| Báb, Persian | 1 | 0 | 1 |
| Bahá’u’lláh, Arabic | 1 | 0 | 1 |
| Bahá’u’lláh, Persian | 1 | 0 | 1 |
| Báb, both languages | 28 | 6 | 7 |
| Bahá’u’lláh, both languages | 1 | 0 | 1 |
| Arabic, both authors | 28 | 7 | 7 |
| Persian, both authors | 1 | 0 | 1 |
| Both authors and languages, different records | 28 | 2 | 7 |
| Both authors and languages, all records | 28 | 7 | 7 |

The empty opportunity sets leave the proposed reading and its continuation untested. The result applies to the pinned paragraphs, the specified tokenizer and the spacing and coverage thresholds.

## Reproduction

[screen.py](screen.py) uses the [original archive and its source exclusions](../partial-inventory/snapshot.json), the Arabic and Persian catalogue labels in [coverage.csv](../partial-inventory/coverage.csv), the primary family identifiers in [components.csv](../text-families/components.csv) and the [paired-petition tokenizer](../paired-petitions/paired.py). Every paragraph is used whole within the archive’s blank-line boundaries. The preliminary screen includes potential quotations, damaged portions and duplicate works to preserve the upper bound. Half numbers are the parity of the SHA-256 digest of `extra21/` followed by the primary family identifier.

The program checks whether the six tokens flanking each possible center appear consecutively anywhere in the shorter paragraph. It verifies token equality after looking up each hash. For each pair, taking the earliest matching center and then the earliest at least nine tokens later gives the maximum possible count with that spacing. A first center farther to the right can only restrict later choices. This permits matches out of order and reuse of shorter positions, so a valid alignment can only reach the same count or less.

Run with Python 3.12 and NumPy. The program first checks twelve synthetic additions at the minimum spacing and confirms that several matching occurrences in the shorter paragraph count only once for any given longer position.

```sh
python3 -B screen.py "$COLLECTION" --output counts.json
```

[The complete counts](counts.json) include the census by author, language and half, the denominators and site-count histograms for each scope, and the seven relaxed pairs’ source links and coordinates. Positions count from one within their tokenized paragraph. Each relaxed pair retains every matching center and every consecutive six-token start that supports it. No source words were output.

## Why a thirteenfold recurrence still counts as one place

As a further check after the screen, count **distinct possible starts on the shorter side**. Of the seven apparent matches at twelve or more positions, six reuse a single shorter position. The remaining one draws on just three possible positions. A valid one-to-one alignment would need at least twelve. This restriction alone excludes all seven, even if lengths and all sample divisions are ignored.

For instance, [BH00248 ¶3](https://portlandiator.github.io/PI_browser/?id=BH00248&paragraph=3&lang=original) contributes positions 7, 19, 31 and so on through 151. All thirteen point to **one position**, word 80 in [BB00003 ¶2112](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=2112&lang=original). The [earlier study](../one-and-he/recitations.md) already describes this litany. The repeated form makes the same possible correspondence appear thirteen times. The comparison supplies no stream of successive additions. The converse problem can also occur. A single longer-side position can be matched several times in the shorter paragraph.

[Recount of all seven](recount.py) · [One row per apparent match](relaxed.csv). Run `python3 -B recount.py` here. The earlier split and different-family conditions gave 2,768,944 candidate comparisons with the length bound or 6,810,064 without it. The much larger pooled denominators above include previously excluded comparisons. They are not additional independent evidence.
