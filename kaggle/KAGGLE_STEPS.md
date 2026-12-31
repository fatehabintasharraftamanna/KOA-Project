# Training on Kaggle (GPU T4, as used for the paper)
Training and XAI need a GPU and the dataset, so they were run in a Kaggle notebook. Add the dataset
"Knee Osteoarthritis Dataset with Severity" and upload `src/knee_oa_xai` as a dataset or copy it to /kaggle/working.

```python
%cd /kaggle/working/knee_oa_xai
!pip -q install timm grad-cam lime tabulate scikit-image opencv-python-headless
DATA = "/kaggle/input/datasets/shashwatwork/knee-osteoarthritis-dataset-with-severity"
OUT  = "/kaggle/working/results"
```
Then run in this order (see `run_on_kaggle_original.ipynb` for the original cells, including the integrity and
inverted-image step that must run before training):
1. `!python integrity.py ...`  (find inverted images, writes `inverted_manifest.csv`)
2. `!python run_all.py --data {DATA} --out {OUT} --stage 1 --epochs 30`   (25 configurations, seed 42)
3. `!python run_all.py --data {DATA} --out {OUT} --stage 2 --epochs 30`   (best loss per backbone, seeds 1337, 2026)
4. `!python aggregate.py --out {OUT}`
5. `!python xai.py --data {DATA} --out {OUT} --per_grade 20`

The code in `src/knee_oa_xai` is the version that produced the reported results (it includes the corrected
Chen loss and CORAL initialisation). Training logs and metrics of all 35 runs are in `results/`.
The demo model at `app/weights/best.pt` is tracked with Git LFS. Run-specific training checkpoints are
not included with the recorded result tables; download or reproduce them separately if needed.
