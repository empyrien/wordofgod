# Which information selects a word?

[Prior exposure and tests](two-scales-plan.md) · [Script](two_scales.py) · [All combinations and search locations](results/two-scales.json.gz)

**A total and two endpoints can select one written form.** In this case the answer is already known. A distinctive feature of the Báb’s example is the possibility of checking the position of a repeated letter against outside vocabulary.

### What is already known

[Mohammad Norozi’s discussion of the Epistle of Qāʾimiyyat](https://www.holy-writings.com/?a=SEARCH&d=%2Fen%2FBah%C3%A1%27%C3%AD+Faith%2F2+-+Bah%C3%A1%27%C3%AD+Studies%2FArticles+%28unpublished%29%2FThe+Epistle+of+Qa%CA%BEimiyyat.txt&i=fa&q=mercy&w=%2Fen%2FBah%C3%A1%27%C3%AD+Faith%2F2+-+Bah%C3%A1%27%C3%AD+Studies%2FArticles+%28unpublished%29) explicitly notes the equality. See also [Stephen Lambden on the recipient](https://hurqalya.ucmerced.edu/node/4051). The Báb Himself gives the names together in [BB00047 ¶55](https://portlandiator.github.io/PI_browser/?id=BB00047&paragraph=55&lang=original).

| Form | Ordered values | Total |
|---|---|---:|
| شيخ علي, Shaykh ʿAlí | 300 + **10** + 600 + 70 + 30 + **10** | 1,020 |
| عظيم, ʿAẓím | 70 + 900 + **10** + 40 | 1,020 |
| ش خ ع ل ي, inventory in [¶54](https://portlandiator.github.io/PI_browser/?id=BB00047&paragraph=54&lang=original) | 300 + 600 + 70 + 30 + **10** | 1,010 |
| عظم | 70 + 900 + 40 | 1,010 |

The five written letters agree exactly with keeping the **last** yāʾ of شيخ علي. A first-occurrence rule would give شيخعل. The passage mentions a repeated ten. The syntax around the thousand and ten includes a negative in PI, and the [Cambridge-based online reading](https://oceanoflights.org/bab-camb-21-044-060-ar/) has a gap in place of the letters. The spellings in ¶53 also differ. The counts describe possible readings of a particular passage. They do not establish a general rule that the Báb drops the first of two identical letters.

## Can we put back the missing ten?

One ordinary letter has value 10. Six insertion sites give five different strings because putting a yāʾ immediately before or after the existing final yāʾ gives the same result. We looked for **all five**, joined or separated at any one boundary, outside both source records. Only شيخعلي and شيخ علي were attested.

| Collection | Two tokens | Joined |
|---|---:|---:|
| Báb | 3 | 0 |
| Bahá’u’lláh | 3 | 9 |
| ‘Abdu’l-Bahá | 16 | 1 |

These are counts of forms. In [BH00005 ¶146](https://portlandiator.github.io/PI_browser/?id=BH00005&paragraph=146&lang=original), for example, the matched علي can function as the preposition ʿalā. Matching a string does not identify a person.

## Can we supply the middle letters?

[BB00288 ¶13](https://portlandiator.github.io/PI_browser/?id=BB00288&paragraph=13&lang=original) refers to an initial ʿayn and final mīm. العظيم appears in the passage. Which name the possessive refers to needs interpretation. Combining the bare total from one text with those endpoints from another is our test. If we also supply length four, **1,020 − 70 − 40 = 910**. The only ordered middle pairs are ظ ي and ي ظ. Arithmetic leaves two of 1,078 possible strings at this total. At 1,010 there are eight endpoint fits among 1,450 strings.

Drop the length condition and use every attested spelling restricted to the 28 primary letters. Each collection has both عظمي and عظيم after specifying the initial. Only the latter ends in mīm.

| Collection | 1,020 | Plus initial ع | Plus both ع and م | If only final م is given | 1,010 with both |
|---|---:|---:|---:|---:|---|
| Báb | 45 | 2 | 1 | 7 | عظم |
| Bahá’u’lláh | 41 | 2 | 1 | 5 | عظم and عذرم |
| ‘Abdu’l-Bahá | 37 | 2 | 1 | 1 | عظم |

Allowing deletion of one initial ال before counting changes the first column to 50, 42 and 37 and leaves the unique endpoint answer intact. Keeping the article on العظيم yields 1,051. With the broader alphabet but no article removal the original candidate counts become 47, 44 and 42 and the endpoint answer remains the same.

### How surprising is that?

For each four-letter spelling in each collection, ask whether any other four-letter spelling fits the clues. These are numbers of individually identifiable forms.

| Collection | Types | Sum alone | Both endpoints alone | All three |
|---|---:|---:|---:|---:|
| Báb | 10,162 | 193 | 84 | 7,809 |
| Bahá’u’lláh | 10,216 | 178 | 71 | 8,143 |
| ‘Abdu’l-Bahá | 10,065 | 201 | 54 | 8,110 |

The target’s endpoint pair alone leaves 23, 25 and 23 four-letter spellings respectively. The three clues together are informative, but such uniqueness is common, about 77–81%. We already knew the target and chose the clues from related passages. No discovery probability follows.

## Can we tell which operation to use?

- In [¶52](https://portlandiator.github.io/PI_browser/?id=BB00047&paragraph=52&lang=original) the [parallel edition](https://oceanoflights.org/bab-camb-21-044-060-ar/) supplies 128. Adding the digits of حسين gives 11, and raising that by a factor of ten gives 110, the value of علي. This is a local example.
- [BB00288 ¶8](https://oceanoflights.org/bab-camb-21-060-063-ar/) mentions two pairs of alifs, هو and the name of the Beloved. Adding 11 and 11 gives 22, the value of **حبيب** without the article. Writing the elevens side by side instead gives 1,111, the value of **ظهور**. Juxtaposition is a conjecture. Using the written articles would give 53 and 1,142.
- [BB00047 ¶57](https://portlandiator.github.io/PI_browser/?id=BB00047&paragraph=57&lang=original) links the One, a name’s figure and the name of manifestation. Simply adding 1, 19 or 50 to 1,010 or 1,020 does not yield 1,111. Other combinations can get there, including 1,010 + 101 (عال) or 110 + 1,001 (رضا). A matching result cannot select the operands by itself.

The search saved 478 loose endpoint windows. Ten also had a flag for one of the chosen numbers, with overlapping windows around the known discussion. Other hits include a table in [BH00132 ¶26](https://portlandiator.github.io/PI_browser/?id=BH00132&paragraph=26&lang=original), [BB00027 ¶31](https://portlandiator.github.io/PI_browser/?id=BB00027&paragraph=31&lang=original) on shapes and part of a larger number in BB00072 ¶12. Neither this screen nor the associated searches for expressions about two elevens furnished another clear instance with a given numerical source and both endpoints. The operation for joining to the One remains open.

The most productive result came from a different kind of match. [A worked example of a **remainder**](remainder.md) names only the last letter. It supplied the next test.
