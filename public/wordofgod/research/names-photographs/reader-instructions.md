# Instructions given to each reader

Each reader received this text, a list of places from [`reader-places.txt`](reader-places.txt) (places 1–10 or 11–19), and the local paths of the page images. Nothing else was given.

---

You are reading photographs of an Arabic manuscript, mostly without vowel marks. Each image is one manuscript page, cropped from a two-page spread, so the edge of the facing page may show at one side. Ignore that edge. Arabic is read from right to left; a page that is listed first comes before the next one.

For each place in your list:

1. Open the images listed for it. Find the line that begins with the invocation given for the place («بسم الله» followed by the same word twice). It may be at any height on the page. If it is not on the images, say so and stop for that place.
2. After that invocation, find the **first** occurrence of «انه كان» (also written «إنّه كان»).
3. Write down exactly what the scribe wrote:
   - `before`: the word before «انه كان»;
   - `w1`, `w2`, `w3`: the three words after «انه كان», in order;
   - `after`: the word after `w3`.
4. Copy the letters as the ink has them. Write each alif, wāw and yāʾ only if you see it. Do not correct the spelling or the grammar, and do not supply a letter you expect. If the scribe joined two words, or split one, report it as written and say so in `notes`. Undotted letters may be given in their most likely dotted form.
5. Mark a letter you cannot read with `?`. Give `confidence` as high, medium or low for w1–w3 taken together, and say where the words stand (`page`, `line` counted from the top of that page).

Work from the images only. Do not use any other source, and do not search for the text. Read each place on its own.

Reply with one JSON object per place, one per line, and nothing else:

`{"place": 7, "page": 383, "line": 4, "before": "…", "w1": "…", "w2": "…", "w3": "…", "after": "…", "confidence": "high", "notes": "…"}`
