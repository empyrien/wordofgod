# Two close readings of “hear the call”

[Forecast before checking the pages](call-plan.md) · [Underlying comparison](remaining-witness-plan.md) · [Length results](coarse.json) · [Address results](call-score.json) · [Code for sums](coarse.py) · [Code for phrases](call_score.py)

**Neither near match became exact.** A further test of paired multiples of 19 initially had a very small tail probability. One repeated expression accounts for the excess.

## Why test 8 and 19?

Take the last two verses of [Qur’án 112](https://quran.com/112). In ordinary written-letter counting the first eight letters sum to 190. The last nineteen sum to 361. A word ends at the split. In the Simple Qur’án, 4,441 whole-word spans have those two lengths. Twelve give the first sum, three the second and one gives both. There is also a numerical match without the length condition at [9:108](https://quran.com/9/108), فيه فيه followed by رجال يحبون أن. Its parts have 6 and 11 letters.

One less restrictive test had turned up عليه بهاء الله, a familiar honorific. The first group عليه gives 115, and the next two words give 9 + 66 = 75. Together these give 190 despite missing 114 and 76 separately. In the BH inventory, among 18,692 groups of value 190 with room for another word, the honorific alone accounts for 3,219. Two paragraphs use it before الأبهى هم در این, giving differences **+1, −1, −1, −1** when compared with 114, 76, 50 and 311. Different people are being discussed.

* [BH01747 ¶13](https://portlandiator.github.io/PI_browser/?id=BH01747&paragraph=13&lang=original) has **٩ ٦٦ [بهآء اللّه]**. The letter-only inventory uses words supplied in brackets. The numeral reading also gives 75, but it cannot establish the number of written letters in the document. The [published extract](https://bahai-library.com/bahailib/567.pdf#page=878) and [Ḥuqúqu’lláh entry](https://www.bahai.org/r/494773255) checked here do not print that passage.
* [BH00484 ¶13](https://portlandiator.github.io/PI_browser/?id=BH00484&paragraph=13&lang=original) spells out the words. [Its catalogue record](https://bahai-library.com/inventory/BH00484/) lists Or. 15717.014. I could verify only a different passage in [Áyát-i-Iláhí 2, p. 286](https://bahai-library.com/bahailib/13.pdf).

## The two closest passages

In BH there are 80 exact matches for 190 followed by 361 with arbitrary lengths. Thirteen begin with the honorific. **None** meet both length conditions. In all 226,320 spans with the two lengths, allowing an error of two on each side gives just these.

| Source | 8 letters | 19 letters | Values |
| --- | --- | --- | --- |
| [BH07079 ¶2](https://portlandiator.github.io/PI_browser/?id=BH07079&paragraph=2&lang=original) | الفائزين | سمع النداء واجاب موليه | 189 and 361 |
| [BH11130 ¶70](https://portlandiator.github.io/PI_browser/?id=BH11130&paragraph=70&lang=original) | ايوب اسمع | النداء من الجهة العليا | 190 and 363 |

The first says someone heard the call. The second addresses Ayyúb and tells him to hear the call. Word order and the extra alif matter. In the first, the expression begins the second group. In the second, the group boundary falls inside the expression. Requiring the two words to be identical gives **no shared pair**.

[INBA 18, p. 506, left page, lines 2–3](https://www.datocms-assets.com/74307/1659043719-inba_v018.pdf#page=254) supports the yāʾ form موليه. My prediction of مولاه failed. This first check is particularly sensitive to how the hamza and its seat are counted. For the second, the [Bahá’í Reference Library, near the close](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/138668713/1) and [Yádnámiy-i-Ibn-i-Abhar, p. 118](https://adibmasumian.files.wordpress.com/2021/01/yia.pdf#page=114) both support the predicted wording. The two-point discrepancy remains in both.

The two forms of the expression occur 440 times within BH paragraphs. They occur inside 112 eligible spans, with 100 distinct wordings. The comparison among BB, AB and ten earlier Arabic books predicted another example this close. It gave **zero**. Among 87,892 AB windows four contain either expression, among 72,719 earlier windows two do, and among 95,804 BB windows none do.

The pair drew attention after selection. Comparing any two adjacent words, allowing an initial alif on the first, gives 353 shared pairs in 100,000 random pairs of BH windows. Among actual pairs of windows that could fall under the same ±2 thresholds around *some* two numbers, and excluding identical windows, **41,740 of 906,680** have some shared pair. Restricting both sums to at most twice the target numbers raises that figure to **11,958 of 111,897**. Similar numerical location and repetition of familiar words are related. This exploratory control is not a p-value for the selected wording.

## A test of name followed by command

Ayyúb, ايوب, is 19. اسمع is 171, or 9 × 19. Can a name divisible by 19 help predict a following word divisible by 19? I specified a simple spelling filter for addresses after يا. It includes some ordinary nouns and words that are not imperatives. The comparison swaps the second words among the retained pairs, keeping both sets of marginal frequencies. The one-sided tails are the exact hypergeometric probabilities under that model alone.

| Unit | Pairs | Both multiples of 19 | Expected | Upper tail |
| --- | ---: | ---: | ---: | ---: |
| All positions | 2,665 | 64 | 25.78 | 3.77 × 10⁻¹⁴ |
| First qualifying address per work | 1,590 | 54 | 21.58 | 4.12 × 10⁻¹³ |
| Each distinct two-word form once | 1,171 | 5 | 5.86 | 0.717 |
| Exclude عبد, a check added after inspection | 2,562 | 8 | 7.67 | 0.509 |
| All following forms except اسمع | 2,262 | 0 | 1.81 | 1 |

Every one of the 64 successes has اسمع. Of these, **56 are عبد اسمع**. The others have عباس three times, يحيي three times, ذاكري once, and ايوب once. Repetition continues across separate tablets. Restricting the second word to اسمع in advance makes the second value certain. There is then nothing for numerical selection to explain about that word. For the specific 19 → 171 result, only the original occurrence qualifies. The full address comparison has an upper tail of 0.152 for this more specific combination.

**Conclusion.** Keep this as a warning about how repeated language can dominate a statistical comparison even when sampled once per document. It does not establish a productive rule for selecting the next word.
