# Technology Stack Selection Report

## 1. Purpose and decision status

This report records the technologies already present in the Knee OA research project and evaluates the alternatives requested for frontend, backend, and database. It separates **current implementation** from **recommended future choices**. Listing a candidate here does not mean it has been installed or adopted in the codebase.

The selection is based on the project’s primary workload: Python-based image preprocessing, PyTorch model training and inference, explainability, and a small local research demonstration. The present app is deliberately local, with one configured researcher account and private SQLite prediction summaries; it has no multi-user identity store.

## 2. Executive decision

| Layer | Current implementation | Recommendation for this project | Decision |
| --- | --- | --- | --- |
| Research and ML | Python 3.11–3.13 recommended, PyTorch, torchvision, timm, NumPy, pandas, scikit-learn, SciPy, OpenCV, scikit-image, Matplotlib, pytorch-grad-cam, LIME | Keep the Python research stack. | Retain; this is the core project workflow. See the development environment guide for setup and compatibility notes. |
| Frontend | Static HTML, CSS, and browser JavaScript served by Flask | Keep the current frontend for the local research demo. Choose React if the UI grows into reusable multi-screen workflows; use Next.js only if routing, server rendering, or a larger web product becomes a real requirement. | No framework migration in the current scope. React and Next.js are evaluated options, not current dependencies. |
| Backend/API | Python Flask with local auth, batch/history routes, `/status`, and `/predict`; inference adapter calls the local model | Keep Flask as the inference API so Python can call the existing PyTorch model directly. Django is the strongest of the listed alternatives if a larger application with account management and admin is approved. Node.js is better reserved for a JavaScript-first service that calls Python inference over a defined boundary. Laravel would require a separate PHP stack. | Retain Flask for current local use; no framework migration now. |
| Database | SQLite local prediction-summary history with SQL migrations and parameterized query functions | SQLite fits one local researcher and requires no separate database service. For approved hosted multi-user use, consider PostgreSQL first for related records, constraints, transactions, and flexible JSON fields. MySQL may fit an institutional standard; MongoDB is not preferred for these relationships. | SQLite implemented for local history; PostgreSQL remains conditional for hosted deployment. |
| API format | Same-origin Flask routes; multipart upload and JSON response | Keep the small current API. If a separate frontend or external client is introduced, document and version a JSON API contract, validate uploads on the server, and keep model inference behind the Python service. | Incremental API hardening before any public hosting. |
| Versioning and artifacts | Git/GitHub, Markdown, Word documents; large data/checkpoints/results excluded from current tree | Continue source/document versioning in Git; store authorized datasets and large artifacts in approved research storage with provenance and access controls. | Retain. |

## 3. Evaluation criteria

1. **Fit with the ML code:** Can the web layer call the existing PyTorch inference code without duplicating the model stack?
2. **Scope and operating burden:** Does it suit a local academic prototype without adding a separate database service, frontend build system, or hosting service that the project does not need?
3. **Maintainability:** Can the current team follow a clear boundary between UI, API, model code, and saved research artifacts?
4. **Data integrity:** If persistence is later needed, can the storage system represent linked users, model versions, prediction metadata, and audit records consistently?
5. **Migration cost:** Does the benefit justify rewriting working code and increasing dependencies?

## 4. Frontend options

| Option | Strengths for this project | Trade-offs | Assessment |
| --- | --- | --- | --- |
| Existing static HTML/CSS/JavaScript | No build step; simple local launch; already supports image selection, progress, results, explanations, and printing. | UI state and interactions live in one page; adding many workflows may become harder to maintain. | Best fit for the current local demo. |
| React | Reusable components and explicit UI state can help when the application expands to multiple screens or complex interactions. | Adds Node/npm tooling, a build pipeline, and a separate frontend maintenance surface. | Reasonable future UI choice if complexity justifies it. |
| Next.js (React framework) | Adds routing and server/client rendering features for a larger web application. | More framework and deployment complexity than a localhost-only upload page needs; server-side rendering does not improve the Python model itself. | Defer until a multi-page hosted product is approved. |

**Selected now:** retain static HTML/CSS/JavaScript. **Conditional next step:** use React for a substantial component/state expansion. Consider Next.js only where server-rendered or multi-route web product requirements are confirmed. React and Next.js are related but distinct choices; selecting both as separate frontend stacks would be redundant.

## 5. Backend options

| Option | Fit and strengths | Trade-offs | Assessment |
| --- | --- | --- | --- |
| Existing Flask | Small Python API already serves the app and invokes the PyTorch inference adapter in-process. | Current server is a local prototype; upload validation, checkpoint compatibility checks, API tests, and production operations need more work before any hosting. | Selected for the present scope. |
| Django | Python framework with ORM and built-in facilities suited to a larger data-backed web application. Stays in the same language as the ML system. | Greater framework structure and migration work than the current three-route service requires. | Best listed replacement if user accounts, admin workflows, and durable relational data become approved requirements. |
| Node.js | JavaScript runtime with non-blocking I/O; can serve a React/Next.js frontend and other network-oriented API work. | PyTorch inference remains Python. A Node backend would need a separate Python inference service or a model-runtime port, increasing deployment and failure points. | Do not replace Flask just to match a JavaScript frontend. Consider only with a clear service boundary and JavaScript operations need. |
| Laravel | Mature PHP application framework with routing, database abstractions, and web-app conventions. | Adds PHP and a separate service stack without a project-specific advantage for the current Python model workflow. | Not recommended for this project’s current architecture. |

**Selected now:** Flask remains the backend and inference API. Django is the preferred alternative among the named frameworks if the project later becomes a data-backed Python web service. The alternatives are not all installed or used together.

## 6. Database options

| Option | Strengths | Trade-offs | Assessment for the project |
| --- | --- | --- | --- |
| No database | No setup or maintenance burden; appropriate if the app has no saved history. Research outputs remain files. | The app cannot query persistent prediction history or coordinate multiple users. | Superseded by the local SQLite history store; remains an option for a stateless deployment. |
| PostgreSQL | Relational schema, constraints, transactions, indexing, and JSON support can represent linked users, model versions, and prediction metadata. | Requires schema/migrations, secure deployment, backup, retention, and operational ownership. | Preferred if durable structured records are approved. Do not store raw radiographs or heatmap binaries in ordinary relational rows by default; use authorized object/file storage and keep governed references/metadata. |
| MySQL | Relational tables and constraints; may fit existing institutional hosting or team expertise. | Similar operational responsibilities; no project-specific reason currently outweighs PostgreSQL as the default recommendation. | Acceptable alternative if the hosting environment standardizes on MySQL. |
| MongoDB | Flexible JSON-like documents can be useful for records with genuinely variable shapes. | The proposed project records have stable relationships and integrity requirements; document flexibility does not remove the need for access, retention, and audit design. | Not selected unless a future data model demonstrates a document-oriented need. |

**Selected now:** local SQLite for compact prediction summaries, private in the ignored `instance/` directory. **Conditional future selection:** PostgreSQL for approved hosted multi-user persistence and governance needs.

## 7. Proposed target architecture if scope expands

```mermaid
flowchart LR
    Browser[React UI, if multi-screen needs arise] -->|HTTPS, documented JSON API| API[Python web API: retain Flask or adopt Django after requirements review]
    API --> Infer[Python inference module and PyTorch model]
    API --> DB[(PostgreSQL, only if durable records are approved)]
    API --> Files[Private authorized artifact storage]
    Research[Python research pipeline] --> Files
    Research --> Reports[Reviewed metrics and figures]
```

This is a conditional target, not a description of the current running system. The present local app is static browser UI → Flask → Python/PyTorch, with SQLite used only for local batch and prediction summaries.

## 8. Adoption sequence and gates

| Stage | Work | Gate before moving forward |
| --- | --- | --- |
| Current | Keep the Python ML stack, static UI, Flask local API, and file-based research outputs. | Document existing behavior and keep model/data artifacts in approved locations. |
| Reliability | Add server-side upload checks, checkpoint compatibility validation, API behavior tests, and a run/model provenance manifest. | Demonstrate invalid input, missing/incompatible checkpoint, successful inference, cleanup, and reproducible run metadata. |
| UI growth | Move to React only if multi-screen state, reusable workflows, or accessibility needs exceed the maintainable capacity of the current page. | Approved UI requirements and a migration plan preserving current app behavior. |
| Persistence | Add PostgreSQL only if saved user/prediction history or shared workflows are approved. | Approved data model, access roles, retention/deletion policy, backup plan, and security review. |
| Hosting | Keep model inference behind a Python service; select Django or a separate Node gateway only if measured requirements support it. | Defined threat model, deployment operations, authentication, monitoring, and data-governance approval. |

## 9. Risks and controls

- **Unnecessary rewrite:** adopting every named option would create multiple frontends/backends and raise maintenance cost. Select one technology per responsibility and migrate only against an approved requirement.
- **Inference boundary:** Node.js or PHP does not natively eliminate the need for the current Python/PyTorch runtime. Preserve a Python model service unless the model is deliberately exported and verified in another runtime.
- **Sensitive data:** a database does not itself make image storage safe. Define authorization, minimization, retention/deletion, encryption, backups, and audit needs before retaining uploads or predictions.
- **Public repository exposure:** keep datasets, checkpoints, and patient-level outputs out of Git unless distribution rights and privacy review explicitly permit them. Earlier public Git history may still contain old artifacts; a clean current tree alone does not remove historical copies.
- **Research claims:** framework selection and model explanations do not establish clinical validity. Keep research-only limitations visible.

## 10. References

- [Next.js App Router documentation](https://nextjs.org/docs/app) — routing and server/client component model.
- [Django at a glance](https://docs.djangoproject.com/en/4.2/intro/overview/) — Django framework and ORM overview.
- [Node.js introduction](https://nodejs.org/learn/getting-started/introduction-to-nodejs) — runtime and asynchronous I/O model.
- [Laravel documentation](https://laravel.com/docs) — PHP framework facilities and database abstractions.
- [PostgreSQL overview](https://www.postgresql.org/about/) — relational database capabilities and integrity features.
- [MySQL: What is MySQL?](https://dev.mysql.com/doc/refman/8.0/en/what-is-mysql.html) — relational table model.
- [MongoDB overview](https://www.mongodb.com/docs/manual/) — document model and flexible JSON-like documents.

Framework documentation establishes product features; the recommendation above is a project-specific architecture judgment based on current repository code and stated scope. It does not claim that one database or framework is universally superior.
