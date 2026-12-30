"""Explainability experiments on the selected (or a named) model.
Methods: Grad-CAM, Grad-CAM++, Score-CAM, LIME.  Metrics: deletion / insertion AUC, weight-randomisation sanity check,
ROI IoU / pointing game (vs random & centre baselines, only if roi_sample.csv is filled), method agreement, correct-vs-wrong.
python xai.py --data <root> --out results [--per_grade 20] [--run <run_dir>]
"""
import argparse, json, os
import numpy as np, pandas as pd, torch, cv2
from scipy.stats import spearmanr
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from config import *
import data as D
from models import Net, ProbNet, target_layer, reshape_transform
import roi_tools

_trapz = getattr(np, "trapezoid", None) or np.trapz
dev = "cuda" if torch.cuda.is_available() else "cpu"
MEANT = torch.tensor(MEAN).view(1, 3, 1, 1); STDT = torch.tensor(STD).view(1, 3, 1, 1)


def to_tensor(g):  # g: (224,224) uint8 -> (1,3,224,224) normalised
    x = torch.from_numpy(g).float()[None, None] / 255.0
    return (x.repeat(1, 3, 1, 1) - MEANT) / STDT


def load_model(run, pretrained=False):
    r = json.load(open(os.path.join(run, "test_metrics.json"))); c = r["config"]
    net = Net(c["backbone"], c["loss"], r["K"], pretrained=False)
    net.load_state_dict(torch.load(os.path.join(run, "best.pt"), map_location="cpu"))
    return net.to(dev).eval(), c, r["K"]


def norm01(m):
    m = m - m.min(); return m / (m.max() + 1e-8)


def cam_maps(pnet, net, bb, x, cls):
    from pytorch_grad_cam import GradCAM, GradCAMPlusPlus, ScoreCAM
    from pytorch_grad_cam.utils.model_targets import ClassifierOutputTarget
    out = {}
    for name, M in [("gradcam", GradCAM), ("gradcampp", GradCAMPlusPlus), ("scorecam", ScoreCAM)]:
        cam = M(model=pnet, target_layers=[target_layer(net, bb)], reshape_transform=reshape_transform(bb))
        if name == "scorecam": cam.batch_size = 16
        out[name] = norm01(cam(input_tensor=x, targets=[ClassifierOutputTarget(cls)])[0]); cam.__exit__(None, None, None)
    return out


def lime_map(pnet, g, cls, n):
    from lime import lime_image
    def f(imgs):  # (N,H,W,3) uint8
        t = torch.from_numpy(imgs[..., 0].astype(np.uint8)).float()[:, None] / 255.0
        t = ((t.repeat(1, 3, 1, 1) - MEANT) / STDT).to(dev)
        with torch.no_grad(): return pnet(t).cpu().numpy()
    ex = lime_image.LimeImageExplainer(random_state=0).explain_instance(np.stack([g] * 3, -1), f, labels=(cls,), top_labels=None, num_samples=n, batch_size=64, hide_color=0)
    m = np.zeros(g.shape, np.float32)
    for seg, w in ex.local_exp[cls]: m[ex.segments == seg] = w
    return norm01(m)


@torch.no_grad()
def del_ins(pnet, x, sal, cls, steps=20):
    """Deletion / insertion AUC of P(cls). Pixels ordered by saliency (most important first)."""
    import torchvision.transforms.functional as TF
    order = np.argsort(-sal.ravel(), kind="stable"); n = len(order); fr = np.linspace(0, 1, steps + 1)
    blur = TF.gaussian_blur(x, kernel_size=31, sigma=10.0); zero = torch.zeros_like(x)  # zero == dataset-mean grey
    dels, inss = [], []
    for f in fr:
        mask = torch.zeros(n, device=x.device); mask[torch.from_numpy(order[:int(f * n)]).to(x.device)] = 1; mask = mask.view(1, 1, *sal.shape)
        dels.append(x * (1 - mask) + zero * mask); inss.append(blur * (1 - mask) + x * mask)
    p = pnet(torch.cat(dels + inss))[:, cls].cpu().numpy(); k = len(fr)
    return float(_trapz(p[:k], fr)), float(_trapz(p[k:], fr))


def topmask(sal, frac=0.2):
    return sal >= np.quantile(sal, 1 - frac)


def iou(a, b): return (a & b).sum() / max((a | b).sum(), 1)


def main(a):
    if a.run: run = a.run
    else:
        sel = json.load(open(os.path.join(a.out, "tables", "selected_model.json")))["selected"]
        run = os.path.join(a.out, "runs", a.task, f"{sel['backbone']}__{sel['loss']}__s{sel['seed']}")
    net, c, K = load_model(run); bb = c["backbone"]; pnet = ProbNet(net).to(dev).eval()
    xo = os.path.join(a.out, "xai"); os.makedirs(xo, exist_ok=True)
    df = D.scan(a.data).reset_index(drop=True); df["row"] = np.arange(len(df))
    inv = D.load_inverted(os.path.join(a.out, "inverted_manifest.csv"))
    arr = D.build_cache(df, os.path.join(a.out, "cache", "prep.npz"), inv)
    rois = roi_tools.load_rois(os.path.join(a.out, "roi_sample.csv"))
    te = df[df.split == "test"]
    sel_rows = []
    for gr, g in te.groupby("grade"):
        ann = g[g.path.isin(rois)]
        sel_rows.append(ann if len(ann) else g.sample(min(len(g), a.per_grade), random_state=0))
    sel = pd.concat(sel_rows)
    rng = np.random.RandomState(0); rows, store = [], {}
    for _, r in sel.iterrows():
        g = arr[r.row]; x = to_tensor(g).to(dev).requires_grad_(False)
        with torch.no_grad(): pr = pnet(x)[0].cpu().numpy()
        cls = int(pr.argmax()); m = cam_maps(pnet, net, bb, x, cls)
        if not a.no_lime: m["lime"] = lime_map(pnet, g, cls, a.lime_samples)
        store[r.path] = (g, m, cls, int(r.grade))
        roi = roi_tools.roi_mask(rois[r.path], cv2.imread(r.path, 0).shape) if r.path in rois else None
        names = list(m)
        for n_ in names:
            d, i = del_ins(pnet, x.detach(), m[n_], cls); row = dict(path=r.path, grade=int(r.grade), pred=cls, correct=int(cls == r.grade), method=n_, deletion_auc=d, insertion_auc=i)
            if roi is not None:
                tm = topmask(m[n_]); rm = np.zeros_like(roi); h, w = roi.shape; ys, xs = np.where(roi); bh, bw = ys.max() - ys.min() + 1, xs.max() - xs.min() + 1
                rr = [iou(tm, np.roll(np.roll(roi, rng.randint(h), 0), rng.randint(w), 1)) for _ in range(a.rand_roi)]
                cm = np.zeros_like(roi); cm[(h - bh) // 2:(h - bh) // 2 + bh, (w - bw) // 2:(w - bw) // 2 + bw] = True
                am = np.unravel_index(m[n_].argmax(), m[n_].shape)
                row.update(iou=iou(tm, roi), iou_random=float(np.mean(rr)), iou_centre=iou(tm, cm), point_hit=int(roi[am]), energy_in_roi=float(m[n_][roi].sum() / (m[n_].sum() + 1e-8)))
            rows.append(row)
        for i1 in range(len(names)):
            for j1 in range(i1 + 1, len(names)):
                rows.append(dict(path=r.path, grade=int(r.grade), pred=cls, correct=int(cls == r.grade), method=f"agree:{names[i1]}~{names[j1]}", agreement=float(spearmanr(m[names[i1]].ravel(), m[names[j1]].ravel())[0])))
        print("xai", len(store), "/", len(sel), flush=True)
    R = pd.DataFrame(rows); R.to_csv(os.path.join(xo, "xai_per_image.csv"), index=False)

    # sanity check: randomise weights (head only; whole network) and compare Grad-CAM maps with the trained one
    from pytorch_grad_cam import GradCAM
    from pytorch_grad_cam.utils.model_targets import ClassifierOutputTarget
    san = []
    for mode in ["head", "all"]:
        net2, _, _ = load_model(run); torch.manual_seed(0)
        mods = [net2.head] if mode == "head" else [m_ for m_ in net2.modules() if hasattr(m_, "reset_parameters")]
        for m_ in mods:
            for mm in ([m_] if mode == "all" else m_.modules()):
                if hasattr(mm, "reset_parameters"): mm.reset_parameters()
        p2 = ProbNet(net2).to(dev).eval()
        for pth, (g, m, cls, gr) in list(store.items())[:a.sanity_n]:
            cam = GradCAM(model=p2, target_layers=[target_layer(net2, bb)], reshape_transform=reshape_transform(bb))
            m2 = norm01(cam(input_tensor=to_tensor(g).to(dev), targets=[ClassifierOutputTarget(cls)])[0]); cam.__exit__(None, None, None)
            san.append(dict(randomised=mode, path=pth, spearman=float(spearmanr(m["gradcam"].ravel(), m2.ravel())[0])))
    S = pd.DataFrame(san); S.to_csv(os.path.join(xo, "sanity_gradcam.csv"), index=False)

    # summary tables
    mm = R[~R.method.str.startswith("agree")]; ag = R[R.method.str.startswith("agree")]
    T1 = mm.groupby("method")[["deletion_auc", "insertion_auc"] + [c_ for c_ in ["iou", "iou_random", "iou_centre", "point_hit", "energy_in_roi"] if c_ in mm]].agg(["mean", "std"]).round(4)
    T2 = ag.groupby("method").agreement.agg(["mean", "std"]).round(4)
    T3 = mm.groupby(["method", "correct"])[["deletion_auc", "insertion_auc"] + (["iou"] if "iou" in mm else [])].mean().round(4)
    T4 = mm.groupby(["method", "grade"])[["deletion_auc", "insertion_auc"] + (["iou"] if "iou" in mm else [])].mean().round(4)
    T5 = S.groupby("randomised").spearman.agg(["mean", "std"]).round(4)
    with open(os.path.join(xo, "xai_tables.md"), "w") as f:
        for t, T in [("Faithfulness / localisation per method (Tables 4.6.1, 4.7.1)", T1), ("Method agreement, Spearman (Table 4.6.3)", T2), ("Correct (1) vs wrong (0) predictions", T3), ("Per KL grade", T4), ("Weight-randomisation sanity check, Spearman vs trained Grad-CAM (Table 4.6.4; LOW = good)", T5)]:
            f.write(f"## {t}\n\n{T.to_markdown()}\n\n")
    print(open(os.path.join(xo, "xai_tables.md")).read())

    # gallery: 1 image per grade, all methods
    names = list(next(iter(store.values()))[1]); picks = {}
    for pth, (g, m, cls, gr) in store.items(): picks.setdefault(gr, pth)
    fig, ax = plt.subplots(len(picks), 1 + len(names), figsize=(2.4 * (1 + len(names)), 2.4 * len(picks)))
    ax = np.atleast_2d(ax)
    for i, gr in enumerate(sorted(picks)):
        g, m, cls, _ = store[picks[gr]]; ax[i, 0].imshow(g, cmap="gray"); ax[i, 0].set_title(f"KL{gr} (pred {cls})", fontsize=8)
        for j, n_ in enumerate(names):
            ax[i, j + 1].imshow(g, cmap="gray"); ax[i, j + 1].imshow(m[n_], cmap="jet", alpha=.45); ax[i, j + 1].set_title(n_, fontsize=8)
    for a_ in ax.ravel(): a_.axis("off")
    plt.tight_layout(); plt.savefig(os.path.join(xo, "xai_gallery.png"), dpi=200)


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--data", required=True); p.add_argument("--out", default="results"); p.add_argument("--task", default="5class")
    p.add_argument("--run", default=None); p.add_argument("--per_grade", type=int, default=20); p.add_argument("--lime_samples", type=int, default=500)
    p.add_argument("--no_lime", action="store_true"); p.add_argument("--rand_roi", type=int, default=20); p.add_argument("--sanity_n", type=int, default=30)
    main(p.parse_args())
