"""Form a third, separately blinded packet to assess agreement on proposed readings."""

from collections import defaultdict, Counter
from pathlib import Path
import sys
import json
from choose import HERE, c, digest
from prepare import render


def items():
    data = defaultdict(dict)
    keys = c.read(HERE / "key.csv")
    for j in range(1, 7):
        name = "L" + str(j)
        votes = c.read(HERE / "votes" / (name + ".csv"))
        index = {r["code"]: r for r in keys if r["reader"] == name}
        assert len(votes) == len(index) == len({v["code"] for v in votes})
        for v in votes:
            assert all(v.values()) and None not in v
            assert v["grade"] in ("C", "F", "L", "X")
            k = index[v["code"]]
            uid = (k["id"], k["version"])
            data[uid][int(k["panel"])] = (k, v)
    assert all(set(r) == {1, 2} for r in data.values()) and len(data) == 112
    return data


def joint_code(rows):
    return digest("consensus21/" + "/".join(rows[p][0]["code"] for p in (1, 2)))[:10]


def both(rows):
    return all(v["grade"] in ("C", "F") for k, v in rows.values())


def show(r):
    return " / ".join(r[key] for key in ("gloss", "join1", "join2", "join3"))


def blind(data, folder):
    streams = json.loads((folder / "full.json").read_bytes())
    packet = []
    public = []
    for (k, arm), rows in data.items():
        a, b = rows[1], rows[2]
        z = streams[k][arm]
        string = render(z[:8])
        assert a[0]["digest"] == b[0]["digest"] == digest(string)
        assert a[0]["tail_digest"] == b[0]["tail_digest"] == digest(render(z[8:]))
        code = joint_code(rows)
        if both(rows):
            packet.append(dict(case=code, text=string, A=show(a[1]), B=show(b[1])))
        # Genuine fragments are reconstructible from the pin and coordinates.
        public.append(
            dict(
                case=code,
                pin=k,
                arm=arm,
                language=a[0]["language"],
                split=a[0]["half"],
                first=a[0]["code"],
                second=b[0]["code"],
                verdicts=a[1]["grade"] + b[1]["grade"],
                both=int(both(rows)),
                locations=" ".join(x["source"] for x in z[:8]),
                derived=string if arm != "plain" else "",
            )
        )
    assert len(set(x["case"] for x in public)) == len(public)
    c.write(folder / "assessment.csv", sorted(packet, key=lambda r: r["case"]))
    c.write(folder / "unmasked.csv", sorted(public, key=lambda r: r["case"]))
    print("joint positives for a separate review", len(packet))
    print(Counter(v["grade"] for pair in data.values() for k, v in pair.values()))


if __name__ == "__main__":
    blind(items(), Path(sys.argv[1]))
