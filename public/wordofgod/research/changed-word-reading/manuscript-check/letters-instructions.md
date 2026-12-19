# Reading task: the detached letters at the head of 24 chapters of an Arabic manuscript

You are an independent reader. The manuscript is a long Arabic work in 111 chapters. Each chapter opens the same way: a heading line with the chapter's name; the invocation «بسم الله الرحمن الرحيم» (often inside the heading line); then one verse quoted from the Qur'an's Sura of Joseph; then, in most chapters, a short group of detached letters like the ones that open some suras of the Qur'an (for example «الم» or «كهيعص»); then the chapter's own rhymed prose. Your job is to read the detached letters of 24 chapters in photographs of the manuscript and report exactly which letters the scribe wrote.

For each chapter two readings are offered, labelled A and B in random order. They come from two printed or typed texts that disagree; you are not told which is which, and it does not matter. Either, both or neither may match the manuscript. Report only what you see in the ink. Nobody needs a particular answer.

## The manuscript

- A clear naskh hand, about 25 lines to a page, written right to left, with few vowel signs.
- Verses end with a small divider mark like a tiny «ه» or ring. The detached letters usually stand between two such dividers: one after the Joseph verse, one after the letters. The divider is not a letter; do not transcribe it as «ه».
- The detached letters are written joined together as one group, like a word, and often have a horizontal stroke or a wavy madda sign above them. A long vowel sign or stroke above the group is not a letter. Note it, but do not count it as a letter.
- Dots matter: ع / غ, ف / ق, ص / ض, ط / ظ, ر / ز, س / ش, ح / خ / ج differ only by dots. Look closely for dots above and below, and say when you cannot tell.
- The scribe sometimes writes the letter name out, so a group can end in an extra alif (for example «را» for the letter rā'). Report the alif if it is written.

## How to look

- Render pages or parts of pages with this command (one line):
  `render inba3-facsimile.pdf <PDF page> <out.png> <scale> <x0> <y0> <x1> <y1>`
  where x0 y0 x1 y1 are fractions of the page from its top-left corner. Scale 14 gives an overview of a whole text block; scale 30 a readable band of several lines; scale 60–80 a tight crop of one or two lines. On even PDF pages the text block is on the right half of the photograph (x about 0.40–0.87), on odd PDF pages on the left (x about 0.12–0.68); the block runs from about y 0.05 to y 0.92.
- The written page number given for each chapter comes from a typed edition's page marks and can be off: the chapter heading may stand on the page before or after. Find the heading first (it is written larger or bolder, begins with «سورة», and usually ends with the words «اثنتان واربعون آية»). A heading can share a line with the last words of the chapter before it.
- Then find the end of the Joseph verse using the words given, and make a tight crop (scale 60–80) of the letters with a little of the text on both sides. Decide from the tight crop.
- Write your images under the zoom folder named in your assignment (create it if needed). Use the Read tool to look at images.

## What to record

For every chapter on the list:

- `letters`: the detached letters as you read them, in order, as separate letters with spaces between them (for example `ا ل م ر ا`). Use `?` for a letter you cannot identify. If there are no detached letters there at all, write an empty string.
- `reading`: `A` if the manuscript's letters are exactly reading A, `B` if exactly reading B, `neither` if they are something else, `unclear` if you cannot decide or could not find the place.
- `signs`: any stroke, madda or other sign above or below the group, and the dots you could or could not see.

Do not use what you know of the Qur'an's own letter groups to decide what "should" be there: this work has groups that the Qur'an does not have. Decide from the ink. Do not look at any file other than these instructions and manuscript images you render yourself; other files in that work folder hold other people's answers, and looking at them would spoil the study. Do not use the web.

## Output

Write one JSON file to the path given in your assignment, in this form, and nothing else in that file:

```json
{
  "reader": "your reader label",
  "places": [
    {"id": "c010", "letters": "ا ل م ع", "reading": "A", "signs": "a horizontal stroke above the group; no dot above the last letter", "where": "written page 17, line 9, middle", "confidence": "high", "note": ""}
  ]
}
```

`places` must contain every id exactly once. `confidence` is `high`, `medium` or `low`. Then reply with a short plain-text summary: your answer for each chapter and which were hardest.

## The chapters

- **c010**: chapter 10, headed «سورة العمآء» in the typed edition; written page 17 (PDF page 21).
  The verse before the letters ends: «تَكُونُوا مِنْ بَعْدِهِ قَوْمًا صَالِحِينَ»
  Reading A: «المغ»
  Reading B: «المع»
  The text after the letters begins: «ذكر اللّه الأَكبر في ذكر»
- **c013**: chapter 13, headed «سورة الفردوس» in the typed edition; written page 21 (PDF page 25).
  The verse before the letters ends: «يَلْعَبْ وَ إِنَّا لَهُ لَحَافِظُونَ»
  Reading A: «طهسم»
  Reading B: «طهم»
  The text after the letters begins: «تبارك الّذي لا إِله إِلَّا»
- **c017**: chapter 17, headed «سورة الباب» in the typed edition; written page 28 (PDF page 32).
  The verse before the letters ends: «وَ جَاءُوا أَبَاهُمْ عِشَاءً يَبْكُونَ»
  Reading A: «المعرآ»
  Reading B: «المعر»
  The text after the letters begins: «ذَلِكَ الكِتَابُ لَا رَيْبَ فِيْهِ»
- **c018**: chapter 18, headed «سورة الصّراط» in the typed edition; written page 30 (PDF page 34).
  The verse before the letters ends: «لَنَا وَ لَوْ كُنَّا صَادِقِينَ»
  Reading A: «كهيعسن»
  Reading B: «كهيص»
  The text after the letters begins: «الحمد للّه الّذي قد خلق»
- **c019**: chapter 19, headed «سورة السّينآء» in the typed edition; written page 31 (PDF page 35).
  The verse before the letters ends: «اللَّهُ الْمُسْتَعَانُ عَلَي مَا تَصِفُونَ»
  Reading A: «المرا»
  Reading B: «المر»
  The text after the letters begins: «اسمع ندآء ربّك عَلَي جبل»
- **c022**: chapter 22, headed «سورة المآء» in the typed edition; written page 36 (PDF page 40).
  The verse before the letters ends: «لَكِنَّ أَكْثَرَ النَّاسِ لَا يَعْلَمُونَ»
  Reading A: «طظل»
  Reading B: «(no letters at all: the text runs straight on)»
  The text after the letters begins: «اللّه الّذي لا إِله إِلَّا»
- **c026**: chapter 26, headed «سورة الحلّ» in the typed edition; written page 43 (PDF page 47).
  The verse before the letters ends: «أَنْ يُسْجَنَ أَو عَذَابٌ أَلِيمٌ»
  Reading A: «الرا»
  Reading B: «الر»
  The text after the letters begins: «اللّه الّذي لا إِله إِلَّا»
- **c032**: chapter 32, headed «سورة الحيّ» in the typed edition; written page 58 (PDF page 64).
  The verse before the letters ends: «إِنْ هَذَا إِلَّا مَلَكٌ كَرِيمٌ»
  Reading A: «كهيعص»
  Reading B: «كهيعق»
  The text after the letters begins: «ذكر قدرة اللّه في الكلمة»
- **c034**: chapter 34, headed «سورة الإشارة» in the typed edition; written page 62 (PDF page 60).
  The verse before the letters ends: «إِلَيْهِنَّ وَ أَكُنْ مِنَ الْجَاهِلِينَ»
  Reading A: «حمرا»
  Reading B: «حمر»
  The text after the letters begins: «الحمد للّه الّذي قد أَنزل»
- **c037**: chapter 37, headed «سورة التّعبير» in the typed edition; written page 67 (PDF page 71).
  The verse before the letters ends: «بِتَأْوِيلِهِ إِنَّا نَرَاكَ مِنَ الْمُحْسِنِينَ»
  Reading A: «قعسن»
  Reading B: «فعسن»
  The text after the letters begins: «الحمد للّه الّذي أَنزل عَلَي»
- **c040**: chapter 40, headed «سورة الإنسان» in the typed edition; written page 73 (PDF page 77).
  The verse before the letters ends: «خَيْرٌ أَمِ اللَّهُ الْوَاحِدُ القَهَّارُ»
  Reading A: «طمه»
  Reading B: «طه»
  The text after the letters begins: «ذكر اللّه ربّكم الّذي لا»
- **c042**: chapter 42, headed «سورة العهد» in the typed edition; written page 77 (PDF page 81).
  The verse before the letters ends: «قُضِيَ الأَمر الَّذِي فِيهِ تَستَفِتيَانِ»
  Reading A: «المرا»
  Reading B: «الرا»
  The text after the letters begins: «اللّه قد أَنزل الكتاب من»
- **c044**: chapter 44, headed «سورة الرّؤيآء» in the typed edition; written page 81 (PDF page 85).
  The verse before the letters ends: «رُؤْيَايَ إِنْ كُنْتُمْ لِلرُّؤْيَا تَعبَرَونَ»
  Reading A: «طمرا»
  Reading B: «طمس»
  The text after the letters begins: «الحمد للّه الّذي قد نزّل»
- **c047**: chapter 47, headed «سورة الحجّة» in the typed edition; written page 86 (PDF page 90).
  The verse before the letters ends: «أَرْجِعُ إِلَي النَّاسِ لَعَلَّهُمْ يَعْلَمُونَ»
  Reading A: «المعصر»
  Reading B: «المعصرآ»
  The text after the letters begins: «اللّه قد أَوْحَي إِلَيَّ أَنَّ»
- **c053**: chapter 53, headed «سورة الصّبر» in the typed edition; written page 102 (PDF page 106).
  The verse before the letters ends: «اللَّهَ لَا يَهْدِي كَيْدَ الْخَائِنِينَ»
  Reading A: «كهسم»
  Reading B: «كهم»
  The text after the letters begins: «ذكر وجه ربّك الّذي لا»
- **c055**: chapter 55, headed «سورة الرّكن» in the typed edition; written page 108 (PDF page 112).
  The verse before the letters ends: «إِنَّكَ الْيَوْمَ لَدَيْنَا مَكِينٌ أَمِينٌ»
  Reading A: «كهعغ»
  Reading B: «كهمغ»
  The text after the letters begins: «إِنَّا نحن قد أرسلناك بالحقّ»
- **c070**: chapter 70, headed «سورة القسط» in the typed edition; written page 141 (PDF page 145).
  The verse before the letters ends: «فَلَا تَبْتَئِسْ بِمَا كَانُواْ يَعْمَلُونَ»
  Reading A: «الم»
  Reading B: «المر»
  The text after the letters begins: «ذَلِكَ الكِتَابُ لَا رَيْبَ فِيْهِ»
- **c075**: chapter 75, headed «سورة الشّمس» in the typed edition; written page 152 (PDF page 156).
  The verse before the letters ends: «فَمَا جَزَاؤُهُ إِنْ كُنْتُمْ كَاذِبِينَ»
  Reading A: «المرا»
  Reading B: «المر»
  The text after the letters begins: «اللّه الّذي لا إِله إِلَّا»
- **c076**: chapter 76, headed «سورة الورقة» in the typed edition; written page 153 (PDF page 157).
  The verse before the letters ends: «فَهُوَ جَزَاؤُهُ كَذَلِكَ نَجْزِي الظَّالِمِينَ»
  Reading A: «حمرا»
  Reading B: «حمر»
  The text after the letters begins: «قل يا أَهل المُلْكِ اسمعوا»
- **c084**: chapter 84, headed «سورة الإِسم» in the typed edition; written page 168 (PDF page 172).
  The verse before the letters ends: «عَيْنَاهُ مِنَ الْحُزْنِ فَهُوَ كَظِيمٌ»
  Reading A: «المر»
  Reading B: «المرآ»
  The text after the letters begins: «تِلْكَ آيَاتُ الكِتَابِ مِنْ لَدُنْ»
- **c086**: chapter 86, headed «سورة الطّير» in the typed edition; written page 172 (PDF page 176).
  The verse before the letters ends: «مِنَ اللَّهِ مَا لَا تَعْلَمُونَ»
  Reading A: «الرآ»
  Reading B: «الر»
  The text after the letters begins: «هذا كتاب أَنزلناه بالحقّ لِتَخْرُجَ»
- **c087**: chapter 87, headed «سورة النّبأ» in the typed edition; written page 175 (PDF page 179).
  The verse before the letters ends: «رَوْحِ اللَّهِ إِلَّا الْقَوْمُ الكَافِروُنَ»
  Reading A: «المرا»
  Reading B: «الر»
  The text after the letters begins: «يا أَيُّها الكلمة الأَكبر اللّه»
- **c091**: chapter 91, headed «سورة التّربيع» in the typed edition; written page 184 (PDF page 188).
  The verse before the letters ends: «عَلَيْنَا وَ إِنْ كُنَّا لَخَاطِئِينَ»
  Reading A: «المرا»
  Reading B: «الر»
  The text after the letters begins: «اللّه لا إِله إِلَّا هو»
- **c099**: chapter 99, headed «سورة الجهاد» in the typed edition; written page 202 (PDF page 206).
  The verse before the letters ends: «رَبِّي إِنَّهُ هُوَ الْغَفُورُ الرَّحِيمُ»
  Reading A: «المرآ»
  Reading B: «المر»
  The text after the letters begins: «يا أَهل الأَرض لا تقولوا»
