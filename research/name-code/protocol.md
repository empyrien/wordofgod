# Protocol: names written with “before” and “after”

Written on 13 December 2026, after the development half had been studied and before the other half or any manuscript heading was looked at.

## The rule

The Báb calls himself “‘Alí before Nabíl” and “Nabíl after ‘Alí”. Nabíl (نبيل) and Muḥammad (محمد) are both 92, so this reads ‘Alí-Muḥammad. The same form of words stands in Bahá’u’lláh’s tablets with other people’s names, and with single letters. The question is whether one fixed rule decodes them:

1. **Order.** “A قبل B” is the name A-B. “A بعد B” is the name B-A.
2. **Number.** نبيل stands for محمد.
3. **Letters.** A letter, or several, stands for the name that begins with it. An alif inside the name may be left out, so باء قبل قاف fits باقر.

That the Báb and Bahá’u’lláh use the first two parts is known to readers of these Writings. What has not been counted is how well the rule predicts real names, and whether the third part holds. An earlier study checked one example ([blind predictions](../blind/README.md)).

## Why the catalogue is not used as the answer

The Partial Inventory names many recipients, but its compiler may have taken the name from the coded words themselves. In the development half some entries simply repeat them (“Nabil Qabl-i-Baqir”). So the answer is looked for in two other places.

## Part 1: the same name in plain writing in the same text

[`code.py`](code.py) finds the coded names in all texts by Bahá’u’lláh in the pinned collection, decodes them and looks for the decoded name in the same text, written openly.

- **Halves.** Texts whose inventory number ends in an even digit were used for development. Texts with an odd last digit are the test. Before the split I had seen, for all texts together, how often each pair of words stands around قبل and بعد, but no context and no recipient. In the development half I had seen everything.
- **Counting.** Each coded form counts once for each text. Forms that mean the Báb or Bahá are left out. So are places (“the land of Bá’ before …”).
- **Chance.** For each coded name, the share of 200 other texts that contain the decoded name openly. These are the texts most similar in how many plain names they hold, and then in length. The p-value is the exact upper tail for the sum of these chances.

| Test | Coded form | Hit |
| --- | --- | --- |
| nabil | نبيل with a full name | محمد with that name |
| initial | a full name, or نبيل, with one or more letters | the first name followed by a name that begins with the letters |
| letters | letters with letters | a name that begins with these letters in this order |
| plain | two full names used in both orders, such as علي قبل حيدر | of texts with only one of the two orders, those with the coded one, against the odds in the 200 texts |

For “nabil” and “initial” the open form may itself be joined by قبل, since it still gives both names in full. For “plain” it may not.

Four tests with Holm correction at .05. A pass that rests on fewer than three different coded forms is reported as concerning those forms only. “One vote per form” is reported beside each test because people recur.

**Power.** In the development half the results were: nabil 6 of 36 against 3.7 expected, initial 7 of 26 against 2.5, letters 6 of 35 against 2.6, order 42 of 50 against 38.2. Many coded names stand in short tablets with no plain name at all. The nabil and order tests are therefore weak, and a miss there would say little.

## Part 2: headings in manuscripts

Sample: every text, of either half, in which a coded name with نبيل or letters is addressed with «يا», which has fewer than 3,500 words, and for which the catalogue links a whole copy (not marked “x”) in a photographed INBA volume. There are ten. Scribes often wrote the recipient’s name above a tablet.

Two readers copy whatever stands above and at the beginning of each text. They are not told the coded name, the prediction, the catalogue’s recipient or the purpose. I have not seen these headings. I have seen the catalogue’s recipient for the five with even numbers.

For each place: **agrees** if the heading has a personal name that the rule allows, with both parts; **partly** if it has only one part and nothing against the other; **contradicts** if it names someone the rule does not allow; **no name** otherwise. The rule is supported if at least three headings have a name and no more than a quarter of those contradict it. A contradiction may also mean that the person addressed inside is not the recipient. That will be reported, not explained away.

Chance for part 2: the share of all plain two-part names in the collection that fit each prediction.

## Addendum, 13 December 2026, 04:10. A name spelled across several addresses

Written after part 1 had been scored and before the search described here was run. The manuscript headings of part 2 had not come in.

**What was noticed.** In BH04809 and BH01614 a person is addressed as «يا باء» and some paragraphs later as «يا قاف قبل راء». Together the letters give باقر, the name in the catalogue. One earlier case is known, BH03402, where the letters of مهدي are addressed one by one ([first study](../order/README.md)). An [earlier control](../recipient-names/README.md) looked for a recipient’s name among such letters, but it took only the letter directly after «يا» and so missed the second half of these two.

**Rule.** In every text by Bahá’u’lláh, take each letter called with «يا» or «ايها», with the letters joined to it by قبل, بعد or و, in reading order. Leave out a letter that only repeats the one before it. Keep texts with at least three letters called in at least two separate places. **Hit:** the whole row of letters, with nothing left over, spells a name in the table of the earlier study. An alif inside the name may be missing.

**Chance.** The same letters in every possible order. The chance for a text is the share of the different orders that spell a name. The p-value is the exact upper tail for the sum of these chances. BH04809, BH01614 and BH03402 are left out of the test. One test, .05, reported apart from the four of part 1.

**Second look, descriptive.** Rows that contain a name with other letters before or after it, and whether the catalogue gives that name to the recipient. The cataloguer may have read the same letters.

## Second addendum, 13 December 2026, 04:15. A wider census

Written after the search above was scored. It gave three hits among the only three untouched texts whose letters could spell a name (p = .0046). Reading the thirteen rows showed that the rule cut some of them short: it skipped «يا يا», «يا ا» and «ان يا حرف الدال». What follows is therefore **descriptive** and has no p-value.

`census.py` takes every letter called with «يا», «ايها» or «ايتها», also after «حرف», in both authors. It prints each text in which at least three letters are called in at least three places, next to the catalogue’s recipient. I read the rows.

For the texts that have a photographed copy, two new readers who do not know the purpose copy the first words of the paragraphs and the lines above the text.
