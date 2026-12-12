"""Freeze a different rule per record using its first 475 words only."""
from hashlib import sha256
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import sample
from learn import HERE, train, fit, encode


def extended(folder):
    eligible = {pin:c for pin,i,c,w in sample.cases(folder) if i==2}
    for pin,_,raw in sample.records(folder):
        if pin not in eligible:
            continue
        w = sample.normalize(" ".join(sample.paragraphs(raw))).split()
        if len(w) >= 1140 and sample.lang(w[570:1140]) == eligible[pin]:
            yield pin, eligible[pin], w[:1140]


def forecast(folder, challenge):
    pool = {}
    forecasts = {}
    models = train(folder)
    for pin,c,w in extended(folder):
        pool[pin] = w
        forecasts[pin] = dict(language=c)
        for label,words in (("original", w), ("planted", challenge[pin])):
            assert len(words) == 1140
            forecasts[pin][label] = fit([words[:475]], models[c])["offsets"]
            models[c].cache.clear()
    assert set(challenge)==set(pool)
    return forecasts, pool, models


if __name__=="__main__":
    f = Path(sys.argv[2])
    assert sha256(f.read_bytes()).hexdigest() in (HERE/"continuation.md").read_text()
    forecasts,_,_ = forecast(Path(sys.argv[1]),json.loads(f.read_bytes()))
    with (HERE/"local-forecast.json").open("xb") as dest:
        dest.write(encode(forecasts))
    print(len(forecasts), "rules per condition")
