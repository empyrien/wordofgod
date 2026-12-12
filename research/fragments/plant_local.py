"""Build a blinded positive control. Pass sample.py, the collection directory,
an empty output directory, and optionally --replay path/to/key.json."""
import argparse
from collections import defaultdict
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import random
import secrets
import sys
sys.dont_write_bytecode = True

def offsets(rng):
    while True:
        a = [rng.randrange(19) for _ in range(5)]
        if all(19 + a[(j+1)%5] - a[j] >= 10 for j in range(5)):
            return a

def generate(sample, folder, seed):
    rng = random.Random(seed)
    cases = {k:(i,c) for k,i,c,_ in sample.cases(folder)}
    covers = {}
    pool = defaultdict(dict)
    for pin,_,raw in sample.records(folder):
        if sample.split(pin) != 2 or pin in sample.EXCLUDED:
            continue
        paragraphs = sample.paragraphs(raw)
        if pin in cases:
            i,c = cases[pin]
            words = sample.normalize(' '.join(paragraphs)).split()
            if i == 2 and len(words) >= 1140 and sample.lang(words[570:1140]) == c:
                covers[pin] = (c, words[:1140])
            continue
        for n,p in enumerate(paragraphs,1):
            words = sample.normalize(p).split()
            if len(words) >= 70:
                lang = sample.lang(words)
                if lang in ('ar','fa'):
                    pool[lang].setdefault(pin,[]).append((n,words))
    pins = {c:sorted(v) for c,v in pool.items()}
    keys, donors, challenge = {}, {}, {}
    for k,(lang,words) in covers.items():
        keys[k] = offsets(rng)
        pin = rng.choice(pins[lang])
        n,tokens = rng.choice(pool[lang][pin])
        start = rng.randrange(5,len(tokens)-64)
        donors[k] = dict(pin=pin,paragraph=n,start=start+1)
        for j,word in enumerate(tokens[start:start+60]):
            words[j*19+keys[k][j%5]] = word
        challenge[k] = words
    return challenge, dict(seed=seed,keys=keys,donors=donors)

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('sample','folder','out','--replay'):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location('sample',args.sample)
    sample = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sample)
    seed = json.loads(args.replay.read_bytes())['seed'] if args.replay else secrets.token_hex(32)
    challenge,key = generate(sample,args.folder,seed)
    args.out.mkdir(mode=0o700,parents=True,exist_ok=True)
    for name,data in [('challenge.json',challenge),('key.json',key)]:
        blob = (json.dumps(data,sort_keys=True,ensure_ascii=False,separators=(',',':'))+'\n').encode()
        with (args.out/name).open('xb') as f:
            f.write(blob)
        print(name,sha256(blob).hexdigest())
