# Fifteen words on how to speak

**A precise correction to check in the inventory.** [Lawḥ-i-Yúsuf 1, BH00414 ¶7](https://portlandiator.github.io/PI_browser/?id=BH00414&paragraph=7&lang=original) moves from remembering God morning and evening to His titles. The [printed page, lines 4–5](https://reference.bahai.org/fa/t/b/Q1/images/124.gif) puts an instruction between them.

> ذكّر النّاس بالحكمة والبيان لئلّا يحدث ما يضطرب به الضّعفآء كذلك يأمرك مالك الأسماء

Working English rendering, for discussion only. “Remind the people with wisdom and clear speech, lest something happen that unsettles the weak. Thus commands you the Lord of Names.”

There is a particularly useful parallel [later in this same Tablet, ¶14](https://portlandiator.github.io/PI_browser/?id=BH00414&paragraph=14&lang=original). The addressee is told to exercise wisdom in speaking and to keep what has been sent to him concealed, lest the hearts of those turning to God be unsettled. The first passage is about how to speak to people. The second is about when to withhold something. The Arabic of both connects wisdom, speech and the possible distress of an audience. Neither passage specifies a way to extract hidden writing.

## Evidence

1. The [screen](further/forward/locations.csv) found case 3 in the transcription of [INBA 34, p. 96](https://afnanlibrary.org/d/inba_v034/?page=50). Use viewer **50**, not 96. The manuscript is faint. Two AI readers given the image without the answer could locate pieces, insufficient for an independent reading of every word. The print is the clearest witness to consult. [Archive page](https://reference.bahai.org/fa/t/b/Q1/q1-129.html) · [Parallel scan, PDF page 129](https://bahai-library.com/bahailib/565.pdf#page=129)
2. The [publication transcription](https://oceanoflights.org/bahaullah-pub05-005-ar/) and [Tablet page](https://oceanoflights.org/bahaullah-st-084-1-ar/) both have the complete insertion with thirty surrounding words on each side, ignoring spacing and marks. The two bodies from the opening after the address through the last words are identical after normalization. Do not treat those pages as independent.
3. [Direct comparison](yusuf/comparison.json) of the raw inventory file confirms the shorter join with 20 words on each side (154 letters across ¶¶7–8). It is present in both checked releases, including the later one. The 66-letter clause is absent. It has 15 whitespace tokens in the copy, including a separate conjunction. The spelling and word divisions of a printed page can give a different word count.
4. From the beginning of the Tablet proper to the last 25-letter anchor, the short reading has 6,493 normalized letters. The typed copy has 6,566 and the [two online texts](yusuf/online.json) have 6,565. In each comparison this 66-letter difference is the largest by a wide margin. The next largest spans three letters. These are contiguous changes under a fixed matching-block alignment with the repeated-character filter disabled. Different alignments can place short edits differently.

**Scope.** The print already contains the sentence. Finding a gap in a file cannot tell us which source the editor used or why it reads differently. Retain both readings with sources. [Lawḥ-i-Yúsuf 2, BH00258](../long-additions/README.md) is a different work.

Run [yusuf.py](yusuf.py) as part of the [replay](../reading-followup/README.md#replay). For the optional web comparison save the Tablet page as `ola-y1.html` and the publication transcription as `ola-y2.html`. A site redesign could affect the simple markup removal. Check the displayed body if it fails.
