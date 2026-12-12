"""Separate exact whole-word checks, initial letters and unresolved spellings."""
from forecast import HERE,json,normalize

def run():
    pred=json.loads((HERE/'forecast.json').read_text())['rows']
    obs=json.loads((HERE/'readings.json').read_text())
    assert len(pred)==len(obs)==10
    result={}
    for role in ['attribute','predicate']:
        pairs=[(r,t) for r,t in zip(pred,obs) if r['role']==role]
        for r,t in pairs:assert (r['pin'],r['para'])==tuple(t[:2])
        s=dict(n=len(pairs))
        for test in ['choice','neighbors','abjad','hija']:
            s[test]=sum(t[5]=='read' and normalize(t[3])==r[test] for r,t in pairs)
        if role=='attribute':
            s['initial_best_readings']=sum(t[4]==r['letter'] for r,t in pairs)
            s['initial_set_aside_85']=sum(t[4]==r['letter'] and t[2]!=85 for r,t in pairs)
            s['pass']=s['choice']>=6 and all(s['choice']>s[v] for v in ('neighbors','abjad','hija'))
        result[role]=s
    return result

if __name__=='__main__':
    s=run()
    print(s)
    assert not s['attribute']['pass']
