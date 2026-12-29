"""Verify circumscribed readings in the companion transcriptions. Photos judged separately."""
from hashlib import sha256
from pathlib import Path
import re
import sys
from gather_sites import letters, paras, read, write
from refrains import distance

TARGET = letters('اللبن الذي لم يتغير طعمه وهو بحر الاقرار والاعتراف بنبوة محمد')
UNITY = letters('بحر الاقرار بالوحدانية')
HONEY = letters('وهو بحر التقصير عن معرفة اهل العصمة')
MIDDLE = letters('بعد هذا المقام له ثلاث تجليات معرفة')
WORD = letters('الاسماء والصفات والافعال')
FOUR = letters('الكتاب والسنة والاجماع والعقل')
FORM = letters('بحر الاقرار')
GREET = letters('سلام الله عليهم اجمعين')
NUM = {14: (1133, 6389, 6644), 53: (880, 1487, 1413), 64: (1203,), 60: (905,),
       67: (None, 2682, 2557)}
PAGES = re.compile(r'^\s*ص\s*[0-9٠-٩۰-۹]+\s*$')


def excerpt(s, left, right):
    a = s.index(left)
    b = s.index(right, a) + len(right)
    return s[a:b]


def simple(s):
    # Each change is explicit. The last two address a variant construction in 14.
    return (s.replace('صلياللهعليهواله', '').replace('محمدصوالعسل', 'محمدوالعسل')
            .replace(GREET, '').replace('الغيرالاسن','غيرالاسن').replace('ة','ه')
            .replace('لشيعتهمحمد','لشيعهمحمد').replace('معرفته'+'اهل','معرفهاهل'))


def compare(project, raw, extra, out):
    out.mkdir(exist_ok=True,parents=True)
    paths = {int(r['witness']): Path(r['docx']) for r in read(project/'prep/witness-manifest.tsv')}
    assert sha256((extra/'typed60.doc').read_bytes()).hexdigest() == (
        '24ca663861cea34f9b42e3b5bdac940f130b00b8bf6d06667575d23cfaf695bc')
    paths[60] = extra/'typed60.docx'
    sites = [{}, {}, {}]
    for v,indices in NUM.items():
        pp = paras(paths[v])
        for group,i in enumerate(indices):
            if i is None:
                continue
            sites[group][str(v)] = letters(' '.join(p for p in pp[i-2:i+17] if not PAGES.match(p)))
    texts = {}
    for ln in (raw/'forms.tsv').open():
        if ln.startswith(('BB00022\t','BB00151\t','BB00354\t')):
            h,n,text = ln.split('\t',2)
            texts[h,int(n)] = letters(text)
    rivers, triads, classes = sites
    rivers['PI'] = texts['BB00022',96]
    triads['PI'] = texts['BB00151',6]
    classes['PI'] = texts['BB00354',6] + texts['BB00354',7]
    for k,s in rivers.items():
        rivers[k] = excerpt(s,'انهاراربع','للشاربين')

    # Two insertions, without resolving any of the other differences.
    # M is everything from just after the first sea of acknowledgement to the
    # same boundary at the second reference. H follows "his family" in 60.
    s,t = rivers['53'],rivers['60']
    assert s.count(FORM)==2 and t.count(FORM)==1 and t==rivers['PI']
    a=s.index(FORM)+len(FORM)
    b=s.index(FORM,a)+len(FORM)
    m=s[a:b]
    h=excerpt(t,'وهوبحرالتقصير','العصمة')
    assert m.startswith('بالوحدان') and h==HONEY and s.count(GREET)==1
    river_forms = dict(rivers)
    river_forms['60+M'] = t.replace(FORM, FORM+m)
    river_forms['53+H'] = s.replace(GREET,h+GREET)
    out1=[]
    for k,v in river_forms.items():
        z=simple(v)
        out1.append(dict(source=k,length=len(v),
            order=''.join(q for _,q in sorted((v.index(wd),sym) for wd,sym in
                  [('الماء','W'),('اللبن','M'),('العسل','H'),('الخمر','V')] if wd in v)),
            sea_repeats=v.count(FORM),unity=int(UNITY.replace('ة','ه') in z),forecast=int(TARGET in v),
            honey=int(HONEY.replace('ة','ه') in z),to14=distance(v,rivers['14']),to64=distance(v,rivers['64']),
            loose14=distance(z,simple(rivers['14'])),loose64=distance(z,simple(rivers['64']))))
    write(out/'rivers.csv','source length order sea_repeats unity forecast honey to14 to64 loose14 loose64',out1)
    out2=[]
    for k,s in triads.items():
        s=excerpt(s,'المشعرعرف','مناللهسبحانه')
        left=s.split('وبهذاالمشاعر')[0]
        assert left!=s
        out2.append(dict(source=k,length=len(s),self=s.count('نفسه'),
                         pairs=left.count('الاسماءوالصفات'),full=left.count(WORD),
                         exact=left.count(MIDDLE),variant=left.count(MIDDLE.replace('ثلاث','ثلث')),
                         following=s[len(left):].count(WORD)))
    write(out/'three.csv','source length self pairs full exact variant following',out2)
    out3=[]
    for k,s in classes.items():
        s=excerpt(s,'فيالتكوينوالتشريع','فيقلوبهم')
        out3.append(dict(source=k,length=len(s),legislation=s.count('التشريع'),
                    obedience=s.count('سبيلطاعتهم'),groups=s.count('منهم'),
                    jurists=s.count('منهمالفقهاء'),bases=s.replace('السنه','السنة').count(FOUR)))
    write(out/'four.csv','source length legislation obedience groups jurists bases',out3)
    print('Two intervals in letters',len(m),len(h))


if __name__=='__main__':
    compare(*map(Path,sys.argv[1:]))
