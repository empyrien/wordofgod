# Corpus counts

The scan follows the [frozen questions](plan.md) and uses the [Land and Lord corpus reader](../land-and-lord/turns.py). This gives 23,355 records and 12,454,092 tokens across the inventory, school texts and Qur’an. Positions are paragraph.token, or verse.token for the Qur’an, both starting at one. Each record is a separate stream. A window may cross its paragraph boundaries. The regex tests operate on normalized tokens with the previous study’s alif and yā folding and digit handling. Arabic forms here are given as scanned.

## Question and reply

| Measure | AB | BB | BH | QU | SA | SK |
|---|---:|---:|---:|---:|---:|---:|
| Exact reply formula | 0 | 1 | 92 | 0 | 0 | 0 |
| Exact with prior question, alternative, denial and speech | 0 | 0 | 2 | 0 | 0 | 0 |
| Exact with question and alternative but no denial after the alternative | 0 | 0 | 1 | 0 | 0 | 0 |
| Exact with question, alternative and denial but no speech | 0 | 0 | 0 | 0 | 0 | 0 |
| Reversed adjectives | 0 | 0 | 0 | 0 | 0 | 0 |
| Only العليم immediately after pronoun | 2 | 4 | 286 | 1 | 2 | 0 |
| Only الخبير immediately after pronoun | 0 | 1 | 3 | 0 | 0 | 0 |
| Question, alternative and denial triples, independently of reply | 3 | 0 | 7 | 0 | 6 | 3 |
| Those triples with a later lexical speech term in the window | 1 | 0 | 4 | 0 | 0 | 0 |
| Exact with ordered sensory continuation | 0 | 0 | 2 | 0 | 0 | 0 |
| Exact with all four continuation terms in another order | 0 | 0 | 1 | 0 | 0 | 0 |

The pronoun admits optional conjunction و or ف and optional ل. When present, إنك starts the reply and sets the left edge of the prior 48-token window. The right edge is the last adjective. The scan uses a separate lexical check for each speech term. An intervening standalone و in نادت و قالت does not break the frame. Counts in the top eight reply rows count reply starts, and a drop is an immediate pronoun-plus-one-adjective form. None of the dropped-adjective forms has a complete prior frame. The independent triple control counts each ordered هل, أو, denial triple within 48 tokens including the first token. One frame can supply two triples through two denial verbs.

| Record | Question and speech | Exact reply | First complete continuation |
|---|---|---|---|
| BH00505 | 19.64 هل, 19.71 او, 19.72 ينكرونه and 19.74 انكر, 19.83 قالت | 19.84 انت العليم الخبير | 20.19 اجد, 20.20 عرف, 20.22 كانك, 20.30 طوبي |
| BH03400 | 3.25 هل, 3.34 او, 3.35 ينكرونه and 3.37 انكروا, 3.41 نادت and 3.43 قالت | 3.44 انك انت العليم الخبير | 4.19 اجد, 4.20 رائحة, 4.22 كانك, 4.31 طوبي |

The reply moves from Bethlehem in BH00505 to the land of Syria in BH03400. The next qualifying speech is Sinai’s in BH00505 and al-Baṭḥā’s in BH03400. The first four-term continuation therefore crosses a paragraph and changes speaker in each work. In BH00505 the same first three tokens can also be paired with طوبي at 21.1, outside Sinai’s address. Counting every distinct tuple gives three ordered tuples over two replies. The other six orders, each attested once, all come from the same 72-word interval in BH00505. Their codes are 1324, 1342, 2314, 2341, 3124 and 3412, where the lexicon order is sensory verb, fragrance, كأنك, طوبى. They are overlapping lexical tuples. Repeated words in the window do not add speakers or independent passages.

The additional-BH prediction fails at the lexical screen. BB00055 30.117 supplies the only BB exact formula. Its local address is a prayer and supplies neither a qualifying question nor a continuation. BH02267 4.11 is the lone exact reply with a bare question and alternative at 3.45 and 3.51. The alternative asks whom the remembrance concerns, the people on earth or its creator. The reply formula belongs to a subsequent address to God. Among the independent triple candidates, BH08869 puts its clause’s first denial **before** أو and the retrieved انكر occurs later. BH00564 and BH11630 also supply denial in later clauses. AB00083 has the genuine alternative أو ينكر at 11.29–30, followed by a later قال introducing a saying attributed to Christ and without the reply formula. SA055 and SK007 illustrate why verbal and alternative tokens near one another need control for clause boundaries. In SA055 the alternatives classify what is transmitted and the subsequent denial terms belong to a different argument. In SK007 the two alternatives are حادث and قديم, and وانكرتم occurs in the conditional response.

The accepted fragrance terms in the first complete continuations are what is found, scent and fragrance, in the speech about the robe and reunion. Bare عرف can elsewhere encode the verb “know,” and فهل/أو proximity can also link different clauses. The two qualifying lexical continuations were checked against the local wording. Voice attribution comes from the surrounding grammatical subjects and speech, which the scanner does not infer.

## Titles and the explicit turn

Each full title occurs twice across all panels, giving two pairs in two BH records. The gap between first tokens is three in both cases. The third A anchor in BH01754 4.96 likewise gives good news to the land of Syria. It moves to rejection of the one who came and contains neither title nor either exact turn marker. There are no additional title-pair candidates, regardless of whether the auxiliary blocks are required.

| Record | A | B, purifier | C, builder | D, mount | E, agitation and breeze | Block starts |
|---|---|---|---|---|---|---|
| BH01217 | 4.33 بشر, 4.37 ببر الله | 4.42 بمطهر العلل | 4.45 لباني الهيكل | 5.5 الكرمل | 5.7 اهتز and 5.9 اهتزاز, 5.10 نسمة | ABCDE |
| BH02517 | 4.39 بشر, 4.42 ببر الله | 4.65 مطهر العلل | 4.62 باني الهيكل | 4.51 كوم الله or 4.58 بكرمل | 4.50 اهتز, 4.54 نسمة | AEDCB |

The reverse-of-blocks comparison holds A fixed. In BH02517 the E span encloses the first D mention, and the second D mention follows the complete E span. With بكرمل the sequence after A has the block order E D C B without overlap. A uses the news verb and ببر الله no more than six tokens apart, E uses the agitation and breeze terms no more than eight apart in either direction, and a complete sequence spans at most 120 tokens including its endpoints. The pair rule compares title start-to-start distance and admits a title prefix on the first noun, with the exact definite second noun. All qualifying combinations are retained, with an asterisk where A comes first and both D and E sit on the same side of the two titles.

| Control | BH01217 | BH02517 |
|---|---|---|
| تنكيس anchor | 6.5 التنكيس | None in the record |
| Highest/lowest anchor | 6.10 اعليهم | None in the record |
| From end of title-pair span to turn anchors | +60, +65 | — |
| From ببر to turn anchors | +69, +74 | — |
| Whole pair has both markers within ±48 | No | No |
| Whole pair has both markers within ±120 | Yes | No |

The ten BH occurrences of the exact highest/lowest turn include BH01217. There are 14 lexical occurrences of تنكيس in BH, 11 in AB, two in SA and four in SK. BB and QU have none by the scan rules. Only BH01217 has the exact good-news anchor in the same record as either marker. For the highest/lowest expression the scanner accepts both the separate and the attached conjunction. Distances to a pair measure from the nearest edge of its full two-title interval, with negative values for earlier tokens and zero inside that interval. Distances to the news anchor start from the token ببر. The 48- and 120-token counts are inclusive and cumulative.

In BH01217 ¶6 the turn introduces the example of the learned rejecting Jesus and a fisherman turning to the Kingdom. The nearest actual letter and numerical discussion in this record is ¶8. It starts with ṣād in ṣulḥ at 8.6, 189 tokens after the pair, and speaks of alif, hāʾ and the point. The numbers seventy, forty, seven and ten occur in the same paragraph at 8.100, 8.102, 8.105 and 8.107, respectively +283, +285, +288 and +290 from the title pair. The generic cues inherited from the earlier study do not capture these named letters and number words in the `numeric` and `letter` columns. The supplemental columns show the nearest number word and named-letter candidate. BH02517 has no comparable exposition in the scanned record.

## Tables and reproduction

- [Panel counts](panel-counts.tsv) gives totals for each corpus panel.
- [Replies](replies.tsv) lists exact and near formulas, their prior frames and the sensory tuples.
- [Alternatives](alternatives.tsv) lists the independent question and alternative triples.
- [Title pairs](title-pairs.tsv) gives positions, block orders and cue distances.
- [News anchors](news.tsv) gives every exact ببر الله, associated verbs and distances.
- [Turn markers](turns.tsv) lists each lexical reversal and explicit highest/lowest form.

Run `python3 -B scan.py INVENTORY SCHOOL QURAN_JSON` to regenerate the TSVs. Run `python3 -B verify.py INVENTORY SCHOOL QURAN_JSON` to generate the same tables in a temporary directory and check byte identity.
