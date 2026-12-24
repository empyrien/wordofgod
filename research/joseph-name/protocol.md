# Protocol: who is Joseph?

Written on 14 December 2026, before any passage in the sample was read.

## The question

In chapter 5 of his commentary on the sura of Joseph ([BB00002 ¶74](https://portlandiator.github.io/PI_browser/?id=BB00002&paragraph=74&lang=original)) the Báb says that by the mention of Joseph God intended “Ḥusayn son of ‘Alí”. Bahá’u’lláh’s given name is Ḥusayn-‘Alí. The [study of quotations](../bab-quoted/README.md) found one place, BH00367 ¶14, where he finds himself in the Báb’s word “Joseph”. It called this the nearest thing to a shared key and asked for every other place.

When Bahá’u’lláh calls somebody Joseph, does he use the Báb’s key, or the well-known story of the prophet? In the story Joseph is thrown into a well by his brothers, sold cheaply, imprisoned, known by the scent of his shirt, and at last seen in his beauty.

## What was seen before this was written

- The key and BH00367 ¶14. That place is left out of every test.
- Counts, with no passage shown. “Ḥusayn” stands within fifteen words of “Joseph” at 4 of 215 mentions in Bahá’u’lláh’s texts and at 3 of 137 in the Báb’s. For Abraham in Bahá’u’lláh’s texts it is 8 of 242, and for Moses 3 of 265. So the two names do not stand together unusually often. This is reported as a count, and is not a test.
- From general reading I know that Bahá’u’lláh calls the Manifestation “the divine Joseph” and uses the brothers, the well and the shirt as images. I therefore expect the story to explain most places.

## Sample

`extract.py` takes every paragraph with the name يوسف in the pinned collection, in both authors’ texts: 195 by Bahá’u’lláh in 152 texts and 109 by the Báb in 20 texts, after leaving out repeats of the same nine words. For comparison it draws 40 paragraphs each with Moses (موسى), Abraham (ابراهيم), Noah (نوح) and Jesus (عيسى) from Bahá’u’lláh’s texts. That is 464 places, mixed and divided into two sheets.

## Reading

Four model readers, two for each sheet, started afresh. The [instructions](reader-instructions.md) do not name the authors, the question or the key. Each reader says who is meant by the name, for whom a figure stands, whether the passage uses the old story, and whether the writer gives a ground in the name itself.

## Tests

All three are on Bahá’u’lláh’s texts. A place counts as a **figure** if both readers code it F. Scores are the mean of the two readers.

1. **Does the key do better than the story?** A place speaks for the key if the figure stands for someone the key allows (W, the writer or the Manifestation now present, or I, Ḥusayn son of ‘Alí) and the passage has no element of the story. It speaks for the story if it has an element of the story and the figure stands for someone or something the key does not allow. Other places are 0. One-sided sign-flip test, 99,999 draws. This is generous to the key, since a bare title could have come from the story too.
2. **Is Joseph tied to him more than other prophets’ names are?** The share of figures that stand for W or I, Joseph against the four others together. The labels are dealt again between whole texts, 99,999 times, one-sided. With fewer than ten comparison figures it is reported as not able to decide.
3. **Does he ever state the key?** A place counts if the writer connects the name Joseph with the name Ḥusayn, openly or by letters or number. I read every place where a reader codes a ground in the name, or where Ḥusayn stands in the same paragraph. **The prediction is at least three texts besides BH00367.** There is no p-value.

Holm’s correction over tests 1 and 2, at .05.

| Outcome | Conclusion |
| --- | --- |
| Test 3 is met | The key is in use in Bahá’u’lláh’s texts |
| Test 3 fails, 1 and 2 pass | The key fits, and is not shown to be in use |
| Anything else | A miss. The key should not be used to read “Joseph” in his texts |

## Reported without a test

- Whom the name stands for in the Báb’s own texts, and in how many of them he gives or uses the key.
- Agreement between readers, as Cohen’s kappa, and results with one vote for each text.

## What this cannot show

The search finds the name only. It misses places that tell the story without it, or that use titles such as “the mighty one of Egypt”. “W” and the key’s “Ḥusayn” are the same man in Bahá’u’lláh’s texts, so a place that fits the key does not show that he had the key in mind.
