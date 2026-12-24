"""Ridge regression on words, in its kernel form, with exact predictions from fits that leave out any set of tablets."""
import ctypes as ct, math, os, subprocess, sys, tempfile
from array import array
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def library():
    out = Path(tempfile.gettempdir()) / f"tablet-dates-{os.getuid()}-{int((HERE / 'kernel.c').stat().st_mtime)}.so"
    if not out.exists():
        tmp = str(out) + f".{os.getpid()}"
        subprocess.run([os.environ.get("CC", "cc"), "-O3", "-ffast-math", "-shared", "-fPIC", "-o", tmp, str(HERE / "kernel.c"), "-lm"], check=True)
        os.replace(tmp, out)
    return ct.CDLL(str(out))


LIB = library()
D, F, N, L = (ct.POINTER(t) for t in (ct.c_double, ct.c_float, ct.c_int, ct.c_long))
def ptr(a, t): return ct.cast(a.buffer_info()[0], t)


class Words:
    """Which words are used, and their weights, learned from one set of counted tablets."""
    def __init__(self, bags, least=3):
        df = Counter(w for b in bags for w in b)
        self.index = {w: i for i, w in enumerate(sorted(w for w, n in df.items() if n >= least))}
        self.idf = [0.0] * len(self.index)
        for w, i in self.index.items():
            self.idf[i] = math.log((1 + len(bags)) / (1 + df[w]))

    def rows(self, bags):
        p, c, v = array("l", [0]), array("i"), array("f")
        for b in bags:
            row = sorted((self.index[w], (1 + math.log(n)) * self.idf[self.index[w]]) for w, n in b.items() if w in self.index)
            size = math.sqrt(sum(x * x for _, x in row)) or 1
            c.extend(i for i, _ in row); v.extend(x / size for _, x in row); p.append(len(c))
        return p, c, v


def gram(a, b, cols):
    na, nb = len(a[0]) - 1, len(b[0]) - 1
    out = array("d", bytes(8 * na * nb))
    LIB.gram(na, ptr(a[0], L), ptr(a[1], N), ptr(a[2], F), nb, ptr(b[0], L), ptr(b[1], N), ptr(b[2], F), cols, ptr(out, D))
    return out


class Ridge:
    """y = mean + words + block effect + noise. ridge and block are variances relative to the words."""
    def __init__(self, k, y, group, ridge, block):
        n = self.n = len(y)
        self.mean = sum(y) / n
        a = array("d", k)
        same = {}
        for i, g in enumerate(group): same.setdefault(g, []).append(i)
        for i in range(n):
            a[i * n + i] += ridge
            if block:
                for j in same[group[i]]: a[i * n + j] += block
        if LIB.invert(n, ptr(a, D)): raise ValueError("not positive definite")
        self.inv = a
        self.alpha = array("d", (math.fsum(a[i * n + j] * (y[j] - self.mean) for j in range(n)) for i in range(n)))

    def predict(self, k, leave):
        """One prediction, from kernel row k (an array of length n), without the training rows in leave."""
        s = array("i", sorted(leave)) or array("i", [0]); out, var = array("d", [0]), array("d", [0])
        if LIB.without(self.n, ptr(self.inv, D), 1, ptr(self.alpha, D), len(leave), ptr(s, N), 1, ptr(k, D), ptr(out, D), ptr(var, D)):
            raise ValueError("leave-out failed")
        return self.mean + out[0], var[0]
