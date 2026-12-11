"""Draw the fourteen decimal numbers from the audited arithmetic."""
import json
from pathlib import Path

here = Path(__file__).resolve().parent
data = json.loads((here/"counts.json").read_text(encoding="utf8"))
ink, green, gold = "#233e3b", "#166355", "#ae621b"
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="780" height="616" viewBox="0 0 780 616" role="img" aria-labelledby="title desc">',
       '<title id="title">Fourteen stages of alif</title>',
       '<desc id="desc">The numbers from ten to eleven hundred and eleven written using only ones and zeros. The first seven have twelve ones and eight zeros. The last seven have nineteen ones and nine zeros.</desc>',
       '<rect width="780" height="616" rx="16" fill="#f9f6ec"/>',
       '<path d="M390 34V470 M36 75H744 M36 437H744" stroke="#cfc8b6" fill="none"/>']


def label(x, y, text, size, color=ink, weight=400, align="middle", font="Arial, sans-serif"):
    svg.append(f'<text x="{x}" y="{y}" font-family="{font}" font-weight="{weight}" font-size="{size}" fill="{color}" text-anchor="{align}">{text}</text>')


for i, caption in enumerate(["First seven", "Second seven"]):
    cx = 204 + 372*i
    label(cx, 53, caption, 30, font="Georgia, serif")
    for j, obj in enumerate(data["stages"][7*i:7*i+7]):
        y = 112+j*48
        digits = str(obj["number"])
        label(cx-32, y+9, digits, 28, align="end", font="Menlo, monospace")
        for k, d in enumerate(reversed(digits)):
            x = cx+134-k*36
            if d=="1":
                svg.append(f'<path d="M{x} {y-12}v24" stroke="{green}" stroke-width="6" stroke-linecap="round"/>')
            else:
                svg.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{gold}"/>')
    counts = data["seven_then_seven"][i]
    label(cx-14, 479, f'{counts["ones"]} ones', 25, green, 600, "end")
    label(cx+14, 479, f'{counts["zeros"]} zeros', 25, gold, 600, "start")
svg.append('<rect y="514" width="780" height="102" rx="14" fill="#1d433e"/>')
label(390, 578, '31 ones  +  17 zeros  =  48 places', 37, "#fffaf0", font="Georgia, serif")
svg.append('</svg>')
(here/"stages.svg").write_text("\n".join(svg)+"\n",encoding="utf8")
