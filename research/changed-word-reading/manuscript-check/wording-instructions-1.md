# Reading task: which of two wordings stands in an Arabic manuscript?

You are an independent reader. Fifteen places in a handwritten Arabic manuscript are listed below. At each place two wordings are offered, labelled A and B in random order. One or both come from printed or typed texts; you are not told which, and it does not matter. Your job is to find each place in the photographs of the manuscript and report which wording the scribe wrote: A, B, neither, or cannot tell. Report only what you see in the ink. Nobody needs a particular answer.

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

- **v01**: chapter 4, written page 10 (PDF page 14; the place may run on to the next page or stand on the one before).
  Words before: «قد قدّر الله لأحدهما حول الباب جنّتين من الشجرين»
  Reading A: «مرتفعين»
  Reading B: «المرتفعين»
  Words after: «أحدهما يسقى الماء في الحوضين»
- **v02**: chapter 4, written page 10 (PDF page 14; the place may run on to the next page or stand on the one before).
  Words before: «و قد كان له حيتان في إحدى الخليجين فقال»
  Reading A: «لصاحبه»
  Reading B: «لصاحبيه»
  Words after: «الأوّلين إنّكما على الأمر في الآخرين»
- **v03**: chapter 28, written page 50 (PDF page 54; the place may run on to the next page or stand on the one before).
  Words before: «و إنّ لك الكرّة بعد هذه الدورة»
  Reading A: «بالحقّ هنالك»
  Reading B: «بالحقّ الأكبر هنالك»
  Words after: «فأظهر من السرّ سرّاً على قدر»
- **v04**: chapter 28, written page 50 (PDF page 54; the place may run on to the next page or stand on the one before).
  Words before: «فأظهر من السرّ سرّاً على قدر»
  Reading A: «سمّ الإبرة»
  Reading B: «سمّ من الإبرة»
  Words after: «في الطور الأكبر ليموتنّ الطوريّون في السيناء»
- **v05**: chapter 29, written page 53 (PDF page 57; the place may run on to the next page or stand on the one before).
  Words before: «فإنّي و من في الفردوس بالحقّ الأكبر»
  Reading A: «لمشتاقة لنفس»
  Reading B: «لمشتاقة على نفس»
  Words after: «قد قتلت في سبيله»
- **v06**: chapter 30, written page 56 (PDF page 62; the place may run on to the next page or stand on the one before).
  Words before: «يوسف أيّها الباب الأكبر أعرض عن»
  Reading A: «هذه الشجرة»
  Reading B: «هذا الشجرة»
  Words after: «المخرجة في الباب على الأرض بغير الحقّ»
- **v07**: chapter 54, written page 106 (PDF page 110; the place may run on to the next page or stand on the one before).
  Words before: «هذا العين الصفراء قد قتلناه في هيكل المرئي»
  Reading A: «لما قد قدّر»
  Reading B: «لما قدّر»
  Words after: «الله في الكتاب حظّاً من»
- **v08**: chapter 54, written page 106 (PDF page 110; the place may run on to the next page or stand on the one before).
  Words before: «الله في الكتاب حظّاً من»
  Reading A: «أبواه»
  Reading B: «أبويه»
  Words after: «فخشينا أن يرهقهما خلال النار في جمال البهاء»
- **v09**: chapter 57, written page 112 (PDF page 116; the place may run on to the next page or stand on the one before).
  Words before: «إنّا نحن تالله الحقّ ما ننطق عن الهوى و ما ننزّل»
  Reading A: «حرفاً في»
  Reading B: «حرفاً من»
  Words after: «ذلك الكتاب إلّا بإذن»
- **v10**: chapter 57, written page 112 (PDF page 116; the place may run on to the next page or stand on the one before).
  Words before: «فإنّ سرّ هذا الباب مستور تحت عماء السطر و»
  Reading A: «مرقوم فوق»
  Reading B: «مرقوم ما فوق»
  Words after: «حجاب الستر بأيدي الله»
- **v11**: chapter 57, written page 112 (PDF page 116; the place may run on to the next page or stand on the one before).
  Words before: «حجاب الستر بأيدي الله»
  Reading A: «ربّ السرّ و السطر»
  Reading B: «ربّ الستر السطر»
  Words after: «و لقد خلق الله في حول ذلك الباب»
- **v12**: chapter 57, written page 113 (PDF page 117; the place may run on to the next page or stand on the one before).
  Words before: «هنالك يحمل عرش الله ملائكة العماء»
  Reading A: «في الأنفس»
  Reading B: «الأنفس في»
  Words after: «الثمان و قد كان الحكم في أمّ الكتاب»
- **v13**: chapter 57, written page 113 (PDF page 117; the place may run on to the next page or stand on the one before).
  Words before: «و قد كان الحكم في أمّ الكتاب مشهوداً»
  Reading A: «فسوف»
  Reading B: «فيومئذ»
  Words after: «يعرضون المجرمون على الرحمن في حول العرش»
- **v14**: chapter 58, written page 116 (PDF page 120; the place may run on to the next page or stand on the one before).
  Words before: «نصيراً يا بقيّة الله قد»
  Reading A: «فديت»
  Reading B: «أفديت»
  Words after: «بكلّي لك و أرضيت السبّ في سبيلك»
- **v15**: chapter 57, written page 112 (PDF page 116; the place may run on to the next page or stand on the one before).
  Words before: «و قدّر الله له سفناً من ياقوتة الرطبة الحمراء»
  Reading A: «و لا يركب»
  Reading B: «لا يركب»
  Words after: «فيها إلّا أهل البهاء بإذن الله العليّ»
