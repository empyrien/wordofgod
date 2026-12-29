"""Independent check by Claude Code, opread491. Supplied code and four tests."""
def windows(
    paras: list[list[str]], kind: str, limit: int, cross: bool
) -> list[tuple[tuple[int, ...], str]]:
    """Return ((start, start, start, start), order) tuples in text order.

    Method: from each word, append whole words until they spell a target or can
    no longer become one. Matches therefore always begin and end at word edges.

    Readings of the spec to check first if your results differ:
    - An attached و or ف is in the same word as the letter after it. Standing
      alone it is an ordinary word: it counts toward limit and is never a start.
    - Names may contain odd breaks too. An article split from its noun gives one
      hit starting at the article, not two hits that remove each other.
    - Removed hits keep their place in the sequence, so no window spans them.
    - All qualifying windows are returned, including those that share hits.
    """
    targets = {
        "name": {
            "S": "تسبيح",
            "H": "تحميد",
            "L": "تهليل",
            "K": "تكبير",
        },
        "literal": {
            "S": "سبحان الله",
            "H": "الحمد لله",
            "L": "لا اله الا الله",
            "K": "الله اكبر",
        },
    }[kind]
    clitics = ("و", "ف")
    articles = ("", "ال") if kind == "name" else ("",)

    # Every accepted spelling without spaces, and every beginning of one.
    spellings = {
        clitic + article + text.replace(" ", ""): label
        for label, text in targets.items()
        for clitic in ("", *clitics)
        for article in articles
    }
    beginnings = {s[:n] for s in spellings for n in range(1, len(s) + 1)}

    # Global word position -> (word, paragraph number).
    words = [(word, p) for p, para in enumerate(paras) for word in para]

    # 1. Original hits as (first word, last word, label), in text order.
    hits = []
    seen = set()
    for first, (opening, home) in enumerate(words):
        if opening in clitics:  # free-standing, so not attached
            continue
        spelled = ""
        for last in range(first, len(words)):
            word, p = words[last]
            if p != home and not cross:
                break
            spelled += word
            if spelled not in beginnings:
                break
            if spelled in spellings:
                label = spellings[spelled]
                # A repeat of (label, last) is the noun minus its split article.
                if (label, last) not in seen:
                    seen.add((label, last))
                    hits.append((first, last, label))
                break  # no spelling is the beginning of another

    # 2. A hit is clean only if no other hit uses any of its words.
    uses = [0] * len(words)
    for first, last, _ in hits:
        for i in range(first, last + 1):
            uses[i] += 1
    clean = [max(uses[first:last + 1]) == 1 for first, last, _ in hits]

    # 3. Slide over the original sequence, so removed hits act as barriers.
    found = []
    for i in range(len(hits) - 3):
        four = hits[i:i + 4]
        starts = tuple(first for first, _, _ in four)
        order = "".join(label for _, _, label in four)
        gaps = [right[0] - left[1] - 1 for left, right in zip(four, four[1:])]
        # With cross=False no hit straddles a break, so starts are sufficient.
        same_para = len({words[s][1] for s in starts}) == 1
        if (
            all(clean[i:i + 4])
            and len(set(order)) == 4
            and max(gaps) <= limit
            and (cross or same_para)
        ):
            found.append((starts, order))
    return found


if __name__ == "__main__":
    # Expected values were derived by hand from the spec; not yet executed.
    def split(*lines):
        return [line.split() for line in lines]

    # Odd breaks inside formulas, clitics, and two windows that share hits.
    text = split("قال سب حان الله والحمد لله ولااله الا الله ثم فالله اكبر سبحان الله")
    assert windows(text, "literal", 1, False) == [
        ((1, 4, 6, 10), "SHLK"),
        ((4, 6, 10, 12), "HLKS"),
    ]

    # Line 2 holds two hits sharing a word. Both are removed, and the hits
    # before them cannot join the hits after them.
    text = split(
        "سبحان الله والحمد لله",
        "سبحان الله اكبر",
        "ولا اله الا الله والله اكبر وسبحان الله والحمد لله",
    )
    assert windows(text, "literal", 99, True) == [((7, 11, 13, 15), "LKSH")]

    # A paragraph break inside a formula is ignored only when cross=True.
    text = split(
        "سبحان الله والحمد",
        "لله ولا اله الا الله",
        "والله اكبر",
    )
    assert [windows(text, "literal", 0, c) for c in (True, False)] == [
        [((0, 2, 4, 8), "SHLK")],
        [],
    ]

    # Names: a longer word is no hit, a lone clitic counts toward the gap, a
    # split article starts its hit, and line 2 is out of reach.
    text = split(
        "التسبيح ثم والتحميد وتسبيحات و ال تهليل فتكبير",
        "وتسبيح",
    )
    assert [windows(text, "name", n, False) for n in (2, 1)] == [
        [((0, 2, 5, 7), "SHLK")],
        [],
    ]
