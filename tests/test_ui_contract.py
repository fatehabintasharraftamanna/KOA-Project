"""Source-level checks for the React UI; Playwright covers rendered behavior."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "frontend"


def test_frontend_entry_uses_react_typescript_and_responsive_page_root():
    page = (FRONTEND / "index.html").read_text(encoding="utf-8")
    entry = (FRONTEND / "src" / "main.tsx").read_text(encoding="utf-8")
    assert '<html lang="en">' in page
    assert 'id="root"' in page
    assert "main.tsx" in page
    assert "ReactDOM.createRoot" in entry


def test_frontend_uses_typed_same_origin_api_and_accessible_states():
    app = (FRONTEND / "src" / "App.tsx").read_text(encoding="utf-8")
    client = (FRONTEND / "src" / "api.ts").read_text(encoding="utf-8")
    assert '"/auth/status"' in app
    assert '"/login"' in app
    assert '"/readyz"' in app
    assert '"/predict"' in app
    assert '"/history?limit=20"' in app
    assert "aria-live" in app
    assert "credentials: 'same-origin'" in client
    assert "https://" not in client


def test_frontend_uses_tailwind_and_reduced_motion_rules():
    package = (FRONTEND / "package.json").read_text(encoding="utf-8")
    css = (FRONTEND / "src" / "styles.css").read_text(encoding="utf-8")
    assert '"tailwindcss"' in package
    assert "@media(prefers-reduced-motion:reduce)" in css
