"""Write browne.csv, the names printed by E. G. Browne in JRAS 1892, pp. 652-659, read from the page images.

Units I-VII are the index of BBF. 10, units VIII-XIX that of BBF. 9. A name after a slash is Browne's alternative.
Status: text = the chapter is in the manuscript; unwritten = the scribe says so or the unit is blank;
absent = Browne marks the chapter as missing; no name = missing from the printed list.
"""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = {
    1: "الله وحاد احاد حيآء قوام بقآء جلال عزاز جمال عظام نوار قدام كمال قراب حكام قداد علام سلاط ملاك",
    2: "فراد صماد مجاد مناع قداس عدال فضال كثير علاء رفيع كريم جواد رقيب رحيم وهاب باطن ظاهر قاهر شديد",
    3: "بطاش سميع بديع بصير ناظر ناصر وتر لطيف خبير آبد حليم مربب - حقيق مولى غفور معطى مقبل دافع",
    4: "مخلص قاتح رازق خالق وارث ذاكر محسن منزل ميسر سريع مسدد حنان آمن برهان ديان رضى سبحان معين مجذل",
    5: "فاخر وفى فاصل فارق قاضى نافع جامع شافى شفيع مفرج مرجى صاحب بهيج دليل مغنى هادى مقلب مطلب منفس",
    6: "كفيل وكيل مديل مطرز نبيل صريخ مؤمن مرئف معطف مكون مبين ملقن مهون مثنى مزين معلن مسرر مقسم مبرر",
    7: "صادق دآئم مخفى مملي مبدى معيد مقوى مبسط مقبض مبلغ ممحى مغلب منقذ مثبت مبرء مصور مصبر مطهر مضمر",
    8: "مرشد مرصد معمد شهيد بشير نذير مذخر مكنز معصم مقصم مسلم محفظ مشكر مضرر مؤخذ مبعد مشرف مكفى مدعى",
    9: "مرهوب مقصود فاطر مستخر محاسب جبار راتق ممهل مرسل رائى مميت ودود مشفق مرفق كالئى داعى فالق فاتق سابق",
    10: "سامق مرتاح مسوى آلف منتقم محيط مقيت ملهم معروف موصوف منعوت زارع دارئ ازل كبير باذخ ضامن آمر ناهى",
    11: "مقسط مسرح منعم مقنى منجى مسبب راغب معقب مرتب منظم كاتب مذهب ممد مظلل مبنى تواب عامر جاود حارك",
    12: "سكان بناء ضراب خراج دخال مساك جزاء وقاد غراس اباب بلاء نطاق فطان سقاء بقاء ذكاء زياد شياء اجال",
    13: "لباس قماص سخاط حلال حرام اذان اياد كفاف وحاء كشاف عذاب هلاك جذاب فياض كلام حشار نشار بعاث عراض",
    14: "ختام قصاص صباب ركاب خوال طياب بلاد دراك الاف نزاع نفاخ سباغ طباع ولاج وساق رداد فراض سقاط ليان",
    15: "مكار فراغ عزال براك حذف دمار حراز وعاد رباط دراج وضاع بيار/مبير غياث/مغيث بياض نكاس نباذ نشاء فساح صفاح",
    16: "وصال عتاق رتال زداد محاص محاق هزاء/مهزئ تراك قفاء نساخ نساء اتاء تمام كساء زياغ طماس غراق غواص خزاء",
    17: "سطار ستار قتال رجاع زهاق رقام عجال فعال خساف سلاك حفاف فجار لزام نقاض شراح كوار دوار طوار زلاف",
    18: "وزاع مطار وعاظ هيان نساف فهام طواء قرار تراف زجاء حداث جيار سيار وزار بواء حياف تبار صفاء جبار",
    19: "شراع وباق سماء شراء زواج مساس اثار/مؤثر تقان/متقن سحات خيار برام حتام/محتم نماء/منمى حواز/محوز فراش/مفرش "
        "الات فياء/مفئى برا/مبرئ وقاء",
}
UNWRITTEN = {(1, g) for g in range(1, 20)} | {(2, g) for g in range(1, 10)} | {(3, 10), (4, 4), (4, 13), (5, 3)} \
    | {(u, g) for u in (12, 13, 14, 17, 18) for g in range(1, 20)}
ABSENT = {(9, 7), (11, 7), (11, 17), (11, 18), (11, 19)} \
    | {(15, g) for g in range(1, 20) if g not in (12, 13)} | {(16, g) for g in range(1, 20) if g != 7} \
    | {(19, g) for g in (1, 2, 3, 4, 5, 6, 9, 10, 11, 16, 19)}
PAGE = {1: 657, 2: 657, 3: 658, 4: 658, 5: 658, 6: 658, 7: 658, 8: 652, 9: 652, 16: 654, 17: 654, 18: 654, 19: 654}


def table():
    for u, line in NAMES.items():
        words = line.split()
        assert len(words) == 19, (u, len(words))
        for g, word in enumerate(words, 1):
            name, _, other = word.partition("/")
            status = "no name" if name == "-" else "unwritten" if (u, g) in UNWRITTEN else \
                "absent" if (u, g) in ABSENT else "text"
            yield dict(unit=u, gate=g, name="" if name == "-" else name, other=other, status=status,
                       page=PAGE.get(u, 653))


if __name__ == "__main__":
    rows = list(table())
    with (HERE / "browne.csv").open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), {s: sum(r["status"] == s for r in rows) for s in ("text", "unwritten", "absent", "no name")})
