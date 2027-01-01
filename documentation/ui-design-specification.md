# UI Design System and Developer Handoff

## Product surface

The current interface is a local React + TypeScript single-page research tool in `frontend/`. It has a sign-in/setup state and an authenticated analysis workspace. The workspace supports checkpoint status, image selection, prediction results, and recent-history deletion. It is not a patient portal, diagnostic product, or shared multi-user dashboard.

## Visual tokens

| Token | Value | Use |
| --- | --- | --- |
| Navy | `#10263f` | Header and high-contrast chrome. |
| Teal | `#087e78` | Primary actions and research identity. |
| Ink | `#14283d` | Body text. |
| Muted | `#53677a` | Supporting text. |
| Pale background | `#f5f8fa` | Page surface. |
| Border | `#d8e3e7` | Cards and separators. |
| Error | `#9b2c20` | Text error feedback. |
| Warning | `#75440a` on `#fff5de` | Setup and research-use notices. |

Use the existing color tokens and spacing from `frontend/src/styles.css`. Tailwind utilities may support layout and focus behavior; component-specific styling remains in the stylesheet. Lucide icons are decorative alongside visible text labels.

## Layout and components

- Sticky navy header with KOA mark and sign-out action after login.
- Centered content width up to 1120 px.
- Research hero with model readiness notice.
- Upload card with labeled native file input, selected-file list, and analyze action.
- Result cards with model class, OA probability, processed image, Grad-CAM image, and text/progress probability rows.
- History panel with timestamp, status, model label, and explicit delete action.
- Persistent research-only disclaimer.
- Login/setup card with visible labels and alert feedback.

The layout uses a two-column hero and three-column result grid on wide screens. It collapses at 760 px and 480 px. Respect `prefers-reduced-motion` for added transitions.

## Interaction states

| State | Expected behavior |
| --- | --- |
| Loading auth | Announce a concise loading message. |
| Auth unavailable/unconfigured | Explain local configuration or API connectivity without exposing secrets. |
| Signed out | Show username/password form and inline login error feedback. |
| Model unavailable | Show an explicit status and disable analysis. |
| Files selected | Show removable file entries; keep original filenames in browser memory only. |
| Analyzing | Disable duplicate submit, announce progress, and retain per-image results as they finish. |
| Partial failure | Show completed/failed counts while preserving successful results. |
| History deletion | Ask for confirmation and refresh list after success. |

## Accessibility handoff

Use semantic HTML, visible text with icons, explicit form labels, keyboard-operable controls, `:focus-visible` outlines, announced status/error feedback, descriptive image alternatives, and readable percentages. Verify contrast and keyboard operation in a browser. Playwright/axe covers the sign-in view only; it does not establish full WCAG conformance.

## Design tooling

Figma and FigJam are recommended for future design system, prototype, and user-flow work. No Figma project is currently part of the repository. Keep the React implementation and design file synchronized if a design file is created.
