from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEBSITE = ROOT / "website"


class LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[dict[str, str | None]] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if tag == "a":
            self.links.append(attributes)
        if attributes.get("id"):
            self.ids.add(attributes["id"])


def test_landing_page_uses_one_app_link_config():
    config = (WEBSITE / "config.js").read_text(encoding="utf-8")
    index = (WEBSITE / "index.html").read_text(encoding="utf-8")

    assert config.count("http://localhost:8501") == 1
    assert "http://localhost:8501" not in index
    assert 'data-config-url="appUrl"' in index


def test_landing_page_has_real_sections_and_links():
    index = (WEBSITE / "index.html").read_text(encoding="utf-8")
    parser = LinkParser()
    parser.feed(index)

    assert {"detect", "explain", "fix", "how-it-works", "before-after"} <= parser.ids
    assert any(link.get("data-config-url") == "githubUrl" for link in parser.links)
    assert any(link.get("data-config-url") == "manualUrl" for link in parser.links)
    assert any(link.get("data-config-url") == "appUrl" for link in parser.links)


def test_landing_page_has_static_fallback_and_reduced_motion():
    styles = (WEBSITE / "styles.css").read_text(encoding="utf-8")
    script = (WEBSITE / "script.js").read_text(encoding="utf-8")

    assert "static-3d" in styles
    assert "prefers-reduced-motion" in styles
    assert "window.THREE" in script
    assert "enableStaticFallback" in script


def test_landing_page_readme_explains_run_and_link_tests():
    readme = (WEBSITE / "README.md").read_text(encoding="utf-8")

    assert "python -m http.server" in readme
    assert "http://localhost:8000/website/" in readme
    assert "http://localhost:8501" in readme
    assert "GitHub" in readme
