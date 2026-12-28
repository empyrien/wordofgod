# The letters for the four elements in the commentary on the mystery of Há’

> **Photographic follow-up.** [Six manuscript readings and the three questions below](https://github.com/empyrien/wordofgod/blob/5e0c1828bb6733bfdef107e614e407a85935712c/research/witness-additions/ladder.md). INBA 67 and Princeton 2 and 7 have the same shifted assignments. INBA 14, 53 and 86 leave three ranks unassigned. The word *abjad* is visible in 14. The original report below describes the earlier typed comparison.

**Result.** In BB00029 ¶69 the Báb gives each rank of creation a letter, going down the abjad order from Alif. The Partial Inventory text gives Ṣád to fire and then names air, water and earth with no letter. An earlier study restored «ق, ر, ش» for them from the order of the alphabet. Four typed texts were compared here. **Three have the same gap. The typed INBA 67 has a letter at every element: «ثم للنار القاف و للهوآء الرآء و للماء الشين وللتراب التاء».** So the letters ق, ر and ش were in at least one copy, in that order. They stand one place higher than the restoration put them, at fire, air and water. Ṣád is missing, earth has Tá’, and Thá’ then serves both the mineral and the plant. The restoration gives an unbroken alphabet from Alif to Ẓá’ with each letter once, and INBA 67 does not. That argues for the restoration, but it is the same argument from regularity that produced it. Only the photographs of INBA 67, pp. 73–74, or another manuscript, can say what a scribe wrote. Over the whole commentary the Partial Inventory text is closest to INBA 53 (93% of words matching) and furthest from INBA 67 (89%), so INBA 67 is a separate line of the text and not its source.

The Báb states this scheme openly. Nothing here concerns a hidden message.

## Why this was asked

The [letter-recipes study](../letter-recipes/README.md) found that the Báb gives the four elements letters in more than one way. In one of them, BB00029 ¶69, he walks down the abjad: Alif is the Universal Spirit, Bá’ the Universal Soul, and so on through the spheres to Fá’ for the moon. Then the typed text reads “for fire Ṣád, and for air, and for water, and for earth”, and goes on to Tá’ for the mineral. Three letters are missing, and the alphabet has exactly three between Ṣád and Tá’. That study wrote on 13 December 2026: “The missing letters must be ق, ر and ش. A manuscript can check this.”

The project’s local sources include the typed Afnan transcriptions of three manuscript volumes that hold the commentary, INBA 53 (pp. 125–156), 67 (pp. 52–85) and 86 (pp. 154–193). None had been read at this paragraph.

## What was done

I first searched the typed volumes for «للنار» and read the lines around ¶69, so the outcome at the elements was known to me before the [protocol](protocol.md) was written. The protocol records this, fixes the scoring of the earlier prediction, and adds one question that had not been looked at: which typed volume the Partial Inventory text follows. It was hashed before the first run ([`frozen.sha256`](frozen.sha256)).

[`collate.py`](collate.py) reads the four texts, normalizes them as the project’s [inventory reader](../partial-inventory/inventory.py) does, cuts the ladder from «فلك القمر» to «رتبة الحروف», extracts the letter given to each rank ([`ladder.csv`](ladder.csv)), and aligns the whole commentary word by word between each pair of texts ([`result.json`](result.json)). The ladder windows as normalized are in [`windows.json`](windows.json). Two faults of the parser were mended after the first run and are listed in the protocol’s addendum. Neither touches the elements.

## Results

### The ladder

All four texts agree on the seventeen letters from Alif to Fá’. From the moon on:

| Rank | Unbroken abjad | Partial Inventory | INBA 53 | INBA 67 | INBA 86 |
| --- | --- | --- | --- | --- | --- |
| Moon | ف | ف | ف | ف | ف |
| Fire | ص | ص | ص | **ق** | ص |
| Air | ق | — | — | **ر** | — |
| Water | ر | — | — | **ش** | — |
| Earth | ش | — | — | **ت** | — |
| Mineral | ت | ت | ت | ث | ب |
| Plant | ث | ث | ث | ث | not named |
| Animal | خ | خ | خ | خ | خ |
| Jinn | ذ | ذ | ذ | ذ | د |
| Angel | ض | ض | rank not named | ض | ض |
| Man | ظ | ظ | ظ | ظ | ظ |

INBA 86 has slips of its own: Bá’ for the mineral, «حرف الثاء و هو الثاء» where the plant should be named, and Dál for Dhál. INBA 53 drops the word for the angel and writes «الضال».

**The earlier prediction, scored as the protocol fixed it.** No text has ق, ر, ش at air, water and earth, so it is not a hit. INBA 67 has ق, ر, ش in this order inside the ladder, one rank higher. By the protocol that is a partial result. INBA 53 and 86 give no verdict.

**Which reading is the older?** Two accounts fit INBA 67.

- Its line could be the original, and the other three copies could have lost three letters. Then Ṣád has no rank, and Thá’ has two.
- Or a copy that had the gap was filled in by someone counting on from Fá’ who passed over the Ṣád already written. Then ق, ر, ش, ت were supplied by a reader, and their agreement with the restoration is not independent of the alphabet.

The first leaves the ladder broken where the rest of it is regular. The second needs a filler who skipped a letter in plain view. Neither can be decided from typed texts. The restoration still gives the only ladder that runs through the alphabet from Alif to Ẓá’ with no letter missing or repeated. Ghayn, the last letter, is not given a rank in any copy. The passage ends “and to this the rank of the letters ends”.

### Which copy the Partial Inventory text follows

| Pair | Matching words, share of the shorter text |
| --- | --- |
| Partial Inventory / INBA 53 | .934 |
| Partial Inventory / INBA 86 | .925 |
| INBA 53 / INBA 86 | .912 |
| Partial Inventory / INBA 67 | .890 |
| INBA 53 / INBA 67 | .874 |
| INBA 67 / INBA 86 | .874 |

The Partial Inventory text is nearest INBA 53, as the protocol expected. INBA 67 is the furthest from all three. So the gap is not the work of whoever made the Partial Inventory text, and INBA 67 stands apart. These shares measure typed texts, with their typists’ habits, and are not a stemma of the manuscripts.

**Noticed afterwards.** At the head of the ladder the Partial Inventory text has «الالف فى مقام ابجد», “Alif in the station of *abjad*”. All three typed volumes have «فى مقام الحدّ», “in the station of the limit”. The Partial Inventory reading is in none of the three. It may come from a fourth copy or from an editor.

## Limits

- **All four texts are typed.** A typist may restore, fill or drop letters. The project has shown that the typed text of the commentary on Joseph [sometimes restores the Qur’an](../disputed-runs/README.md) where the scribe did not. The letters in INBA 67 may be the typist’s.
- I read the windows knowing the earlier prediction and the INBA 67 line. Nothing was read blind, because there was no image to read. The extraction is by script, and the table above can be checked against [`windows.json`](windows.json).
- The whole-text shares depend on the normalization and on the page ranges taken from the catalogue. A few lines from the neighbouring works on the first and last pages are included.
- Other copies named in the catalogue, INBA 14, the Princeton and other Afnan volumes, were not available here.

## What to check next

1. **The photographs of INBA 67, pp. 73–74** ([Afnan Library](https://afnanlibrary.org/d/inba_v067/?page=75)). If the scribe wrote «القاف … الرآء … الشين … التاء», the line is in a manuscript and the question becomes which copy is older. If the scribe left blanks or wrote Ṣád, the letters are the typist’s.
2. **INBA 14, pp. 283–320**, and any other early copy of BB00029, at the same line.
3. Where the Partial Inventory text has «مقام ابجد», whether any copy has it.

## Rerun

Python 3.9 or later, no packages. `COLLECTION` is the pinned Partial Inventory folder described in the [source guide](../partial-inventory/README.md). The three text files are the typed Afnan transcriptions of INBA 53, 67 and 86 ([bahai-library.com, INBA typed volumes](https://bahai-library.com/inba/_typed_pdf/INBA_typed_67.pdf)), saved as plain text with their page markers «ص N».

```sh
python3 collate.py COLLECTION INBA53.txt INBA67.txt INBA86.txt
```

It writes [`ladder.csv`](ladder.csv), [`windows.json`](windows.json) and [`result.json`](result.json).
