# Knee OA severity grading with explainable deep learning — experiment code

Reproduces every experiment of the thesis (Chapter 3 method, Chapter 4 results).

## What it does
| Script | Purpose |
|---|---|
| `integrity.py` | dataset counts, cross-split near-duplicates (dHash), suspected inverted images + preview grid |
| `train.py` | one run = backbone × loss × seed (preprocess: percentile clip + CLAHE + 224², AdamW, cosine, AMP, early stopping on **validation QWK**; test set evaluated once) |
| `run_all.py` | stage 1: 5 backbones × 5 losses (seed 42); stage 2: best loss per backbone (by *validation* QWK) × 2 more seeds. Resumable |
| `aggregate.py` | tables (CSV + Markdown), confusion matrices, 95 % bootstrap CI, paired bootstrap + McNemar vs best CE model |
| `xai.py` | Grad-CAM / Grad-CAM++ / Score-CAM / LIME, deletion & insertion AUC, weight-randomisation sanity check, method agreement, ROI IoU / pointing game vs random & centre baselines |
| `roi_tools.py` | make / annotate the 100-image (20 per grade) joint-space ROI sample |
| `external.py` | external validation on another dataset |

Backbones: ResNet-50, DenseNet-121, EfficientNet-B3, ConvNeXt-Tiny, Swin-T. Losses: CE, weighted CE, Chen ordinal (PD-2), CORAL, Gaussian soft-label (CORN also available).

## Dataset layout expected
```
<root>/train/{0,1,2,3,4}/*.png     <root>/val/...      <root>/test/...
```
Official benchmark: 8,260 images, 5,778 / 826 / 1,656. An extra `auto_test` folder (Kaggle 9,786 release) is ignored on purpose.

## Run on Kaggle (recommended, free GPU)
1. Kaggle → New Notebook → upload `run_on_kaggle.ipynb` (File → Import). Accelerator **GPU**, Internet **ON**.
2. *Add Input* → your knee-OA dataset, and upload this whole folder as a Kaggle dataset (or unzip it into `/kaggle/working/knee_oa_xai`).
3. Run the cells in order. Do the **smoke test** first. Re-run after any session timeout; finished runs are skipped.
4. Last cell creates `results.zip` → download and send it back.

Time estimate (T4/P100): ~10–25 min per run at 30 epochs; stage 1 = 25 runs, stage 2 = 10 runs. Stage 1 may need 2–3 Kaggle sessions — that is fine (resumable). If you are short of time, run fewer epochs (`--epochs 20`) or fewer backbones (`--backbones resnet50 convnext_tiny swin_t`) and **tell us**, so the thesis text matches what was really run.

## Local / Colab
```
pip install -r requirements.txt
python integrity.py --data DATA --out results
python run_all.py   --data DATA --out results --stage 1
python run_all.py   --data DATA --out results --stage 2
python aggregate.py --out results
python roi_tools.py sample --data DATA --out results      # then: python roi_tools.py annotate --out results  (needs a screen)
python xai.py       --data DATA --out results
```
Tests for the torch-free parts: `pytest tests`.

## Honesty rules (important for the thesis)
* Model selection uses the **validation** set only; the test set is evaluated once per run.
* Report whatever comes out — including the cases where the ordinal loss does not beat CE.
* Numbers in the thesis must come from `results/tables/*` and `results/xai/*`, never typed from memory.
* The inverted-image fix is applied **only** if you copy `inverted_suspects.csv` to `inverted_manifest.csv` after visually checking the grid.
