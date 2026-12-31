"""Train ONE configuration (backbone x loss x seed x task) and write val/test metrics + predictions.
Example:  python train.py --data /kaggle/input/.../ --backbone resnet50 --loss ce --seed 42
"""
import argparse, json, os, time, math, random
import numpy as np, pandas as pd, torch
from torch.utils.data import DataLoader
from config import *
import data as D
from losses import make_loss, predict, class_probs
from models import Net
from metrics import all_metrics


def set_seed(s):
    random.seed(s); np.random.seed(s); torch.manual_seed(s); torch.cuda.manual_seed_all(s)


@torch.no_grad()
def run_eval(net, loader, device, head, K):
    net.eval(); ys, ps, pr = [], [], []
    for x, y in loader:
        x = x.to(device, non_blocking=True)
        with torch.autocast(device_type="cuda", enabled=device == "cuda"):
            lg = net(x)
        lg = lg.float()
        ps.append(predict(lg, head, K).cpu().numpy()); pr.append(class_probs(lg, head, K).cpu().numpy()); ys.append(y.numpy())
    return np.concatenate(ys), np.concatenate(ps), np.concatenate(pr)


def main(a):
    device = "cuda" if torch.cuda.is_available() else "cpu"
    K = num_classes(a.task)
    out = os.path.join(a.out, "runs", a.task, f"{a.backbone}__{a.loss}__s{a.seed}")
    if os.path.exists(os.path.join(out, "test_metrics.json")) and not a.force:
        print("skip (done):", out); return
    os.makedirs(out, exist_ok=True); set_seed(a.seed)

    df = D.scan(a.data)
    inv = D.load_inverted(os.path.join(a.out, "inverted_manifest.csv"))
    arr = D.build_cache(df, os.path.join(a.out, "cache", "prep.npz"), inv, clahe=not a.no_clahe)
    df = df.reset_index(drop=True); df["row"] = np.arange(len(df))
    if a.limit:                                         # quick smoke test
        df = df.groupby("split", group_keys=False).apply(lambda g: g.sample(min(len(g), a.limit), random_state=0))
    dft = D.apply_task(df, a.task)
    parts = {s: dft[dft.split == s] for s in ["train", "val", "test"]}
    ds = {s: D.KneeDS(arr[p.row.values], p.label.values, train=(s == "train")) for s, p in parts.items()}
    cw = D.class_weights(parts["train"].label.values, K)

    kw = dict(num_workers=a.workers, pin_memory=device == "cuda")
    tl = DataLoader(ds["train"], batch_size=BATCH, shuffle=True, drop_last=True, **kw)
    vl = DataLoader(ds["val"], batch_size=64, **kw); el = DataLoader(ds["test"], batch_size=64, **kw)

    net = Net(a.backbone, a.loss, K, pretrained=not a.no_pretrained).to(device)
    lossf = make_loss(a.loss, K, cw, device)
    lr = LR.get(a.backbone, DEFAULT_LR)
    if a.loss == "coral":
        hp = [p for n, p in net.named_parameters() if n.startswith(("head", "coral_bias"))]
        bp = [p for n, p in net.named_parameters() if not n.startswith(("head", "coral_bias"))]
        opt = torch.optim.AdamW([{"params": bp, "lr": lr, "weight_decay": WD}, {"params": hp, "lr": lr * 10, "weight_decay": 0.0}])
    else:
        opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=WD)
    steps = a.epochs * len(tl); warm = len(tl)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: (s + 1) / warm if s < warm else 0.5 * (1 + math.cos(math.pi * (s - warm) / max(1, steps - warm))))
    scaler = torch.amp.GradScaler("cuda", enabled=device == "cuda")

    best, bad, hist = (-9, -9), 0, []
    t0 = time.time()
    for ep in range(a.epochs):
        net.train(); tot = 0.0
        for x, y in tl:
            x, y = x.to(device, non_blocking=True), y.to(device, non_blocking=True)
            with torch.autocast(device_type="cuda", enabled=device == "cuda"):
                lg = net(x)
            loss = lossf(lg.float(), y)
            opt.zero_grad(set_to_none=True); scaler.scale(loss).backward()
            scaler.unscale_(opt); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            scaler.step(opt); scaler.update(); sched.step(); tot += loss.item()
        yv, pv, _ = run_eval(net, vl, device, net.head_type, K)
        m = all_metrics(yv, pv, K)
        hist.append({"epoch": ep + 1, "train_loss": tot / len(tl), "val_qwk": m["qwk"], "val_acc": m["accuracy"], "val_macro_f1": m["macro_f1"]})
        print(f"[{a.backbone}/{a.loss}/s{a.seed}] ep{ep+1} loss {tot/len(tl):.4f} val QWK {m['qwk']:.4f} acc {m['accuracy']:.4f} ({time.time()-t0:.0f}s)", flush=True)
        key = (m["qwk"], m["accuracy"])
        if key > best:
            best, bad = key, 0; torch.save(net.state_dict(), os.path.join(out, "best.pt"))
        else:
            bad += 1
            if bad >= PATIENCE:
                break
    net.load_state_dict(torch.load(os.path.join(out, "best.pt"), map_location=device))
    yv, pv, _ = run_eval(net, vl, device, net.head_type, K)
    yt, pt, prt = run_eval(net, el, device, net.head_type, K)   # test set evaluated ONCE, after selection
    res = {"config": vars(a), "K": K, "lr": lr, "epochs_run": len(hist), "val": all_metrics(yv, pv, K), "test": all_metrics(yt, pt, K),
           "seconds": time.time() - t0}
    pd.DataFrame(hist).to_csv(os.path.join(out, "history.csv"), index=False)
    pr = pd.DataFrame(prt, columns=[f"p{k}" for k in range(K)])
    pr.insert(0, "y", yt); pr.insert(1, "pred", pt); pr.insert(0, "path", parts["test"].path.values)
    pr.to_csv(os.path.join(out, "test_predictions.csv"), index=False)
    json.dump(res, open(os.path.join(out, "test_metrics.json"), "w"), indent=1)
    print("TEST", {k: round(v, 4) for k, v in res["test"].items() if isinstance(v, float)})


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", required=True); p.add_argument("--out", default="results")
    p.add_argument("--backbone", default="resnet50", choices=list(BACKBONES)); p.add_argument("--loss", default="ce", choices=list(HEAD_OF_LOSS))
    p.add_argument("--task", default="5class", choices=list(TASKS)); p.add_argument("--seed", type=int, default=42)
    p.add_argument("--epochs", type=int, default=EPOCHS); p.add_argument("--workers", type=int, default=2)
    p.add_argument("--limit", type=int, default=0, help="max images per split (smoke test)")
    p.add_argument("--no_clahe", action="store_true"); p.add_argument("--no_pretrained", action="store_true"); p.add_argument("--force", action="store_true")
    main(p.parse_args())
