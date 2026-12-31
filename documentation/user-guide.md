# User Guide

## What this application does

The optional local Knee OA Analyzer accepts knee X-ray images, runs the configured research model, and displays five KL-grade probabilities, the predicted grade, and a Grad-CAM heatmap. It is an academic research prototype, **not a medical device or diagnosis**. Do not use its output to make treatment or clinical decisions.

## Before you start

You need:

1. A Windows, macOS, or Linux computer with a compatible Python environment. Windows setup steps are in the [installation guide](development-environment-setup.md).
2. Access to the private `backend/` and `database/` repositories cloned beside the public project repository. The public repository alone does not include the app service or database implementation.
3. A local `.env` with the researcher account and session secret configured.
4. An authorized checkpoint compatible with the app's ConvNeXt-Tiny, five-grade model. Model weights are not provided publicly.
5. A functioning PyTorch runtime. The current project test machine installed PyTorch, but its Windows import is blocked by a missing `libomp140.x86_64.dll`; real prediction will not work until the runtime is fixed.

## Start the app and sign in

1. Complete the local setup and environment configuration in the [installation guide](development-environment-setup.md).
2. Start `START_APP.bat` on Windows, or run the platform-specific command in the installation guide.
3. Open `http://127.0.0.1:5000` on the same computer.
4. Sign in with the local researcher username and password you configured in `.env`. There is no public sign-up or password recovery.
5. Check the model-ready status before selecting images. If it says the model is unavailable, check the authorized checkpoint path and PyTorch runtime first.

Keep the service on the local computer. The current app is not approved for public or clinical use.

## Analyze images

1. Select up to 10 JPG or PNG images using **Choose images**, or drop them into the upload area.
2. Review the thumbnails. Remove files you do not want to analyze.
3. Choose **Analyze images** and wait. The app processes the selected images one at a time and reports progress and per-file errors.
4. Review the results table. Choose **View details** to see the processed X-ray, Grad-CAM view, heatmap opacity control, each KL probability, and the KL2-or-higher probability.
5. Use the browser's print action to print or save the current in-memory results as PDF.

The grade is the model's highest-probability KL0–KL4 class. The five probabilities describe model output, not certainty about a patient's condition. Grad-CAM highlights regions that influence this model; it does not establish a lesion, anatomy, or clinical explanation.

## Local history and privacy

Completed batches appear in **Analysis history**. **Refresh history** reloads saved summary records. **Delete** removes the selected batch and its prediction rows after confirmation. History is scoped to the configured researcher account.

The backend temporarily receives each image for processing and removes its temporary file when the request finishes. It saves prediction summaries in local SQLite, but does not save image bytes or the original uploaded filename in history. Browser previews and current result images remain in browser memory until you clear/close the page or sign out. The local SQLite database is not encrypted by the app; protect the computer account and the database storage.

## Sign out

Choose **Sign out** in the page header. This clears the session and the page's current in-memory files and results. It does not delete history; use the history **Delete** action for that.

## Troubleshooting

| Message or symptom | What to check |
| --- | --- |
| Sign-in setup is required | Set `KOA_APP_USERNAME`, a Werkzeug password hash in `KOA_APP_PASSWORD_HASH`, and a random `KOA_SESSION_SECRET` in the private `.env`. Never paste the secret into a public file. |
| Model is unavailable | Confirm `KOA_WEIGHTS` points to an authorized checkpoint. `/status` checks file presence; it does not prove architecture compatibility. |
| PyTorch fails with a Windows DLL error | Install a platform-matched PyTorch build and required runtime. In the current Windows environment, `libomp140.x86_64.dll` is missing; check the [PyTorch install selector](https://pytorch.org/get-started/locally/) and resolve that runtime before prediction. |
| File rejected | Use a readable JPG/PNG image within the server's 20 MiB request limit. The server also validates decoded image format and dimensions when the real inference adapter is available. |
| Cannot reach the server | Start `backend/server.py` or `START_APP.bat` and confirm `127.0.0.1:5000` is available. |
| History cannot load or save | Confirm private `database/` code is present and `KOA_DATABASE_PATH` points to a writable local path. Do not put the live database in Git. |
| Port 5000 is in use | Stop the other local process or follow a reviewed server configuration change; the current dev server port is fixed. |

For request paths and response details, see [API Integration](api-integration.md). For backend setup and route permissions, see [Backend Development](backend-development.md). For a prepared, not-yet-deployed hosting plan, see [Deployment and Hosting](deployment-hosting.md).
