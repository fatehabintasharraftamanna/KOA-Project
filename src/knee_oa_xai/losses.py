"""Loss functions and ordinal decoding. K = number of grades."""
import torch, torch.nn as nn, torch.nn.functional as F
import numpy as np
from config import SIGMA


def pd2_matrix(K):
    i = torch.arange(K).float()
    return 2 * (i[:, None] - i[None, :]).abs() + 1          # w(m, i)


def class_probs(logits, head, K):
    """Return (B, K) class probabilities for any head."""
    if head == "softmax":
        return F.softmax(logits, 1)
    s = torch.sigmoid(logits)
    pg = torch.cumprod(s, 1) if head == "corn" else torch.cummin(s, 1).values   # P(y > k)
    p = torch.cat([1 - pg[:, :1], pg[:, :-1] - pg[:, 1:], pg[:, -1:]], 1).clamp_min(1e-8)
    return p / p.sum(1, keepdim=True)


def predict(logits, head, K):
    if head == "softmax":
        return logits.argmax(1)
    s = torch.sigmoid(logits)
    pg = torch.cumprod(s, 1) if head == "corn" else s
    return (pg > 0.5).sum(1)


def make_loss(name, K, class_w=None, device="cpu"):
    if name == "ce":
        return lambda lg, y: F.cross_entropy(lg, y)
    if name == "wce":
        w = torch.tensor(class_w, dtype=torch.float32, device=device)
        return lambda lg, y: F.cross_entropy(lg, y, weight=w)
    if name == "chen":
        Wm = pd2_matrix(K).to(device)
        def f(lg, y):
            p = F.softmax(lg, 1)
            off = 1.0 - F.one_hot(y, K).float()
            pen = -(off * Wm[y] * torch.log((1 - p).clamp_min(1e-7))).sum(1)
            return (F.cross_entropy(lg, y, reduction="none") + pen).mean()
        return f
    if name == "soft":
        idx = torch.arange(K, device=device).float()
        def f(lg, y):
            q = torch.exp(-((idx[None, :] - y[:, None].float()) ** 2) / (2 * SIGMA ** 2))
            q = q / q.sum(1, keepdim=True)
            return -(q * F.log_softmax(lg, 1)).sum(1).mean()
        return f
    if name == "coral":
        def f(lg, y):
            lv = (y[:, None] > torch.arange(K - 1, device=lg.device)[None, :]).float()
            return F.binary_cross_entropy_with_logits(lg, lv)
        return f
    if name == "corn":
        def f(lg, y):
            total, n = 0.0, 0
            for k in range(K - 1):
                m = y > (k - 1) if k > 0 else torch.ones_like(y, dtype=torch.bool)
                if m.sum() == 0:
                    continue
                tgt = (y[m] > k).float()
                total = total + F.binary_cross_entropy_with_logits(lg[m, k], tgt, reduction="sum")
                n += int(m.sum())
            return total / max(n, 1)
        return f
    raise ValueError(name)
