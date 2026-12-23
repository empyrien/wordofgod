# The third letter can be the second alif

**An attested distinction, and a limit.** The Báb can count how many times a letter appears in a word. In His commentary on the Sūrat al-Kawthar the *second alif* is the third written letter. This makes one interpretation of [a difficult line in the Qayyúmu’l-Asmá’](center-plan.md) possible. The grammar is different enough that it cannot settle that reading.

## A control with a visible answer

At [¶9](https://portlandiator.github.io/PI_browser/?id=BB00007&paragraph=9&lang=original) the cited text starts إنا أعطيناك. At [¶49](https://portlandiator.github.io/PI_browser/?id=BB00007&paragraph=49&lang=original) the gloss on its first word proceeds through alif, nūn, alif, and a concealed fourth component. When the discussion turns to **writing** these letters at [¶¶51–54](https://portlandiator.github.io/PI_browser/?id=BB00007&paragraph=51&lang=original) the order is exceptionally clear. A shadda is not being drawn as a second nūn.

| Order in writing | Letter | Order within the letter | Word used in the explanation |
|---:|---|---|---|
| 1 | إ | first alif | آلاء, favors |
| 2 | ن | nūn | نور, light |
| 3 | ا | second alif | أمر, command |

Compare [the first alif, INBA 53, p. 198, last two lines](https://www.datocms-assets.com/74307/1659040814-inba_v053.pdf#page=200), [nūn and the second alif, p. 199, lines 2–5](https://www.datocms-assets.com/74307/1659040814-inba_v053.pdf#page=201) and the [typeset text, printed p. 17, lines 11–15](https://oceanoflights.org/file/Bab-BKW-06.pdf#page=18). The typeset text says it is based on INBA 53. In [a second copy, ks013](https://bayanic.com/lib/scan/sacred/Point/Kowthar/ks013.jpg), compare the last two lines on the right with lines 1–4 on the left. This appears to read من الف الاول and then من الالف الثاني, with a different article and first ordinal ending. All show the same order. No claim of independent descent. The image checks concerned these clauses only.

## Is the syntax identical?

No. Compare the words around the ordinal.

| Record | What precedes “second” | What follows | Status |
|---|---|---|---|
| [BB00007 ¶54](https://portlandiator.github.io/PI_browser/?id=BB00007&paragraph=54&lang=original) | من ألف | في الكلمة الأولى | alif → nūn → alif. The gloss on the second alif follows the intervening nūn. |
| [BB00002 ¶622](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=622&lang=original) | مركز الميم **من** | من حرف اسم محمد العربي | An extra من after the letter. No series of other letters from the same name in [the preceding verse](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=621&lang=original) or [the following one](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=623&lang=original). |

The narrower comparator requested in [the query plan](ordinal-plan.md) did not occur elsewhere. Even if one takes “second” to identify the second written letter in the latter case, the center could still be associated with mīm in some other way. I would leave an interpretive translation to specialists.

## All four searches

The query used masculine, feminine and short definite forms (enumerated in [the code](ordinal.py)). It has a small explicit list for inflections of اسم, no lemmatization and no expansion of tokens with additional particles. Thus, for example, والثاني is not الثاني. The result describes this search in [these texts](../partial-inventory/snapshot.json). It does not establish absence in other transcriptions. The sets overlap.

| Scope | Báb | Bahá’u’lláh |
|---|---:|---:|
| All ordinal tokens | 5,562 | 1,828 |
| A. Letter name + من + ordinal | 2 | 0 |
| A also followed by من + a letter cue | 1 | 0 |
| B. Letter name + ordinal | 42 | 2 |
| B also followed by من + a letter cue | 0 | 0 |
| C. من + ordinal + من + a letter cue | 1 | 0 |
| D. Ordinal + من + a letter cue, then a name cue within three words | 1 | 0 |

The single C and D are both the starting passage. The other A [BB00016 ¶13](https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph=13&lang=original) runs “from the first to the thousand/alif” with no corresponding spelling. B mixes genuine repeated-letter discussions, month abbreviations, numbers, common words and other homographs. There are two ordinals within 29 positions of a Muḥammad token in BB00002. The other, [¶1650](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=1650&lang=original), concerns the first scene of testimony. It does not count mīms.

## “Center” itself

In the same work the Báb speaks of the center of kāf [¶1152](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=1152&lang=original), bāʾ [¶2217](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=2217&lang=original), and kāf in a word of command [¶2655](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=2655&lang=original). Also compare the point of the bāʾ in the center of fire [¶315](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=315&lang=original), and the center of alif [BB00238 ¶3](https://portlandiator.github.io/PI_browser/?id=BB00238&paragraph=3&lang=original). Thus “center of a letter” does not require a duplicated letter. Two immediate يا hits are vocatives. The other adjacent mīm in [BB00029 ¶69](https://portlandiator.github.io/PI_browser/?id=BB00029&paragraph=69&lang=original) occurs in verse introduced as a quotation. See [all 26 proximity pairs](center-pairs.csv).

## Reproduce

The plan is at 164cf9b, the program at 7500c3a, before the new queries ran. Earlier concordances and work by other contributors already include some of these texts. The control was selected from the output and cannot count as a blind prediction.

```sh
python3 -B research/opus-pentacle/ordinal.py .work/collection .work/ordinal --contexts
diff research/opus-pentacle/ordinal.csv .work/ordinal/ordinal.csv
diff research/opus-pentacle/ordinal.json .work/ordinal/ordinal.json
```

SHA-256 for the copy of INBA 53 checked here is `f9d31e73b086bb53388a8667dd8bdccf5ba3645252bb97a8330af9c6c7b1d66d`. The typeset PDF gives `a121d63f77760f55c6ce37b2ddeb94b8b4ee7a2f1c9bda7c39ed2c41a526264b`. Copy ks013 gives `f704cd01e4486a98e53dbcf1d9708176a7838f3d9d055a3bebbe2030b795663e`.
