import json
import random
import statistics as st
from collections import defaultdict

rs = [json.loads(l) for l in open("outputs/benchmark_judged.jsonl", encoding="utf-8") if l.strip()]
quality, claims = defaultdict(dict), defaultdict(dict)
for r in rs:
    k = (r["topic_id"], r["repeat"])
    quality[k][r["variant"]] = r["quality"]
    claims[k][r["variant"]] = r["unverified_claims"]

def paired(metric, a, b):
    d = [m[a] - m[b] for m in metric.values() if a in m and b in m]
    random.seed(0)
    boots = sorted(st.mean(random.choices(d, k=len(d))) for _ in range(5000))
    return len(d), st.mean(d), boots[125], boots[4874], sum(x > 0 for x in d), sum(x < 0 for x in d)

for a, b in [("linear", "baseline"), ("feedback", "baseline"), ("feedback", "linear"),
 ("grounded", "feedback"), ("grounded", "baseline")]:
    for name, m in [("quality", quality), ("unverified", claims)]:
        n, mean, lo, hi, up, down = paired(m, a, b)
        print(f"{a} - {b} | {name}: diff {mean:+.2f}, 95% CI [{lo:+.2f}, {hi:+.2f}], n={n}, higher in {up}, lower in {down}")