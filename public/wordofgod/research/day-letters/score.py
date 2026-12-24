"""Score the blind readings. Usage: python3 score.py key.json packets.json readings.json results.csv result.json

readings.json: {"reader-1": [ {code, figure, confidence, evidence, note}, ... ], ...}"""
import csv, json, re, sys, unicodedata

ALIASES = [  # canonical name, patterns (lower case, accents removed)
    ("Muḥammad al-Báqir", [r"baqir"]),
    ("Muḥammad al-Jawád", [r"jawad", r"taqi"]),
    ("‘Alí son of Ḥusayn", [r"ali (son of|ibn|b\.?) (al-)?husayn", r"sajjad", r"zayn"]),
    ("‘Alí al-Riḍá", [r"rida", r"reza", r"ali (son of|ibn) musa"]),
    ("‘Alí al-Hádí", [r"hadi", r"naqi"]),
    ("Ḥasan al-‘Askarí", [r"askari"]),
    ("Ja‘far al-Ṣádiq", [r"ja.?far", r"sadiq"]),
    ("Músá al-Káẓim", [r"musa", r"kazim"]),
    ("the Qá’im", [r"qa.?im", r"mahdi"]),
    ("Fáṭimah", [r"fatim"]),
    ("Ḥusayn", [r"husayn"]),
    ("Ḥasan", [r"hasan"]),
    ("‘Alí", [r"\bali\b"]),
    ("Muḥammad", [r"muhammad", r"prophet"]),
]
REGISTER = {3: "Muḥammad", 4: "‘Alí", 5: "Fáṭimah", 6: "Ḥasan", 7: "Ḥusayn", 9: "Muḥammad al-Báqir"}
PRED_O = {11: "Músá al-Káẓim", 12: "‘Alí al-Riḍá", 14: "‘Alí al-Hádí"}
PRED_H = {11: "Ḥusayn"}


def plain(s):
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).lower().replace("‘", "").replace("’", "")


def canon(figure):
    f = plain(figure or "")
    if not f or "cannot" in f:
        return "cannot tell"
    for name, pats in ALIASES:
        if any(re.search(p, f) for p in pats):
            return name
    return "other: " + figure


def arabic(s):
    keep = []
    for c in unicodedata.normalize("NFKC", s).translate(str.maketrans({"ک": "ك", "ی": "ي", "ى": "ي", "ة": "ه", "أ": "ا", "إ": "ا", "آ": "ا"})):
        if unicodedata.category(c).startswith("M") or c in "ـ‌‍":
            continue
        keep.append(c if c.isalpha() else " ")
    return " ".join("".join(keep).split())


def main(keyf, packf, readf, csvf, jsonf):
    key = json.load(open(keyf, encoding="utf-8"))
    packets = json.load(open(packf, encoding="utf-8"))
    readings = json.load(open(readf, encoding="utf-8"))
    who = {c: [r for r, order in key["orders"].items() if c in order] for c in key["key"]}
    rows, by = [], {}
    for reader, answers in readings.items():
        for a in answers:
            code = a["code"]
            text = arabic(" ".join(p["text"] for p in packets[code]))
            ev = a.get("evidence") or []
            ev = [e if isinstance(e, str) else e.get("text", "") for e in ev]
            found = [bool(arabic(re.sub(r"[\[\(]?¶?\s*\d+[\]\)]?", " ", e))) and arabic(re.sub(r"[\[\(]?¶?\s*\d+[\]\)]?", " ", e)) in text for e in ev]
            fig = canon(a.get("figure"))
            counted = fig if (fig == "cannot tell" or any(found)) else "cannot tell"
            k = key["key"][code]
            rows.append({"reader": reader, "code": code, "day": k["day"], "role": k["role"], "figure": a.get("figure"),
                         "canonical": fig, "evidence_found": f"{sum(found)}/{len(found)}", "counted": counted,
                         "confidence": a.get("confidence"), "note": a.get("note", "")})
            by.setdefault(code, []).append(counted)
    control_hits = sum(r["counted"] == REGISTER[r["day"]] for r in rows if r["role"] == "control")
    control_n = sum(r["role"] == "control" for r in rows)
    reliable = control_hits >= 9
    days = {}
    for code, k in key["key"].items():
        v = by.get(code, [])
        agreed = v[0] if len(v) == 2 and v[0] == v[1] and v[0] != "cannot tell" else None
        d = k["day"]
        days[d] = {"code": code, "role": k["role"], "readings": v, "agreed": agreed,
                   "register": REGISTER.get(d), "prediction_O": PRED_O.get(d), "prediction_H": PRED_H.get(d)}
        if k["role"] == "test":
            days[d]["resolved"] = bool(agreed) and reliable
            days[d]["O"] = ("supported" if agreed == PRED_O[d] else "contradicted") if days[d]["resolved"] else "unresolved"
    result = {"control readings naming the register's figure": f"{control_hits}/{control_n}", "reliability met": reliable,
              "control days agreed on the register's figure": sum(days[d]["agreed"] == REGISTER[d] for d in REGISTER),
              "prediction O supported on": [d for d in PRED_O if days[d].get("O") == "supported"],
              "prediction H (day 11)": ("supported" if days[11].get("resolved") and days[11]["agreed"] == "Ḥusayn" else "not supported"),
              "days": {str(d): days[d] for d in sorted(days)}}
    with open(csvf, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(sorted(rows, key=lambda r: (r["day"], r["reader"])))
    json.dump(result, open(jsonf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:6])
