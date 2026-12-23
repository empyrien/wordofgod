"""What all checks share: the list of checks, comparisons that say what went wrong, and small invented texts."""
import fifth_invented as I
import fifth_runs as R
import fifth_sets as T3
import fifth_stats as S
import fifth_texts as X

ONE, YANI, SAID = S.ONE, I.YANI, I.SAID
TESTS, DIGESTS = [], {}


def test(function):
    TESTS.append(function)
    return function


def same(what, found, wanted):
    if found != wanted:
        raise AssertionError("{}: found {!r}, wanted {!r}".format(what, found, wanted))


def true(what, value):
    if not value:
        raise AssertionError(what)


def stops(what, words, function, *args, **named):
    """The call must end with a Stop whose message holds these words."""
    try:
        function(*args, **named)
    except X.Stop as error:
        true("{}: stopped for another reason: {}".format(what, error), words in str(error))
        return
    raise AssertionError(what + ": did not stop")


def near(what, found, exact, draws, width=4.5):
    """A simulated share must lie within the error of its draws around the exact one."""
    f, e = found / ONE, float(exact)
    true("{}: {:.4f} is too far from {:.4f}".format(what, f, e),
         abs(f - e) <= width * (e * (1 - e) / draws) ** .5 + 2 / draws)


def study(*records):
    return X.Study(X.Texts(records))


def new(n, base=5000):
    """n invented words that are no filler."""
    return [I.word(base + i) for i in range(n)]


def runs(*records):
    s = study(*records)
    return s, R.Runs(s)


def pair(left, right, lead=(), lead_right=(), work="BH00002"):
    """Two records of two works that hold these stretches, each after 50 words and before 50 more.

    The two have no filler word in common, so nothing but the stretches can agree."""
    draw = S.Draw("pair", len(left), len(right))
    pages = [I.page(50, {}, draw, filler) + list(said) + list(run) + I.page(50, {}, draw, filler)
             for run, said, filler in ((left, lead, I.FILLER[:500]), (right, lead_right, I.FILLER[500:]))]
    return runs(I.record("BH00001", pages[0]), I.record("BH00002", pages[1], work=work))


def shared_of(s, r=None, found=None, **named):
    if found is None:
        explained = T3.explanation_windows(s)[0]
        found = {"explained": explained, "plain": T3.plain_windows(s, T3.by_class(s, explained))[0]}
    return T3.Shared(s, r or R.Runs(s), found, **named)
