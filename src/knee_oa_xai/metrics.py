"""Metrics for ordinal KL grading (numpy / sklearn / scipy only)."""
import numpy as np
from sklearn.metrics import f1_score, matthews_corrcoef


def confusion(y, p, K):
    y = np.asarray(y, int); p = np.asarray(p, int)
    cm = np.zeros((K, K), dtype=np.int64)
    np.add.at(cm, (y, p), 1)
    return cm


def qwk_from_cm(cm):
    K = cm.shape[0]; n = cm.sum()
    if n == 0:
        return 0.0
    O = cm / n
    E = np.outer(cm.sum(1), cm.sum(0)) / (n * n)
    i, j = np.indices((K, K))
    w = (i - j) ** 2 / float((K - 1) ** 2)
    den = (w * E).sum()
    return float(1 - (w * O).sum() / den) if den > 0 else 0.0


def qwk(y, p, K):
    return qwk_from_cm(confusion(y, p, K))


def per_class_recall(y, p, K):
    cm = confusion(y, p, K)
    s = cm.sum(1)
    return np.where(s > 0, np.diag(cm) / np.maximum(s, 1), 0.0)


def all_metrics(y, p, K):
    y = np.asarray(y, int); p = np.asarray(p, int)
    cm = confusion(y, p, K)
    err = np.abs(y - p)
    wrong = err > 0
    prec = np.diag(cm) / np.maximum(cm.sum(0), 1)
    rec = np.diag(cm) / np.maximum(cm.sum(1), 1)
    return {
        "n": int(len(y)),
        "accuracy": float((y == p).mean()),
        "qwk": qwk_from_cm(cm),
        "mae": float(err.mean()),
        "macro_f1": float(f1_score(y, p, labels=list(range(K)), average="macro", zero_division=0)),
        "macro_precision": float(prec.mean()),
        "macro_recall": float(rec.mean()),
        "mcc": float(matthews_corrcoef(y, p)) if len(set(y)) > 1 or len(set(p)) > 1 else 0.0,
        "one_off_error_share": float((err == 1).sum() / wrong.sum()) if wrong.sum() else 0.0,
        "per_class_recall": [float(v) for v in rec],
        "majority_baseline": float(np.bincount(y, minlength=K).max() / len(y)),
        "confusion": cm.tolist(),
    }


METRIC_FNS = {
    "accuracy": lambda y, p, K: float((y == p).mean()),
    "qwk": lambda y, p, K: qwk(y, p, K),
    "mae": lambda y, p, K: float(np.abs(y - p).mean()),
    "macro_f1": lambda y, p, K: float(f1_score(y, p, labels=list(range(K)), average="macro", zero_division=0)),
}


def bootstrap_ci(y, p, K, metric="accuracy", n_boot=2000, seed=0, alpha=0.05):
    y = np.asarray(y, int); p = np.asarray(p, int)
    fn = METRIC_FNS[metric]; rng = np.random.default_rng(seed)
    vals = np.empty(n_boot)
    for b in range(n_boot):
        idx = rng.integers(0, len(y), len(y))
        vals[b] = fn(y[idx], p[idx], K)
    return float(np.quantile(vals, alpha / 2)), float(np.quantile(vals, 1 - alpha / 2))


def paired_bootstrap(y, p1, p2, K, metric="qwk", n_boot=2000, seed=0, alpha=0.05):
    """CI of metric(p1) - metric(p2) using the same resampled indices."""
    y = np.asarray(y, int); p1 = np.asarray(p1, int); p2 = np.asarray(p2, int)
    fn = METRIC_FNS[metric]; rng = np.random.default_rng(seed)
    d = np.empty(n_boot)
    for b in range(n_boot):
        idx = rng.integers(0, len(y), len(y))
        d[b] = fn(y[idx], p1[idx], K) - fn(y[idx], p2[idx], K)
    lo, hi = np.quantile(d, [alpha / 2, 1 - alpha / 2])
    return float(fn(y, p1, K) - fn(y, p2, K)), float(lo), float(hi)


def mcnemar(y, p1, p2):
    from scipy.stats import chi2
    y = np.asarray(y); c1 = np.asarray(p1) == y; c2 = np.asarray(p2) == y
    b = int((c1 & ~c2).sum()); c = int((~c1 & c2).sum())
    if b + c == 0:
        return 0.0, 1.0
    stat = (abs(b - c) - 1) ** 2 / (b + c)
    return float(stat), float(chi2.sf(stat, 1))
