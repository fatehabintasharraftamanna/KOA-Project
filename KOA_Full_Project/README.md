# Knee OA grading project (thesis and paper code)

Explainable deep learning for Kellgren–Lawrence grading: 5 backbones × 5 losses, 35 training runs,
bootstrap statistics, quantitative XAI evaluation, demo app and results website.

## Folders
| Folder | Content |
|---|---|
| `src/knee_oa_xai/` | Experiment code: data, models, losses, training, `run_all.py`, `aggregate.py`, `xai.py`, integrity checks, unit tests |
| `results/` | Outputs of all 35 runs (metrics, histories, test predictions), tables, figures and XAI results (no `.pt` weights) |
| `analysis/` | `paper_extra_stats.py`: recomputes the extra numbers in the paper from `results/` |
| `app/` | **User app**: upload a knee X-ray in the browser, get the osteoarthritis probability, KL grade and a heatmap |
| `site/results.html` | Interactive results explorer (open in a browser) |
| `kaggle/` | Steps and original notebook for training on a GPU |
| `docs/` | Thesis v4 and the IEEE-format paper (anonymous and named versions) |

## Run in VS Code (Windows/Linux/Mac, Python 3.10+)
1. File → Open Folder → `KOA_Full_Project`.
2. Terminal: `python -m venv .venv`, activate it, then `pip install -r requirements.txt`.
3. Run and Debug panel (Ctrl+Shift+D), pick a configuration:
   - **2) Rebuild result tables** and **3) Extra paper statistics** work immediately, no GPU or weights needed.
   - **1) User app** needs `app/weights/best.pt` (the `best.pt` of `convnext_tiny__soft__s42` from Kaggle). Then open http://127.0.0.1:5000 .
4. Open `site/results.html` in a browser for the results explorer.

Training from scratch needs a GPU and the dataset, see `kaggle/KAGGLE_STEPS.md`.
Research prototype, not a medical device.

## User app (for non-programmers)
Put `best.pt` into `app/weights/`, then on Windows double-click `START_APP.bat` (first start installs the packages and can take several minutes). The browser page opens; drag a knee X-ray into it and press **Analyse X-ray**.
The page shows the probability of KL grade 2 or higher, the most likely grade (KL0–KL4) and a heatmap.
