# From visible features to a new reading

[Overview](README.md) · [Previous Arabic and Persian trials](../two-openings/README.md) · [Coordinates and grades](data/outcomes.csv)

The procedures below are experiments. The Writings do not prescribe them in the passages cited. Reading new words is the objective. A numerical pattern, marked spelling or recognizable quotation can help locate a passage without being the result sought.

## Twelve addresses

Claude suggested moving diagonally through the verb clauses of addresses to the members of the Temple. The address order can be checked in the [Súriy-i-Haykal](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/summons-lord-hosts/) and the [inventory text](https://portlandiator.github.io/PI_browser/?id=BH00007&paragraph=19&lang=original). The paragraph numbers here follow the inventory.

* **Members** in BH00007 ¶¶21, 22, 23, 63, 66 and 69. The named parts or faculties are eye, hearing, tongue, foot, breast and heart. The original request for ten separate member addresses cannot be met.
* **Temple** in ¶¶19, 20, 33, 38, 74 and 83. The headings without an individual member address the Temple directly.

We [fixed the adaptations](temple-plan.md) after counting the headings. Two separate tagging passes agreed on 176 verb positions. This is exact agreement of two calls to the same model, without independent adjudication of ambiguous unvowelled words. A working unit begins at one agreed verb and ends just before the next, limited to 3–7 words. Separate particles do not move with the verb. A unit can cut a grammatical clause in the wrong place.

1. Take the first unit in one address, the second in the next and so on. Use both sets in paragraph order. Even allowing a paragraph to be skipped if short, this reached eight out of ten. The first five units took 28 words, outside the planned 18–25.
2. Take units 1, 2, 1, 2, 1, 2 across six addresses, comparing 2, 1, 2, 1, 2, 1. Among the members, ¶22 had only one eligible unit. The Temple addresses supplied both readings.
3. Take the first four-word block in address one, the second in address two and so on. Compare every cyclic rotation. This was possible for six members and for four Temple addresses. The shorter Temple comparison had been specified in advance. ¶38 has only 21 words after the heading. Among the six member selections, zero began at an agreed verb.

[Room in each address](data/room.csv) · [All tags](data/morph-tags.csv) · [Adjacent verb spans](data/verb-pairs.csv) · [Lost cases](data/temple-counts.csv) · [Actual selections](data/temple-units.csv)

### Why the best-sounding address falls apart

The six-Temple verb reading, `556fdf95` and `d82cde28`, received two 2s at both lengths. The first cut gives **قم بنفسک علی شأن | خلق بین الأرض و السّمآء و**. The listener expects to learn how to arise. “Created between earth and heaven” does not clearly complete that expectation. The later instruction about taking the reins makes sense on its own. In the [source](https://portlandiator.github.io/PI_browser/?id=BH00007&paragraph=19&lang=original), the omitted next verb is یقومنّ. Removing it separates the opening instruction from what follows as its consequence.

The scores for the two fixed-width diagonals were 1 and 1 for members, 2 and 2 for the shorter Temple opening, and 1 and 1 for each full selection. All three unbroken comparisons earned two top scores at both lengths. No rotation passed.

## Around a quotation

Claude proposed taking Persian on one side of an Arabic quotation and continuing after a different one. We limited the [test](quotations-plan.md) to auditable **parallels** with the [Arabic Qur’án](https://cdn.jsdelivr.net/npm/quran-json@3.1.2/dist/quran.json). A unique four-word anchor of 13 or more letters expands as far as the exact normalized wording extends within that verse and paragraph. A common phrase can coincide accidentally. A longer quotation can extend beyond these bounds. The residual paragraph determines the language label, so some selected words on the margins may themselves be Arabic.

* The verb-filtered Persian version needed twelve eligible interruptions in one work. Its nine eligible interruptions were in nine different BH works. No BB paragraph passed.
* The fixed version took four words before the first parallel, four after the second, and so on. Six selections give the 24-word opening. Six more complete 48 words. The comparisons exchanged sides or read both sides of the first, third, fifth and subsequent odd sites.
* The Persian Bayán (BB00001) had 17 eligible Persian paragraphs. The Kitáb-i-Íqán (BH00002) had 33. These were the only two qualifying Persian records. In Arabic, 18 BB records had at least twelve. Digest order selected the Book of the Spirit (BB00009) and the summary of the Book of Names (BB00016). The largest BH Arabic count was eleven.

The four main readings and both alternatives in each case received no joint top score at either length. Among their four continuous comparisons, two passed at opening, two at full length, only one at both. This limited sensitivity narrows what the failures tell us. [All matching sites](data/q-sites.csv) · [Sample](data/q-screen.csv)

## Written marks

At [BH00564 ¶5](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/886206003/1) Bahá’u’lláh mentions two types of constrained verse, riddles and reversible writing. The words **دعوها باسمی** direct writers to set them aside in His name. In the [earlier investigation](../dotted-verse/README.md), the named devices supplied possible literary context. We use them as locations in a new [reading experiment](marks-plan.md). The reference is a caution about assuming authorial intent.

* **Opposite words.** Use a pair with one word made entirely of pointed letters and the other made entirely of unpointed letters. See [Maṭlūb's description of khayfāʾ](https://books.rafed.net/view/1992/page/487).
* **Alternating letters.** Use a word of five or more written letters that alternates the two types. Treat lām-alif as one unpointed unit in the alternation check.
* **Reversal.** Use one normalized word reading the same backwards, at least three letters and two distinct letters. This finds common words too.

The [primary screen](data/mark-census.csv) found 94,330 opportunities across the three definitions. The same location may qualify under two definitions. For each available marker, author and language we took a work by digest order and kept three words after each of eight successive marks. Twelve samples represent eleven work identifiers. BB00001 occurs twice. Compare words just before and words displaced one later. Each reserve is four more selections by the unchanged method.

### Sensitivity to final yá

What if a final yá is classed as unpointed throughout? Of the first eight selected sites in four works per category, **17 of 32** opposite-word sites remained among the first eight, only **2** in the same ordinal slot. For alternation the figures were **28 and 20**. Reversal stayed at **32 and 32** by construction. The change affects classification, not spelling or order in the source. This is a sensitivity test on prepared script. It cannot establish which form appears in a particular manuscript. [Every selected site](data/mark-windows.csv)
