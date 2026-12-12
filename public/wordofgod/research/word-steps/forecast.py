"""Select one start and rule per segment without access to the answer key."""
import json
from hashlib import sha256
from pathlib import Path
import sys
sys.dont_write_bytecode = True
from inputs import HERE, BOUNDED, tails, trace, train, encode


def choose(w,model):
    candidates = []
    for base in BOUNDED:
        for start in range(19):
            p = trace(w[:228],base,start,12)
            assert len(p)==12
            score = sum(model.weight(w[a],w[b]) for a,b in zip(p,p[1:]))
            candidates.append((-score,base,start))
    cost,base,start = min(candidates)
    return dict(base=base, start=start, prefix_score=-cost)


def design(folder, altered, models):
    decisions = {}
    for pin,c,w in tails(folder):
        assert len(altered[pin]) == 475
        decisions[pin] = dict(language=c, original=choose(w,models[c]),
                              planted=choose(altered[pin],models[c]))
    assert decisions.keys() == altered.keys()
    return decisions


if __name__=="__main__":
    folder = Path(sys.argv[1])
    blob = Path(sys.argv[2]).read_bytes()
    assert sha256(blob).hexdigest() in (HERE/"protocol.md").read_text()
    forecasts = design(folder, json.loads(blob), train(folder))
    with (HERE/"choices.json").open("xb") as handle:
        handle.write(encode(forecasts))
    print(len(forecasts),"selections for each condition")
