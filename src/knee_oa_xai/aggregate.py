"""Collect run results -> tables (CSV + Markdown) and confusion-matrix figures for the thesis (Chapter 4)."""
import argparse, glob, json, os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from config import *
from metrics import bootstrap_ci, paired_bootstrap, mcnemar


def load_runs(out, task):
    rows = []
    for f in sorted(glob.glob(os.path.join(out, "runs", task, "*", "test_metrics.json"))):
        r = json.load(open(f)); c = r["config"]
        rows.append(dict(backbone=c["backbone"], loss=c["loss"], seed=c["seed"], dir=os.path.dirname(f),
                         val_qwk=r["val"]["qwk"], val_acc=r["val"]["accuracy"],
                         **{f"test_{k}": r["test"][k] for k in ["accuracy", "qwk", "mae", "macro_f1", "mcc", "one_off_error_share"]},
                         **{f"recall_KL{i}": v for i, v in enumerate(r["test"]["per_class_recall"])},
                         majority=r["test"]["majority_baseline"], K=r["K"]))
    return pd.DataFrame(rows)


def ms(x):
    return f"{np.mean(x):.4f} ± {np.std(x):.4f}" if len(x) > 1 else f"{np.mean(x):.4f}"


def cm_fig(cm, title, fn, K):
    cm = np.array(cm); R = cm / cm.sum(1, keepdims=True)
    fig, ax = plt.subplots(figsize=(3.9, 3.5)); ax.imshow(R, cmap="Blues", vmin=0, vmax=1)
    for i in range(K):
        for j in range(K):
            ax.text(j, i, f"{R[i,j]*100:.0f}%\n({cm[i,j]})", ha="center", va="center", fontsize=7, color="white" if R[i, j] > .55 else "black")
    ax.set_xticks(range(K)); ax.set_yticks(range(K)); ax.set_xlabel("Predicted KL grade"); ax.set_ylabel("True KL grade"); ax.set_title(title, fontsize=9)
    plt.tight_layout(); plt.savefig(fn, dpi=250); plt.close()


def main(a):
    df = load_runs(a.out, a.task)
    if df.empty: raise SystemExit("no finished runs found")
    K = int(df.K.iloc[0]); tab = os.path.join(a.out, "tables"); fig = os.path.join(a.out, "figures"); os.makedirs(tab, exist_ok=True); os.makedirs(fig, exist_ok=True)
    md = []
    # Table 4.4.1: backbone x loss (seed 42)
    s1 = df[df.seed == SEEDS[0]].sort_values(["backbone", "loss"])
    s1.to_csv(os.path.join(tab, "ablation_seed42.csv"), index=False)
    md.append("## Table 4.4.1  Backbone x loss (seed 42; test set)\n\n" + s1[["backbone", "loss", "val_qwk", "test_accuracy", "test_qwk", "test_mae", "test_macro_f1"]].round(4).to_markdown(index=False))
    # best loss per backbone by VALIDATION QWK, all seeds
    best_rows, summ = {}, []
    for bb, g in s1.groupby("backbone"):
        b = g.sort_values(["val_qwk", "val_acc"], ascending=False).iloc[0]
        best_rows[bb] = b.loss
        gg = df[(df.backbone == bb) & (df.loss == b.loss)]
        d = dict(backbone=bb, selected_loss=b.loss, n_seeds=len(gg), majority=gg.majority.iloc[0])
        for k in ["test_accuracy", "test_qwk", "test_mae", "test_macro_f1", "test_mcc", "test_one_off_error_share"] + [f"recall_KL{i}" for i in range(K)]:
            d[k] = ms(gg[k].values)
        summ.append(d)
    S = pd.DataFrame(summ); S.to_csv(os.path.join(tab, "best_per_backbone.csv"), index=False)
    md.append("## Tables 4.4.2.x / 4.4.3  Best loss per backbone (validation QWK); mean ± std over seeds\n\n" + S.to_markdown(index=False))
    # overall best (by validation QWK) -> bootstrap CI, paired test vs. best CE model
    top = s1.sort_values(["val_qwk", "val_acc"], ascending=False).iloc[0]
    pr = pd.read_csv(os.path.join(top.dir, "test_predictions.csv"))
    ci = {m: bootstrap_ci(pr.y.values, pr.pred.values, K, m, a.boot) for m in ["accuracy", "qwk", "mae", "macro_f1"]}
    info = {"selected": dict(backbone=top.backbone, loss=top.loss, seed=int(top.seed)), "ci95": ci}
    ce = s1[s1.loss == "ce"]
    if len(ce):
        c = ce.sort_values(["val_qwk"], ascending=False).iloc[0]; pc = pd.read_csv(os.path.join(c.dir, "test_predictions.csv"))
        if len(pc) == len(pr):
            info["vs_best_ce"] = dict(ce_model=f"{c.backbone}/{c.loss}",
                                      paired_bootstrap_qwk=paired_bootstrap(pr.y.values, pr.pred.values, pc.pred.values, K, "qwk", a.boot),
                                      paired_bootstrap_acc=paired_bootstrap(pr.y.values, pr.pred.values, pc.pred.values, K, "accuracy", a.boot),
                                      mcnemar=mcnemar(pr.y.values, pr.pred.values, pc.pred.values))
    json.dump(info, open(os.path.join(tab, "selected_model.json"), "w"), indent=1)
    md.append("## Selected model (best validation QWK) with 95% bootstrap CI\n\n```json\n" + json.dumps(info, indent=1) + "\n```")
    # confusion matrices (seed 42 of each backbone's best loss) + selected model
    for bb, ls in best_rows.items():
        r = json.load(open(os.path.join(a.out, "runs", a.task, f"{bb}__{ls}__s{SEEDS[0]}", "test_metrics.json")))
        cm_fig(r["test"]["confusion"], f"{bb} + {ls}", os.path.join(fig, f"cm_{bb}.png"), K)
    cm_fig(json.load(open(os.path.join(top.dir, "test_metrics.json")))["test"]["confusion"], f"Selected: {top.backbone} + {top.loss}", os.path.join(fig, "cm_selected.png"), K)
    open(os.path.join(tab, "thesis_tables.md"), "w").write("\n\n".join(md))
    print("\n\n".join(md))


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--out", default="results"); p.add_argument("--task", default="5class"); p.add_argument("--boot", type=int, default=2000)
    main(p.parse_args())
