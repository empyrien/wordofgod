"""Qawluhu ... intaha: does each voice of a two-voice letter read on across the other?"""
from collections.abc import Iterator
from itertools import pairwise
from zlib import crc32

# Unify yeh and kaf; delete tatweel, dagger alif, ZWNJ and any remaining vowel signs.
FOLD = {0x0649: 0x064A, 0x06CC: 0x064A, 0x06A9: 0x0643,
        **dict.fromkeys([0x0640, 0x0670, 0x200C, *range(0x064B, 0x0653)])}


def words(text: str) -> list[str]:
    return text.translate(FOLD).split()


# "His word"
OPEN = set(words("قوله وقوله"))
# "ends"
CLOSE = set(words("انتهی"))
# If one of these follows, intaha means "reached" and is not a closing mark
REACHED = set(words("الی الیه الیها الیک"))
# Praise verbs that stand alone, then those that take a subject (jalla jalaluhu)
ALONE = set(words("تبارک تعالی تقدس"))
WITH_NOUN = set(words("جل جلت عز عزت عم عمت علا عظم عظمت"))
FORMULA = ALONE | WITH_NOUN
AND = "و"
HEH = "ه"
ALLAH = "الله"
# Words shown on each side of a join
LO, HI = 8, 16


def quote_start(w: list[str], i: int) -> int:
    """First quoted word after qawluhu at i; i + 1 means no praise formula follows."""
    j = i + 1
    while True:
        k = j + 1 if w[j:j + 1] == [AND] else j
        verb = w[k] if k < len(w) else ""
        if verb[:1] == AND and verb[1:] in FORMULA:
            verb = verb[1:]
        if verb not in FORMULA:
            return j
        j = k + 1
        noun = w[j] if j < len(w) else ""
        if verb in WITH_NOUN and len(noun) > 3 and noun[-1] == HEH and noun != ALLAH:
            j += 1


def brackets(w: list[str]) -> list[tuple[range, range] | None]:
    """(letter, quotation) index ranges per closer, or None if its opener is not unique."""
    out, start, opens = [], 0, []
    for i, x in enumerate(w):
        if x in OPEN and (j := quote_start(w, i)) > i + 1:
            opens.append((i, j))
        elif x in CLOSE and not REACHED.intersection(w[i + 1:i + 2]):
            out.append((range(start, opens[0][0]), range(opens[0][1], i))
                       if len(opens) == 1 else None)
            start, opens = i + 1, []
    return out


def propose(id: str, language: str, family: str, paragraphs: list[list[str]]) -> Iterator[dict]:
    """Yield one dict per join. The choice never depends on the words that are kept."""
    at = [(p, n) for p, par in enumerate(paragraphs) for n in range(len(par))]
    found = brackets([x.translate(FOLD) for par in paragraphs for x in par])
    for side, stream in enumerate(("letter", "quoted")):
        seg = [pair[side] if pair else range(0) for pair in found]
        # Skip the first and last brackets: greetings and farewells reveal direction.
        use = {k for k in range(1, len(found) - 2) if min(len(seg[k]), len(seg[k + 1])) >= LO}
        for k in sorted(use):
            if use.isdisjoint((k - 1, k + 1)):
                continue  # the stream needs a second join to cross
            s, t = seg[k], seg[k + 1]
            span = min(HI, len(s), len(t)) - LO + 1
            h = crc32(f"{id}|{stream}|{k}".encode())
            a, b = LO + h % span, LO + (h >> 16) % span  # vary where the join falls
            longer = max(s, t, key=len)
            m = (len(longer) - a - b) // 2
            gap = t[0] - s[-1] - 1
            yield {
                "reason": f"{stream} voice resumes after {gap} set-aside words "
                          f"(bracket {k} to {k + 1} of {len(found)}, counting from 0)",
                "positions": [at[i] for i in (*s[-a:], *t[:b])],
                "control": [at[i] for i in (*t[-a:], *s[:b])],
                "intact": [at[i] for i in longer[m:m + a + b]] if m >= HI else [],
                "join_at": a, "join_no": k, "stream": stream, "gap": gap,
            }


def weave(n: int, opener: str = "قوله تعالی") -> list[list[str]]:
    """Synthetic letter: L0 L1 ... is one running text and Q0 Q1 ... is another."""
    body = []
    for k in range(n):
        body += [f"L{i}" for i in range(12 * k, 12 * k + 12)] + opener.split()
        body += [f"Q{i}" for i in range(80 * k, 80 * k + 80)] + ["انتهی"]
    return [body[i:i + 50] for i in range(0, len(body), 50)]


def selftest() -> None:
    demo = words("نامه شما رسید و در محضر قوله تعالی کلید این گنج در دست انتهی "
                 "خوانده شد و این بنده قوله جل جلاله کسی است که دل را پاک نموده انتهی "
                 "جواب را نوشت قوله تبارک و تعالی و از غیر گذشته انتهی")
    letter, quoted = ([demo[i] for pair in brackets(demo) for i in pair[side]] for side in (0, 1))
    assert letter == words("نامه شما رسید و در محضر خوانده شد و این بنده جواب را نوشت")
    assert quoted == words("کلید این گنج در دست کسی است که دل را پاک نموده و از غیر گذشته")

    pars = weave(7)
    found = list(propose("BH00000", "fa", "synthetic", pars))
    assert [(f["stream"], f["join_no"]) for f in found] == [
        (stream, k) for stream in ("letter", "quoted") for k in (1, 2, 3, 4)]

    def runs_on(cells: list[tuple[int, int]]) -> bool:
        return all(y - x == 1 for x, y in pairwise(int(pars[p][n][1:]) for p, n in cells))

    for f in found:
        assert runs_on(f["positions"]) and f["positions"] == sorted(f["positions"])
        assert not runs_on(f["control"]) and len(f["control"]) == len(f["positions"])
        assert runs_on(f["intact"]) and bool(f["intact"]) == (f["stream"] == "quoted")
        assert LO <= f["join_at"] <= HI
    # Masking every kept word changes nothing: the choice is blind to content.
    masked = [["x" if x[0] in "LQ" else x for x in par] for par in pars]
    assert [f["positions"] for f in propose("BH00000", "fa", "synthetic", masked)] == [
        f["positions"] for f in found]
    # Too few joins; qawluhu without praise; two openers for one closer; intaha as "reached".
    for bad in (weave(4), weave(9, "قوله"), weave(9, "قوله تعالی Z قوله تعالی")):
        assert not list(propose("BH00000", "fa", "synthetic", bad))
    assert brackets(words("قوله تعالی باغ انتهی الیه")) == []


if __name__ == "__main__":
    selftest()
