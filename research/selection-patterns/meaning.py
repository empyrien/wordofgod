"""A descriptive second pass, after the standalone readings. Never regrade them here."""

from collections import defaultdict
from pathlib import Path
import sys

from blind import nums, results
from sample_texts import source_map, tag, write, table

# Invented controls. No wording in this dictionary comes from a Tablet.
CALIBRATE = [
    (
        0,
        "وضعت الأخت السراج في الدار وحملت الماء إلى الحقل",
        "وضعت الأخت السراج في وحملت الماء إلى الحقل",
    ),
    (0, "پدر در باغ درختی کاشت و مادر به خانه رفت", "پدر در و مادر به خانه رفت"),
    (1, "كتب الرجل الرسالة في الصباح ثم وضعها في صندوقه", "كتب الرجل الرسالة ثم وضعها في صندوقه"),
    (1, "معلم امروز با دقت انشای مرا خواند و لبخند زد", "معلم انشای مرا خواند و لبخند زد"),
    (2, "لا يفتح الحارس الباب بعد المغرب", "يفتح الحارس الباب بعد المغرب"),
    (2, "اگر باران ببارد در خانه می‌مانیم", "در خانه می‌مانیم"),
    (3, "أرسل الخياط رسالة إلى أخيه وأرسلت الطبيبة دواء إلى المعلم", "أرسل الخياط دواء إلى المعلم"),
    (
        3,
        "بافنده پارچه را به خیاط داد و آموزگار کتاب را به کودک سپرد",
        "بافنده کتاب را به کودک سپرد",
    ),
]
PROMPT = """Act as a philologist of Persian and Arabic. Compare each excerpt A to the longer passage B that contains its words. Range from everyday cases to older prose. No tools. B can supply nearby context, but no silent repairs of A. Its outer edges may be open. Identify the most important difference in what the words actually say. Assign one category. Use 0 for an interior break that prevents connected sense, 1 for a retained claim or abridgment with the same relationships, 2 for changed apparent scope or force from dropping a condition, restriction, reference, negation or qualification, 3 for a specific new intelligible relationship made between retained words (e.g. a different object for a verb). For 3 require a precise new assertion beyond mere generalization or reversal, and quote the join which makes it. The classes are not a ranking. Avoid assigning intention or source. Answer one plain tab-separated line per case with ID, digit, short account in English comparing A with B and a few Arabic or Persian words showing your reason. Do not add headings."""


def cases(out):
    for family in ("cut", "unit", "phase"):
        short = results(out, family + "short")
        for (item, arm), row in sorted(results(out, family + "long").items()):
            if arm in ("main", "minus", "plus") and row["pass"] and short[item, arm]["pass"]:
                yield family + "long", item, arm, row
    for stage, item in (("fourth", "ar1"), ("furthershort", "T23-1"), ("furtherlong", "T23-1")):
        yield stage, item, "main", results(out, stage)[item, "main"]


def run(raw, out, private):
    chosen = list(cases(out))
    assert len(chosen) == 13
    src = source_map(raw, {r["pin"] for *_, r in chosen})
    groups = defaultdict(list)
    for stage, item, arm, r in chosen:
        pin = r["pin"]
        pos = nums(r["positions"])
        assert list(pos) == sorted(set(pos))
        words = src[pin][2]
        primary = " ".join(words[i - 1] for i in pos)
        assert tag(primary) == r["sha256"]
        reference = " ".join(words[max(0, pos[0] - 6) : pos[-1] + 5])
        groups[pin].append((stage, item, arm, r["id"], "", primary, reference))
    for i, (goal, long, short) in enumerate(CALIBRATE):
        it = iter(long.split())
        assert all(word in it for word in short.split())
        groups["control" + str(i)].append(("made", str(i + 1), "example", "", goal, short, long))
    piles = [[] for _ in range(7)]
    rows = []
    tasks = []
    snippets = []
    for group, cards in sorted(groups.items(), key=lambda pair: (-len(pair[1]), tag(pair[0]))):
        places = sorted(
            range(len(piles)), key=lambda k: (len(piles[k]), tag(f"context/{k}/{group}"))
        )
        for j, (stage, item, arm, origin, goal, short, long) in zip(places, cards):
            code = tag(f"context/{stage}/{item}/{arm}")[:9]
            rows.append([code, j + 1, group, stage, item, arm, origin, goal, tag(short), tag(long)])
            snippet = f"{code} A  {short}\nB  {long}\n"
            snippets.append([code, short, long])
            piles[j].append(snippet)
    for j, pile in enumerate(piles, 1):
        assert len(pile) == 3
        cards = sorted(pile, key=lambda v: tag("meaning/" + v))
        for panel in (1, 2):
            name = f"meaning-{j:02}-{panel}"
            seq = cards if panel == 1 else cards[1:] + cards[:1]
            body = PROMPT + "\n\n" + "\n".join(seq)
            (private / (name + ".txt")).write_text(body, encoding="utf8")
            tasks.append([name, j, panel, len(cards), tag(body)])
    write(out, "meaning-cases", "id pile group stage item arm origin control reading context", rows)
    write(out, "meaning-tasks", "name pile panel n sha256", tasks)
    write(private, "meaning-local", "id shorter reference", snippets)


def report(out):
    records = table(out, "meaning-cases")
    sessions = {r["packet"]: r for r in table(out, "meaning-sessions")}
    grades = table(out, "meaning-grades")
    tasks = table(out, "meaning-tasks")
    categories = {}
    for task in tasks:
        name = task["name"]
        assert sessions[name]["prompt"] == task["sha256"]
        selected = [r for r in grades if r["packet"] == name]
        expected = {r["id"] for r in records if r["pile"] == task["pile"]}
        assert len(selected) == len(expected) == int(task["n"])
        assert {r["id"] for r in selected} == expected
        for r in selected:
            assert r["panel"] == task["panel"] and r["score"] in set("0123")
            categories[r["id"], r["panel"]] = r["score"]
    assert len(categories) == len(grades) == len(records) * 2 and len(sessions) == len(tasks)
    write(
        out,
        "meaning-review",
        "id stage item arm control first second",
        [
            [r[k] for k in ("id", "stage", "item", "arm", "control")]
            + [categories[r["id"], p] for p in ("1", "2")]
            for r in records
        ],
    )


if __name__ == "__main__":
    if sys.argv[1] == "report":
        report(Path(sys.argv[2]))
    else:
        run(*map(Path, sys.argv[1:4]))
