"""Compare two facsimiles, matching body text across changed framing.

Needs NumPy and opencv-python-headless 4.10.0.84. Each PDF must first be
rendered to PGM using the commands in the accompanying study.
"""
from pathlib import Path
from collections import Counter, defaultdict
import argparse
import csv
import io
import numpy as np
import cv2

cv2.setNumThreads(2)
HERE = Path(__file__).resolve().parent
SIFT = cv2.SIFT_create(nfeatures=850)
MATCH = cv2.BFMatcher(cv2.NORM_L2)


def describe(file):
    im = cv2.imread(str(file), cv2.IMREAD_GRAYSCALE)
    if im is None:
        raise ValueError(file)
    # Keep writing on both sides. Ignore watermarks, border and page labels.
    mask = np.zeros_like(im)
    h, w = im.shape
    mask[int(.091*h):int(.90*h), int(.09*w):int(.905*w)] = 255
    points, desc = SIFT.detectAndCompute(im, mask)
    xy = np.array([p.pt for p in points], np.float32).reshape(-1, 2)
    return (xy, desc, h)


def compare(A, B):
    x, dx, hx = A
    y, dy, hy = B
    null = (0, 0, 0, 0)
    if min(len(x), len(y)) < 6:
        return null
    pairs = [(p.queryIdx, p.trainIdx) for p, q in MATCH.knnMatch(dx, dy, k=2)
             if p.distance < .77 * q.distance]
    if len(pairs) < 5:
        return null
    a, b = np.asarray(pairs).T
    M, inlier = cv2.estimateAffinePartial2D(x[a], y[b], method=cv2.RANSAC,
                                           ransacReprojThreshold=5, maxIters=500)
    if M is None or abs(M[1, 0]) > .20 or not .45 < M[0, 0] < 2.3:
        return null
    good = inlier.ravel().astype(bool)
    # Count distinct positions, collapsing multiple orientations for a stroke.
    xi = np.unique(x[a[good]], axis=0)
    yi = np.unique(y[b[good]], axis=0)
    span = min(np.ptp(xi[:, 1])/hx, np.ptp(yi[:, 1])/hy)
    width = min(np.ptp(xi[:, 0])/hx, np.ptp(yi[:, 0])/hy)
    return (min(len(xi), len(yi)), round(100*span), round(100*width), len(pairs))


def passes(v):
    return v[0] >= 10 and v[1] >= 32 and v[2] >= 13


def search(path):
    a = {i: describe(path / f'a-{i:03}.pgm') for i in range(7, 246)}
    b = {j: describe(path / f'b-{j:03}.pgm') for j in range(1, 236)}
    d = {}
    # The two files differ by 12 images. Include a distant control for each.
    for i, ai in a.items():
        for j in sorted(set(range(max(1, i-13), min(236, i+3))) | {1+(i+109)%235}):
            d[i,j] = compare(ai, b[j])
    ia, ib = set(a), set(b)
    for (i,j), v in d.items():
        if passes(v):
            ia.discard(i)
            ib.discard(j)
    print('Unassigned before broader search', sorted(ia), sorted(ib), flush=True)
    for i in a:
        for j in b:
            if (i in ia or j in ib) and (i,j) not in d:
                d[i,j] = compare(a[i], b[j])
    return d, a, b


def report(d, a, b):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['standard_pdf', 'rescan_pdf', 'points', 'vertical_pct',
                     'horizontal_pct_of_height', 'ratio_candidates'])
    links = defaultdict(list)
    unmatched = set(b)
    for i in a:
        for j in b:
            if (i,j) in d and passes(d[i,j]):
                writer.writerow([i,j,*d[i,j]])
                links[j].append(i)
                unmatched.discard(j)
        if all(i not in v for v in links.values()):
            writer.writerow([i,'','','','',''])
    for j in sorted(unmatched):
        writer.writerow(['',j,'','','',''])
    counts = Counter(i-j for i,j in d if passes(d[i,j]))
    print('Tests', len(d), 'offsets', counts)
    print('Distant controls', sum(passes(d[i,1+(i+109)%235]) for i in a), '/', len(a))
    print('Unassigned standard', sorted(set(a) - {i for v in links.values() for i in v}))
    print('Unassigned rescan', sorted(unmatched))
    print('Same-scan comparison 14 vs 34', compare(a[14], a[34]))
    print('Same-scan controls 14 vs remaining',
          sum(passes(compare(a[14], a[i])) for i in a if i not in {14,34}), '/', len(a)-2)
    for j, v in links.items():
        if len(v) > 1:
            print('Multiple matches', j, v)
    return out.getvalue()


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('frames', type=Path)
    cli.add_argument('--create', action='store_true')
    args = cli.parse_args()
    rows = report(*search(args.frames))
    dest = HERE / 'scans.csv'
    if args.create:
        dest.write_text(rows, encoding='utf-8')
    else:
        # Minor numerical differences across OpenCV platforms are possible.
        project = lambda t: [r[:2] for r in csv.reader(io.StringIO(t))]
        if project(rows) != project(dest.read_text(encoding='utf-8')):
            raise ValueError('Page assignment differs')
        print('Page assignments match.')


if __name__ == '__main__':
    main()
