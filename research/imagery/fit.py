"""Blind word and order forecasts. The inventory is pinned by inventory.records.
Only the masking step reads the ordered targets. Forecasts contain no source-order indices.
"""
import sys
sys.dont_write_bytecode = True
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations
import json
from pathlib import Path
from hashlib import sha256
from sources import (HERE, SNAPSHOT, records, paragraphs, normalize, marked,
                     auto_rows, IMAGE, TOPIC, screen, definite, held)
sys.path.insert(0, str(HERE.parent/"fourteen"))
from counts import abjad

# From the safe English prompt descriptions, before opening the answers.
# "mixed" here means n-1 bare and one definite, without assigning a slot.
SPECS = {
    "B1": ("any",   "تراب شجر", "قدر الوهية"),
    "B2": ("def",   "ثوب نهر", "صلاة كتاب"),
    "B3": ("bare",  "لؤلؤ بحر شجر", "دين ولاية"),
    "B4": ("bare",  "باب كاس وجه", "صلاة قرب"),
    "B5": ("bare",  "نار", "صلاة رحمة"),
    "B6": ("mixed", "نار", "صلاة دين"),
    "H1": ("def",   "ريح ليل", "نبوة دين"),
    "H2": ("def",   "نهر وجه", "ظهور اسم خلق"),
    "H3": ("def",   "وجه", "توحيد صلاة"),
    "H4": ("def",   "عرش نهر", "خلق نبوة صلاة"),
    "H5": ("def",   "قلم بحر", "اسم خلق ظهور"),
    "H6": ("suffix","نار طير سماء", "صلاة ظهور"),
}
SEALS = {"bb":"aef663a9b22be8c7390acf61f3e6280a5d2ac0f63c26edf686b7ed03a9c0004d",
         "bh":"5d75df7c909d3fc1999cad25a54375438bcba3868cf56f4145cdab2e72a8b997"}


def read(name):
    return json.loads((HERE/name).read_text(encoding="utf8"))


def encode(x):
    return (json.dumps(x, ensure_ascii=False, sort_keys=True, indent=2)+"\n").encode()


def sealed(tmp):
    # Write coordinates only. Raw source passages are not republished.
    d = {}
    for author, fingerprint in SEALS.items():
        b = (tmp / ("imagery-"+author) / "key.json").read_bytes()
        assert sha256(b).hexdigest() == fingerprint
        for row in json.loads(b):
            t = row["targets"]
            assert len({v["paragraph"] for v in t})==1
            d[row["id"]] = [row["pin"], t[0]["paragraph"], [v["position"] for v in t]]
    return d


def near(words,lex):
    found = []
    for w in reversed(words):
        m = marked(w,lex)
        if m and m not in found:
            found.append(m)
        if len(found) == 3:
            break
    return sorted(found)


def mask(folder, ids):
    samples = {}
    gold = {}
    hold = {v[0] for v in ids.values()}
    cases = {v[0]:(k,v[1],v[2]) for k,v in ids.items()}
    cues = {c["id"]:c for c in read("cues.json")}
    seen = set()
    omit = set()
    census = Counter()
    for pin, _, raw in sorted(records(folder), key=lambda r:r[0]):
        human = pin in cases
        if not human and not held(pin):
            continue
        lines = [normalize(p).split() for p in paragraphs(raw)]
        if human:
            key,p,idx = cases[pin]
            assert pin==cues[key]["pin"] and len(idx)==cues[key]["n"]
        else:
            census[pin[:2]+"_eligible_to_screen"] += 1
            candidate = next(auto_rows(lines), None)
            if candidate is None:
                continue
            p, idx = candidate
            key = pin
            census[pin[:2]+"_list"] += 1
        assert idx == sorted(set(idx))
        line = lines[p-1]
        answer = [line[i-1] if human else line[i-1].removeprefix("و") for i in idx]
        sig = tuple(sorted(answer))
        if not human and sig in seen:
            census[pin[:2]+"_repeated_set"] += 1
            continue
        if not human:
            seen.add(sig)
        census[pin[:2]+("_selected" if human else "_automatic")] += 1
        # Only the preceding paragraph and preceding part of the same paragraph.
        before = ((lines[p-2] if p>1 else [])+line[:idx[0]-1])[-120:]
        span = before[-60:]
        omit.update(tuple(span[i:i+10]) for i in range(len(span)-9))
        if human:
            frame, pictures, subjects = SPECS[key]
            images, topics = sorted(pictures.split()), sorted(subjects.split())
        else:
            frame = "def"
            images, topics = near(before[-60:],IMAGE),near(before,TOPIC)
        surfaces = [t for t in before[-60:] if marked(t,IMAGE) in images]
        assert set(images) <= set(IMAGE.values()) and set(topics) <= set(TOPIC.values())
        # No source order is passed beyond this boundary. The bag is for order only.
        samples[key] = dict(pin=pin, human=human, frame=frame, n=len(idx),
                            images=images, topics=topics, surfaces=surfaces,
                            bag=sig, previous=set(before[-60:]))
        gold[key] = dict(pin=pin, paragraph=p, positions=idx, answer=answer)
    assert set(cases)=={s["pin"] for s in samples.values() if s["human"]}
    return samples,gold,hold,omit,census


@lru_cache(maxsize=None)
def image_label(w):
    return marked(w, IMAGE)


@lru_cache(maxsize=None)
def topic_label(w):
    return marked(w, TOPIC)


def blocks(folder,hold,omit,stats):
    for pin,_,raw in records(folder):
        if pin in hold or held(pin):
            continue
        stats["training_records"]+=1
        text=normalize(raw.decode("utf-8-sig")).split()
        # Reject the whole training record if a ten-word run overlaps any test span.
        if any(tuple(text[j:j+10]) in omit for j in range(len(text)-9)):
            stats["excluded_parallel_records"]+=1
            continue
        for i in range(0,len(text),64):
            words = text[i:i+64]
            if len(words)<8:
                continue
            stats["training_blocks"]+=1
            yield words


def base(w):
    return w.removeprefix("ال")


class Evidence:
    def __init__(self, blocks):
        self.positions = defaultdict(dict)
        self.scenes = defaultdict(set)
        self.fields = []
        self.surfaces = []
        self.freq = Counter()
        self.distinct = {}
        for i,words in enumerate(blocks):
            for w in dict.fromkeys(words):
                tag = image_label(w)
                if tag:
                    self.scenes[tag].add(i)
            self.fields.append({topic_label(w) for w in words} - {None})
            tokens = [w for w in dict.fromkeys(words) if screen(w)]
            self.surfaces.append(tokens)
            self.freq.update(tokens)
            for j,w in enumerate(dict.fromkeys(words)):
                self.positions[w][i]=j
        self.candidates = {w for w,n in self.freq.items() if n>=3}

    @lru_cache(maxsize=None)
    def weights(self,images):
        # Rank (joint + 20*background)^2 / df without a smoothing parameter fitted on test.
        ids = set().union(*(self.scenes[x] for x in images))
        count = Counter(t for b in ids for t in self.surfaces[b])
        N = len(self.surfaces)
        return {w:((N*c+20*self.freq[w])**2)/self.freq[w]
                for w,c in count.items() if w in self.candidates}

    @lru_cache(maxsize=None)
    def top(self,images,frame,n,values=()):
        score = self.weights(images) if images else {}
        def allowed(w):
            if frame=="def":return definite(w)
            if frame=="bare":return not w.startswith("ال")
            if frame=="suffix":return not w.startswith("ال") and w.endswith("ه")
            return True
        if frame=="mixed":
            return self.top(images,"bare",n-1,values)+self.top(images,"def",1,values)
        def priority(w):
            return (-score.get(w,400*self.freq[w]),-self.freq[w],w)
        if not values:
            # Non-cooccurring forms have the same order as background frequency.
            pool = (set(score)|set(self.top((),frame,n))) if images else self.candidates
        else:
            pool = set().union(*(self.distinct.get(v,set()) for v in values))
        return sorted(filter(allowed,pool),key=priority)[:n]

    def choose(self,n,frame,images,surfaces):
        # Neither the concealed words nor their totals are arguments here.
        if not self.distinct:
            for w in self.candidates:
                self.distinct.setdefault(abjad(base(w)),set()).add(w)
        imgs = tuple(images)
        ans = {"plain":self.top((),frame,n), "image":self.top(imgs,frame,n)}
        # Remove every word identical to a clue after dropping a single article.
        values = tuple(sorted({abjad(base(x)) for x in surfaces}-{None}))
        omit = {base(x) for x in surfaces}
        def equal(g,m):
            if not values:
                return []
            if g=="mixed":
                return equal("bare",m-1)+equal("def",1)
            return [x for x in self.top(imgs,g,m+2*len(omit),values) if base(x) not in omit][:m]
        ans["abjad"]=equal(frame,n)
        echo=[]
        for x in reversed(surfaces):
            y=base(x)
            if frame=="def":
                y="ال"+y
            elif frame in ("any","mixed"):
                y=x
            if y not in echo and (frame!="suffix" or y.endswith("ه")):
                echo.append(y)
        ans["reuse"]=echo[:n]
        return ans,values

    @lru_cache(maxsize=None)
    def signs(self,x,y):
        a,b = self.positions[x],self.positions[y]
        return {j:1 if a[j]<b[j] else -1 for j in a.keys() & b.keys()}

    @lru_cache(maxsize=50000)
    def order(self,bag,topics):
        # Use each distinct unordered pair's first occurrence in a block.
        votes = {}
        support = 0
        for i,x in enumerate(bag):
            for y in bag[i+1:]:
                if x==y:
                    votes[x,y]=0
                    continue
                signs=self.signs(x,y)
                weights=[(5 if not self.fields[j].isdisjoint(topics) else 1)*d for j,d in signs.items()]
                support += any(abs(v)>1 for v in weights)
                votes[x,y]=round(1000000*sum(weights)/(1+sum(map(abs,weights))))
                votes[y,x]=-votes[x,y]
        scores={}
        for seq in set(permutations(bag)):
            scores[seq]=sum(votes[x,y] for i,x in enumerate(seq) for y in seq[i+1:])
        high=max(scores.values())
        ties=[k for k,v in scores.items() if v==high]
        winner=min(ties,key=lambda seq:sha256(" ".join(seq).encode()).digest())
        return dict(words=list(winner),ties=len(ties),supported=support)


def run(folder,ids):
    samples,gold,hold,omit,census = mask(folder,ids)
    model=Evidence(blocks(folder,hold,omit,census))
    predictions={}
    for key,s in sorted(samples.items()):
        guesses,vals=model.choose(s["n"],s["frame"],s["images"],s["surfaces"])
        # All initial forecasts are made from the image and grammar before order information.
        b=s["bag"]
        t=tuple(s["topics"])
        predictions[key]=dict(pin=s["pin"], n=s["n"], images=s["images"], theology=t,
            frame=s["frame"], abjad_values=vals, guesses=guesses,
            combined=model.order(tuple(sorted(guesses["image"])),t),
            neutral=model.order(b,()), conditioned=model.order(b,t))
    return dict(commit=SNAPSHOT["commit"],census=dict(census),vocabulary=len(model.candidates),
                forecasts=predictions),samples,gold,model


if __name__=="__main__":
    private = len(sys.argv)>2
    ids = sealed(Path(sys.argv[2])) if private else read("coordinates.json")
    out,*_ = run(Path(sys.argv[1]),ids)
    data=encode(out)
    if private:
        (HERE/"frozen.json").write_bytes(data)
    else:
        assert data==(HERE/"frozen.json").read_bytes()
    print("Prediction file SHA256",sha256(data).hexdigest(),out["census"])
