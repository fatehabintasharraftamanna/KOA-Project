"""Recomputes the extra statistics reported in the paper from results/ (no dataset, no GPU needed)."""
import json, os, numpy as np, pandas as pd
from sklearn.metrics import cohen_kappa_score
ROOT = os.path.join(os.path.dirname(__file__), "..", "results", "runs", "5class")
BB = ["resnet50", "densenet121", "efficientnet_b3", "convnext_tiny", "swin_t"]; LS = ["ce", "wce", "chen", "coral", "soft"]
def load(b, l, s):
    d = f"{ROOT}/{b}__{l}__s{s}"; return json.load(open(d + "/test_metrics.json")), pd.read_csv(d + "/test_predictions.csv")
qwk = lambda y, p: cohen_kappa_score(y, p, weights="quadratic")
best = {b: max(LS, key=lambda l: load(b, l, 42)[0]["val"]["qwk"]) for b in BB}
print("Best loss per backbone (validation QWK):", best)
for b in BB:
    t = np.array([[load(b, best[b], s)[0]["test"][k] for k in ("qwk", "accuracy", "mae")] for s in (42, 1337, 2026)])
    m, sd = t.mean(0), t.std(0, ddof=1)
    print(f"{b:16s} QWK {m[0]:.3f}±{sd[0]:.3f}  Acc {100*m[1]:.1f}±{100*sd[1]:.1f}  MAE {m[2]:.3f}±{sd[2]:.3f}")
_, A = load("convnext_tiny", best["convnext_tiny"], 42); y = A["y"].values; pa = A["pred"].values; n = len(y)
rng = np.random.default_rng(5); idx = [rng.integers(0, n, n) for _ in range(1000)]
print("Paired bootstrap, QWK(ConvNeXt) - QWK(other), seed 42:")
for b in BB:
    if b == "convnext_tiny": continue
    pb = load(b, best[b], 42)[1]["pred"].values; d = [qwk(y[i], pa[i]) - qwk(y[i], pb[i]) for i in idx]
    print(f"  vs {b:16s} {qwk(y,pa)-qwk(y,pb):+.3f} [{np.percentile(d,2.5):+.3f}, {np.percentile(d,97.5):+.3f}]")
Q = np.array([[load(b, l, 42)[0]["test"]["qwk"] for l in LS] for b in BB]); g = Q.mean()
ssb = 5 * ((Q.mean(1) - g) ** 2).sum(); ssl = 5 * ((Q.mean(0) - g) ** 2).sum(); sst = ((Q - g) ** 2).sum()
print(f"Variance of test QWK: backbone {100*ssb/sst:.0f}%, loss {100*ssl/sst:.0f}%, residual {100*(sst-ssb-ssl)/sst:.0f}%")
yb, pbn = (y >= 2).astype(int), (pa >= 2).astype(int)
print(f"Derived KL<2 vs >=2: acc {100*(yb==pbn).mean():.1f}%, sens {100*pbn[yb==1].mean():.1f}%, spec {100*(1-pbn[yb==0].mean()):.1f}%")
