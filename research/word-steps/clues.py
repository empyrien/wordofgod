"""Locate the Báb's stated operations and verify a 14-letter mnemonic in the pinned corpus."""
from collections import Counter
from pathlib import Path
import sys
sys.dont_write_bytecode = True
from inputs import HERE, records, paragraphs, normalize, abjad, encode
from counts import ABC

ANCHORS = {
    ("BB00001",1277): ["مستغاث", "عدد اللهم", "الف و لام"],
    ("BB00003",4391): ["المقطعات", "اسم المتكبر", "صراط علي حق نمسكه"],
    ("BB00005",996): ["الحروف من الالف الي الغين", "اطرح رباعا", "خذ حرف الباقي"],
    ("BB00005",1421): ["دون مكررها", "اسم المتكبر", "مع الالف واللام"],
    ("BB00005",1530): ["حروف مقطعات", "تكراراتها", "اسم المتكبر", "تسعه عشر قسمه"],
    ("BB00175",12): ["صراط علي حق نمسكه"],
    ("BB00175",15): ["جمعت الاحرف خذ الاحاد", "و اترك العشرات"],
    ("BB00373",5): ["اسم المتكبر","صراط علي حق تمسكه"],
    ("BB00421",1): ["اطرح السبعة"],
    ("BB00677",24): ["ابجد هوز حطي كلمن سعفص قرشت ثخذ ضظغ"],
}


def possible_sets(target=693, size=14):
    # Update larger sets first so every letter can enter a set at most once.
    ways = [Counter({0:1})]+[Counter() for _ in range(size)]
    for letter in ABC:
        for n in range(size,0,-1):
            for value,count in ways[n-1].items():
                total = value+abjad(letter)
                if total<=target:
                    ways[n][total] += count
    return ways[size][target]


def check(folder):
    counts, locations, verified = Counter(), [], []
    screens = {prefix:Counter() for prefix in ("BB","BH")}
    phrases = {prefix:set() for prefix in screens}
    letters = "المصركهيعطسحقن"
    goal = set(letters)
    assert len(goal)==len(letters)==14
    target = "صراط علي حق نمسكه"
    assert sorted(letters)==sorted(target.replace(" ",""))
    assert abjad(letters)==abjad("المتكبر")==693
    for pin,_,raw in records(folder):
        counts[pin[:2]+"_records"] += 1
        for n,para in enumerate(paragraphs(raw),1):
            counts[pin[:2]+"_paragraphs"] += 1
            s = normalize(para)
            if (pin,n) in ANCHORS:
                assert all(x in s for x in ANCHORS[pin,n]), (pin,n,s)
                verified.append([pin,n])
            t = s.split()
            start = length = 0
            for end,w in enumerate(t):
                length += len(w)
                while length>14:
                    length -= len(t[start])
                    start += 1
                if length==14 and end-start==3:
                    s4 = " ".join(t[start:end+1])
                    letters4 = s4.replace(" ","")
                    prefix = pin[:2]
                    screen = screens[prefix]
                    screen["four_words_and_14_letters"] += 1
                    value = abjad(letters4)
                    if value is not None:
                        screen["valued"] += 1
                    if value==693:
                        phrases[prefix].add(s4)
                        screen["sum_693"] += 1
                        if len(set(letters4))==14:
                            screen["sum_693_no_repeats"] += 1
                        if set(letters4)==goal:
                            screen["exact_letters"] += 1
                if length==14 and set("".join(t[start:end+1]))==goal:
                    locations.append(dict(pin=pin,paragraph=n,word=start+1,text=" ".join(t[start:end+1])))
    assert len(verified)==len(ANCHORS)
    vals = {x:abjad(x) for x in ("اللهم","احد","حي","مستغاث","المستغاث","المتكبر",
                                "المصركهيعطسحقن","صراطعليحقنمسكه","صراطعليحقمنسكه","صراطعليحقتمسكه")}
    assert vals["مستغاث"]==19*vals["اللهم"]-vals["احد"]
    assert vals["المستغاث"]==19*vals["اللهم"]+vals["حي"]
    for prefix in screens:
        for name in ("sum_693_no_repeats","exact_letters"):
            screens[prefix].setdefault(name,0)
        screens[prefix]["distinct_phrases_at_693"] = len(phrases[prefix])
    return dict(coverage=counts,possible_sets=possible_sets(),screen=screens,verified=sorted(verified),values=vals,matches=sorted(locations,key=lambda x:(x["pin"],x["paragraph"])))


if __name__=="__main__":
    data = encode(check(Path(sys.argv[1])))
    dest = HERE/"clues.json"
    if sys.argv[2:]==["--create"]:
        with dest.open("xb") as out:
            out.write(data)
    else:
        assert data==dest.read_bytes()
    print(data.decode())
