"""Check the frozen length-only proposals using the actual placement of each heading."""
from no_labels import csv,sys,Path,read_raw,write
from itertools import groupby


def assess(out):
    rows=lambda k:list(csv.DictReader((out/('red-'+k+'.csv')).open()))
    proposals=rows('unaided')
    match={int(r['i']):int(r['j'])for r in rows('matched')}
    places={int(r['red']):r for r in rows('places')}
    corrections={(int(r['scan']),int(r['row']))for r in rows('corrections')}
    coords,lens=read_raw(out)
    details=[]
    summary=[]
    for prop in proposals:
        step=int(prop['step'])
        result=[]
        for offset in range(int(prop['length'])):
            i=int(prop['i'])+offset;j=int(prop['j'])+offset
            scan,line=coords[j-1]
            expected=match.get(i)
            item=places.get(expected,{})
            a=int(item.get('scan')or 0)
            b=int(item.get('line')or 0)
            same=(a,b)==(scan,line)
            near=(scan==a and abs(line-b)==1 and (scan,line)in corrections and (a,b)in corrections)
            result.append(dict(step=step,i=i,raw=j,scan=scan,line=line,red=expected or '',
                   verified_scan=a or '',verified_line=b or '',correct=int(same),shifted=int(near)))
        row=dict(step=step,keep=prop['keep'],n=len(result))
        for metric in ['exact','allow_row']:
            binary=[r['correct']or(metric=='allow_row' and r['shifted'])for r in result]
            counts=[list(items)for good,items in groupby(enumerate(binary),key=lambda t:t[1]) if good]
            longest=max(counts,key=len,default=[])
            row.update({metric+'_right':int(sum(binary)),metric+'_longest':len(longest),
                  metric+'_start':result[longest[0][0]]['i'] if longest else '',
                  metric+'_long_spans':sum(len(g)>=20 for g in counts)})
        summary.append(row);details+=result
        print(row)
    write(out/'red-unaided-check.csv',summary)
    write(out/'red-unaided-places.csv',details)


if __name__=='__main__':assess(Path(sys.argv[1]))
