# A numerical rule gives an initial. What gives the order within that initial?

The closest parallel we found to the internal ordering of the names in [‘Abdu’l-Bahá’s commentary on the Pen](pen.md) is **a particular traditional enumeration of divine names**. In one earlier text 79 of the 86 headwords recur exactly after normalizing spelling. Group the shared words by the first letter after ال and count which comes before which. Across 16 groups with at least two common words, **147 of 168 pairs retain their relative order**. Two other traditional orders fare much worse. This is evidence for an inherited order or common repertoire. It is not evidence for a new message.

[What we knew when we chose the comparison](catalogue-plan.md) · [All groups and exceptions](catalogue-groups.csv) · [Exact counts](catalogue-groups.json) · [Calculation](catalogue.py)

## See it in the bāʾ group

| Position | Earlier enumeration, keeping the eight bāʾ names | Commentary on the Pen |
|---:|---|---|
| 1 | البصير | البصير |
| 2 | **الباقي** | **البديع** |
| 3 | **البديع** | **الباقي** |
| 4 | البارئ | البارئ |
| 5 | الباطن | الباطن |
| 6 | الباسط | الباسط |
| 7 | البر | البر |
| 8 | الباعث | الباعث |

These eight are scattered among other names in the earlier list. Once brought together only one pair changes order. Numerically each has exactly the same initial. See [the beginning of the bāʾ group on p. 135](https://bahai-library.com/bahailib/258.pdf#page=138) and [its continuation on p. 136](https://bahai-library.com/bahailib/258.pdf#page=139).

The wāw group does something else. Number its seven members by the earlier order. In the Pen they appear **1, 4, 3, 2, 6, 7, 5**. The interior segment 2–4 reverses, then 5 moves to the end. In the mīm group we see **2, 1, 3, 5, 4, 7, 6, 8**. In ḥāʾ (ح) all six common words stay in order. The two khāʾ words exchange places. There is no common command to reverse. At least 14 of the 79 shared items would have to move to reproduce every group. Thirteen of 16 groups keep the same first **shared** item.

## Which tradition?

The first match was a complete seven-name run of ghayn then fāʾ, from الغفور through الفالق. It occurs both in the Báb and Bahá’u’lláh study's **earlier comparison panels** and in [the Pen, p. 140](https://bahai-library.com/bahailib/258.pdf#page=143). The two earlier texts also contain الوتر, الوهاب, الواسع in reverse of the Pen order *with other names in between*. The [two sequences](pen-catalogues.csv) share 91 written headwords, all in the same order, including a contiguous stretch of 32. **They are not two independent replications.** The surrounding attributions are different.

* **ET05v04**, [al-Majlisí, Biḥār al-Anwār, vol. 4, pp. 186–187](https://raw.githubusercontent.com/OpenITI/1125AH/79224e0b65eeb57a34a2b964f4663b5c61b889b6/data/1111Majlisi/1111Majlisi.BiharAnwar/1111Majlisi.BiharAnwar.Shia001432Vols-ara1). The heading refers to al-Tawḥīd and the chain includes Ja‘far al-Ṣādiq. Compare [a published discussion of the enumeration attributed to al-Ṣadūq](https://saraer.org/uploaded/shaaer/shaaer_101/parts/full.pdf#page=30). Our calculations use the pinned Arabic in al-Majlisí. The account specifies 99 names. Counting الله and الإله separately and taking قاضي الحاجات, كاشف الضر and خير الناصرين as one each gives 100 entries here. Do not force the target number by deleting a term.
* **IT07**, [al-Kaf‘amí, al-Miṣbāḥ, chapter 32](https://raw.githubusercontent.com/OpenITI/0925AH/d09b86e88061df914c2ed4e0e5d733d339ce5381/data/0905IbnCaliTaqiDinKafcami/0905IbnCaliTaqiDinKafcami.Misbah/0905IbnCaliTaqiDinKafcami.Misbah.Shia001399-ara1), paragraphs 314–316 by our indexing. The first version is introduced through Ibn Fahd and a report from al-Riḍā. It has 99 under these conventions. The other two enumerations follow it directly. See [their full parsed entries](catalogue-later.csv). The first of the alternatives repeats words and gives 96 entries under this division. The latter gives 99. Use the first occurrence when scoring repeated names. We have not adjudicated the historical authenticity of the traditions.

The strongest unbroken overlap came to our attention **before** this measurement. An exact permutation calculation asks how unlike arbitrary order the match is *given these sources*. All shared names and their initial classes are held fixed. We independently permute within each class. Adding the possible inversion counts successively for each inserted word gives the exact distribution, accounting for the many pairs that share a word. We also freeze the first shared name in each later group and score only the remaining pairs. The exact tail areas are descriptive, one-sided and unadjusted for the investigation that led to these sources.

| Compared with the Pen | Words shared | Pairs in order | After freezing first | Tail area after freezing |
|---|---:|---:|---:|---:|
| al-Majlisí | 79 | **147/168** | **93/111** | 0.0000000232 |
| al-Kaf‘amí, first | 76 | **137/155** | **85/101** | 0.0000000759 |
| al-Kaf‘amí, second | 53 | 52/84 | 28/50 | 0.296 |
| al-Kaf‘amí, third | 54 | 49/84 | 27/49 | 0.332 |
| Sort by abjad letters after the article | 86 | 113/208 | 82/144 | 0.133 |
| Sort by modern Arabic alphabet | 86 | 97/208 | 69/144 | 0.659 |

For al-Majlisí the corresponding all-group tail area is 4.20 × 10⁻¹⁴. Across **different** initials only 1,898/2,913 comparisons go the same way, about 65%, and the longest common subsequence across the entire list is 31. That is why this is a claim about order **inside** groups. No exact intermediary, direction of literary borrowing or first discoverer is established. The [dense-window comparison](catalogue-series.csv.gz) returned 15 cores with 30 different matching words in 180, all in the earlier ET and IT panels. No new source passed the forecast of at least 60 shared names, 12 multi-name groups and more than 90% in order. Using actual surrounding context instead of the exact quotation brings in earlier mentions and reduces agreement. The search cannot exclude a source with a different spelling, missing words or commentary between entries.

## Can we carry that ordering into the Báb and Bahá’u’lláh?

Take two neighboring *different* names in the vocabulary of 86 with the same initial, in one paragraph and at most five word steps apart. For each source score only pairs whose members it contains. Compare increasing relative order with exact adjacency in the source. With one vote per pair, give each distinct unordered pair one vote for the more frequent direction and retain ties.

| Comparator | Occurrences in order | Next in full list | One vote per work and pair, forward / reverse / tie | One per pair in the corpus, forward / reverse / tie |
|---|---:|---:|---:|---:|
| al-Majlisí → BB | 903/969 | 886 | 267 / 30 / 2 | 8 / 12 / 1 |
| Pen → BB | 889/972 | 871 | 259 / 41 / 2 | 6 / 15 / 2 |
| al-Majlisí → BH | 1,021/2,091 | 372 | 936 / 951 / 9 | 13 / 9 / 5 |
| Pen → BH | 1,032/2,139 | 392 | 946 / 989 / 9 | 18 / 15 / 5 |

In the Báb, 750 uses of الرحمن الرحيم and 119 of الأول الآخر do most of the work. The reduced count exposes how few other pairs agree. Even the *second* list in al-Kaf‘amí gets 906/957 and 975/1,016 in the two panels, on a different subset that includes frequent formulas. Automatic ascent cues in the preceding forty words give 2/5 reversals for BB and 9/18 for BH against al-Majlisí. Descent cues give 7/10 and 46/104 forward. These include unrelated references to revelation. We did not find wording making such movement a direction switch.

* The only BB triple in **exact reverse consecutive** order in the Pen is in [the Báb’s commentary on the Hidden Treasure, p. 61](https://oceanoflights.org/file/Publications-02_10.pdf#page=61). He gives **القائم** first, followed by **القيوم القدوس القديم** with conjunctions. The Pen has القديم القدوس القيوم. The first name is absent from that list. Al-Majlisí has the same relative direction as the Pen with intervening names. The Báb goes on to discuss one hundred, twenty hāʾs and fives. The arithmetic 20 × 5 = 100 is clear. The names have four written letters without the article and six with it. Counting each as five would require explaining the unit. See also [the failed continuation of steps of 14](../equal-names/steps.md). None of these counts selects the order. Removing BB00090 leaves one triple, a heading in [BB00199](https://portlandiator.github.io/PI_browser/?id=BB00199&paragraph=1&lang=original), in neither direction. The proposed three-name forward recurrence fails.
* In BH there are 21 triples comparing relative direction. In the al-Majlisí comparison six run forward, eight backward and seven in another order. The six forward examples reduce to the same three ʿayn words العليم العزيز العظيم, often separated by a new formula. The reverse side includes “great” modifying a tree, favor or cause. [BH02218](https://www.bahai.org/r/887738228) has an unmistakably continuous **القوي القاهر القدير**, reversing the relative order of those three in both catalogues. They are not neighboring entries in either source. [BH00362](https://www.bahai.org/r/472575841) has القريب, القوي, القدير in that relative order, reversing al-Majlisí but missing the Pen order. No movement cue precedes either qāf group in the specified window. No BH run of three **consecutive entries** in the Pen was found.
* With BH00089 and BB00090 excluded and intervening words permitted within 40 steps, there are 12 and 19 distinct ordered triples common to al-Majlisí in BB and BH, of which 5 and 2 increase and 0 and 5 decrease. No universal direction survives this relaxation.
* The [earlier 200–20–2 example](pen-test.md) can still be picked out by initials using the earlier lists, but they do not choose all three exact headwords. No new three-headword run emerged using each earlier catalogue's own entries. In the [361-name table](../two-names/names.csv) a looser 12-in-100 scan on the last column with articles supplied attains 10/18 within-initial comparisons, below the catalogue signal. Some BB dense hits stem from the [same transmitted quotation](../three-sources/README.md).

[Pair positions](catalogue-pairs.csv.gz) · [All comparisons](catalogue-pairs.json) · [Relative triples](catalogue-triples.csv) · [Wider check](catalogue-wide.csv.gz) · [Own-vocabulary trials](catalogue-prior.json) · [Search](catalogue_search.py)
