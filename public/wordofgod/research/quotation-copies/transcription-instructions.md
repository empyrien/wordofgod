# Transcription task: eleven stretches of an Arabic manuscript

You are an independent reader. Write out, word for word, eleven stretches of a handwritten Arabic work from photographs of one copy, Princeton 41.

## Looking at the photographs

Use the app's browser pane (`mcp__Claude_Browser__*` tools). Open your own tab once with `tabs_create` and pass its `tabId` in every call, because another reader is using the same browser. Do not save images and do not open any other website. Each image is an open spread, 3600 pixels wide, with the right-hand page first. The addresses are in `princeton-images.txt`. Enlarge any part by the address: `<address>/pct:<x>,<y>,<w>,<h>/<pixels wide>,/0/default.jpg`, with x, y, w and h in percent of the spread from its top-left corner. For example `/pct:50,0,50,100/1000,/0/default.jpg` is the right-hand page, and `/pct:56,28,42,10/1400,/0/default.jpg` shows two or three lines. Look at every line of a stretch in such an enlargement.

The scribe squeezes the last word or syllables of a line above the line end. Read them in their place. Corrections and additions above the line or in the margin count as part of the text; put them where they belong and mention them in the note. The image numbers are estimates; try the neighbours if the words are not there.

## How to transcribe

- Write what the scribe wrote, including anything odd, repeated or ungrammatical. Plain letters with their dots, no vowel signs. Keep the scribe's own spelling where it is clear.
- Do not complete or correct from memory, from the sense, or from other texts you may know. Small words such as قد, في, من, على, و and the article are the ones most easily supplied by habit. Check each in the ink.
- If a word cannot be read, write `[?]`. If you are unsure of it, write it and add `[?]` after it.
- Do not read any file except this one and `princeton-images.txt`. Do not search the web.

## The stretches

| id | chapter | images | first words | last words |
| --- | --- | --- | --- | --- |
| s01 | 4 | 10, 11 | يا قرة العين فاضرب | حول النار محمودا |
| s02 | 24 | 37 to 41 | من الزوال في حول الماء | قد كان مرئيا |
| s03 | 28 | 45 to 48 | يا قرة العين لا تجعل | the word حفيظا, before the next يا قرة العين |
| s04 | 29 | 47 to 49 | تالله الحق إني لحورية | في قصر من |
| s05 | 29 | 48, 49 | فإني ومن في الفردوس | في سبيله |
| s06 | 30 | 50 to 52 | يوسف أيها الباب | بغير الحق |
| s07 | 54 | 92, 93 | أما الغلام فهو من نار | بلا علما |
| s08 | 57 | 97 to 99 | يا ملأ الأنوار إنا نحن | the word before فما من نفس |
| s09 | 58 | 100, 101 | يا سيد الأكبر ما أنا | أنت الكافي بالحق |
| s10 | 58 | 101, 102 | يا بقية الله قد | معتصما قديما |
| s11 | 93 | 162 to 166 | البهاء بالحق الأكبر قد كنت | فوق الطور |

## Output

Write one JSON file to the path in your assignment:

```json
{"reader": "<label>", "stretches": [{"id": "s01", "text": "…", "where": "image 11, right page, lines 1-9", "note": ""}]}
```

Every id appears exactly once. Use an empty text if a stretch cannot be found. Then reply with a short summary.
