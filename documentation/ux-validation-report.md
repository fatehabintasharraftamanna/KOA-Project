# UX and Accessibility Validation Status

The browser interface was migrated from a single static page to React and TypeScript. This report describes the current automated validation setup; the older Flask/static-page inspection is historical and does not validate the current interface.

## Current evidence

- The React sign-in view has a labeled username/password form, named actions, semantic main/header/footer landmarks, a skip link, visible focus styling, and live status/error regions.
- Playwright and axe-core are configured to exercise the sign-in view and selected WCAG 2.2 A/AA automated rules.
- The frontend supports responsive styles and a reduced-motion preference.
- The source includes a pytest contract check for the React entry, API client, and accessibility state.

## Not yet validated

No current Playwright run, rendered-browser review, screen-reader session, real inference workflow, Lighthouse run, or participant study has been completed for this React migration. Automated axe checks are not a complete WCAG audit. The user interface still needs manual keyboard and screen-reader review at desktop/mobile sizes, plus a safe end-to-end run with authorized model/runtime inputs.

Do not claim WCAG conformance or usability-study results from the configured tests alone. The design tokens and responsive behavior are documented in the [UI Design System and Developer Handoff](ui-design-specification.md).
