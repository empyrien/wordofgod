# The Báb’s answers about sentences

An [earlier study](../asked-sentences/README.md) collected sentences that believers asked Bahá’u’lláh about, with his own answers. He hardly ever explains a sentence by its letters, and where he does, the passage names a letter itself. Here the same is done for the Báb. If he hides meanings in the letters of ordinary sentences, his answers should show it, and they might supply a rule to try on Bahá’u’lláh.

**Result: the Báb explains a sentence in plain words first. In about one answer in five he then turns to its letters, even where the sentence names none. He does it openly and by a different rule each time, so it gives no key.**

- **The first explanation is plain.** Of 24 sentences that name no letter or number, one is explained by letters from the start. For Bahá’u’lláh it is one of 31.
- **Letters come as a second layer.** When the whole answer is read on, letters of the passage are used in 5 of 25. Two of these answers say that this is the inner meaning.
- **The earlier regularity does not hold for the Báb.** This was expected.
- **The meaning is not hidden in the sentence.** His key term is not in the first or last letters of the words or in their number values more often than chance. The sample is small, and this test is weak.
- **No rule carries over.** The four answers of his own use four different steps. The one rule that could be tried on Bahá’u’lláh’s sentences fits none of them.

## The tests

The [protocol](protocol.md) was fixed before any answer was read. A script found 134 places in 71 texts where a word for asking stands near a word for a text or its meaning. Two model readers, who did not know the tests, copied out the sentence and the explanation ([instructions](reader-instructions.md)). They agreed on 98% of the places (kappa .93). Both accept 26 cases ([`answers.csv`](answers.csv)).

| Planned test | Result | p | Adjusted p |
| --- | --- | ---: | ---: |
| 1. Explained by letters though the sentence names none: the Báb against Bahá’u’lláh | 1 of 24, against 1 of 31 | 1 | 1 |
| 2. Key term in the first or last letters | 0 of 26, 0.4 expected | 1 | 1 |
| 3. Key term equal in number to a word or run of words | 1 of 26, 0.9 expected | .63 | 1 |
| 4. Words of the answer in the text a sentence comes from | 40% of words, against 19%, in 12 cases | .0002 | .0008 |

The second reader’s copies agree (p = 1, .50, .71 and .0001).

**Tests 2 and 3 are weak here.** A reading planted in a tenth of the sentences, which is only three, was found 29 and 76 times in 100 with the first reader’s copies and 45 and 40 times with the second’s. So a rule used now and then would usually be missed.

**The fourth result does not stand up.** A stricter comparison, made afterwards as in the earlier study, gives each source the answers to other sentences. Then it is 40% against 37% (p = .30). The words are simply common in such texts.

## Reading on

After the scoring I saw that several answers turn to letters later on, sometimes after my extract ends. I had looked without being blind. So two new readers got the longer answers of both authors, up to 1,760 words each, shuffled and with no author named ([instructions](longer-instructions.md)). They agreed on 45 of 47 items. The other 18 cases have no word for letters or numbers at all.

| Letters of the passage are read, by both readers | The Báb | Bahá’u’lláh | p |
| --- | ---: | ---: | ---: |
| The sentence names no letter | 5 of 25 | 2 of 31 | .22 |
| All cases | 6 of 26 | 5 of 39 | .32 |

**The difference between the authors is not established.** The kind of case differs, though. Bahá’u’lláh’s two both concern the verses of the *Aqdas* on inheritance, which name letters right beside the sentence. The Báb’s five come from passages that name no letter. I noticed this contrast afterwards, and it has not been tested on new material.

## The Báb’s five

Translations are mine.

| Asked about | First answer | Then, by letters |
| --- | --- | --- |
| “His command, when He wills a thing, is only to say to it ‘Be’, and it is” (Qur’an 36:82) | All being is one point before God | All the names of God go back to هو, “He”. Take away the six, and only the Há’ is left: that is the “command”. Later he reads the Káf and Nún of كن, “Be” ([BB00657 ¶8](https://portlandiator.github.io/PI_browser/?id=BB00657&paragraph=8&lang=original)) |
| “We sent it down in the Night of Power” (Qur’an 97:1) | The night is the mind of Muḥammad and, in detail, Fáṭimah | “When you look at the letters of this chapter you see the Há’ as its spirit and root.” He then reads the shape of the letter ([BB00105 ¶12](https://portlandiator.github.io/PI_browser/?id=BB00105&paragraph=12&lang=original)) |
| “Call not on another god besides God” (28:88), which goes on “all things perish but His Face” | There is no god but God | “If you wish the inner path”, the number of الوجه, “the Face”, is fourteen, and so are those who guide to God ([BB00090 ¶17](https://portlandiator.github.io/PI_browser/?id=BB00090&paragraph=17&lang=original)) |
| The tradition that God was in a cloud, عماء, with air above it | The cloud and the air are nothing but God | The cloud is the letter ‘Ayn, “whose number is seventy, and it is the word كن” ([BB00651 ¶41](https://portlandiator.github.io/PI_browser/?id=BB00651&paragraph=41&lang=original)) |
| “The Everlasting”, in the chapter of Unity | An answer of Imam ‘Alí that he quotes | He gives the numbers of the names in the chapter and meanings for single letters ([BB00075 ¶23](https://portlandiator.github.io/PI_browser/?id=BB00075&paragraph=23&lang=original)) |

The sums are right. وجه is 6 + 3 + 5 = 14. عين as a letter is 70, and كن is 20 + 50 = 70. هو is 11, and without the Wáw, 6, it leaves 5, the Há’. The typed text has «هندسة السنة», “the figure of the year”, at that point. I read «الستة», “of the six”, because only that gives the Há’. It needs a manuscript.

**What they share.** All are open. The author says which letter he takes and what it means. The meanings are the ones he also gives in plain words: God’s command, Muḥammad, the holy family. None tells a reader something new or gives a message. But the step changes each time: a letter taken away, a letter called the spirit of a chapter, a word counted, a letter’s number matched to another word. A reader who had only the sentence could not know which step to take.

**A trial.** The first rule can be put generally: a final ه that points to God is the letter Há’, and so God’s command. Of Bahá’u’lláh’s 39 sentences with known answers, 21 have a word that ends in ه or the word هو. None of his answers takes up the Há’. This was exploratory, and the list of words was made by machine ([`after.json`](after.json)).

## A riddle in verse that the Báb quotes

I came on this while choosing search words, and it is not part of the tests. In three works the Báb quotes Arabic verses from the science of letters as a sign of his own coming. The *Seven Proofs* names the author as Sayyid Muḥammad Akhláṭí, some five hundred years earlier ([BB00015 ¶103](https://portlandiator.github.io/PI_browser/?id=BB00015&paragraph=103&lang=original)). The verses also stand in the Book of Names ([BB00003 ¶5286](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=5286&lang=original)) and, with gaps, in a letter to Muḥammad Sháh ([BB00079 ¶42](https://portlandiator.github.io/PI_browser/?id=BB00079&paragraph=42&lang=original)). The letter ascribes them to an Indian master of *jafr*, and the Book of Names to a Muḥammad of years past.

| Words | What can be said |
| --- | --- |
| “after the Rá’ and Ghayn” | 200 + 1000 = 1200. I take it as “after the year 1200”. The Báb declared himself in 1260. |
| “multiply the number of هو by the number of itself, and this is the name of the Pole of the worlds” | In another work the Báb says the same of هو: multiplied by itself it shows “the name of the Most High, and He is ‘Alí” ([BB00090 ¶18](https://portlandiator.github.io/PI_browser/?id=BB00090&paragraph=18&lang=original)). But 11 × 11 is 121, and علي is 110. **The sum does not come out as it stands.** |
| “take مح before مد, after joining” | مح and مد joined make محمد, Muḥammad. |

So the verses seem to spell ‘Alí and Muḥammad, the Báb’s name, and he supplies the ‘Alí himself. The words are in print in [Terry’s English version of Nicolas’s French](https://bahai-library.com/docs/b/bab_nicolas_terry_proofs.doc), which gives no solution. I searched only briefly for one elsewhere.

The photograph of the Book of Names ([INBA 29](https://www.datocms-assets.com/74307/1659043717-inba_v029.pdf#page=294), pages 586–587) has «يجيئ», «الرآ وغين» and «عيني», where the typed text has «يحبى», «الراوغين» and «عين». This shows what a hidden name looked like to the Báb. It tells the reader which step to take. It is not evidence that an unmarked text hides one.

## What this means for the search

- **Do not expect one letter rule.** The Báb’s own answers use a new step nearly every time.
- **Look for the author’s signal.** He says when he is reading letters. An unmarked sentence gives no licence to do it for him.
- **Letters confirm what he has already said.** They are a poor source for something unknown.
- **Two lists to test on.** Any new rule can be tried on these 26 sentences and on Bahá’u’lláh’s [39](../asked-sentences/answers.csv) before it is used where no answer is known.

## Limits

- **Few cases.** With 1 of 24 the true share of letter answers could be as high as 18%. The comparison of the authors would show only a large difference.
- **Only some questions.** Commentaries on a whole chapter are mostly left out, because no words are quoted as asked about. Two of these, on the chapter of Unity and on a tradition about seas, also turn to letters. His letter-by-letter commentary on Súrah 108 is not among the 26.
- **Three answers are not his own.** In B009, B015 and B080 he quotes an Imam. Without them it is 4 of 22 against 2 of 31 (p = .22).
- **One slip in the script.** [`names.py`](names.py) took «الها», “a god”, for the letter Há’ in B090. Test 1 was left as planned. The second count has it right, which is why it has 25 sentences and not 24.
- **Model readers.** All readers and the investigator are the same model, Claude Opus 5.5. I read the letter answers in full, and the question and explanation of the others. No person has checked the codes or translations.
- **Typed texts.** Only the verse riddle was checked in a photograph.

## What to check next

*Found since: [two more answers](../two-men/README.md), BB00102 ¶10 and BB00145 ¶17, very probably on the parable of the two men. Both were missed here because they quote no words of the verse. Neither uses letters, though one gives the “inner” meaning.*

1. A manuscript of BB00657 ¶8, for «الستة» or «السنة».
2. Akhláṭí’s verses: an older copy or a published solution, and how 11 is meant to give ‘Alí.
3. Whether the Báb’s letter readings in whole commentaries also come after a plain meaning, and whether he marks them as inner.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md).

```sh
python3 extract.py COLLECTION
python3 tests.py COLLECTION --power
python3 tests.py COLLECTION
python3 after.py COLLECTION
python3 longer.py COLLECTION
python3 longer_score.py
```

[`places.csv`](places.csv) has every place found, `split-1.jsonl` and `split-2.jsonl` the first readers’ copies, and [`result.json`](result.json) the scores. [`longer.csv`](longer.csv) has the longer answers, `longer-1.jsonl` and `longer-2.jsonl` the second readers’ answers, [`letter-readings.csv`](letter-readings.csv) every letter reading they found, and [`longer-result.json`](longer-result.json) the counts. [`frozen.sha256`](frozen.sha256) has the hashes from before each reading. The protocol has grown by its addendum since the first.
