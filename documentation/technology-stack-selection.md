# Technology Stack Selection

## Adopted architecture

The KOA project keeps Python for model training and inference, and uses a separate TypeScript frontend for the browser interface. The current application boundary is React/Vite → FastAPI → PyTorch/OpenCV and PostgreSQL.

| Area | Technology | Role and reason |
| --- | --- | --- |
| UI/UX design | Figma and FigJam | Design system, wireframes, prototypes, user-flow mapping. They are design tools, not programming languages. |
| Frontend | React.js + TypeScript | Reusable interface components and typed API/state handling. Vite builds the local browser application. |
| Styling and icons | Tailwind CSS, CSS, Lucide React | Responsive utility styling, project-specific visual rules, and consistent icons. |
| Backend | Python + FastAPI | JSON/multipart API, authentication, validation, and direct integration with Python inference. |
| Request validation | Pydantic | Typed request models and clear validation at API boundaries. |
| Image processing and ML | OpenCV, Pillow, PyTorch, torchvision, timm, Grad-CAM | Validate and preprocess radiographs, run the compatible checkpoint, and return explanation imagery. |
| Database | PostgreSQL + SQL | Relational persistence for account-scoped analysis batches and prediction summaries. |
| Database access and migrations | SQLAlchemy + Alembic | Typed ORM operations, transactions, and versioned schema changes. |
| Backend testing | pytest + HTTPX | Unit and API checks without a browser or real checkpoint. |
| Browser and accessibility testing | Playwright + axe-core | User-flow checks and automated accessibility rule checks. |
| Performance review | Lighthouse | Manual or CI review of browser performance and accessibility. |
| Collaboration and delivery | Git, GitHub, Docker, GitHub Actions | Source history, reproducible environments, and automated quality checks. |

## Why this fits the project

React and TypeScript keep UI concerns separate from Python model code. FastAPI remains Python, so image processing and PyTorch inference run in the same service without a second inference runtime. PostgreSQL supports consistent relational history records; SQLAlchemy and Alembic provide a maintainable data-access and migration layer.

The local Docker Compose configuration binds the application and database to loopback. Its sample PostgreSQL credentials are for local development only. A hosted service still needs approved access controls, secret management, network policy, backup and retention ownership, and a compatible model runtime.

## Learning order

1. HTML and CSS fundamentals.
2. JavaScript fundamentals, then TypeScript.
3. React components, state, and accessible forms.
4. Tailwind CSS and responsive layout.
5. Python and the existing image-processing workflow.
6. FastAPI and Pydantic request/response validation.
7. SQL, PostgreSQL, SQLAlchemy, and Alembic.
8. pytest, HTTPX, Playwright, and axe-core.
9. Git/GitHub, Docker, and deployment operations.

Figma work should precede large visual changes when a design file and design owner are available. The current implementation does not claim that a Figma project already exists.

## Source layout

- `frontend/`: React, TypeScript, Vite, Tailwind, Playwright, and axe-core.
- `backend/`: private FastAPI service and Python model adapter.
- `database/`: private SQLAlchemy models and Alembic migrations.
- `src/knee_oa_xai/`: research and model workflow.

The backend and database directories are separate private Git repositories. The root repository contains the public frontend, research code, deployment configuration, documentation, and selected inference checkpoint stored through Git LFS. Keep source datasets, `.env`, private database records, and generated outputs out of Git.
