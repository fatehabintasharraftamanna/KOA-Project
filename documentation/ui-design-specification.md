# UI Design System and Developer Handoff

## 1. Design brief

| Requirement | Project-specific decision |
| --- | --- |
| Product | Knee OA Analyzer, a local academic research interface for inspecting model predictions on knee X-rays. |
| Primary audience | Research students and researchers who run an authorized local checkpoint; supervisors/reviewers who inspect methods and outputs. |
| User roles | One local operator. There are no administrator, moderator, or account roles in the current product. |
| Main task | Check service readiness, select up to 10 JPG/PNG files, review the queue, analyze each file, inspect grade/probability/Grad-CAM, and print a report. |
| Platform | Responsive browser page served from a local Flask process; intended for desktop, tablet, and mobile web access to the same local process. |
| Brand | Existing “Knee OA Analyzer” name and KOA mark; navy and teal palette from the implemented page. |
| Design principle | Make the next action obvious, explain model state and errors, pair visual probability with a number, and keep research-only limits visible. |
| Architecture source | The current app and documented system architecture. It includes a local login/setup gate and private SQLite history API, with no hosted user area or extra product pages. |

This is a project-specific specification for the existing page. It does not claim participant research or a completed external design-reference study; see the [UI/UX review](ui-ux-design.md) for research and validation status.

## 2. Page and screen inventory

| Screen/section | Purpose | Main content and actions | States to support |
| --- | --- | --- | --- |
| Landing / introduction | Explain what the research page does and how to use it. | Brand, short value statement, research interface label, three-step summary, Analyze CTA. | Default; narrow viewport; keyboard focus. |
| Analyze / upload | Add and manage candidate X-rays. | Format/count guidance, checkpoint readiness, drop/browse area, previews, remove and clear actions, Analyze CTA, local handling note. | No model; ready; empty queue; selected queue; unsupported files; over limit; busy; request failure. |
| Results | Inspect completed predictions. | Summary table, grade and confidence, per-image detail action, PDF print action. | Hidden before first success; success; partial batch errors; all requests failed; long filenames/table scroll. |
| Result detail | Understand one model output. | Processed image, heatmap overlay, opacity control, KL probabilities, predicted grade and KL2+ probability. | Selected detail; heatmap opacity range; corrected inversion note; small viewport. |
| How it works | Explain the current inference path. | Five ordered method cards: input, preprocessing, model, KL grades, Grad-CAM. | Desktop/tablet/mobile card reflow. |
| Project information | Give context for academic prototype. | Short project note. | Default and responsive. |
| Research disclaimer | Keep non-clinical limitation prominent. | Research-only warning and care-decision limitation. | Default and print context. |
| System feedback | Tell user what happened. | Model readiness notice, upload validation, per-image progress, success or partial errors. | Ready/missing/unreachable; loading; success; partial/all failure. |

Sitemap: one route (`/`) with a local sign-in/setup gate and, after sign-in, in-page anchors `#upload`, `#results` (conditional), `#method`, `#project`, and `#disc`. No sidebar, breadcrumbs, profile, dashboard, management table, or 404 product view is needed for the present local page. Flask's generic server errors are implementation responses rather than designed product pages.

## 3. Design foundation and tokens

The tokens below reflect the live CSS values in `app/static/index.html`. Hex values are authoritative until changed in the code; do not invent a second palette in a design file.

### Color tokens

| Token | Value | Use |
| --- | --- | --- |
| `color.brand` | `#087E78` | Primary action, progress/probability fill. |
| `color.brand-strong` | `#06645F` | Links, hover action, readable brand text. |
| `color.navy` | `#10263F` | Header/footer, strong surfaces. |
| `color.text` | `#14283D` | Primary text. |
| `color.text-muted` | `#53677A` | Supporting text and labels. |
| `color.background` | `#FFFFFF` | Main page background. |
| `color.surface-soft` | `#F2F7F8` | Results, upload guidance, muted panels. |
| `color.border` | `#D8E3E7` | Card, table, and divider borders. |
| `color.success-text` | `#06645F` | Completion feedback (paired with text). |
| `color.success-surface` | `#EAF7F2` | Success background. |
| `color.warning-text` | `#75440A` | Model notice and research disclaimer. |
| `color.warning-surface` | `#FFF7E7` | Warning background. |
| `color.error-text` | `#9B2C20` | Error text; always paired with an explanation. |
| `color.focus` | `#10263F` | Inner keyboard focus outline, with a white outer ring for visibility on dark/brand surfaces. |

Use semantic status words and symbols as well as color. A red/green fill must not be the only indicator. Selected key foreground/background pairs were calculated during UX validation; see the [UX validation report](ux-validation-report.md). This is not a complete formal WCAG audit. The page currently has a light theme only.

### Typography

| Style | Current specification | Use |
| --- | --- | --- |
| Font family | `system-ui, -apple-system, "Segoe UI", sans-serif` | All product text; no external font download. |
| Display / H1 | `clamp(36px, 5.5vw, 60px)`, line-height `1.08`, weight `700+` | One page title in hero. |
| H2 | `clamp(27px, 3.5vw, 36px)`, line-height `1.2`, weight browser bold | Page-section titles. |
| H3 | `17px`, line-height `1.35` | Cards and result detail. |
| Body | `16px / 1.6` | Default readable content. |
| Body large | `18px / 1.6` | Hero explanatory copy. |
| Small / metadata | `13–14px / 1.5` | Help, table labels, method cards, status. |
| Caption | `12px` | File-name preview captions. |

Keep left alignment for normal reading, avoid long line lengths (`72ch` maximum for prose), and preserve a logical heading order. Do not use all caps for long text; the small eyebrow is the limited exception.

### Spacing, shape, elevation, and motion

| Token | Value | Use |
| --- | --- | --- |
| Spacing scale | `4, 8, 12, 16, 24, 32, 40, 48, 64, 80px` | Align gaps, padding, and section rhythm to this scale. |
| Control radius | `8–10px` | Focusable buttons and compact status shapes. |
| Card radius | `16px` | Upload panels, cards, and large surfaces. |
| Border | `1px solid color.border`; upload target `2px dashed` | Separation without heavy decoration. |
| Elevation | Header shadow `0 4px 16px #10263f1a`; card shadow `0 8px 28px #18364d0a` | Reserve shadow for sticky header and surfaced cards. |
| Icon/mark | KOA mark `36px`; upload symbol container `52px`; remove button `31px` | Current visual assets are simple text symbols, not an external icon library. |
| Container | `min(1120px, 100% - 40px)`; mobile `min(100% - 30px, 540px)` | Center page content and preserve side gutters. |
| Header | Sticky, `68px` minimum desktop; compact two-row treatment on mobile | Persistent anchor navigation. |
| Motion | `150ms` interaction transitions; smooth anchor scrolling unless reduced motion is requested | Avoid motion that delays task completion. |
| Layering | Sticky top navigation `z-index: 10`; skip link `z-index: 30` | Keep overlay order predictable. |

### Grid and breakpoints

| Viewport | Grid and behavior |
| --- | --- |
| Desktop `>850px` | 1120px max container; hero two columns; upload content + 290px guidance panel; five method cards. |
| Tablet `651–850px` | Narrower hero and upload columns; method cards use three columns. |
| Mobile `≤650px` | 15px side gutter; hero/upload become one column; header stacks and navigation scrolls horizontally; result images stack; method cards use two columns. |
| Small mobile `≤390px` | Method cards become one column; probability row columns shrink while keeping labels and numeric values. |

These are current CSS breakpoints/layout rules, not a claim of testing on every device. Avoid page-wide horizontal overflow; long result tables may scroll within `.table-wrap`.

## 4. Component inventory and specifications

| Component | Variants/states needed | Behavior and accessibility |
| --- | --- | --- |
| Header navigation | Default, hover, keyboard focus, current section | In-page links; visible focus; horizontally scrollable on narrow screens. No menu drawer for the current small site. |
| Primary/secondary button | Primary, secondary/outline, hover, focus, active, disabled, loading | Native `<button>` or link according to action; minimum height 46px; disabled while a run is active. Text communicates the action. |
| Upload target | Idle, hover, keyboard focus, drag-over, disabled/busy | Browse on click/Enter/Space; accept JPG/PNG; visible format and max-count hint; associated file input. |
| File preview | Selected, remove focus, busy-disabled | Image alt includes filename; filename caption; remove control names the file. Queue is a labeled list. |
| Notice/status/progress | Info/readiness, warning/no checkpoint, per-image status, native batch progress, success, partial error | Text explains state and next step; live status uses polite announcements; progress has a programmatic name; state is not color-only. |
| Result table | Filled, narrow viewport, partial failure, selected detail | Semantic header cells; details button includes image-specific accessible name and `aria-pressed`; scroll stays inside table wrapper. |
| Grade badge | KL0–KL4 | Label includes grade name; not color-only. |
| Probability meter | Values 0–100%, selected prediction | Named meter includes accessible min/max/current and visible percentage. |
| Image comparison | Original, heatmap overlay, opacity control | Meaningful image alternatives; slider has visible/programmatic label; slider has keyboard support. |
| Method card | Default, responsive reflow | Ordered step number and descriptive heading; card remains readable without hover. |
| Disclaimer panel | Warning/default | Persistent research-only heading and plain-language statement. |
| Print report | Print action, print stylesheet | Uses browser print/save-to-PDF; report heading repeats non-diagnostic limitation. |

The sign-in gate has labeled username/password fields and a password visibility toggle. There is no current dropdown, checkbox, radio group, modal, pagination, toast, tabs, or sidebar. Queue clear/removal is reversible, so no confirmation dialog is needed.

## 5. Interaction state table

| Flow point | State | UI response |
| --- | --- | --- |
| Initial load | Checkpoint ready | No blocking warning; upload controls become available. |
| Initial load | No checkpoint | Warning explains that a compatible local checkpoint is required and names `KOA_WEIGHTS`. Prediction is unavailable. |
| Initial load | Service unreachable | Plain message tells the user to start `backend/server.py` and reload. |
| Select files | Invalid type or more than 10 | Keep accepted images; state what was skipped or that the 10-image limit was reached. |
| Queue | One or more selections | Show previews, filenames, per-file remove, Clear, and count-aware Analyze label. |
| Analyze | Busy | Disable queue mutations; button says “Analyzing…”; announce sequential image progress and advance a native progress bar after every request. |
| Analyze | Full success | Show explicit completion count, result table, first detail, probabilities, and overlay. |
| Analyze | Partial success | Show completed/total count and named failures; retain successful result details. |
| Analyze | All fail | Show named errors, leave queue available for correction and retry, and do not show an empty result table. |
| Detail | Change selected row | Replace detail panel with selected image explanation. |
| Detail | Adjust opacity | Update overlay without sending another request. |
| Print | Save report | Browser print dialog; stylesheet hides app chrome and renders result cards. |

## 6. Figma workspace organization and handoff

The following page names are the proposed organization if the team creates or maintains a Figma file. A Figma document/prototype is not present in the repository, and this specification does not claim that a remote Figma file was created.

| Figma page | Content for this project |
| --- | --- |
| `00 - Cover` | Knee OA Analyzer, spec version/date, research-only badge, owner/team when approved. |
| `01 - Design Brief` | Project overview, users, task, scope, actual section list, accessibility targets. |
| `02 - References` | Existing app capture and approved inspiration links, each labeled as reference only. |
| `03 - Wireframes` | One-page desktop/tablet/mobile structure and upload → result flow. |
| `04 - Design System` | Color, typography, spacing, radius, shadows, breakpoints, motion, contrast notes. |
| `05 - Components` | Header, buttons, upload target, preview, alerts, table, badge, meter, image/slider, method card, disclaimer. |
| `06 - Desktop UI` | Introduction, empty/ready upload, selected queue, results/detail, no-model, partial-error. |
| `07 - Tablet UI` | Same task-critical screens with tablet column changes. |
| `08 - Mobile UI` | Same states with stacked layout and touch spacing. |
| `09 - Prototype` | Start analysis, add/remove file, loading → result, view another result, adjust heatmap, print, recover from error. |
| `10 - Handoff` | Component/state tables, token values, source file path, asset/alt-text notes, known gaps, version history. |

Use Figma variables for semantic colors and spacing where a Figma workspace is available; use component properties for button status, notices, and upload/result states; use Auto Layout for cards and rows; define responsive constraints at the breakpoints above. Export only assets that actually exist in the implementation. The browser UI remains the source of truth until a Figma file is created and reconciled with the code.

## 7. Developer handoff

- **Source of truth:** `app/static/index.html` for current styles, markup, and interactions.
- **Architecture boundary:** static browser page → same-origin Flask API → Python inference adapter/PyTorch and private SQLite history. Authentication gate exists; prediction history has API endpoints but no separate history screen in the current UI.
- **Assets:** project banner is in `assets/`; app mark and small arrows are text/CSS. Do not substitute protected or unlicensed illustrations.
- **Images:** preserve descriptive alt text for previews, processed X-rays, and heatmap. Do not place patient-identifying sample images in a public design file.
- **Error copy:** include filename, explain what happened, and offer the next available recovery step. Never expose traceback or server internals to the user.
- **Responsive acceptance:** controls do not overlap; text remains legible; no page-level horizontal scroll; tables can use local horizontal scroll; the upload and print actions remain reachable.
- **Accessibility acceptance:** keyboard-only task path; visible focus; labeled inputs/actions; status announcement; percentages remain available as text; contrast audit against WCAG 2.2 AA before any conformance claim.
- **Privacy behavior:** uploads go to the local Flask service, temporary server files are removed after a request, and result state is held in the browser session. No history or account data is persisted.
- **Known engineering gap:** browser file checks improve usability but are not server-side size/decoded-dimension validation. Keep the app on localhost until server validation and operational controls are reviewed.

## 8. Quality checklist status

| Checklist group | Status |
| --- | --- |
| Project requirements, users, feature scope, and page inventory | Documented from repository evidence; user research remains unvalidated. |
| Color, typography, spacing, grid, layout, and tokens | Specification recorded from current CSS; semantic foundation is implemented in the page. Formal contrast audit remains open. |
| Reusable components and relevant state variants | Documented for existing controls. Figma component library not created. |
| Required product screens and empty/loading/error/success states | One-page product states specified; actual page has the core states. Server-side invalid image states remain a backend gap. |
| Desktop, tablet, mobile layouts | Breakpoints documented and CSS responsive rules exist; device/browser QA remains open. |
| Interaction flow and handoff specifications | Documented in this file and `ui-ux-design.md`. |
| Clickable Figma prototype and Figma assets | Not created because no Figma file/session is connected in this workspace. Browser app is interactive. |
| Participant usability testing | Not performed; do not claim design validation from code inspection alone. |
| Exported asset package | No new assets required or exported. |

## 9. Version notes

This specification describes the local implementation and the UI changes committed with it. If the product adds authentication, persistence, hosted inference, a dashboard, or new user roles, update requirements and architecture first, then revise the page inventory and design system instead of adding assumed screens.
