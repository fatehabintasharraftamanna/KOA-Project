# UI/UX Design Notes

The current KOA research interface uses React and TypeScript. The design prioritizes a clear local sign-in/setup gate, an explicit model-ready state, a short upload-to-results path, and a visible research-use limitation.

The signed-in flow is: check model status → select/remove local files → analyze one image at a time → inspect KL probabilities and Grad-CAM → review/delete saved summaries → sign out. The browser keeps current image/result state in memory; the PostgreSQL history stores minimized summary fields only.

The interface has responsive layout rules, visible keyboard focus, native form labels, text feedback, and reduced-motion support. The current Playwright/axe check only covers the sign-in view and has not yet been run. Manual browser, screen-reader, mobile, and real inference validation remain outstanding. See the [UI Design System](ui-design-specification.md) and [UX validation status](ux-validation-report.md).
