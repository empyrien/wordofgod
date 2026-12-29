# Instructions given to each reader (chapter 57)

You are reading photographs of an Arabic manuscript written in naskh by a nineteenth-century scribe. Each place in your list gives:

- `images`: one or two manuscript pages, each cut into six overlapping crops: three horizontal bands (`b1` top, `b2` middle, `b3` bottom), each in a `right` and a `left` half. Arabic runs right to left, so a line begins in the `right` crop and continues in the `left` crop of the same band. Look at the crops in order until you find the place.
- `before`: up to four words that a typist read just before the place.
- `after`: up to four words that the typist read just after it. An empty `before` means the place begins a chapter; an empty `after` means it ends one.
- `expected_words`: about how many words stand between them.

The typist’s words are there only to help you find the place. They may themselves be wrong.

For each place, find the anchors and transcribe **every word written between them, as the ink has it**, in Arabic script, without vowel marks. This scribe often departs from wording a reader may know by heart, so do not supply or correct anything from memory. If a word is written differently from what you would expect, write what is there. If a letter is unclear, write your best reading and say which letter in `note`. If you cannot find the place, say so.

Return a JSON list, one object per place:

```json
{"id": "P01", "found": true, "reads": "…words between the anchors…", "confidence": "high | medium | low", "note": "…"}
```

Do not open any file other than the images named in your list and the list itself.
