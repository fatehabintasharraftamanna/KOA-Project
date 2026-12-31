# UX Validation Report

**Project:** Knee OA Analyzer local research interface
**Validation date:** 2027-01-01
**Scope:** `app/static/index.html` and the local Flask routes used by its one-page analyze flow.

This UI-focused report is supplemented by the current [Testing and QA report](testing-and-qa.md). Flask and database tests use the private backend test suite; UI contract checks live in the public `tests/` folder.

## 1. Validation goals

- Check whether a first-time research user can find the main task and understand file/checkpoint requirements.
- Check upload, progress, result, error, and retry behavior against current code and route responses.
- Review keyboard and screen-reader semantics, key text contrast pairs, responsive rules, trust copy, and cognitive load.
- Record what was actually tested, what was only inspected, and what still requires users or a real browser/model.

## 2. Method and environment

1. Reviewed the current page, UI specification, and documented API architecture.
2. Ran the current project test suite: `python -m pytest -q -p no:cacheprovider`.
3. Used Flask’s test client to smoke-check page delivery, readiness, missing upload, no-checkpoint behavior, and response/temporary-file cleanup with a stub inference adapter.
4. Calculated contrast ratios for selected token pairs from the CSS, found a weak focus-ring color, changed it to a two-tone dark/white indicator, and recalculated key pairs.
5. Reviewed the responsive CSS breakpoints and the analysis flow in code.
6. Checked inline JavaScript syntax with Node and added automated static UI contract checks for duplicate IDs, accessible upload controls, page landmarks, and same-origin API paths.

No live browser viewport, screen-reader session, Lighthouse/WAVE scan, or real model prediction was run. PyTorch 2.16.0+cpu and torchvision 0.29.2+cpu are installed in the local virtual environment, but importing PyTorch fails because the Windows OpenMP DLL `libomp140.x86_64.dll` is unavailable. The stubbed inference route check verifies Flask response shape and cleanup only; it does not validate model correctness or visual browser behavior. No participant interviews or usability sessions were conducted, and no satisfaction feedback is claimed.

## 3. Results summary

- Current automated suite: **25 passed** (see the Testing and QA report for the exact command and category breakdown). Pytest cache was disabled for this run.
- Frontend source checks: inline JavaScript syntax **passed** and automated UI contract tests check duplicate IDs, accessible upload controls, page landmarks, and same-origin API paths.
- Route checks: `GET /` returned `200`; a stubbed missing-checkpoint state returned `ready: false`; missing/unsupported/oversized/invalid uploads returned `400`/`415`/`413`/`422`; stubbed inference returned `200` with five probabilities, and temporary uploads were removed on success and invalid-image errors.
- Focus indicator: initial teal `#39B6AA` against white measured **2.49:1**. It was replaced by a dark `#10263F` outline plus white outer ring. Selected post-change pairs measured **15.32:1** (dark/white), **15.32:1** (white/navy), and **4.92:1** (white/brand teal).
- Other selected pairs measured: body/white **14.99:1**, muted/white **5.85:1**, muted/soft surface **5.42:1**, link/white **7.01:1**, warning/warning surface **7.62:1**, error/white **7.57:1**, and table heading/table surface **7.27:1**.

These are calculations for selected solid-color pairs, not a full WCAG audit. Gradient surfaces, every component state, browser rendering, and non-text UI boundaries still need review in a real browser.

## 4. Checklist assessment

| # | Validation area | Status | Evidence / remaining work |
| ---: | --- | --- | --- |
| 1 | Usability testing | **Blocked** | No representative participants or live browser session. Run task-based sessions before claiming usability validation. |
| 2 | Navigation testing | **Partial** | One-page anchors and conditional Results link are present by code inspection. Back/forward and viewport behavior were not browser-tested. Breadcrumbs are not applicable to one page. |
| 3 | User-flow validation | **Partial** | Main route states and recovery paths were reviewed; Flask route smoke checks passed. Actual browser file selection and real inference flow were not run. |
| 4 | Visual hierarchy | **Inspected** | Hero CTA, upload heading, result summary, and disclaimer order match the task sequence in source. No participant first-click test or screenshot review was possible. |
| 5 | Accessibility | **Partial** | Skip link, keyboard upload instructions, named controls, live status, numeric values, and focus indicator are in code. Selected text contrast pairs pass 4.5:1; no live screen reader or complete WCAG audit. |
| 6 | Responsive UX | **Partial** | Static test confirms the 850 px, 650 px, and 390 px CSS breakpoints and reduced-motion rule. No actual device or browser viewport was used for visual validation. |
| 7 | Form validation | **Partial** | Browser accepts JPG/PNG and limits the queue to 10; server-side request size, media type, and invalid-decoded-image response behavior are covered by route checks. Actual Pillow/model validation remains unverified in this environment. There are no login/contact forms. |
| 8 | Error handling | **Partial** | `400` missing-image and `503` missing-checkpoint responses were checked; app code has unreachable-server and per-file recovery messages. No live network interruption or dedicated 404/500 browser screen was tested. |
| 9 | Feedback and interactions | **Partial** | Native batch progress, success/partial-error copy, selected-result `aria-pressed`, and checkpoint setup guidance are in code; inline JS syntax passed. Stub route confirms response and temp-file cleanup. Hover, drag/drop, slider, print dialog, and actual clicks were not tested in browser. |
| 10 | Cognitive load | **Inspected** | One primary task, three-step summary, concise file guidance, and no unnecessary account/dashboard controls. Not participant-tested. |
| 11 | Content clarity | **Inspected** | Labels state format/count, action, readiness, predicted grade, probabilities, and non-clinical limits. No comprehension study. |
| 12 | Consistency | **Inspected** | Shared CSS tokens and repeated button/card patterns are documented; source review only. |
| 13 | User trust | **Partial** | App explains local inference and temporary-upload deletion and keeps research-only warning visible. No formal privacy policy or hosted-service controls exist or are claimed. |
| 14 | Performance perception | **Partial** | Native per-request progress and polite status text are present; route/page smoke response completed locally. No Lighthouse or slow-network profile. |
| 15 | Empty states | **Partial** | No-checkpoint notice and hidden-until-success results were inspected and `/status` returned not-ready. Browser visual presentation was unavailable. |
| 16 | User satisfaction | **Blocked** | No user feedback was collected. |
| 17 | Task completion | **Partial** | Route-level flow reached a stubbed successful response and cleaned its upload. End-to-end success with a real checkpoint and user remains unverified. |
| 18 | Design improvement | **Completed for one finding** | Low-contrast focus ring was changed; selected contrast pairs were recalculated. Cross-device retest remains blocked. |

## 5. Findings and actions

| ID | Finding | Severity | Action / owner | Retest |
| --- | --- | --- | --- | --- |
| UX-01 | Original focus outline had 2.49:1 contrast against white. | Medium: keyboard focus could be hard to distinguish on light surfaces. | Changed to dark outline plus white outer ring in `app/static/index.html`. Owner: project developer. | Selected pairs recalculated at 15.32:1 and 4.92:1. Live browser confirmation pending. |
| UX-02 | No participant task completion or satisfaction evidence is available. | Medium: actual ease-of-use remains unknown. | Recruit 3–5 representative research users, observe the tasks below, and record completion/errors/feedback. Owner: research lead. | Not run. |
| UX-03 | Browser automation host unavailable; mobile/tablet/desktop layout cannot be confirmed visually here. | Medium: CSS rules exist but rendered behavior is unverified. | Open local app in supported browsers at 390px, 768px, and 1280px widths; capture evidence and fix overflow/overlap. Owner: app/QA engineer. | Not run. |
| UX-04 | PyTorch is installed but its Windows native extension cannot load because `libomp140.x86_64.dll` is unavailable, so the real inference adapter cannot be imported. | Medium: model output and actual image workflow are unverified. | Resolve the runtime dependency and repeat with an authorized compatible checkpoint. Owner: ML/data engineer. | Stubbed route passed; real inference not run. |
| UX-05 | Real model-backed image format/dimension validation has not run in this environment. | Medium before any broader use. | Keep `413`/`415`/`422` route behavior covered and verify decoded-image checks with the actual inference dependencies. Owner: backend engineer. | Stubbed route behavior passed; real image/model validation remains open. |
| UX-06 | No live browser viewport or screen-reader session is available in the current QA setup. | Medium for UI assurance. | Add browser-driven checks when a browser automation runtime and real app environment are available. Owner: app/QA engineer. | Static UI contract and JavaScript syntax checks pass; rendered browser behavior remains open. |

## 6. Suggested participant scenarios

When participants and the real app environment are available, ask each user to:

1. Explain what the tool does and whether they would use it for a care decision.
2. Find out why analysis may be unavailable when no checkpoint is configured.
3. Select two valid images, remove one, then analyze the remaining image.
4. Explain the predicted grade and locate the five class probabilities.
5. Change heatmap opacity and print/save a report.
6. Recover from an unsupported file or unavailable server without coaching.
7. Complete the same core task with keyboard only and state where focus is.

Record task completion, time, errors, requests for help, confidence, and a short ease rating. Do not treat five users as clinical validation or general population evidence.

## 7. Decision and next iteration

The code-level review and route smoke checks found no failing existing project tests and confirmed expected missing-checkpoint/API states. The contrast finding was corrected. The UX is **not fully validated** because participant testing, visual cross-device review, screen-reader review, and real model inference were unavailable. Next iteration should address UX-02 through UX-05 and retest the focus ring in a real browser.
