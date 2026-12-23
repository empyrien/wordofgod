"""Reproduce candidate prompts for the visual census. This cannot count words.

python3 -B research/opus-pentacle/locate.py .work/plates/reference.pdf
Requires numpy 2.3.5, Pillow 13.0.0 and pypdf 6.21.4. The measurements,
training coordinates and hand flags are in local CSVs. No recognition model
is used. A partial letter shape can rank higher than a complete word.
"""
from hashlib import sha256
from io import BytesIO
from math import hypot
from pathlib import Path
import csv
import logging
import sys

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from PIL import Image
from pypdf import PdfReader

from geometry import edges, margin, polygons
from paper import SOURCE

BASE = Path(__file__).resolve().parent
IMAGE = "e5b02c70bb28915c9772f23bb6c1d9ffda1c6a677f184edff4cad91bc28f6ce5"


def photograph(file):
    if sha256(file.read_bytes()).hexdigest() != SOURCE:
        raise ValueError("Different PDF")
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    raw = PdfReader(file).pages[1].images[0].data
    if sha256(raw).hexdigest() != IMAGE:
        raise ValueError("Different embedded image")
    img = Image.open(BytesIO(raw))
    if img.size != (1655, 2475):
        raise ValueError("Check scale")
    return img


def box(x, k):
    for _ in range(k):
        for axis in (0, 1):
            x = (np.roll(x, 1, axis=axis) + 2*x + np.roll(x, -1, axis=axis))/4
    return x


def locations(shape):
    mask = np.zeros(shape, np.uint8)
    for j, pts in enumerate(polygons().values(), 1):
        xx, yy = zip(*pts)
        x1, x2 = max(int(min(xx)-20), 0), min(shape[1], int(max(xx)+21))
        y1, y2 = max(int(min(yy)-20), 0), min(shape[0], int(max(yy)+21))
        y, x = np.ogrid[y1:y2, x1:x2]
        valid = np.ones((y2-y1, x2-x1), bool)
        for a, b in edges(pts):
            dx, dy = b[0] - a[0], b[1] - a[1]
            valid &= (dx*(y-a[1])-dy*(x-a[0])) >= -12*hypot(dx,dy)
        mask[y1:y2,x1:x2][valid] = j
    return np.where(mask>0)


def normalized(x):
    x = x.astype('float32')
    x -= x.mean(axis=1, keepdims=True)
    x /= np.linalg.norm(x, axis=1, keepdims=True)+0.05
    return x


def peaks(image, templates):
    gray = np.asarray(image.convert('L')).astype(float)
    amt = np.clip((192-gray)/120,0.,1.).astype('float32')
    src = box(amt,2)-box(amt,25)
    pool = sliding_window_view(np.pad(src,((10,10),(12,24))),(20,36))[:,:,::2,::2]
    kernel = normalized(np.stack([pool[y,x].ravel() for _,x,y in templates]))
    ys,xs = locations(src.shape)
    out = np.zeros(src.shape,'float32')
    who = np.zeros(src.shape,'int32')
    for a in range(0,len(xs),15000):
        x,y = xs[a:a+15000],ys[a:a+15000]
        m = normalized(pool[y,x].reshape((len(x),-1)))
        z = m@kernel.T
        ix = np.argmax(z,axis=1)
        out[y,x] = z[np.arange(len(x)),ix]
        who[y,x] = ix
    y,x = np.where(out>0.32)
    taken = np.zeros(src.shape,bool)
    pts = list(polygons().values())
    counts = [0]*6
    for ii in np.argsort(-out[y,x]):
        i,j = int(x[ii]),int(y[ii])
        if taken[j,i]:
            continue
        taken[max(0,j-8):j+9,max(0,i-14):i+15] = True
        d = [margin((i,j),p) for p in pts]
        k = max(range(6),key=lambda a:d[a])
        counts[k] += 1
        yield [f"{k+1}_{counts[k]}",i,j,f"{out[j,i]:.4f}",templates[who[j,i]][0],k+1,f"{d[k]:.1f}"]


def table(filename):
    with (BASE/filename).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


if __name__=="__main__":
    train = [(r["id"],int(r["x"]),int(r["y"])) for r in table("models.csv")]
    raw = photograph(Path(sys.argv[1]))
    fields = "id x y score template area margin".split()
    if "--csv" in sys.argv:
        writer = csv.writer(sys.stdout,lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(peaks(raw,train))
    else:
        # Compare coordinates, not ranks, to allow small numerical differences.
        confirmed = {(r["x"],r["y"]):r for r in table("screen.csv")}
        n = 0
        for row in peaks(raw,train):
            n += 1
            t = confirmed.pop((str(row[1]),str(row[2])),None)
            if t and abs(float(t['score'])-float(row[3])) > .00011:
                raise ValueError(f"Check location {t['id']}")
        if confirmed:
            raise ValueError(f"Locations not repeated: {list(confirmed)}")
        print(f"{len(train)} sample shapes, {n} candidate patches, all recorded marks located")
