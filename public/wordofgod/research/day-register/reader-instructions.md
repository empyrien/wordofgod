# Instructions given to the two readers of the register

You will read eight photographs, `p4a.jpg`, `p4b.jpg`, `p5a.jpg`, `p5b.jpg`, `p6a.jpg`, `p6b.jpg`, `p7a.jpg` and `p7b.jpg`. They are enlarged parts of four consecutive handwritten pages, in Arabic, in nastaliq script. The `b` picture continues the `a` picture of the same page and repeats a few lines. Read only these pictures. Do not open any other file, do not search the web, and do not use what you may know about the work.

The pages are a table with one entry for each day. The entries are separated by long horizontal lines. An entry has some or all of these parts:

- a heading with the day of the week, a number for the day, a divine name after «الله», and a name for the day («يوم الجمال» and the like);
- at the right, a column that begins «قدر في بيان …» or «في بيان …»;
- in the middle, one or two short notes;
- at the left, one or more short notes, often over a horizontal stroke with a number below.

For every entry give, in Arabic letters exactly as you read them:

1. `day`: the number, or null.
2. `name`: the divine name in the heading.
3. `column`: everything you can read in the right-hand column.
4. `return`: the words that follow «رجع» or «الرجع» in that column up to the end of the phrase, or null if there is no such word.
5. `first`: the words that follow «ذكر» where it is followed by something other than «رجع», or null.
6. `left`: every note in the middle and at the left, each as a separate string with its number.
7. `doubt`: every word you are not sure of, with the other reading you considered.

Write «؟» for a word you cannot read. Do not guess from context what a word should be. If a name is followed by a small raised mark or a number, say so.

Answer with a JSON list and nothing else.
