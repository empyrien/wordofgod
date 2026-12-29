# Different introductions to the same words

**Claude Code wrote a test and we ran it on 6,155,977 words.** It recovered five phrases introduced differently in the two author panels. Three are from the Qurʾān. The other two lead to a tradition about knowledge and to a sermon about Moses. There is real variation in where a quotation ends. The sample was too small to establish a general tendency.

[Session 611](data/other-cues-readers.csv) was given examples and the input format without access to the corpus. Its [program](claude_cues.py) and [decision rule](other-cues-plan.md) were committed in [490a984c](https://github.com/empyrien/wordofgod/commit/490a984c16073e1c1c5c64dfb1ea573c91c1762a) before the inventory run. The two synthetic examples return PASS and NULL respectively. Our [runner](other_cues.py) supplies the input and saves the coordinates without altering the algorithm.

## What the experiment asked

Take four consecutive words after a quotation marker in the Báb’s writings. How often do Bahá’u’lláh records with the same words have a **different kind of quotation marker** pointing to them? Compare with a nearby ordinary clause of roughly the same frequency. Use both members only if they belong to the same Báb family and have the same language label. A pair’s score is a difference of fractions, not the total number of copies. For example, the “signs” phrase occurs in five other-panel families. Two have a qualifying introduction, so its fraction is 2/5.

| Phrase after the introduction | The Báb | Matching other-panel introductions | Families with such an introduction / all containing it |
|---|---|---|---:|
| **إن شانئك هو الأبتر** · [Q 108:3](https://quran.com/108/3) | [BB00007 ¶197](https://portlandiator.github.io/PI_browser/?id=BB00007&paragraph=197&lang=original) | [BH01763 ¶4](https://portlandiator.github.io/PI_browser/?id=BH01763&paragraph=4&lang=original) | 1/2 |
| **سنريهم آياتنا في الآفاق** · [Q 41:53](https://quran.com/41/53) | [BB00007 ¶290](https://portlandiator.github.io/PI_browser/?id=BB00007&paragraph=290&lang=original) | [Íqán ¶108](https://portlandiator.github.io/PI_browser/?id=BH00002&paragraph=108&lang=original), [Four Valleys](https://portlandiator.github.io/PI_browser/?id=BH00306&paragraph=27&lang=original) | 2/5 |
| **و ما أمرنا إلّا** · [Q 54:50](https://quran.com/54/50) | [BB00010 ¶20](https://portlandiator.github.io/PI_browser/?id=BB00010&paragraph=20&lang=original) | [Íqán ¶162](https://portlandiator.github.io/PI_browser/?id=BH00002&paragraph=162&lang=original), [BH00476 ¶32](https://portlandiator.github.io/PI_browser/?id=BH00476&paragraph=32&lang=original) | 2/3 |
| **العلم تمام المعلوم و** · the tradition on knowledge | [BB00021 ¶25](https://portlandiator.github.io/PI_browser/?id=BB00021&paragraph=25&lang=original) | [Íqán ¶204](https://portlandiator.github.io/PI_browser/?id=BH00002&paragraph=204&lang=original) | 1/2 |
| **فتوقّعوا ظهور مكلّم موسى** · the Sermon of the Two Gulfs | [BB00506 ¶60](https://portlandiator.github.io/PI_browser/?id=BB00506&paragraph=60&lang=original) | [BH00316 ¶13](https://portlandiator.github.io/PI_browser/?id=BH00316&paragraph=13&lang=original), [BH00388 ¶15](https://portlandiator.github.io/PI_browser/?id=BH00388&paragraph=15&lang=original), [BH01506 ¶7](https://portlandiator.github.io/PI_browser/?id=BH01506&paragraph=7&lang=original) | 3/6 |

Arabic is lightly normalized for reading. Some editions attach a conjunction to the next word. Paragraph numbers follow the inventory. Eight of the nine other-panel markers are forms of the Persian **می‌فرماید** (“He says”). Thus much of what the program recognized is an Arabic saying cited in a different language setting. [All nine placements](data/other-cues-reuse.csv). The [earlier sermon study](../friday-counts/sermons.md) looked beyond the opening and found that the fuller continuation in the Báb’s texts does not follow the same words in the second panel. Exact spelling affects the total even for the opening.

## How to read the numbers

* Of 2,489 distinct marked wordings, 82 fell inside the declared frequency range. The [matching rules](data/other-cues-pairs.csv) left **31 pairs from 15 Báb families**. The minimum was 80 pairs **and** 25 families. Two shared families were removed from the input panels before matching.
* The mean introduced fraction is **77/930 ≈ 8.28%** for cited words and **zero** for the matched examples. This is different from the five positive phrases out of 31. At least ten different positive phrases were required.
* Only **four families** contribute to the observed difference. Exchange the two sides together inside each Báb family. There are sixteen distinct sign assignments on the four contributing families. Just one is at least as favorable as what we observed. The [exact tail](data/other-cues-exact.csv) is **1/16 = 0.0625**. The original [9,999 random exchanges](data/other-cues-counts.csv) gave **0.0657**. The cutoff was 0.01. No amount of additional simulation would give the fixed sample enough independent families.
* These calculations assume that swapping labels is reasonable. Even within a frequency band an ordinary phrase is unlikely to be treated like a scriptural quotation. A shared source accounts for all five examples without requiring one author to copy the other. No new sentence can be inferred from the difference in rates.

## Two endings worth inspecting

**The signs.** In [the Four Valleys, ¶11](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/call-divine-beloved/9), after **حتّى يتبيّن لهم أنّه**, the text continues **لا إله إلّا هو** (“there is no God but Him”) where Q 41:53 has **الحقّ** (“the Truth”). In the Íqán example the citation stops earlier, at “within themselves”. A stop and a substitution are different observations.

The [official original note 98](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/call-divine-beloved/10) and [English note 105](https://www.bahai.org/library/authoritative-texts/bahaullah/call-divine-beloved/10) point readers to the verse for comparison. An [earlier English rendering](https://bahai-library.com/writings/bahaullah/sv/401.html) includes both endings, with a change of quotation boundary. The two translations and original can already be seen together in [Adib Masumian's 2019 comparison, p. 53](https://bahai-library.com/pdf/b/bahaullah_seven_valleys_comparison.pdf#page=53). The study independently retrieved a documented example.

**Knowledge and action.** Read [the Báb’s commentary on hāʾ, INBA 67, manuscript p. 13, lines 4–5](https://afnanlibrary.org/d/inba_v067/?page=16) and [the Íqán, PDF p. 38](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-iqan/kitab-i-iqan.pdf#page=38) side by side. Both cite a tradition. The ending has **تمام الفعل** in the first and **تمام الخلق** in the second. The last words mean “action” and “creation”. There is another occurrence in [the Báb’s explanation of a tradition, manuscript p. 198, lines 12–13](https://afnanlibrary.org/d/inba_v067/?page=201) with **الفعل** but **القوّة** in place of **القدرة** earlier in the saying. [‘Abdu’l-Bahá’s explanation, printed p. 80](https://bahai-library.com/bahailib/48.pdf#page=49) gives **الخلق** with another internal wording.

[Valī-Allāh Kaffāshī, item 184, pp. 146–148](https://oceanoflights.org/file/menabe-ve-maakhz-ayat-ve-ahadis-dar-ketab-ighan-sharif.pdf#page=148) identifies the tradition attributed to al-Mufaḍḍal and discusses the two readings. See [Hasan Ansari on its transmission](https://kateban.com/post/3377) and [a printed recension](https://alawibook.com/view/6ae5de79d1575f812248ab56?page=24). The components circulate in differing forms and orders. We cannot tell which version each writer had to hand. Nothing here warrants emending either book.

Sessions 650 and 651 examined the extracted examples **after** the comparison. Their useful suggestion was to separate a quotation that stops from one with a different reading. Session 652 proposed a [new test of grammatical closure](closing-plan.md) outside all the known examples. That question concerns why two versions can diverge at a particular place. It does not require guessing their wording.

## Check the result

Use Python 3.12 with the [prepared inventory](README.md#replay) in `RAW`. The private report includes short examples and stays on the machine that prepared the text.

```bash
D=research/formula-readings
O=$(mktemp -d)
python3 -B "$D/claude_cues.py"
python3 -B "$D/other_cues.py" "$RAW" "$O" "$O/private"
python3 -B "$D/check_cues.py" "$O"
for f in counts pairs reuse exact
do
    cmp "$D/data/other-cues-$f.csv" "$O/other-cues-$f.csv"
done
```
