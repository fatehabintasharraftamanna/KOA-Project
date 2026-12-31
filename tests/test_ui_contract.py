"""Static UI contract checks; these do not replace rendered-browser testing."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "app" / "static" / "index.html"


class UIContractParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.by_id = {}
        self.elements = []
        self.inline_script = []
        self._in_script = False

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        self.elements.append((tag, values))
        if "id" in values:
            self.ids.append(values["id"])
            self.by_id[values["id"]] = (tag, values)
        if tag == "script" and not values.get("src"):
            self._in_script = True

    def handle_endtag(self, tag):
        if tag == "script":
            self._in_script = False

    def handle_data(self, data):
        if self._in_script:
            self.inline_script.append(data)


def _page():
    parser = UIContractParser()
    parser.feed(PAGE.read_text(encoding="utf-8"))
    return parser


def test_page_has_unique_ids_and_named_upload_controls():
    page = _page()
    assert all(count == 1 for count in Counter(page.ids).values())
    chooser_tag, chooser = page.by_id["file"]
    drop_tag, drop = page.by_id["drop"]
    assert chooser_tag == "input"
    assert chooser["type"] == "file" and "multiple" in chooser
    assert chooser.get("aria-label")
    assert drop_tag == "div" and drop.get("role") == "button"
    assert drop.get("tabindex") == "0" and drop.get("aria-controls") == "file"


def test_login_feedback_history_and_results_landmarks_exist():
    page = _page()
    for element_id in ["auth-gate", "login-form", "auth-message", "workspace", "results", "history", "history-message", "history-rows", "logout"]:
        assert element_id in page.by_id
    assert page.by_id["auth-gate"][1].get("aria-labelledby") == "auth-title"
    assert page.by_id["auth-message"][1].get("aria-live") == "polite"


def test_ui_uses_expected_same_origin_api_contract():
    script = "".join(_page().inline_script)
    for endpoint in ["/auth/status", "/login", "/logout", "/status", "/analysis-batches", "/predict", "/history?limit=20", "/history/summary"]:
        assert endpoint in script
    assert "fetch('https://" not in script and 'fetch("https://' not in script


def test_responsive_breakpoints_and_reduced_motion_rules_exist():
    css = PAGE.read_text(encoding="utf-8")
    for breakpoint in ["850px", "650px", "390px"]:
        assert f"@media (max-width: {breakpoint})" in css
    assert "@media (prefers-reduced-motion: reduce)" in css
