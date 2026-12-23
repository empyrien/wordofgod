"""Create the research plate from the independent position ledger, no external resources."""
from pathlib import Path
import csv
from html import escape
import argparse

HERE=Path(__file__).resolve().parent


def make(records):
    rows=list(records)
    assert len(rows)==28 and sum(int(x["same"]) for x in rows)==14
    assert all((x["same"]=="1")== (x["your1"]==x["your2"]) for x in rows)
    assert int(rows[-1]["running"])==1000
    els=['<svg xmlns="http://www.w3.org/2000/svg" width="708" height="1208" viewBox="0 0 708 1208" role="img" aria-labelledby="title desc">',
         '<title id="title">The fourteen words that stay in place</title>',
         '<desc id="desc">Both series of the prayer have twenty-eight grammatical pairs. Only matching Arabic second-person forms in the same row contribute the number assigned to that row. In Eastern abjad order the fourteen numbers add to one thousand. A following table lists the entire comparison.</desc>',
         '<style>text{font-family:Helvetica,Arial,sans-serif;font-variant-numeric:tabular-nums}'
         '.paper{fill:#fcfbf8}.ink{fill:#192b38}.sea{fill:#075755}.light{fill:#52616c}.rule{fill:#c9d1d0}.hit{fill:#deefeb}'
         '.accent{fill:#86501d}.ar{font-family:Geeza Pro,Noto Naskh Arabic,Amiri,Arial,serif}'
         '.serif{font-family:Georgia,Times New Roman,serif}'
         '@media(prefers-color-scheme: dark){.paper{fill:#121c21}.ink{fill:#ebf0f1}.sea{fill:#a0e9df}.hit{fill:#143738}'
         '.light{fill:#b7c7ca}.accent{fill:#f0c083}.rule{fill:#43555d}}</style>',
         '<rect width="708" height="1208" class="paper"/>']

    def add(x,y,s,size,style="ink",align="start",bold=400):
        els.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" font-weight="{bold}" class="{style}">{escape(str(s))}</text>')

    def band(x,y,w,h,style):
        els.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="{style}"/>')

    add(24,32,"THE BÁB    /    PRAYER OF THE WĀW    /    ¶192",13,"accent","start",600)
    add(24,74,"Fourteen words stay in place",35,"ink serif")
    add(24,106,"Only matching words contribute the value of their position in abjad order.",17,"light")
    add(24,131,"The joining “and” is set aside in the second list.",17,"light")
    band(24,150,660,1,"rule")
    for x,s,align in [(49,"Slot","middle"),(166,"Comparison","middle"),(338,"Request","middle"),(462,"Letter","middle"),
                      (561,"Add","end"),(662,"Sum","end")]:
        add(x,177,s,16,"light",align,500)
    for i,r in enumerate(rows):
        y=202+32*i
        hit=r["same"]=="1"
        ink="sea" if hit else "light"
        if hit:
            band(24,y-15,660,32,"hit")
            band(24,y-15,3,32,"sea")
        add(49,y+7,i+1,17,ink,"middle")
        add(166,y+7,r["your1"],22,ink+" ar","middle")
        add(253,y+6,"=" if hit else "≠",19,ink,"middle")
        add(338,y+7,r["your2"],22,ink+" ar","middle")
        add(462,y+7,r["letter"],22,ink+" ar","middle")
        add(561,y+7,("+"+r["value"]) if hit else "—",18,ink,"end",600 if hit else 400)
        add(662,y+7,f'{int(r["running"]):,}',18,ink,"end")
    band(24,1093,660,1,"rule")
    add(24,1136,"21 + 19 + 260 + 700",31,"sea serif")
    add(668,1136,"= 1,000",35,"sea serif","end",600)
    add(24,1166,"Keeping “and” leaves one match. The ordinary alphabet gives 3,733 without “and”.",16,"light")
    add(24,1190,"Observed after comparison. No instruction to make this sum has been identified.",16,"light")
    return "\n".join(els+["</svg>"])+"\n"


if __name__=="__main__":
    arg=argparse.ArgumentParser()
    arg.add_argument("folder",type=Path,nargs="?",default=HERE)
    arg.add_argument("--check",action="store_true")
    args=arg.parse_args()
    with (args.folder/"same-sums.csv").open(encoding="utf8") as f:
        graphic=make(csv.DictReader(f))
    target=args.folder/"same.svg"
    if args.check:
        assert graphic==target.read_text(encoding="utf8")
    else:
        target.write_text(graphic,encoding="utf8")
