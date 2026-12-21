# Three names gathered into one word

An observation about **the Báb’s commentary on the first chapter of the Qur’an**. The author tells us which names to consider, how many times each occurs and which word gathers them. Reading the letters numerically gives a precise explanation of the passage. There is also a possible explanation of their order. The evidence for the sum is stronger.

[Read the passage in Arabic](https://portlandiator.github.io/PI_browser/?id=BB00032&paragraph=19&lang=original) · [Manuscripts and previous readings](sources.md) · [Study of the order](junctions.md) · [Tests in other works](tests.md) · [Reproduce](#reproduce)

## The text

See [INBA 14, p. 14, left panel, lines 7–17](https://afnanlibrary.org/d/inba_v014/?page=9) and [INBA 69, p. 129, lines 3–12](https://afnanlibrary.org/d/inba_v069/?page=131). The words below omit intervening clauses. Orthography is lightly normalized. The digital text divides the page between paragraphs 19 and 20.

> اسم علي ومحمد مرتين … ومرة محمد وعلي … ولقد جمع كل ذلك حروف الوتر … فاعرف سر اسم الرب وحرف البر

A working sense is “the name ‘Alí and Muḥammad twice … and once Muḥammad and ‘Alí … the letters of al-Witr have gathered all that … know then the secret of the name al-Rabb and the letter of al-Barr.” The Báb mentions the unseen and the visible, three, numerical signs, letters, geometry and the angles of a triangle. See [the fuller translation by Wahid Azal](https://www.academia.edu/166163061/Translation_of_the_B%C4%81b_s_Arabic_Tafs%C4%ABr_S%C5%ABrah_al_%E1%B8%A4amd_Commentary_on_Qur%CA%BE%C4%81n_1_). The readings *al-Witr* and *al-Barr* here evoke divine names. The unvocalized words admit other readings.

![The two names each way, the total of witr and the next two titles](three-pairs.svg)

## What makes this a constrained reading?

1. **The text supplies both the operands and how often to use them.** Count the personal names themselves, without the conjunction. علي is 70 + 30 + 10. محمد is 40 + 8 + 40 + 4. That makes **202** in either direction. The passage gives two instances and one instance. The combined value is **606**.
2. **It names what gathers them.** Taking just the letters of وتر gives 6 + 400 + 200 = **606**. The calculation uses every letter once. Nothing in the two manuscripts writes the digits 606 here. We noticed the equation while re-reading the passage. It was not a blind prediction.
3. **The two words singled out next have to use these letters if the target is two letters worth 202.** The ordinary 28-letter system has no value between 100 and 200. Two values of 100 would still be short. The larger letter must be 200, leaving 2. Of 784 ordered pairs, **رب and بر are the only two**. The Báb gives both, calling one a name and the other a letter. This is a conditional deduction. The two-letter length is visible in the answer.

The last check also illustrates a limit. The sum can never decide which of the two orders to use. **Thirty** three-letter strings give 606. A search taking 606 alone could not uniquely recover وتر. Here that word is printed in the passage. [All solutions](combinations.csv) · [Alternative counts](values.json)

### Is removing the article legitimate?

The copies have **الوتر**, **الرب**, **البر**. Including the definite article increases each value by 31, giving 637, 233 and 233. That breaks both equalities. There is a close positive control for omitting it. Later in the same commentary [the same author writes **البسم** and supplies 102](https://afnanlibrary.org/d/inba_v069/?page=136). **بسم** is 102 and **البسم** is 133. The [later comparison of dominion and Muḥammad](../third-word/README.md) and the [number 304 for the decree](../two-counts/README.md) give two more local reasons to count a named word without its grammatical article. Other words, especially الله, have to be studied on their own terms.

Counting a conjunction in each pair would give 624. Expanding both pronounced doubled consonants gives 252 per pair. Neither choice explains the same words. The following clause involving *al-ḥamd* and seven is **unsolved** as a simple calculation. 7 × 83 is 581, and 7 × 52 is 364. The opening chapter has seven verses and is itself called the Seven Oft-Repeated. No instruction here requires treating that phrase as division by seven.

## What this does and does not explain

The traditional succession of the Twelve has exactly **two** immediate ‘Alí → Muḥammad junctions and **one** Muḥammad → ‘Alí junction. The ninth Imám participates twice. [See how easily this changes](junctions.md) when we change the starting point. The commentary never supplies those position numbers. The unseen and visible chains are an unresolved difficulty for that reading.

There is no transfer yet to the Writings of Bahá’u’lláh. **None of the 16 occurrences of al-Witr** in the comparison set had the required cues for the proposed operation. Another prayer of the Báb brings the three words together through a choice of divine names in alphabetic order. It has a different immediate explanation and has prompted [a new exact word test](../thirty-names/plan.md). We have no result here that generates a new sentence.

This is an interpretation of language already present. No statistical significance or priority is claimed. In particular, [the value of وتر is already on record elsewhere](https://dosyalar.semazen.net/e_kitap/Katalog_4.pdf#page=29). The narrower question is whether the threefold reading explains what the author means by gathering *these* names.

## Reproduce

[Original plan](https://github.com/empyrien/wordofgod/blob/1bc59342cf1e3a93948b9403d09e179f07e71e57/research/three-neighbors/plan.md) · [Arithmetic follow-up](https://github.com/empyrien/wordofgod/blob/49ae55a822d765426e7a0c6437d406d199bc0e0f/research/three-neighbors/witr-plan.md) · [Predictions before checking the words](https://github.com/empyrien/wordofgod/blob/0c9fc9ac44ba8b6c01505466141e5e024c37442d/research/three-neighbors/calls.md) · [Next question about 606 and 66](../middle-zero/plan.md)

Use the first two inputs described [here](../the-four-birds/reproduction.md) in a checkout with the [earlier list table](../seven-signs/lists.csv). Python 3.12, standard library.

```sh
python3 -B verify.py INVENTORY_DIRECTORY EARLIER_DOCX_DIRECTORY
```

[verify.py](verify.py) regenerates all fourteen data files in a temporary directory, compares them byte for byte, tests the two rules in both directions and reopens the source for the words and distances. [predict_pairs.py](predict_pairs.py) is the masked script, renamed from directions.py to avoid an import collision. No manuscript transcriptions, theological conclusions or judgments of syntax are automated.
