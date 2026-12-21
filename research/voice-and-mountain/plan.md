# Could the surrounding image tell us which consonant to read?

In the [earlier test](https://github.com/empyrien/wordofgod/blob/c2a113b74d526711f9f0d7e705709497e17e2ad2/research/the-two-bows/first.csv), just four first pairs in 278 works of Bahá’u’lláh had ش before ض. In one, [BH01816 ¶2](https://portlandiator.github.io/PI_browser/?id=BH01816&paragraph=2&lang=original), a mountain is humbled. [Qur’an 59:21](https://quran.com/59/21) already uses the first word in this very construction. In another, [BH00348 ¶17](https://portlandiator.github.io/PI_browser/?id=BH00348&paragraph=17&lang=original), a face and body are assigned different expressions. The obvious hypothesis is literary. Some nouns attract one root more than the other, including in places without the pair. The first question now concerns **individual words**.

## What is already known

We have seen the complete list of matching pairs and examples with necks, voices, faces, bodies, souls and a mountain. We know the five Qur’anic examples below and a precedent for necks and voices in the Prayer of the Signs. We have not yet searched for these associations across the words left over after setting aside the earlier paired works. These are new measurements on a familiar corpus. They cannot establish a unique origin.

## Test of individual words

1. Take the [same regular expression and corpus rules](../the-two-bows/plan.md) and mask the distinguishing consonant in *every* marked word. Exclude all works supplying **any** row of the previous pairs file, even different spellings or the comparison set. Exclude the nine initial works plus BB00037, BB00338, BB00668, BH01371, BH00478, AB01450, AB00234, AB09394 and BH03676 if any remain. This sacrifices coverage to reduce the risk of teaching the answer to the test.
2. Use five cues from a prior text. Each predicts a letter between two possible roots, with the rest of the form held fixed. Only the following singular and plural spellings count.

| Cue | Forms | Predicted consonant | External example |
|---|---|---|---|
| Neck | عنق اعناق رقبة رقبه رقاب | ض | [26:4](https://quran.com/26/4) and [the Prayer of the Signs](https://ablibrary.net/book_content/b/4470/425?lang=fa) |
| Voice | صوت اصوات | ش | [20:108](https://quran.com/20/108) |
| Face | وجه وجوه | ش | [88:2](https://quran.com/88/2) |
| Heart | قلب قلوب | ش | [57:16](https://quran.com/57/16) |
| Mountain | جبل جبال | ش | [59:21](https://quran.com/59/21) |

Allow one initial و or ف, then optionally ب or ل, then either the article ال or one of the suffixes ي ك ه ها نا هم كم كن هن هما كما or nothing. Include contracted لل with the article. No other deletion. A mechanical match to a noun may have a different sense. Keep and flag it.

3. In the same paragraph take the nearest listed cue up to **three word positions** either side. If distinct cue classes tie, abstain. Keep the nearest one, leftmost on ties of the same class. Retain **the first eligible position in each work**. Report how many marked words and works receive no call. Report the two Authors individually, then pool their first positions for one primary comparison. Keep ‘Abdu’l-Bahá separate for a check. For sensitivity extend the window to nine positions and repeat. Give counts for every cue even if zero. Treat the same context, two words on each side of the masked word including the masked shape, as one observation in a separate check.
4. Score the two consonants separately. Compare against always choosing the more frequent observed root and against randomly assigning the observed labels to the fixed predictions, conditioning on the total count of each. Give the exact upper tail of the number of correct predictions under that exchange model. For the primary result require both kinds of predictions present, at least 10 of each, a gain of at least ten percentage points over the stronger constant choice, and a one-sided tail at most .01. For a claim that generalizes to the related corpus also require at least one of each kind there and an improvement in the same direction. Check distinctive errors and any apparent rare case directly. Related formulas and quotations limit a statistical reading. This exercise chooses one of two letters. It is not a test of a new sentence.

## Direct echoes, reported separately

In all three corpora, including known works, find every marked word immediately preceded by لرايته, فرايته or رايته after normalization. Show separately those preceded by a mountain term within 15 positions and those with نزل or a word containing نزل in the preceding 25 positions. Compare the next word, the presence of سلطنة or خشية after من, and the reference to الأمثال in the next 19 positions. Review other marked words with a mountain in the preceding 15 even without the exact frame. Where the Qur’anic phrasing recurs, ask how often it has خاشعا first, how often the **other** term is خاضعا, and how often the source continues with متصدعا. Count every occurrence. No numerical inference from reuse of the same Qur’anic word.
