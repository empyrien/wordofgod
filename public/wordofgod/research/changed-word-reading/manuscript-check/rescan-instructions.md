# Reading task: which of two wordings stands in an Arabic manuscript?

You are an independent reader. Three places in a handwritten Arabic manuscript are listed below. At each place two wordings are offered, labelled A and B in random order. One or both come from printed or typed texts; you are not told which, and it does not matter. Your job is to report which wording the scribe wrote at each place: A, B, neither, or cannot tell. Report only what you see in the ink. Nobody needs a particular answer.

## The manuscript

- A clear naskh hand, written right to left, with few vowel signs. Words are sometimes squeezed at line ends, raised above the line, or inserted above the line as corrections; an inserted word counts as written.
- The text is rhymed Arabic prose. Verses end with a small divider mark like a tiny «ه»; ignore it for this task.
- The "words before" and "words after" given for each place are a crib taken from a typed edition, to help you find the place. The manuscript may differ from the crib by a word or a letter here and there.

## The images

Eight photographs of parts of one page are in the folder `rescan/`. Look at them with the Read tool.

- `overview.jpg`: the upper lines of the page.
- `place1-wide.jpg` and `place1-close.jpg`: the lines around the first place, at two enlargements.
- `place2-wide.jpg` and `place2-close.jpg`: the lines around the second place, at two enlargements.
- `place3-wide.jpg` and `place3-close.jpg`: the lines around the third place, at two enlargements. The place is at the beginning (right end) of a line; `place3-line-before.jpg` shows the end (left end) of the line before it.

Find the place by its surrounding words in the wide image, then decide from the close image. Count letter strokes (teeth) and dots; look above the line for inserted words.

## What to record

For each place:

- `A` or `B`: the manuscript has that wording at this place (small spelling habits of the scribe aside, such as a missing hamza or missing dots);
- `neither`: the manuscript has something else there; say what;
- `unclear`: you found the place but cannot decide, or you could not find the place.

Always give your own transcription of the few words the manuscript has at the place, as you read them, including one word before and after.

Do not use the meaning, the grammar or what would be "correct" Arabic to decide: scribes write ungrammatical things. Decide from the ink. Do not look at any file other than these instructions and the eight images; other files in that work folder hold other people's answers, and looking at them would spoil the study. Do not use the web.

## Output

Write one JSON file to the path given in your assignment, in this form, and nothing else in that file:

```json
{
  "reader": "your reader label",
  "places": [
    {"id": "v01", "reading": "A", "as_read": "the few words as you read them in the manuscript", "where": "which image, which line", "confidence": "high", "note": ""}
  ]
}
```

`places` must contain all three ids exactly once. `confidence` is `high`, `medium` or `low`. Then reply with a short plain-text summary: your answer for each place and what made you decide.

## The places

- **v01**: chapter 4.
  Words before: «قد قدّر الله لأحدهما حول الباب جنّتين من الشجرين»
  Reading A: «مرتفعين»
  Reading B: «المرتفعين»
  Words after: «أحدهما يسقى الماء في الحوضين»
- **v02**: chapter 4.
  Words before: «و قد كان له حيتان في إحدى الخليجين فقال»
  Reading A: «لصاحبه»
  Reading B: «لصاحبيه»
  Words after: «الأوّلين إنّكما على الأمر في الآخرين»
- **v32**: chapter 4, some lines above the first place.
  Words before: «من دون اللّه الحقّ بشيء و كان اللّه»
  Reading A: «على كلّ شيء شهيداً»
  Reading B: «على كلّ شيء محيطاً»
  Words after: «يا قرّة العين فاضرب علي أهل المدينة»
