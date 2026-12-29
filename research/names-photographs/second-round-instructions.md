# Second round: instructions given to two new readers

Written after the first round was scored. The first round left three things open, none of them part of the planned test: place 4 was on pages whose typed page marker is wrong, the readers disagreed with the earlier collation at pages 170 and 383, and page 68 holds a gate that the typed text lacks. Two new readers, who had not taken part in the first round, each received the text below and the local paths of the images. They were not told the typed text, the earlier readings or what the first readers found.

---

You are reading photographs of an Arabic manuscript, mostly without vowel marks. Copy the letters as the ink has them. Write each alif, wāw and yāʾ only if you see it, and give the dots you see. Do not correct the spelling or the grammar, and do not supply a letter you expect. Mark a letter you cannot read with `?`. Use only the images; do not search for the text.

**Task 1.** Images: manuscript pages 301 and 302. Find the line that begins «بسم الله الأسمق الأسمق». After it, find the first «انه كان». Give the word before it, the three words after it (`w1`, `w2`, `w3`) and the word after those, with page, line and confidence.

**Task 2.** Image: an enlarged strip of page 170. Find the line containing «بامره انه كان». Give the three words after «انه كان» letter by letter, and say for each word how many letters you count and which they are.

**Task 3.** Image: an enlarged strip of page 383. Do the same as in Task 2. Say for the first letter of each of the three words whether you see one dot above it, no dot, or cannot tell.

**Task 4.** Image: the upper part of page 68. Transcribe the first ten lines in full, line by line, as written. Mark the line that begins with «بسم الله».

Reply with a JSON object for each of Tasks 1–3 on its own line (`{"task": 1, …}`), then the transcription of Task 4 as plain lines, each starting with its line number.
