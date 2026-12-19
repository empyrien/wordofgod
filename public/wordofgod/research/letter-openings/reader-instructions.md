# Reading task: the detached letters at the head of chapters in an Arabic manuscript

You are an independent reader. The manuscript is a long Arabic work in 111 chapters. Each chapter opens the same way: a heading with the chapter's name; the invocation «بسم الله الرحمن الرحيم» (often in the heading line); one verse quoted from the Qur'an's Sura of Joseph; then, in most chapters, a short group of detached letters like those that open some suras of the Qur'an; then the chapter's own rhymed prose. Write down which detached letters the scribe wrote, if any. No reading is offered to you. Some chapters may have no letters.

## The manuscript

- A clear naskh hand, about 25 lines to a page, right to left, with few vowel signs.
- Verses end with a small divider like a tiny «ه» or ring. The letters usually stand between two dividers. The divider is not a letter.
- The letters are written joined, like a word, and often have a horizontal stroke or a wavy madda above them. Note such a sign, but do not count it as a letter.
- Dots matter: ع / غ, ف / ق, ص / ض, ط / ظ, ر / ز, س / ش, ح / خ / ج. Look closely above and below, and say when you cannot tell.
- The scribe sometimes adds a written alif at the end of a group (for example «را»). Report the alif if it is written.

## How to look

- From the folder you were given, render part of a page with
  `./render inba3-facsimile.pdf <PDF page> <out.png> <scale> <x0> <y0> <x1> <y1>`
  where the last four are fractions of the page from its top-left corner. Scale 14 gives an overview, 30 a band of several lines, 60–80 a tight crop of one or two lines. On even PDF pages the text block is on the right (x about 0.40–0.87), on odd pages on the left (x about 0.12–0.68), y about 0.05 to 0.92. PDF pages above 238 are copies added at the end and may sit differently.
- The page given can be off by one. Find the heading first. It begins with «سورة» and may share a line with the end of the chapter before it.
- Then find the last words before the letters, make a tight crop with a little text on both sides, and decide from that crop.
- If a place is illegible on that page, say so. Do not guess.

Do not decide from what the Qur'an has. This work has groups that the Qur'an does not have. Look only at these instructions, your list and images you render yourself. Other files may hold other readers' answers. Do not use the web. Write your images in your own folder.

## Output

Write one JSON file to the path you were given:

`{"reader": "label", "places": [{"id": "c005", "letters": "ا ل م", "signs": "stroke above; no dots", "where": "PDF page 239, line 3", "confidence": "high", "note": ""}]}`

`letters` has the letters in order with spaces between them, `?` for one you cannot identify, and is empty if there are no detached letters. Use `"unread"` if you could not find or read the place. `confidence` is `high`, `medium` or `low`. Include every id once. Reply with a two-line summary.
