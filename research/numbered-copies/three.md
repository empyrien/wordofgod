# Three passages on one yellow leaf

Why does number **679** in [INBA 84, p. 176](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=179) contain three catalogue entries in succession? The clearest explanation comes from [p. 44](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=47), just before the invocation هو العلیم الخبیر. With spacing regularized, the Persian note reads

> این سه فقره در یک ورقه زرد بخط مبارک جمال قدم جل ذکره الاعظم بوده

“These three passages were on one yellow leaf in the blessed handwriting of the Ancient Beauty [Bahá’u’lláh], glorified be His most great mention.”

The same note appears on [p. 104](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=107), where the numeral is cramped. On p. 176 small writing flanks the large invocation under 679. Parts of the note are faint there. The fuller reading depends on comparison. The number 679 belongs to this last copy. The other two can be located by the words and headings.

The photographs show copies of a report about the leaf. We cannot inspect the leaf itself, authenticate the handwriting or tell how the passages lay on it. The repeated wording may transmit a single report.

## Where to divide the text

| Catalogue entry | Opening and close | What changes |
|---|---|---|
| [BH10901](https://portlandiator.github.io/PI_browser/?id=BH10901&lang=original) | هو العليم الخبير · يا أفناني … رب العالمين | The speaker recalls the addressee coming, seeing and hearing. |
| [BH10839](https://portlandiator.github.io/PI_browser/?id=BH10839&lang=original) | هو المعطي الكريم · طوبى لك … المقتدر القدير | A second invocation begins a blessing. After قل (“say”), the recipient speaks a prayer to God. |
| [BH11422](https://portlandiator.github.io/PI_browser/?id=BH11422&lang=original) | قد شهدت … الغيب والشهود | There is no new invocation. The testimony will be “with you” and comes “from God.” |

On pp. 104 and 176 the testimony starts on a fresh line. The change in whom “you” addresses supports a break. The prayer ends intelligibly by itself, and no conjunction or pronoun requires the testimony to follow it. The unvowelled شهدت alone does not decide between “I testified” and “you testified.” The third passage could still function as a close to the second. The Persian فقره allows “passage” or “section” without settling whether three Tablets were composed separately.

The page turn from 44 to [45](https://www.datocms-assets.com/74307/1659547133-inba_v084.pdf#page=48) falls **inside the second passage**, just before وشربت (“and you drank”). On p. 45 the prayer appears to end at المقتدر. The other two copies also give القدير. After الغيب والشهود on line 6 I read جناب افنان الذی کان حاضراً لدی الوجه (“the honoured Afnán who was present before the Face”), followed by a cramped seal notation, apparently خاتم مبارک بهاء الله. The parallel at the foot of p. 104 is clearer. A new text begins on p. 45 with بسمی المسجون الغریب. The common address fits the opening يا أفناني, but the title alone does not identify which Afnán. A written seal notation is no substitute for an impression.

## What the comparisons establish

The [census](README.md) treated 679 as a single extract of 119 typed words. No one PI record met the coverage threshold. Combining matches across PI covered 85.6% of its letters. The [follow-up plan](three-plan.md) named the three candidate records after their catalogue locations and openings were known. This was a check of a proposed identification.

[The script](wordcheck.py) located each complete PI text separately within each stretch, without requiring the three locations to be ordered. The table gives normalized letter similarity, rounded to one decimal place.

| Manuscript pages | BH10901 | BH10839 | BH11422 |
|---|---:|---:|---:|
| 44–45 | 98.7% | 93.5% | 97.0% |
| 104 | 98.3% | 98.5% | 97.0% |
| 176 | 93.5% | 99.0% | 98.0% |

All three copies give the same sequence. [The fitted letter intervals](data/three.csv) meet at five of six junctions. At the other, on p. 45, the fits overlap by two letters. That is an ambiguity in aligning the shorter ending. It gives no reason to read any letters twice. On p. 176 the first fit starts three typed words before the body boundary, in the invocation. The last fit ends eight words before the extract ends, leaving the address outside the fit.

There is a further caution about the third passage. Its **entire 26-word PI text** also appears as paragraph 4 of the catalogue record [BH07617](https://portlandiator.github.io/PI_browser/?id=BH07617&lang=original). Both records give the same ten-word exact match at offset 97 in 679 in the [word comparison](data/word-checks.csv). The testimony alone is too short for the 30-word test. To check the identity, compare the words after the first two fields for BH11422 paragraph 1 and BH07617 paragraph 4 in the replay’s raw `forms.tsv`. The [photographed copies in INBA 19 and 32](third-context.md) end at الفرد الخبير before the extra paragraph. The catalogue overlap alone cannot establish a second manuscript setting for the testimony.

The copied sequence and the note explain why a compiler might keep these passages together. They leave open the order of composition, any intended reading order on the leaf and the direction of copying. The three appearances cannot count as three independent confirmations of a rule for arranging texts.
