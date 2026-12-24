"""Does a sentence name a letter or a number? Fixed before any answer was read. Usage: python3 names.py"""
import re, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "asked-sentences"))
from score import norm

LETTERS = "الف همزه باء تاء ثاء جيم حاء خاء دال ذال راء زاء زاي سين شين صاد ضاد طاء ظاء عين غين فاء قاف كاف لام ميم نون هاء واو ياء".split()
WORDS = "حرف حرفا حرفين حروف احرف نقطه نقاط عدد اعداد نصف ثلث ربع خمس سدس سبع ثمن تسع عشر".split()
NUMBERS = ("اثنان اثنين اثني اثنا ثلاث ثلاثه ثلث ثلثه اربع اربعه خمسه سته ستين سبعه سبعين ثمان ثمانيه ثماني تسعه تسعين عشره عشرين عشرون ثلاثين اربعين خمسين ثمانين مائه مايه الاف الوف "
           "ثالث رابع خامس سادس سابع ثامن تاسع عاشر دو سه چهار جهار پنج بنج شش هفت هشت نه ده دوازده نوزده بيست صد هزار").split()
OPENINGS = "الم المص الر المر كهيعص طه طسم طس يس ص حم حمعسق عسق ق ن".split()
NAMED = {norm(w) for w in LETTERS + WORDS + NUMBERS + OPENINGS} - {""}
SHORT = {norm(w) for w in LETTERS if len(norm(w)) < 3}  # also ordinary words, such as Persian با


def names(sentence):
    """The words of the sentence that name a letter or a number. Wáv by itself is “and”."""
    out = []
    for w in norm(sentence).split():
        forms = {w} | {w[len(p):] for p in ("و", "ف", "ب", "ل", "ال", "وال", "فال", "بال", "لل") if w.startswith(p) and len(w) - len(p) > 2}
        article = re.fullmatch("[وفبل]?ال(?:با|تا|ثا|حا|خا|را|زا|طا|ظا|فا|ها|يا)", w)  # two letters once the hamza is dropped
        if forms & NAMED - SHORT or article or re.fullmatch("[^و]", w):
            out.append(w)
    return out


if __name__ == "__main__":
    import csv
    for r in csv.DictReader(open(Path(__file__).resolve().parent.parent / "asked-sentences" / "answers.csv", encoding="utf-8")):
        if names(r["sentence"]) or "letters" in (r["how_1"], r["how_2"]):
            print(r["id"], r["how_1"], r["how_2"], names(r["sentence"]), "|", r["sentence"])
