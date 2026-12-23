"""Letters, words and the fixed word lists of plan.md.

Three spellings of a word are kept apart.
  form   the letters as typed, without marks. Unlike the project's usual normalization it keeps آ أ إ, because
         آن ("that", Persian) and أن ("that ...", Arabic) belong to different lists.
  match  the letters used for comparing: آ أ إ as ا, ة as ه, ؤ as و, ئ as ي, پ چ ژ گ as ب ج ز ك, no ء, final اي
         as ا, and final ت as ة where that form exists.
  cut    the match form without a joined و or ف, a one-letter preposition, the article or a pronoun,
         each cut only if what is left has three letters, stands alone and is commoner than the whole.
         The ه that stands for ة, or for a ت counted as ة, is no pronoun and is never cut.
"""
import re
import unicodedata

# Every Arabic-script letter that the project's normalization keeps, in Unicode order.
LETTERS = ((0x620, 0x63F), (0x641, 0x64A), (0x66E, 0x66F), (0x671, 0x674), (0x679, 0x6D3), (0x6D5, 0x6D5),
           (0x6E5, 0x6E6), (0x6EE, 0x6EF), (0x6FA, 0x6FC), (0x6FF, 0x6FF), (0x750, 0x77F), (0x8A0, 0x8B4),
           (0x8B6, 0x8C7), (0xFE73, 0xFE73))
# Marks, tatweel and the two joiners vanish without dividing a word.
MARKS = ((0x300, 0x36F), (0x610, 0x61A), (0x640, 0x640), (0x64B, 0x65F), (0x670, 0x670), (0x6D6, 0x6DC),
         (0x6DF, 0x6E4), (0x6E7, 0x6E8), (0x6EA, 0x6ED), (0x8D3, 0x8E1), (0x8E3, 0x8FF), (0x200C, 0x200D),
         (0xFE20, 0xFE2F))
SAME = {"ٱ": "ا", "ی": "ي", "ک": "ك", "ى": "ي", "ۀ": "ه"}
ALEFS = str.maketrans("آأإ", "ااا")
OUTSIDE = set()   # marks met that are not in the table above, for the census


class Table(dict):
    def __missing__(self, code):
        value = " "
        if unicodedata.category(chr(code)).startswith("M"):
            value = None
            OUTSIDE.add(code)
        self[code] = value
        return value


TABLE = Table()
for lo, hi in LETTERS:
    TABLE.update((c, SAME.get(chr(c), chr(c))) for c in range(lo, hi + 1))
for lo, hi in MARKS:
    TABLE.update((c, None) for c in range(lo, hi + 1))

MATCH = str.maketrans({
    "آ": "ا", "أ": "ا", "إ": "ا", "ة": "ه", "ۃ": "ه", "ؤ": "و", "ئ": "ي", "پ": "ب", "چ": "ج", "ژ": "ز", "گ": "ك", "ڪ": "ك",
    "ھ": "ه", "ہ": "ه", "ۂ": "ه", "ە": "ه", "ے": "ي", "ۓ": "ي", "ې": "ي", "ۍ": "ي", "ێ": "ي",
    "ء": None, "ٴ": None, "ۥ": None, "ۦ": None})


def forms(text):
    """The words of a paragraph, in the project's division and spelling except for آ أ إ."""
    return unicodedata.normalize("NFKC", text).translate(TABLE).split()


def usual(form):
    """The same word as the project's normalize() writes it."""
    return form.translate(ALEFS)


def written(text):
    """The words as typed, with hamzas and marks, one for each word of forms()."""
    out, part, letters = [], [], False
    for char in unicodedata.normalize("NFKC", text) + " ":
        value = TABLE[ord(char)]
        if value == " ":
            if letters:
                out.append("".join(part))
            part, letters = [], False
        else:
            part.append(char)
            letters = letters or value is not None
    return out


def plain(form):
    """Matching letters before the two rules about word endings."""
    return form.translate(MATCH)


def ending(word):
    """Final اي as ا (لقاي, لقا). Three letters must stay, so راي and جاي keep theirs."""
    return word[:-1] if len(word) >= 4 and word.endswith("اي") else word


ROUND = "ةۃ"
PRONOUNS = ("هما", "كما", "هم", "هن", "كم", "كن", "ها", "نا", "ني", "ه", "ك", "ي")   # the Arabic ones
PERSIAN = ("شان", "ش") + PRONOUNS     # with "his" and "their" of Persian, for a diagnostic only


class Lexicon:
    """How often each match form stands in the counted texts, and how a word is cut."""

    def __init__(self, counts, pronouns=PRONOUNS):
        """counts: form -> number of places."""
        self.round = {ending(plain(f)) for f in counts if f[-1] in ROUND}
        self.count, self.pronouns = {}, pronouns
        for form, n in counts.items():
            m = self.match(form)
            self.count[m] = self.count.get(m, 0) + n
        self.done = {}

    def settle(self, word):
        word = ending(word)
        if len(word) >= 3 and word[-1] == "ت" and word[:-1] + "ه" in self.round:
            word = word[:-1] + "ه"
        return word

    def match(self, form):
        return self.settle(plain(form))

    def parts(self, form):
        """(match form, cut form, whether a joined و was cut) of a word as typed."""
        match = self.match(form)
        kept = form[-1:] in ROUND or match[-1:] == "ه" and ending(plain(form))[-1:] == "ت"
        return (match,) + self.cut(match, kept)

    def without(self, whole, rest):
        rest = self.settle(rest)
        if len(rest) >= 3 and self.count.get(rest, 0) > self.count.get(whole, 0):
            return rest

    def cut(self, word, kept=False):
        """(cut form, whether a joined و was cut) of a match form. kept: its final ه stands for ة or ت."""
        if (word, kept) not in self.done:
            self.done[word, kept] = self._cut(word, kept)
        return self.done[word, kept]

    def _cut(self, word, kept):
        joined = False
        if word[:1] in ("و", "ف"):
            rest = self.without(word, word[1:])
            if rest:
                joined, word = word[0] == "و", rest
        if word[:1] in ("ب", "ل", "ك"):
            # لل is ل before a word that begins with ل (للقاء), or ل with the article, which loses its ا (للشمس)
            # and, before a word that begins with ل, one ل as well (للغة). The commonest reading is taken.
            tries = (word[1:],) if word[:2] != "لل" else (word[1:], "ال" + word[2:], "الل" + word[2:])
            fit = [rest for rest in (self.without(word, x) for x in tries) if rest]
            if fit:
                word = max(fit, key=lambda rest: self.count[rest])
        if word[:2] == "ال":
            word = self.without(word, word[2:]) or word
        for end in () if kept else self.pronouns:
            if word.endswith(end):
                rest = self.without(word, word[:-len(end)])
                if rest:
                    word = rest
                    break
        return word, joined


# The lists of plan.md, in match letters. A joined و or ف may stand before any of them.
BACK = {"يعني", "اعني", "معناه", "تفسيره", "تاويله"}
WITH_ARTICLE = {"المراد", "المقصود"}
BARE = {"مراد", "مقصود"}
SENSE = {"معني", "معناي", "مضمون"}          # معنى, Persian معنای, مضمون
OF_IT = {"به", "منه"}
THAT = {"انست", "اينست", "انكه", "انستكه", "اينستكه"}   # آنست, اينست, آنکه, and آنست که, اينست که in one word
OF = {"من", "از"}
OTHER = re.compile(r"[وف]?[بلك]?(?:ال|ل)?(?:معني|معناي|تفسير|تاويل)(?:هما|هم|هن|ها|كم|كما|ك|نا|ه|ي|يش|ش)?"
                   r"|[وف]?[بلك]?معنا(?:هما|هم|هن|ها|كم|كما|ك|ه|يش|ش)"
                   r"|[وف]?[بلك]?(?:تفسير|تاويل)ا")      # تفسيرًا, تأويلًا
SAY_VERB = {"قال", "يقول", "قيل", "فرمود", "فرموده", "فرمودند", "ميفرمايد", "ميفرمايند",
            "فرمودهاند", "فرمودهاست"}       # the last two are فرموده with اند or است after a joiner
SAY_NOUN = re.compile(r"[وف]?[بلك]?(?:ال)?(?:قوله|حديث|مذكور|مسطور)")

F_BACK, F_ARTICLE, F_BARE, F_SENSE, F_OF_IT, F_THAT, F_MADDA, F_AN, F_THIS, F_IS, F_OF, F_OTHER, F_SAY, F_MI, \
    F_FARMAYAD, F_WAW = (1 << i for i in range(16))
F_LISTED = F_BACK | F_ARTICLE | F_BARE | F_SENSE | F_OTHER      # words that can begin an explanation phrase


def flags(form):
    """What a word can be in the two lists. Decided by spelling alone, before any count."""
    m = plain(form)
    heads = {m, m[1:]} if m[:1] in ("و", "ف") else {m}
    out = 0
    for names, flag in ((BACK, F_BACK), (WITH_ARTICLE, F_ARTICLE), (BARE, F_BARE), (SENSE, F_SENSE),
                        (SAY_VERB, F_SAY)):
        if heads & names:
            out |= flag
    if OTHER.fullmatch(m):
        out |= F_OTHER
    if SAY_NOUN.fullmatch(m):
        out |= F_SAY
    if m in OF_IT:
        out |= F_OF_IT
    if m in THAT and form[0] not in "أإ":
        out |= F_THAT
    if form in ("آن", "ان"):         # أن and إن are typed for the Arabic particle and never for آن
        out |= F_MADDA if form == "آن" else F_AN
    if m == "اين":
        out |= F_THIS
    if m == "است":
        out |= F_IS
    if m in OF:
        out |= F_OF
    if "مي" in heads:
        out |= F_MI
    if m in ("فرمايد", "فرمايند"):
        out |= F_FARMAYAD
    if m == "و":
        out |= F_WAW
    return out


def explanation(flag, i, end, arabic):
    """(last word, 'back' or 'ahead') of an explanation phrase that starts at word i, or None.

    flag gives the flags of the word at a place. ان typed without madda or hamza is taken for the Arabic
    particle in records catalogued as Arabic, where معنى ان looks ahead and belongs to the other list. In all
    other records it is taken for آن. doubtful() tells where the decision rests on that.
    """
    f = flag(i)
    if f & F_BACK:
        return i, "back"
    g = flag(i + 1) if i + 1 < end else 0
    if f & F_ARTICLE and g & F_OF_IT:
        return i + 1, "back"
    if f & (F_SENSE | F_BARE):
        # آنست and اينست may be typed as two words
        apart = i + 2 < end and flag(i + 2) & F_IS
        if g & F_THAT:
            return i + 1, "back"
        if g & F_MADDA or g & F_AN and not arabic:
            return (i + 2 if apart else i + 1), "back"
        if g & F_THIS and apart:
            return i + 2, "back"
    if f & (F_ARTICLE | F_BARE) and g & F_OF:
        return i + 1, "ahead"
    if f & F_OTHER:
        return i, "ahead"
    return None


def doubtful(flag, i, end):
    """Does the phrase at word i consist of معنى, مضمون, مراد or مقصود with a bare ان?"""
    return bool(flag(i) & (F_SENSE | F_BARE) and i + 1 < end and flag(i + 1) & F_AN)


def saying(flag, i, end):
    """Last word of a word of saying that starts at word i, or None. می فرماید may be typed as two words."""
    f = flag(i)
    if f & F_SAY:
        return i
    if f & F_MI and i + 1 < end and flag(i + 1) & F_FARMAYAD:
        return i + 1
    return None
