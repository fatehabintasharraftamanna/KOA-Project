# UI/UX Design Review and Improvement Record

## 1. Goal and scope

This review applies the supplied professional UI/UX checklist to the current local Knee OA Analyzer page at `app/static/index.html`. It covers the public-facing research demo flow: understand the tool, check model readiness, select images, run inference, inspect results, and print a report.

The page is a local research interface, not a multi-page public service. The local account gate and API-backed SQLite prediction summaries exist, but the page has no history browser, search, filtering, or breadcrumb workflow. The page already had responsive layout, drag-and-drop, status messages, per-image detail views, a heatmap opacity control, print output, visible keyboard focus, and reduced-motion support. This document distinguishes those existing features from the refinements made in this update.

## 2. Provisional user needs

No participant interviews or observed usability sessions are represented as completed. The following are provisional task-based profiles inferred from the repository’s stated audience and should be checked with real users in a later review:

| Provisional user | Main task | Likely need |
| --- | --- | --- |
| Research student | Run a small batch with a compatible local checkpoint and review probabilities. | Clear file constraints, checkpoint readiness, progress, errors, and an understandable result. |
| Supervisor or reviewer | Inspect how a prediction is presented and print a review copy. | Plain-language method notes, visible limitations, readable values, and a clear research-only warning. |
| Keyboard or assistive-technology user | Complete the same upload and result-review path without relying on a mouse or color alone. | Skip navigation, named controls, announced status, keyboard activation, and textual values for visual meters. |

## 3. Information architecture

The current single-page section order is:

1. **Introduction** — purpose and three-step workflow.
2. **Analyze** — file requirements, model readiness, upload queue, progress, and actions.
3. **Results** — prediction summary, per-image details, probabilities, heatmap, and print action; shown only when results exist.
4. **How it works** — input, preprocessing, model, KL grades, and Grad-CAM.
5. **Project** — academic prototype context.
6. **Disclaimer** — research-only and non-clinical use.

```mermaid
flowchart TD
    Start[Open local research page] --> Intro[Read purpose and workflow]
    Intro --> Analyze[Go to Analyze]
    Analyze --> Ready{Compatible model ready?}
    Ready -->|No| Setup[Read checkpoint notice and configure locally]
    Setup --> Analyze
    Ready -->|Yes| Select[Choose up to 10 JPG or PNG images]
    Select --> ReviewQueue[Review previews, remove files, or clear queue]
    ReviewQueue --> Run[Analyze images sequentially]
    Run --> Outcome{Any predictions returned?}
    Outcome -->|No| Recover[Read per-file error and retry after correction]
    Recover --> ReviewQueue
    Outcome -->|Yes| Results[Review summary and per-image details]
    Results --> Explain[Inspect probabilities and adjust heatmap opacity]
    Explain --> Print[Print or save a PDF report]
    Results --> Disclaimer[Keep research-only limitation in view]
```

## 4. Design and interaction decisions

| Area | Decision in the current interface |
| --- | --- |
| Navigation and hierarchy | Keep one sticky section navigation, a prominent task action, and a clear introduction → upload → result sequence. Avoid extra routes for the current single task. |
| Visual system | Keep the existing navy/teal palette, system font stack, consistent cards, buttons, borders, spacing, and restrained hover states. Preserve readable line length and generous whitespace. |
| Responsive behavior | Keep the existing flexible grids and breakpoints for phone, tablet, and desktop. Wide result tables scroll inside their own container instead of widening the whole page. |
| Upload interaction | Preserve browse, drag-and-drop, multiple selection, up-to-10 browser-side count/type checks, image previews, and per-file removal. Explain keyboard activation next to the drop area. |
| Loading and feedback | Keep a polite live status announcement for each image and announce clear success or partial-completion counts after the run. |
| Error prevention and recovery | Keep unsupported-file and over-limit feedback; retain file names in per-image errors so users can identify and retry a failed image. A fully failed run leaves the queue available for correction/retry. |
| Result comprehension | Keep grade labels and numeric probabilities alongside bars, make meter values available to assistive technology, and give each details action the corresponding image name. |
| Privacy and trust | State that this is a local research prototype, results are not medical advice, and the app uses temporary upload files that are removed after inference. Do not promise clinical privacy controls or validation that are not implemented. |
| Motion | Keep brief interactions and honor `prefers-reduced-motion`. |
| Confirmation dialogs | Do not add confirmation for reversible queue removal/clear actions; controls are labeled and the selected previews are visible. Add confirmation only if a future destructive persistent action is introduced. |

## 5. Accessibility and responsive checklist

| Checklist item | Status | Evidence or limitation |
| --- | --- | --- |
| Easy navigation, intuitive sequence, minimal complexity | Present | Single-page anchors and one primary upload flow. |
| Consistent visual patterns and readable typography | Present | Shared button/card styles, system fonts, consistent spacing and headings. |
| Keyboard navigation | Present and refined | Native navigation/buttons, Enter/Space support on upload target, visible focus, and new skip link. |
| Screen-reader names and live feedback | Present and refined | Named upload control, status live region, selected-image list semantics, result labels and named details buttons. Browser/screen-reader combinations still need participant validation. |
| Color contrast and color-independent meaning | Partially assessed | Text values accompany probability bars; palette is centralized. No formal WCAG contrast audit has been recorded. |
| Image alternative text | Present | Preview, processed image, and heatmap have text alternatives; generated plots are also explained by adjacent labels. |
| Form labels and input guidance | Present and refined | File input has an accessible name; visible text explains accepted formats, count, and keyboard use. Server-side validation remains a separate engineering gap. |
| Focus indication | Present | Global `:focus-visible` outline and upload-target focus styling. |
| Responsive layout and touch targets | Present; verify on devices | Layout collapses at mobile breakpoints and buttons have comfortable minimum height. No device lab audit is claimed. |
| No page-level horizontal overflow | Designed for | Tables use an internal horizontal-scroll wrapper. Verify on target browser sizes during QA. |
| Loading, success, error, and empty states | Present and refined | Checkpoint notice, progress, selected-file queue, completion/partial errors, and results visibility. No checkpoint still blocks predictions with an actionable notice. |
| Destructive-action confirmation | Not needed in current scope | Queue changes are reversible and no saved records are deleted. |
| Authentication, password visibility, MFA | Local login gate and password visibility toggle are implemented; MFA is not in scope for this single-user loopback app. | There is one configured researcher account and no hosted user management. |

## 6. Refinements made in this update

- Added a keyboard-visible **Skip to main content** link.
- Added explicit keyboard instructions and input control association to the upload area.
- Marked selected image previews as a labeled list for assistive technologies.
- Added an accessible section heading relationship for results.
- Exposed numeric probability bars as named meters while preserving visible percentages.
- Named each “View details” action with its image filename.
- Replaced a blank successful-run message with a completion count; partial failures now report how many images finished and include the per-file errors.
- Added a native batch progress bar and marked the currently selected result-detail action with `aria-pressed`.
- Updated the no-checkpoint notice to explain the new `.env.example` → `.env` setup.

## 7. Workflow and handoff status

| Workflow stage | Record |
| --- | --- |
| User research | Not performed with participants. Provisional needs above are hypotheses from existing scope and code. |
| Persona and journey | Task-based provisional profiles and the current user journey are recorded above; validate them with intended researchers/reviewers. |
| Information architecture and flow | Current section map and analysis flow are recorded above. |
| Wireframe | The current page sections and interaction hierarchy serve as the implemented structural layout. No separate Figma wireframe file is supplied. |
| Visual design | Existing HTML/CSS visual system retained and accessibility/feedback refinements recorded above. |
| Clickable prototype | The running local page is interactive; no Figma prototype is claimed. |
| Usability testing | Not performed in this update. Recruit representative users and record tasks, completion, errors, and feedback before claiming validation. |
| Design improvement | Changes in Section 6 were made from code inspection against the supplied checklist. |
| Developer handoff | This report documents current sections, flow, decisions, accessibility evidence, and remaining checks. The source implementation remains `app/static/index.html`. |

## 8. Follow-up verification

Before a broader release, check the page at representative phone/tablet/desktop widths, verify keyboard-only operation and focus order, inspect screen-reader announcements, measure text/control contrast against an agreed WCAG target, and run short task-based sessions with intended research users. Also address server-side image type, byte-size, and decoded-dimension checks before accepting uploads beyond trusted localhost use. These checks are planned and are not reported as completed here.

The code-level and route checks completed for this iteration, including the focus-indicator contrast fix, are recorded in the [UX validation report](ux-validation-report.md).
