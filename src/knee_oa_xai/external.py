"""External validation: evaluate the selected model on ANOTHER knee X-ray dataset with KL labels (never used in training).
python external.py --ext <root of other dataset, same <split>/<0..4> layout, or a single folder with 0..4 subfolders> --out results
Reports accuracy / QWK / MAE / macro-F1 / confusion matrix. Expect a drop - report it honestly (domain shift).
"""
import argparse, json, os
import numpy as np, pandas as pd, torch
from torch.utils.data import DataLoader
from config import *
import data as D
from metrics import all_metrics
from train import run_eval
from xai import load_model


def scan_any(root):
    try:
        return D.scan(root).assign(split="ext")
    except Exception:
        rows = []
        for g in sorted(os.listdir(root)):
            if g.isdigit() and int(g) <= 4:
                rows += [(os.path.join(root, g, f), "ext", int(g)) for f in sorted(os.listdir(os.path.join(root, g))) if f.lower().endswith(D.EXTS)]
        return pd.DataFrame(rows, columns=["path", "split", "grade"])


def main(a):
    sel = json.load(open(os.path.join(a.out, "tables", "selected_model.json")))["selected"]
    run = os.path.join(a.out, "runs", "5class", f"{sel['backbone']}__{sel['loss']}__s{sel['seed']}")
    net, c, K = load_model(run); dev = "cuda" if torch.cuda.is_available() else "cpu"
    df = scan_any(a.ext).reset_index(drop=True)
    arr = np.stack([D.preprocess(p) for p in df.path])
    dl = DataLoader(D.KneeDS(arr, df.grade.values, train=False), batch_size=64, num_workers=2)
    y, p, pr = run_eval(net, dl, dev, net.head_type, K)
    res = all_metrics(y, p, K); res["n"] = int(len(y)); res["model"] = sel
    os.makedirs(os.path.join(a.out, "external"), exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "external", "external_metrics.json"), "w"), indent=1); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    q = argparse.ArgumentParser(); q.add_argument("--ext", required=True); q.add_argument("--out", default="results"); main(q.parse_args())
