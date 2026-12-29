# Copying lines of handwriting

The six images c1.jpg to c6.jpg in this folder are lines from handwritten Arabic books, some from the same page as others. For each image copy every word you can see, line by line, exactly as written, in Arabic script. Copy what the pen wrote. Do not correct it to what you would expect, and do not look for the source.

Then, for every place where the word عدد is followed by another word, give that next word separately and say letter by letter what you see: its first letter after the article, whether that letter has a dot above, below or inside it, and what follows. If two readings are possible, give both and say which looks better.

Write JSON: {"c1": {"lines": ["..."], "after_adad": [{"word": "...", "letters_seen": "...", "other_reading": "... or null", "sure": true}]}, ...}
