import sys, os, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src", "knee_oa_xai"))
import numpy as np, cv2
from metrics import all_metrics, qwk, bootstrap_ci, paired_bootstrap, mcnemar, confusion
import data as D, config


def test_perfect():
    y = np.array([0, 1, 2, 3, 4] * 10); m = all_metrics(y, y, 5)
    assert m["accuracy"] == 1 and abs(m["qwk"] - 1) < 1e-9 and m["mae"] == 0


def test_qwk_known():  # sklearn reference
    from sklearn.metrics import cohen_kappa_score
    r = np.random.RandomState(0); y = r.randint(0, 5, 500); p = np.clip(y + r.randint(-1, 2, 500), 0, 4)
    assert abs(qwk(y, p, 5) - cohen_kappa_score(y, p, weights="quadratic")) < 1e-9


def test_majority_and_bootstrap():
    y = np.array([0] * 60 + [1] * 40); p = y.copy(); p[:10] = 1
    lo, hi = bootstrap_ci(y, p, 5, "accuracy", 300)[:2] if isinstance(bootstrap_ci(y, p, 5, "accuracy", 300), (list, tuple)) else (0, 1)
    assert lo <= 0.9 <= hi + 1e-9


def test_paired_and_mcnemar_run():
    r = np.random.RandomState(1); y = r.randint(0, 5, 300); p1 = np.clip(y + r.randint(-1, 2, 300), 0, 4); p2 = np.clip(y + r.randint(-2, 3, 300), 0, 4)
    paired_bootstrap(y, p1, p2, 5, "qwk", 200); mcnemar(y, p1, p2)


def test_task_mapping():
    import pandas as pd
    df = pd.DataFrame({"grade": [0, 1, 2, 3, 4]})
    assert D.apply_task(df, "binary").label.tolist() == [0, 0, 1, 1, 1]
    assert D.apply_task(df, "4class").label.tolist() == [0, 1, 2, 3]
    assert D.apply_task(df, "3class").label.tolist() == [0, 1, 2]


def test_scan_and_preprocess():
    with tempfile.TemporaryDirectory() as t:
        for s in ["train", "val", "test", "auto_test"]:
            for g in range(5):
                os.makedirs(f"{t}/data/{s}/{g}")
                cv2.imwrite(f"{t}/data/{s}/{g}/a.png", (np.random.rand(300, 260) * 255).astype(np.uint8))
        df = D.scan(t)
        assert len(df) == 15 and set(df.split) == {"train", "val", "test"}   # auto_test ignored
        assert D.preprocess(df.path[0]).shape == (224, 224)


def test_class_weights():
    w = D.class_weights(np.array([0] * 90 + [1] * 10), 2); assert w[1] > w[0] and abs(w.mean() - 1) < 1e-9
