# Reading task: which wording stands in an Arabic manuscript?

You are an independent reader. Nineteen places in a handwritten Arabic work are listed in `places.md`. At each place two or three wordings are offered in random order. They come from typed or printed texts; you are not told which, and it does not matter. Find each place in the photographs of **your** manuscript and report which wording the scribe wrote. Nobody needs a particular answer.

## Looking at the photographs

Look at the photographs in the app's browser pane (`mcp__Claude_Browser__*` tools). Open your own tab once with `tabs_create` and pass its `tabId` in every call, because another reader is using the same browser. Do not download or save the images, and do not open any other website.

- **Princeton 41**: each image is an open spread, 3600 pixels wide, with the right-hand page first. The addresses are in `princeton-images.txt`. Any part can be enlarged by the address itself: `<address>/pct:<x>,<y>,<w>,<h>/<pixels wide>,/0/default.jpg`, where x, y, w and h are percentages of the spread from its top-left corner. For example `/pct:50,0,50,100/1000,/0/default.jpg` is the right-hand page, and `/pct:50,30,30,12/1400,/0/default.jpg` a band of two or three lines.
- **Bayanic scan**: `https://bayanic.com/lib/scan/sacred/Point/Qayum/QayyumNNN.jpg` with a three-figure number. Each is an open spread, 858 by 702 pixels, right-hand page first. Enlarge with the `zoom` action on a small region of the screenshot. These images are small; say `unclear` where the letters cannot be made out.

Take a screenshot after each address loads. First find the line by the words around it, then enlarge that line tightly and decide from the enlargement. The image numbers in `places.md` are estimates; if the words are not there, try the images just before and after. Verses of the Qur'anic Joseph story and chapter headings, often in red, mark the chapter openings.

The scribe squeezes words in above the line at line ends, and adds corrections above the line or in the margin. A correction counts as part of the text; mention it in the note.

## What to record

- `A`, `B` or `C`: the manuscript has that wording here, small habits aside, such as a missing hamza.
- `neither`: the manuscript has something else; say what.
- `unclear`: you could not find the place, or cannot decide.

Give your own transcription of the few words there, with one or two words before and after. Where the wordings differ only by dots, say which dots you see. Do not decide by meaning, grammar or what the text "ought" to say. Decide from the ink.

Do not read any file except this one, `places.md` and `princeton-images.txt`. Other files hold other people's answers. Do not search the web.

## Output

Write one JSON file to the path in your assignment, and nothing else there:

```json
{"reader": "<label>", "manuscript": "<name>", "places": [{"id": "p01", "reading": "A", "as_read": "…", "where": "image 11, right page, line 7", "confidence": "high|medium|low", "note": ""}]}
```

Every id appears exactly once. Then reply with a short summary.
