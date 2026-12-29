"""Afterwards: check the arithmetic behind the Báb's remarks in BB00657 and BB00012. Writes after.json."""
import json
from pathlib import Path
V = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ", [*range(1, 10), *range(10, 100, 10), *range(100, 1001, 100)]))
total = lambda w: sum(V[c] for c in w)
out = {
    "¶16, my name in the number of الرب": {"رب": total("رب"), "علي محمد": total("علي") + total("محمد")},
    "¶9-10, the meaning of Há’ is باب": {"ه": total("ه"), "باب": total("باب")},
    "¶21, the letters of their two names are seven": len("علي") + len("محمد"),
    "¶22, the seventh word ends in اب": "كتاب".endswith("اب"),
    "¶22, ب with ه gives seven": total("به"),
    "BB00012 ¶70, ع is all the letters of كن": {"ع": total("ع"), "كن": total("كن")},
}
Path(__file__).with_name("after.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
