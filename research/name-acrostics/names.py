"""The list of names looked for, and the control names."""

import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "acrostics"))
from streams import CODE

EXTRA = """حسينعلي ميرزاحسينعلي عليمحمد سيدعليمحمد محمدعلي حسينعليمحمد الباب بابالله النقطه نقطهاولي نقطهبيان البيان
البها بهاالله الابهي جمالابهي جمالمبارك عبدالبها شوقيافندي القايم القيوم المستغاث غياث درويش درويشمحمد النوري الشيرازي
ايران طهران بغداد شيراز ادرنه طاهره قرهالعين زرينتاج القدوس بابالباب ملاحسين ملاعلي اشراقخاوري غصناعظم غصناطهر
ورقهعليا نوابه اسيهخانم مهدعليا ميرزامهدي ميرزاموسي ميرزايحيي صبحازل اقاجان ميرزااقاجان خادمالله زينالمقربين
منيظهرهالله يظهرهالله العظيم الديان اعظم بهجي قاييم""".split()


def fold(name):
    return tuple(CODE[c] for c in name if c in CODE)


def table():
    data = json.loads((HERE.parent / "recipient-names" / "names.json").read_text(encoding="utf-8"))
    return sorted({n for n in (fold(x) for x in [*data["men"].values(), *data["women"].values(), *EXTRA]) if len(n) >= 4})


def controls(names):
    rng, real, out = random.Random(20261214), set(names), []
    for name in names:
        for _ in range(1000):
            other = list(name)
            rng.shuffle(other)
            if tuple(other) not in real and tuple(other[::-1]) not in real:
                out.append(tuple(other))
                break
    return sorted(set(out))
