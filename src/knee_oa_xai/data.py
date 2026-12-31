"""Data loading: folder scan, preprocessing (percentile clip + CLAHE + resize), cache, datasets."""
import os, glob, random
import numpy as np
import pandas as pd
import cv2
from config import *

EXTS = (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff")
SPLIT_ALIASES = {"train": "train", "val": "val", "valid": "val", "validation": "val", "test": "test"}
IGNORE_DIRS = {"auto_test"}   # extra folder in the 9,786-image Kaggle release; NOT part of the 8,260 benchmark


def find_root(root):
    """Find the directory that directly contains train/val/test (searches up to 3 levels)."""
    cands = [root]
    for d in range(3):
        nxt = []
        for c in cands:
            if any(os.path.isdir(os.path.join(c, s)) for s in SPLIT_ALIASES):
                return c
            nxt += [os.path.join(c, x) for x in os.listdir(c) if os.path.isdir(os.path.join(c, x))]
        cands = nxt
    raise FileNotFoundError(f"No train/val/test folders found under {root}")


def scan(root):
    """Return DataFrame(path, split, grade). Expects root/<split>/<grade 0..4>/image."""
    root = find_root(root)
    rows = []
    for sdir in sorted(os.listdir(root)):
        if sdir.lower() in IGNORE_DIRS or sdir.lower() not in SPLIT_ALIASES:
            continue
        split = SPLIT_ALIASES[sdir.lower()]
        for gdir in sorted(os.listdir(os.path.join(root, sdir))):
            if not gdir.isdigit() or int(gdir) > 4:
                continue
            for f in sorted(os.listdir(os.path.join(root, sdir, gdir))):
                if f.lower().endswith(EXTS):
                    rows.append((os.path.join(root, sdir, gdir, f), split, int(gdir)))
    df = pd.DataFrame(rows, columns=["path", "split", "grade"])
    if df.empty:
        raise RuntimeError("No images found. Check the folder layout: <root>/<train|val|test>/<0..4>/*.png")
    return df


def load_inverted(path):
    if path and os.path.exists(path):
        return set(pd.read_csv(path)["path"].tolist())
    return set()


def preprocess(path, size=IMG, clahe=True, invert=False):
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise IOError(path)
    if invert:
        img = 255 - img
    lo, hi = np.percentile(img, (1, 99))
    img = np.clip((img.astype(np.float32) - lo) / max(hi - lo, 1e-6), 0, 1)
    img = (img * 255).astype(np.uint8)
    if clahe:
        img = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8)).apply(img)
    return cv2.resize(img, (size, size), interpolation=cv2.INTER_AREA)


def build_cache(df, cache_path, inverted=frozenset(), clahe=True):
    if os.path.exists(cache_path):
        z = np.load(cache_path, allow_pickle=True)
        if list(z["paths"]) == list(df["path"]):
            return z["arr"]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex:
        arr = np.stack(list(ex.map(lambda p: preprocess(p, clahe=clahe, invert=(p in inverted)), df["path"])))
    os.makedirs(os.path.dirname(cache_path) or ".", exist_ok=True)
    np.savez_compressed(cache_path, arr=arr, paths=np.array(df["path"]))
    return arr


def apply_task(df, task):
    m = TASKS[task]
    df = df[df["grade"].isin(m.keys())].copy()
    df["label"] = df["grade"].map(m)
    return df


class KneeDS:
    """torch Dataset (torch imported lazily so that data.py can be imported without torch)."""
    def __new__(cls, *a, **k):
        import torch
        from torch.utils.data import Dataset

        class _DS(Dataset):
            def __init__(self, arr, labels, train=False):
                from torchvision.transforms import v2
                self.arr, self.labels, self.train = arr, np.asarray(labels), train
                self.aff = v2.RandomAffine(degrees=10, translate=(0.05, 0.05), scale=(0.9, 1.1))
                self.mean = torch.tensor(MEAN).view(3, 1, 1); self.std = torch.tensor(STD).view(3, 1, 1)

            def __len__(self):
                return len(self.arr)

            def __getitem__(self, i):
                x = torch.from_numpy(self.arr[i])[None]
                if self.train:
                    x = self.aff(x)
                x = x.float() / 255.0
                if self.train:
                    c = random.uniform(0.85, 1.15); b = random.uniform(-0.15, 0.15)
                    x = ((x - 0.5) * c + 0.5 + b).clamp(0, 1)
                x = (x.repeat(3, 1, 1) - self.mean) / self.std
                return x, int(self.labels[i])
        return _DS(*a, **k)


def class_weights(labels, K):
    cnt = np.bincount(labels, minlength=K).astype(float)
    w = cnt.sum() / (K * np.maximum(cnt, 1))
    return w / w.mean()
