# Protocol: the letters for the elements in BB00029 ¶69

Written on 16 December 2026, before [`collate.py`](collate.py) was run. 

## What was seen beforehand

- The [letter-recipes study](../letter-recipes/README.md) of 13 December 2026 read BB00029 ¶69 in the Partial Inventory text: “then for fire Ṣád, and for air, and for water, and for earth”, with no letter after air, water or earth. It wrote: “Fá’ comes just before and Tá’ just after. The missing letters must be ق, ر and ش. A manuscript can check this.” Its register row calls this a restoration not yet checked. That study did not consult the typed Afnan volumes for this paragraph.
- In this session I searched the local typed volumes for «للنار» and read the lines around ¶69 in the typed INBA 53, 67 and 86. **So the outcome at the ladder is already known to me** and is not a blind test. INBA 53 and 86 have the same gap as the Partial Inventory text. INBA 67 has «ثم للنار القاف و للهوآء الرآء و للماء الشين وللتراب التاء».
- I have not compared the rest of the commentary between the four texts.

## The prediction being scored

The one fixed in advance by the earlier study: ق for air, ر for water, ش for earth, with ص for fire as typed.

- **Hit:** a witness has ق, ر, ش at air, water and earth.
- **Partial:** a witness has ق, ر and ش in this order inside the ladder, but at other ranks.
- **Miss:** a witness has other letters at those places.
- A witness with the gap gives no verdict.

The prediction was made from the Partial Inventory text alone, so a typed volume that is its source, or a copy of it, is not a separate witness.

## Question decided before the run

Which typed volume does the Partial Inventory text of BB00029 follow? `collate.py` aligns the whole commentary, word by word, between the four texts after the inventory’s normalization, and gives the share of matching words of the shorter text for each pair.

**Expected:** the Partial Inventory text is closer to INBA 53 or 86 than to INBA 67, since it shares their gap. If it is closest to INBA 67, the gap was introduced by whoever made the Partial Inventory text, and INBA 67 is not a separate witness to the prediction.

## What will not be concluded

All four are typed transcriptions. A typist may fill or drop letters. Only the photographs of INBA 67, pp. 73–74, or another manuscript can say what the scribe wrote. Nothing here bears on a hidden message: the passage states its scheme openly.

## Addendum, 16 December 2026, after the first run

Two changes to the parser in `collate.py`, both because it misread lines that I then checked by eye in [`windows.json`](windows.json). INBA 67 is typed «هوالثاء», with no space, so a word that begins «هوال» is split. And a rank named after «حرف» now takes its letter only from «و هو X» directly after it; before, INBA 86’s mineral took the letter of the next line. Neither change touches the four elements, where the verdict lies.

One check was added: the letters from Alif to the moon and the word after «الالف في مقام» in each text. It was added after I saw that the Partial Inventory text has «ابجد» there.

The hash of the protocol before this addendum and of the first `collate.py` are the first two lines of [`frozen.sha256`](frozen.sha256). The last lines are the files as published.
