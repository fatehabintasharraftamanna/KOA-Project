"""ROI helpers for the localisation analysis (thesis section 4.7).
  python roi_tools.py sample   --data <root> --out results [--per_grade 20]   -> results/roi_sample.csv (empty x,y,w,h)
  python roi_tools.py annotate --out results                                   -> interactive (needs a screen: run on your own PC)
Annotate = draw ONE box around the joint space (the gap between femur and tibia) per image, press ENTER/SPACE to confirm, c to skip.
Box coordinates are in ORIGINAL image pixels. Anyone (e.g. a clinician / supervisor) can also fill x,y,w,h in the CSV by hand.
"""
import argparse, os
import numpy as np, pandas as pd, cv2
import data as D


def sample(a):
    df = D.scan(a.data); df = df[df.split == "test"]
    rows = [g.sample(min(len(g), a.per_grade), random_state=0) for _, g in df.groupby("grade")]
    s = pd.concat(rows)[["path", "grade"]].copy()
    for c in "xywh": s[c] = np.nan
    os.makedirs(a.out, exist_ok=True); s.to_csv(os.path.join(a.out, "roi_sample.csv"), index=False); print(len(s), "images ->", os.path.join(a.out, "roi_sample.csv"))


def annotate(a):
    fn = os.path.join(a.out, "roi_sample.csv"); s = pd.read_csv(fn)
    for i, r in s.iterrows():
        if not np.isnan(r.x): continue
        im = cv2.imread(r.path)
        sc = 900 / max(im.shape[:2]); v = cv2.resize(im, None, fx=sc, fy=sc)
        x, y, w, h = cv2.selectROI(f"joint space  KL{r.grade}  ({i+1}/{len(s)})", v, False)
        cv2.destroyAllWindows()
        if w > 0 and h > 0:
            s.loc[i, ["x", "y", "w", "h"]] = [x / sc, y / sc, w / sc, h / sc]
            s.to_csv(fn, index=False)
    print("saved", fn)


def load_rois(path):
    """dict: image path -> (x, y, w, h) in original pixels (only annotated rows)."""
    if not path or not os.path.exists(path): return {}
    s = pd.read_csv(path).dropna(subset=["x", "y", "w", "h"])
    return {r.path: (r.x, r.y, r.w, r.h) for r in s.itertuples()}


def roi_mask(box, orig_hw, size=224):
    x, y, w, h = box; H, W = orig_hw; m = np.zeros((size, size), bool)
    x0, x1 = int(round(x * size / W)), int(round((x + w) * size / W)); y0, y1 = int(round(y * size / H)), int(round((y + h) * size / H))
    m[max(y0, 0):max(y1, y0 + 1), max(x0, 0):max(x1, x0 + 1)] = True
    return m


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("cmd", choices=["sample", "annotate"]); p.add_argument("--data"); p.add_argument("--out", default="results"); p.add_argument("--per_grade", type=int, default=20)
    a = p.parse_args(); (sample if a.cmd == "sample" else annotate)(a)
