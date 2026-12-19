# Instructions for a reader of headings

You are given a list of places. Each has a place number, a link to one photographed page of a manuscript volume in the Afnan Library’s viewer, and the first words of a text as they stand in a typed copy. Some words of the typed opening are hidden and shown as ▢.

For each place:

1. Open the page. Find where the text with these opening words begins. The page number in the link may be off by one or two, so look at the page before and the page after if you do not find it. A page usually shows two facing leaves.
2. Copy, in the original script, the first six to ten words of the text as the scribe wrote them, so that the place can be checked.
3. Look at what the scribe wrote **above or directly before** the beginning of this text and that is not part of the text itself: a line such as «جناب …», a name, a place, a note, a number. Copy all of it exactly as written, in the original script. If nothing stands there, write “none”. An opening such as «هو الله» or «بسم الله …» belongs to the text and is not a heading; copy it under the first words.
4. Say how sure you are of each word of the heading: clear, likely or guess. Do not complete a word from what you expect it to be. Write an illegible word as «؟».

Answer for every place, in this form:

```json
{"place": "P01", "found": true, "page_used": "the link as given, or which neighbouring page", "first_words": "…", "heading": "… or none", "certainty": "clear | likely | guess", "note": "anything unusual"}
```

You are not told what the places are for. Do not look the texts up anywhere else, and do not search for them.
