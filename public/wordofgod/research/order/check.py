"""Cross-check the reports and repeat the record omission calculations."""
from collections import Counter
import json
from pathlib import Path
import sys
sys.dont_write_bytecode=True
from lists import score, KEYS, SNAPSHOT, FORMULA
from anagram import normalize, abjad


def read(name):
    d=json.loads(Path(__file__).with_name(name+".json").read_text(encoding="utf8"))
    assert d["commit"]==SNAPSHOT["commit"]
    return d


def check():
    a=read("anagram")
    b=read("adjacent")
    l=read("lists")
    s=read("seventh")
    h=read("temple")
    m=read("mahdi")
    q,r=["".join(a["source"][k].split()) for k in ("question","answer")]
    assert Counter(q)==Counter(r) and len(q)==15
    maps={tuple(t["positions"]) for t in a["orders"]}
    assert len(maps)==96 and all("".join(q[i-1] for i in p)==r for p in maps)
    assert abjad(normalize(r))==a["source"]["abjad"]==1154
    assert a["source"]["last_words"]==698
    assert len(a["rows"])==103 and a["counts"]["eligible"]==81
    assert a["counts"]["opening_any_map"]==a["counts"]["equal_length"]==0
    assert all(not t["changed"] for t in a["fifteen"]["matches"])
    assert [t["id"] for t in a["rows"] if t.get("opening_bag")]==[11,12,36]
    assert not b["candidates"] and b["counts"]["reordered"]==397
    assert b["first_word"]["BH"]["with_initial"]==["يموت"]
    assert "".join(t["letter"] for t in l["source"]["markers"])==FORMULA
    assert l["source"]["orders"]==11520
    assert len(l["markers"])==141 and l["formula"]==l["alphabet"]==1
    assert l["summaries"]["BH"]["stages64"]["at_least"]==8
    for pin,tail in (("BH00634",623),("BH00610",434)):
        kept=[t for t in l["positions"]["BH_stages"] if t["pin"]!=pin]
        result=score(kept,KEYS["stages64"])
        assert result["at_least"]==tail
        print("Without",pin,tail,"of",result["total"],"orders tie or beat the key")
    assert all(all(t[k] for k in ("conjunctions","first","third","sequence")) for t in s["checks"].values())
    assert s["totals"]=={"64":2,"weekday5":2}
    assert h["order_counts"]=={"any":24,"contains":1,"first":0,"fixed":1}
    assert [h["BB"]["results"][k]["solutions"] for k in ("any","contains","fixed")]==[873610272,2716777,1083]
    assert not h["BB"]["missing"] and h["vocative"]["missing"]==["هوية"]
    assert [t["pin"] for t in h["other_groups"] if t["distinct"]>=3]==["BH03402"]
    assert h["examples"]["BH03402"]==m["markers"]
    assert m["key"]=="مهدي" and m["normalized_text_agrees"] and not m["consecutive_official"]
    assert m["assignments"]["contains"]==3 and m["assignments"]["fixed"]==0
    assert all(row==["ان","يا"] for row in m["marked_openings"])
    print("All six results checked.")


if __name__=="__main__":
    check()
