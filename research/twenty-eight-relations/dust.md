# Two words with equal sums. Does the spelling turn in context?

[Forecast before the context search](https://github.com/empyrien/wordofgod/blob/a70f2aa/research/twenty-eight-relations/dust-plan.md) · [Where the three constraints come from](fifteen.md) · [Observed forms](paired-hamza.csv)

Look for a word with one variable hamza, **eight** in its other letters, a final ء like that in Bahāʾ, and a ه that could supply the separate value **five**. With an optional article the two authors supply the same two spellings. If a medial seated hamza is allowed too, the BH corpus also contains باؤه. The text of the Tablet identifies the intended answer independently of the arithmetic.

| Reading order | 1 | 2 | 3 | 4 | With 1 / 6 |
| --- | --- | --- | --- | --- | --- |
| بهاء, glory | ب, 2 | ه, 5 | ا, 1 | ء | 9 / 14 |
| هباء, dust | ه, 5 | ب, 2 | ا, 1 | ء | 9 / 14 |

Exchanging the two initials preserves both sums. The identifiability problem is genuine. The question was whether **either author actually uses the exchange**.

### The one close literary parallel

In [the Lawḥ-i-Raʾís, §7](https://www.bahai.org/fa/library/authoritative-texts/bahaullah/summons-lord-hosts/summons-lord-hosts.pdf?903085b7=#page=41), **فوالّذی انطق البهآء** introduces an oath. The passage goes into Persian and returns to Arabic before **ولو يشاء ليجعلكم هباء منبثا**. The same paragraph contains both words, 44 normalized positions apart. Compare [the English](https://www.bahai.org/library/authoritative-texts/bahaullah/summons-lord-hosts/summons-lord-hosts.pdf?162f46af=#page=55) and [INBA 35, p. 44](https://www.datocms-assets.com/74307/1659043003-inba_v035.pdf#page=25). The second expression echoes [Qur’án 56:6](https://quran.com/56/6). Compare [25:23](https://quran.com/25/23). Neither the sentence nor its context directs an exchange of letters.

The only pair within 40 is [BH01861, end of ¶5 and ¶6](https://portlandiator.github.io/PI_browser/?id=BH01861&paragraph=5&lang=original). There the image of dust is followed 27 positions later by a closing salutation in a **new** paragraph. The direction is opposite. The term تغيير in the extended context does not direct a change to the spelling. With wider prefixes, [BH01091 ¶8](https://portlandiator.github.io/PI_browser/?id=BH01091&paragraph=8&lang=original) adds كهباء 56 positions away.

| Strict, by dust position | Báb | Bahá’u’lláh |
| --- | ---: | ---: |
| Occurrences of the name or glory | 877 | 12,229 |
| Occurrences of dust | 18 | 22 |
| Dust followed by one of the scriptural formulas | 13 | 9 |
| Both in a work | 14 | 17 |
| Same paragraph | 0 | 1 |
| Within 12 / 40 / 150 | 0 / 0 / 0 | 0 / 1 / 6 |

In [the official volumes](brl-dust.csv) other within-paragraph pairs are 99, 126, 132, 184 or 207 apart. A long paragraph there can contain several inventory paragraphs. The volumes combine Tablets. Overlap between editions does not supply a second witness to a deliberate device.

### Controls

* Moving the positions of dust together around each BH work gives **2.43** expected within 40, against **one** observed. The exact upper tail is 0.943. Restricting alternative places to the same paragraph gives 1.76 expected and to hamza endings 3.03. These calculations address the 40-step condition only. The two different primary hits above are not two successes at that distance.
* For any two different letters X,Y followed by اء, the [opposite initials](initial-swaps.csv) give 27 distinct unordered pairs in the Báb panel and 17 in Bahá’u’lláh. In BH the much more frequent close exchange is سماء and مساء, sky and evening. In BB these occur near one another as do رضاء and ضراء. These are spelling comparisons without sense disambiguation.
* The [letter screen](dust-letters.csv) did not supply a pair of signs with dust directing the exchange. Compare the [explicit account of the Point](upright.md) for evidence about the order of the name. By contrast, **the equal values do no work in choosing which comes first**.

[Full results](dust.json) · [Contexts](dust.csv) · [All counted pairs](dust-pairs.csv) · [Wider forms](dust-all.csv) · [Other candidates](dust-alternatives.csv) · [Other exchanges](close-swaps.csv) · [Script](dust.py) · [Official volume comparison](point_name.py)
