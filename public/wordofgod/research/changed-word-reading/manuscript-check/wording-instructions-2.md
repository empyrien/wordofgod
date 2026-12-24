# Reading task: which of two wordings stands in an Arabic manuscript?

You are an independent reader. Eighteen places in a handwritten Arabic manuscript are listed below. At each place two wordings are offered, labelled A and B in random order. One or both come from printed or typed texts; you are not told which, and it does not matter. Your job is to find each place in the photographs of the manuscript and report which wording the scribe wrote: A, B, neither, or cannot tell. Report only what you see in the ink. Nobody needs a particular answer.

## The manuscript

- A clear naskh hand, about 22 to 25 lines to a page, written right to left, with few vowel signs. Words are sometimes squeezed at line ends, raised above the line, or inserted above the line as corrections; an inserted word counts as written.
- The text is rhymed Arabic prose. Verses end with a small divider mark like a tiny «ه»; ignore it for this task.
- The "words before" and "words after" given for each place are a crib taken from a typed edition, to help you find the place. The manuscript may differ from the crib by a word or a letter here and there.

## How to look

- Render pages or parts of pages with this command (one line):
  `render inba3-facsimile.pdf <PDF page> <out.png> <scale> <x0> <y0> <x1> <y1>`
  where x0 y0 x1 y1 are fractions of the page from its top-left corner. Scale 14 gives an overview of a whole text block; scale 30 a readable band of several lines; scale 50–70 a tight crop of two lines. On even PDF pages the text block is on the right half of the photograph (x about 0.40–0.87), on odd PDF pages on the left (x about 0.12–0.68); the block runs from about y 0.05 to y 0.92.
- PDF page = written page + 4, except written pages 56–61 are PDF pages 62–67 and written pages 62–63 are PDF pages 60–61. The written page number given for each place comes from the typed edition's page marks and can be off by a few lines, so the place may be at the foot of the page before or the head of the page after.
- Write your images under the zoom folder named in your assignment (create it if needed). Use the Read tool to look at images.
- First find the line by its surrounding words, then make a tight crop (scale 50–70) of that line with the lines above and below, and decide from the tight crop. Count letter strokes and dots; look above the line for inserted words.

## What to record

For every place:

- `A` or `B`: the manuscript has that wording at this place (small spelling habits of the scribe aside, such as a missing hamza or missing dots);
- `neither`: the manuscript has something else there; say what;
- `unclear`: you found the place but cannot decide, or you could not find the place.

Always give your own transcription of the few words the manuscript has at the place, as you read them, including one word before and after.

Do not use the meaning, the grammar or what would be "correct" Arabic to decide: scribes write ungrammatical things. Decide from the ink. Do not look at any file other than these instructions and manuscript images you render yourself; other files in that work folder hold other people's answers, and looking at them would spoil the study. Do not use the web.

## Output

Write one JSON file to the path given in your assignment, in this form, and nothing else in that file:

```json
{
  "reader": "your reader label",
  "places": [
    {"id": "v01", "reading": "A", "as_read": "the few words as you read them in the manuscript", "where": "written page 10, line 14, middle", "confidence": "high", "note": ""}
  ]
}
```

`places` must contain every id exactly once. `confidence` is `high`, `medium` or `low`. Then reply with a short plain-text summary: your answer for each place and which were hardest.

## The places

- **v16**: chapter 28, written page 50 (PDF page 54; the place may run on to the next page or stand on the one before).
  Words before: «بإذن الله الحكيم و هو الله قد كان عليك»
  Reading A: «بالحقّ على الحقّ»
  Reading B: «على الحقّ بالحقّ»
  Words after: «حفيظاً يا قرّة العين انظر إلى الناس»
- **v17**: chapter 57, written page 113 (PDF page 117; the place may run on to the next page or stand on the one before).
  Words before: «على الرحمن في حول العرش على الحقّ بالحقّ»
  Reading A: «رمزاً»
  Reading B: «زمراً»
  Words after: «فما من نفس نحكم عليه باليمين»
- **v18**: chapter 40, written page 73 (PDF page 77; the place may run on to the next page or stand on the one before).
  Words before: «أهل الرّجوع مكتوبا يا أيّها النّاس ألم يأتكم»
  Reading A: «نبأ الّذين»
  Reading B: «نبأ الأوّلين»
  Words after: «بالحقّ العليّ قويّا و إنّا نحن قد»
- **v19**: chapter 56, written page 111 (PDF page 115; the place may run on to the next page or stand on the one before).
  Words before: «الله عزيزا قديما و من النّاس من يتّخذ»
  Reading A: «من دون الله أنداداً»
  Reading B: «من دون الباب أنداداً»
  Words after: «من علمآئهم يحبّونهم كحبّ اللّه و إنّ»
- **v20**: chapter 84, written page 169 (PDF page 173; the place may run on to the next page or stand on the one before).
  Words before: «كان بالحقّ مرشوحا و إنّا نحن قد أنزلنا»
  Reading A: «إليك الآيات بالحقّ»
  Reading B: «إليك الكتاب بالحقّ»
  Words after: «من ربّك و لكنّ أكثر النّاس لا»
- **v21**: chapter 92, written page 188 (PDF page 192; the place may run on to the next page or stand on the one before).
  Words before: «الأمر للّه الحقّ فمن يخلقكم من تراب ثمّ»
  Reading A: «من نقطة»
  Reading B: «من نطفة»
  Words after: «ثمّ من علقة من مضغة فهل من»
- **v22**: chapter 97, written page 197 (PDF page 201; the place may run on to the next page or stand on the one before).
  Words before: «إلّا في أربعة من أشهر الحرم فإذا انسلخ»
  Reading A: «الأشهر الحرم»
  Reading B: «الأشهر المعلومات»
  Words after: «فاقتلوا المشركين حيث وجدتموهم و خذوهم و»
- **v23**: chapter 105, written page 216 (PDF page 220; the place may run on to the next page or stand on the one before).
  Words before: «فيما لا تعلمون إذن اللّه موليكم قد كان»
  Reading A: «بما تعملون»
  Reading B: «بما تعلمون»
  Words after: «خبيرا و إنّ الله قد حرّم عليكم»
- **v24**: chapter 107, written page 222 (PDF page 226; the place may run on to the next page or stand on the one before).
  Words before: «قبل الميتة و الدّم و لحم الخنزير و»
  Reading A: «ما أحلّ لغير»
  Reading B: «ما أهلّ لغير»
  Words after: «ذكر اللّه الأكبر هذا فمن اضطرّ في»
- **v25**: chapter 108, written page 223 (PDF page 227; the place may run on to the next page or stand on the one before).
  Words before: «و اسجدوا للّه الّذي قد خلقهنّ إن كنتم»
  Reading A: «إيّاه تعبدون»
  Reading B: «إيّانا تعبدون»
  Words after: «بالحقّ و هو اللّه كان بما تعملون»
- **v26**: chapter 110, written page 231 (PDF page 235; the place may run on to the next page or stand on the one before).
  Words before: «ظاهر و لا باطن إلّا نفسي الحقّ إنّي»
  Reading A: «أنا الله لا إله»
  Reading B: «أنا الحقّ لا إله»
  Words after: «إلّا أنا العليّ الّذي قد كنت بالحقّ»
- **v27**: chapter 90, written page 182 (PDF page 186; the place may run on to the next page or stand on the one before).
  Words before: «هو اللّه كان عليّا قديما و إنّ الّذين»
  Reading A: «يدعون من دون»
  Reading B: «يدعون الباب من دون»
  Words after: «الباب فهم قد كانوا أمواتا علي الأرض»
- **v28**: chapter 97, written page 199 (PDF page 203; the place may run on to the next page or stand on the one before).
  Words before: «الله بكلّ شيء عليما يا أهل الأرض قاتلوا»
  Reading A: «في سبيل ذكر الله»
  Reading B: «في سبيل الله»
  Words after: «العليّ علي الّذين يقاتلونكم و لا تعرضوا»
- **v29**: chapter 81, written page 164 (PDF page 168; the place may run on to the next page or stand on the one before).
  Words before: «و قد كان الحكم في أمّ الكتاب مقضيّا»
  Reading A: «يا أيّها الّذين آمنوا لا تقولوا»
  Reading B: «يا أيّها المؤمنون لا تقولوا»
  Words after: «علي كلمة الشّرك بعد الحقّ فإنّ الفرقان»
- **v30**: chapter 66, written page 133 (PDF page 137; the place may run on to the next page or stand on the one before).
  Words before: «علّمناكم بالحقّ لتكوننّ باللّه العليّ حميدا أفغير اللّه»
  Reading A: «نبتغي»
  Reading B: «تبغي»
  Words after: «حكما و هو الحقّ قد أنزل الكتاب»
- **v31**: chapter 101, written page 209 (PDF page 213; the place may run on to the next page or stand on the one before).
  Words before: «الجنّ بعد أفول القمر و من بعد أن»
  Reading A: «نزغ»
  Reading B: «نزع»
  Words after: «الشّيطان بيني و بينهم من دون الإشارة»
- **v32**: chapter 4, written page 10 (PDF page 14; the place may run on to the next page or stand on the one before).
  Words before: «من دون اللّه الحقّ بشيء و كان اللّه»
  Reading A: «على كلّ شيء شهيداً»
  Reading B: «على كلّ شيء محيطاً»
  Words after: «يا قرّة العين فاضرب علي أهل المدينة»
- **v33**: chapter 70, written page 142 (PDF page 146; the place may run on to the next page or stand on the one before).
  Words before: «دون اللّه أربابا لأنفسهم و ما أمروا إلّا»
  Reading A: «ليعبدوا الله إلهاً واحداً»
  Reading B: «ليعبدوا إلهاً واحداً»
  Words after: «و ما من دون اللّه خلق و»
