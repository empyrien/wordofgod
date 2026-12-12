"""After scoring, inspect repeated wording around the fixed clues and the one near example."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import json, sys
from paired_trial import save
from keys import HERE, encode, normalize, paragraphs, records, initial, abjad


def inspect(folder):
    frozen = json.loads((HERE/"keys.json").read_bytes())["book"]
    sources = defaultdict(lambda:defaultdict(dict))
    for pin, _, raw in records(folder,"BB"):
        if pin == "BB00003":
            continue
        for n,p in enumerate(paragraphs(raw),1):
            w = normalize(p).split()
            for j, word in enumerate(w):
                if word not in frozen:
                    continue
                following = []
                for k in range(j+1,len(w)):
                    if w[k] != "و":
                        following.append(w[k])
                        if len(following) == 3:
                            break
                if "".join(initial(t) for t in following) != frozen[word]["cue"]:
                    continue
                # Ten words before, the label and eleven after, clipped at the paragraph edges.
                text = " ".join(w[max(0,j-10):j+12])
                context = sha256(text.encode()).hexdigest()
                sources[word][context].setdefault(pin,[n,j+1])
    coverage = {}
    for label, entry in frozen.items():
        groups = sources[label]
        count = len({pin for d in groups.values() for pin in d})
        assert entry["supporting_records"] == count
        coverage[label] = dict(records=count, distinct_contexts=len(groups),
                               shared_contexts=sum(len(d)>1 for d in groups.values()))
    near = [m for m in json.loads((HERE/"matches.json").read_bytes())
            if m["side"]=="near" and m["both_positive"]]
    assert len(near) == 1
    match = near[0]
    name = match["label"]
    assert sum(abjad(t) for t in match["words"]) == abjad(name)
    locations = []
    for pin,_,raw in records(folder,match["pin"]):
        offset = 0
        for n,p in enumerate(paragraphs(raw),1):
            w = normalize(p).split()
            for index, word in zip(match["positions"],match["words"]):
                if offset < index <= offset+len(w):
                    assert w[index-offset-1] == word
                    locations.append(dict(paragraph=n, position=index-offset, word=word, value=abjad(word)))
            offset += len(w)
    assert len(locations) == 3
    return dict(coverage=coverage, example=dict(label=name, sources=sources[name],
                pin=match["pin"], positions=locations))


if __name__ == "__main__":
    result = inspect(Path(sys.argv[1]))
    save("witness.json", encode(result))
    print(result["example"])
    print([w for w,d in result["coverage"].items() if d["records"]>1 and d["distinct_contexts"]==1])
