# Instructions for the blind readers

You will get one file, `blind-kit.csv`, with numbered strings in Arabic script. The spelling is simplified: ة is written ه, ى and ی are written ي, ک and گ are written ك, پ is ب, چ is ج, ژ is ز, ؤ is و, and a free hamza is left out. The column `units` says what a string is made of.

- **letters**: a row of letters without spaces.
- **words**: a row of whole words with spaces.

Some strings may be pieces of running Arabic or Persian. They can begin or end in the middle of a word or sentence, and a few letters or words at the ends may not belong. Others may be in an order that means nothing, even though single words, or pairs of words, look right. You are not told how many there are of each.

For each string:

1. For letters, divide the string into words as well as you can. For words, copy the string. Do not change, add, drop or move anything.
2. Find the longest run of neighbouring words that fit together in grammar and meaning. Write it out and translate it.
3. Judge the whole string: 3 = a connected phrase or sentence, 2 = partly connected, 1 = single words or stock pairs only, 0 = nothing.

A familiar pair of words is not enough for 2. Ask whether the words before and after it carry the same thought on.

Answer with a CSV of five columns: `item, division, run, translation, judgement`. Put quotation marks round the second, third and fourth columns. Do not look anything up, and open no other file.
