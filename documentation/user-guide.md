# Local Research App User Guide

## Start and sign in

1. Start PostgreSQL and the local app with `START_APP.bat` on Windows, or follow the [development setup](development-environment-setup.md).
2. Open `http://127.0.0.1:5173` during local development.
3. Create a researcher account if registration is enabled, or sign in with the account supplied by the local administrator. Usernames are 3–32 lowercase letters, numbers, dots, underscores, or hyphens; passwords must be at least 8 characters.
4. Check the model status. A missing checkpoint path prevents prediction.

## Analyze authorized images

Choose up to 10 JPG or PNG knee radiographs, then select **Analyze images**. The app processes each file through the local FastAPI and Python model service. Review the predicted KL class, probability values, processed image, and Grad-CAM visualization. Remove a saved history entry with its **Delete** action; the app asks for confirmation.

The interface stores current results in browser memory. The configured database keeps prediction summaries such as timestamp, grade, probability values, model label, and inversion status, separated by account. Uploaded images and original filenames are not saved in history. Change your password from **Account settings**. Forgotten-password email recovery is not configured. The local research database is not automatically encrypted by the app; protect the computer account, database volume, and backups.

## Troubleshooting

| Problem | Check |
| --- | --- |
| Sign-in is not configured | Set `KOA_SESSION_SECRET` in `.env`; enable registration or configure a bootstrap account hash. |
| Cannot reach the page | Start Vite and FastAPI, and confirm `127.0.0.1:5173` and `127.0.0.1:8000` are available. |
| Database is unavailable | Run `docker compose up -d postgres`; check `/api/readyz` and the API process log. |
| Model is unavailable | Confirm `KOA_WEIGHTS` points to an authorized compatible checkpoint. Path availability does not prove it will load. |
| Prediction fails | Check the local PyTorch runtime, checkpoint compatibility, and API log. Use only safe, authorized research input. |
| Upload rejected | Use a readable JPG or PNG under 20 MiB and within model image dimension limits. |

This tool is for academic research only. A model estimate is not a diagnosis and must not guide care decisions.
