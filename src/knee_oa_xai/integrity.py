"""Dataset integrity report: counts, cross-split near-identical images, suspected inverted (negative) images, preview grid.
python integrity.py --data <root> --out results
"""
import argparse, json, os
import numpy as np, pandas as pd, cv2
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import data as D


def one(path):
    im = cv2.imread(path, cv2.IMREAD_GRAYSCALE)      # each file is read ONCE
    f = im.astype(np.float32) / 255.0
    h, w = f.shape; b = max(2, h // 10)
    border = np.concatenate([f[:b].ravel(), f[-b:].ravel(), f[:, :b].ravel(), f[:, -b:].ravel()]).mean()
    centre = f[h // 4:3 * h // 4, w // 4:3 * w // 4].mean()
    return cv2.resize(im, (32, 32), interpolation=cv2.INTER_AREA).astype(np.float32).ravel(), border, centre


def main(a):
    from concurrent.futures import ThreadPoolExecutor
    df = D.scan(a.data); os.makedirs(a.out, exist_ok=True)
    rep = {"counts": df.groupby(["split", "grade"]).size().unstack(fill_value=0).to_dict(), "total": int(len(df))}
    print("reading", len(df), "images (parallel) ...", flush=True)
    with ThreadPoolExecutor(16) as ex:
        res = list(ex.map(one, df.path))
    S = np.stack([r[0] for r in res]); df["border"] = [r[1] for r in res]; df["centre"] = [r[2] for r in res]
    Z = (S - S.mean(1, keepdims=True)) / (S.std(1, keepdims=True) + 1e-6)
    ti = np.where(df.split.values == "train")[0]; oi = np.where(df.split.values != "train")[0]
    rows, mx = [], np.zeros(len(oi))
    for s in range(0, len(oi), 256):
        C = Z[oi[s:s + 256]] @ Z[ti].T / Z.shape[1]
        mx[s:s + 256] = C.max(1); arg = C.argmax(1)
        for k in range(C.shape[0]):
            if C[k, arg[k]] >= a.corr: rows.append((df.path.iloc[ti[arg[k]]], df.path.iloc[oi[s + k]], float(C[k, arg[k]])))
    pd.DataFrame(rows, columns=["train_path", "other_path", "corr"]).to_csv(os.path.join(a.out, "near_identical_pairs.csv"), index=False)
    rep["val_test_images_with_near_identical_train_image"] = {f">={t}": int((mx >= t).sum()) for t in (0.98, 0.99, 0.995, 0.999)}
    df["gap"] = df.border - df.centre
    sus = df[df.gap > 0].sort_values("gap", ascending=False)
    sus[["path", "split", "grade", "border", "centre", "gap"]].to_csv(os.path.join(a.out, "inverted_suspects.csv"), index=False)
    rep["suspected_inverted(border>centre)"] = int(len(sus))
    json.dump(rep, open(os.path.join(a.out, "integrity_report.json"), "w"), indent=1, default=str)
    pick = pd.concat([sus.head(12), df[~df.path.isin(sus.path)].sample(12, random_state=0)])
    fig, ax = plt.subplots(4, 6, figsize=(12, 8))
    for k, (a_, (_, r)) in enumerate(zip(ax.ravel(), pick.iterrows())):
        a_.imshow(cv2.imread(r.path, 0), cmap="gray"); a_.axis("off"); a_.set_title(("SUSPECT " if k < len(sus.head(12)) else "normal ") + f"KL{r.grade}", fontsize=8)
    plt.tight_layout(); plt.savefig(os.path.join(a.out, "inverted_grid.png"), dpi=120)
    print(json.dumps(rep, indent=1, default=str))


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--data", required=True); p.add_argument("--out", default="results")
    p.add_argument("--corr", type=float, default=0.995, help="correlation threshold for near-identical images")
    main(p.parse_args())
