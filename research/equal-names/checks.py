"""Run the small specification checks separately from the full inventory replay."""

from address import literal_strings, shape
from chains import FOUR, constraint, lists, windows
from partners import compare, dictionary, keys, val
from steps import runs, test_key, value


def main():
    assert len(dictionary()) == 49
    assert list(map(val, FOUR)) == [14] * 4
    assert val("هو") ** 2 == val("ياعلي") == val("هوعلي") == val("ياسمي") == 121
    assert shape("ياعلي") and shape("ياسمي") and not shape("هوعلي")
    assert len(literal_strings()) == 210
    assert val("قائم") == 151 and value("قائم") == 142
    assert list(map(value, ["قائم", "قيوم", "قدوس", "قديم"])) == [142, 156, 170, 154]
    assert tuple(FOUR) in [r for _, r in lists("الوجه و اليد والجواد و الوهاب".split())]
    assert not list(lists("الوجه و اليد و الوجه".split()))
    assert not list(lists("الوجه و يد و الجواد".split()))
    assert not list(lists("الوجه و الجواد و الدواج".split()))
    assert windows(["الوجه", "يد", "وهاب"] + ["و"] * 21 + ["الجواد"])[0] == 4
    assert windows(["الوجه", "يد", "وهاب"] + ["و"] * 22 + ["الجواد"])[0] == 3
    assert constraint("سنة", "اجماع") == constraint("اجماع", "سنه")
    assert constraint("قصد", "صدق") is None
    seq = list(runs("القائم والقيوم الفرد المقتدر القدوس".split()))
    assert len(seq) == 1 and seq[0][2][1] == "فرد" and seq[0][4][1] == "قدوس"
    k = keys()
    assert test_key([("قائم", "قيوم", "قدوس")], k)["real"] == 1
    assert test_key([("قائم", "قيوم", "فرد")], k)["real"] == 0
    control = compare(k, {("وجه", "يد"): [1, 1, 1], ("صدق", "قصد"): [1, 1, 1]})[0]
    assert control["all"]["real"] == 1 and control["unconditional_equalities_removed"] == 1
    print("All specification checks passed.")


if __name__ == "__main__":
    main()
