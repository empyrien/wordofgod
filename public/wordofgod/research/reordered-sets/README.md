# A complete circuit among millions of possibilities

In the Báb’s [Book of Names](https://portlandiator.github.io/PI_browser/?id=BB00003&paragraph=970&lang=original), take the next initial after each occurrence of ثم بما. Beginning at the 49th occurrence, thirteen initials in reading order give

**ا ن ي ا ق ا ي ن ق ي ق ن ا**

Draw an arrow from each letter to its successor. Each of the four letters leads to each of the other three letters exactly once. The first and last letter are identical. This is a directed Euler circuit. The endpoints are nearly 66,000 words apart. Nothing in the passage was used to choose this marker in advance or to explain why one should start at 49.

## Why one example is weak

The [plan](plan.md) swept across markers one to three words long, paragraph edges and ordinary word streams. For each stream there were four views of its words. We also sought all six arrangements of three symbols, all 24 of four, Latin squares of orders four to nineteen and complete lists of ordered pairs, with or without self-pairs, in overlapping and disjoint forms.

| Search | Records | Streams | Symbols scanned | Exact hits of any type |
| --- | ---: | ---: | ---: | ---: |
| [Discovery](discovery.json) | 9,858 | 488,536 | 55,225,256 | 1 |
| [Reserve](reserve.json) | 2,454 | 83,896 | 9,148,376 | 0 |

Even fixing the counts 4, 3, 3 and 3, only 16 in 25,025 arrangements form such a circuit. This calculation is far too selective to describe the chance of finding one in this search. The [control plan](control-plan.md) asks how often *any* four symbols would give a circuit, at *any* start. Under shuffling within each stream we expect **1.666** across 49,362,824 starts in discovery. In nonoverlapping blocks of 26, using only windows inside blocks, we expect 2.334 across 28,001,500 starts. The observed example straddles two blocks. No circuit is wholly within one. The reserve gives expectations of .166 and .163. There are **zero** eligible reserve starts for the original marker specifically. The targeted replication was unavailable.

## Calculation and reproduction

There are 768 traversals from a specified initial symbol. In a stream with counts for each symbol, choose a starting symbol with at least four occurrences and three distinct others with at least three. Multiply the falling factorials of those counts of lengths four, three, three and three. Multiply by 768, sum over choices counting the other three as unordered, then divide by the falling factorial of the stream length of order thirteen. Multiply each probability by the number of windows and sum. This gives an expectation without assuming independent windows. Actual language and shared passages violate simple shuffle assumptions. No probability of authorial intent follows.

With Python 3.9 or later, a C++17 compiler and the [pinned archives](../partial-inventory/snapshot.json), from the checkout root run

```
c++ -O3 -std=c++17 research/reordered-sets/tables.cpp -o tables
python3 research/reordered-sets/search.py ../PI_browser/data/collection ./tables discovery
python3 research/reordered-sets/search.py ../PI_browser/data/collection ./tables reserve
python3 research/reordered-sets/controls.py ../PI_browser/data/collection ./tables
```

The [search](search.py) rechecks every positive from the [compiled scan](tables.cpp). The [control implementation](controls.py) enumerates circuits, compares a second implementation on 802 streams and checks the [stored results](controls.json). Positions in the discovery record are one-based normalized word offsets from the start of the work.
