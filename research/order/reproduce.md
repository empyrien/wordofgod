# Reproduce the ordering experiments

Use a repository checkout and Python 3.9 or newer. The [PI Browser revision and hashes](../partial-inventory/snapshot.json) identify the source archive. The commands assume a sibling PI_browser checkout at that revision. Keep source downloads outside the published research files. Run from the repository root.

```sh
cd research/order
collection=../../../PI_browser/data/collection
inputs=$(mktemp -d)
base=https://www.bahai.org/fa/library/authoritative-texts/bahaullah
curl -fL "$base/kitab-i-aqdas/kitab-i-aqdas.xhtml" -o "$inputs/aqdas.xhtml"
curl -fL "$base/summons-lord-hosts/summons-lord-hosts.xhtml" -o "$inputs/temple.xhtml"
curl -fL "$base/additional-tablets-bahaullah/138668453/1" -o "$inputs/mihdi.html"
python3 -B anagram.py "$collection" "$inputs/aqdas.xhtml" anagram.json
python3 -B lists.py "$collection" lists.json
python3 -B seventh.py "$collection" seventh.json
python3 -B adjacent.py "$collection" adjacent.json
python3 -B temple.py "$collection" "$inputs/temple.xhtml" temple.json
python3 -B mahdi.py "$collection" "$inputs/mihdi.html" mahdi.json
python3 -B check.py
```

The downloaded XHTML editions have pinned checksums. The HTML page for Mírzá Mihdí is a live web page. Its hash in the results may change with markup. The script checks the four addresses and compares normalized body text independently of HTML layout. [Inventory reader](../partial-inventory/inventory.py) · [Spelling policy](../blind/predict.py) · [Letter values](../fourteen/counts.py) · [Question parser](../abjad-weights/questions.py)

## Code and data

| Procedure | Code | Data |
| --- | --- | --- |
| [Letter conservation and positional maps](protocol.md) | [anagram.py](anagram.py) | [103 questions, all orders and controls](anagram.json) |
| [First letter per prayer and word lists](protocol.md) | [lists.py](lists.py) | [Marked positions and full permutation counts](lists.json) |
| [Missing terms](seventh.md) | [seventh.py](seventh.py) | [Positions and expanded search](seventh.json) |
| [Local anagrams](adjacent.md) | [adjacent.py](adjacent.py) | [All counts and first-word candidates](adjacent.json) |
| [Temple predictions](temple-plan.md) and [other marked expressions](letters-plan.md) | [temple.py](temple.py) | [All ten occurrences and nineteen ordering controls](temple.json) |
| [Name prediction](mahdi-plan.md) | [mahdi.py](mahdi.py) | [Official comparison and alternatives](mahdi.json) |

[Cross-checks and sensitivity calculations](check.py) use only the saved files. We also reran all six generators and compared each output byte for byte.

## Visual source checks

The following checks are human readings of the manuscript images. The hashes identify the particular downloads. Readers can verify the order without using the scripts.

- [Berlin catalogue](https://digital.staatsbibliothek-berlin.de/werkansicht/?PPN=PPN1737970457) · [Folio 137v, image 278](https://content.staatsbibliothek-berlin.de/dc/1737970457-0278/full/full/0/default.jpg), lines 6–8. SHA-256 `a4ef8c7fd6517eb0f5a1294eada60f48efd9f2e60980c114b7546f113cdf4f51`.
- [Afnan Library, INBA 23, p. 195](https://www.datocms-assets.com/74307/1659043060-inba_v023.pdf#page=106) and [p. 196](https://www.datocms-assets.com/74307/1659043060-inba_v023.pdf#page=107). These are PDF pages 106–107 in the checked file. SHA-256 `a0f911819955212358f6f6804456fb10f002749f59dd8e321ead8663e9b15215`.

[The four-letter name](README.md) · [The question and answer](anagram.md) · [The seven stages](stages.md)
