# Instructions to the readers of part B

You will see short passages of Arabic or Persian. In each, two words are marked with [ ]: «بعد حين» or a close form, “after a while”. The author is not named. For each passage answer:

1. **use**: how does the passage take the marked words?
   - `plain`: an ordinary span of time, “later”, “at some time”, or part of a formula such as “always”.
   - `year`: a year or date that the passage itself names or computes, for example by a number, by the value of letters, or by saying which year is meant.
   - `foretold`: a time foretold or awaited, such as a coming day or appearance, without naming a year or number.
2. **year_named**: if `year`, the year or number as the passage gives it, in its own words; otherwise empty.
3. **quoted**: `yes` if the marked words are part of a quotation of someone else (the Qur’an, a tradition, another writer), `no` if not, `unsure`.
4. **note**: at most 20 English words.

Read only the passage. Do not use outside knowledge to supply a year the passage does not give. Return JSON: a list of objects with `number`, `use`, `year_named`, `quoted`, `note`.
