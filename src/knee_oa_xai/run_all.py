"""Run the experiment grid.
Stage 1: every backbone x loss with one seed (42).   Stage 2: for each backbone, its best loss (by VALIDATION QWK) with the other seeds.
Resumable: finished runs are skipped.
"""
import argparse, subprocess, sys, json, glob, os
from config import *


def run(a, bb, loss, seed, task):
    cmd = [sys.executable, "train.py", "--data", a.data, "--out", a.out, "--backbone", bb, "--loss", loss, "--seed", str(seed),
           "--task", task, "--epochs", str(a.epochs), "--workers", str(a.workers)]
    if a.limit: cmd += ["--limit", str(a.limit)]
    if a.no_pretrained: cmd += ["--no_pretrained"]
    subprocess.run(cmd, check=True)


def best_loss(out, task, bb):
    best = None
    for f in glob.glob(os.path.join(out, "runs", task, f"{bb}__*__s{SEEDS[0]}", "test_metrics.json")):
        r = json.load(open(f)); k = (r["val"]["qwk"], r["val"]["accuracy"])
        if best is None or k > best[0]: best = (k, r["config"]["loss"])
    return best[1] if best else None


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", required=True); p.add_argument("--out", default="results")
    p.add_argument("--stage", type=int, default=1, choices=[1, 2]); p.add_argument("--task", default="5class")
    p.add_argument("--backbones", nargs="+", default=list(BACKBONES)); p.add_argument("--losses", nargs="+", default=LOSSES)
    p.add_argument("--epochs", type=int, default=EPOCHS); p.add_argument("--workers", type=int, default=2)
    p.add_argument("--limit", type=int, default=0); p.add_argument("--no_pretrained", action="store_true")
    a = p.parse_args()
    if a.stage == 1:
        for bb in a.backbones:
            for ls in a.losses:
                run(a, bb, ls, SEEDS[0], a.task)
    else:
        for bb in a.backbones:
            bl = best_loss(a.out, a.task, bb)
            if bl is None: print("no stage-1 result for", bb); continue
            for s in SEEDS[1:]:
                run(a, bb, bl, s, a.task)
