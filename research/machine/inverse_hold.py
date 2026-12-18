"""All 19 possible figure omissions with neither base nor change locations fixed."""

from inverse import pairs, solve
import json
from pathlib import Path

for src in ("ocean", "pi"):
    out = {}
    for r in range(1, 20):
        print(src, r, flush=True)
        out[r] = solve(pairs(src, omit=r))
    Path(f"inverse-hold-{src}.json").write_text(json.dumps(out, indent=1) + "\n")
