from html.parser import HTMLParser
from pathlib import Path

from fastapi.testclient import TestClient

from archsearch.api import create_app
from archsearch.domain import Site


class LocalAssets(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.assets: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag in {"script", "img"} and values.get("src"):
            self.assets.append(str(values["src"]))
        if tag == "link" and values.get("rel") == "stylesheet":
            self.assets.append(str(values["href"]))


def test_frontend_assets_are_served_locally_without_a_model(
    tmp_path: Path, sample_sites: list[Site],
) -> None:
    with TestClient(create_app(home=tmp_path, sites=sample_sites)) as client:
        for route in ("/", "/explore"):
            page = client.get(route)
            assert page.status_code == 200
            assert "考古图志" in page.text
            assets = LocalAssets()
            assets.feed(page.text)
            assert assets.assets
            for uri in assets.assets:
                assert uri.startswith("/static/")
                response = client.get(uri)
                assert response.status_code == 200, uri
                assert response.content
        assert client.get("/api/status").json()["semantic"]["ready"] is False
        assert client.get("/static/vendor/leaflet/images/marker-icon.png").status_code == 200


def test_homepage_and_legacy_workbench_links(tmp_path: Path, sample_sites: list[Site]) -> None:
    with TestClient(create_app(home=tmp_path, sites=sample_sites)) as client:
        landing = client.get("/?utm_source=bookmark", follow_redirects=False)
        assert landing.status_code == 200
        assert 'href="/explore"' in landing.text
        assert 'id="search-form"' not in landing.text

        legacy_queries = (
            "q=%E9%81%97%E5%9D%80+%2B&mode=semantic&tag=a&tag=b",
            "site=auth%3Agb-shakespeare%3Agrave&phase=burial-1616",
            "history_view=0%2C25%2C2",
            "browse_country=GB&points=1",
        )
        for query in legacy_queries:
            redirect = client.get(f"/?{query}", follow_redirects=False)
            assert redirect.status_code == 307
            assert redirect.headers["location"] == f"/explore?{query}"

        workbench = client.get(f"http://testserver/?{legacy_queries[0]}#map")
        assert workbench.status_code == 200
        assert workbench.url.path == "/explore"
        assert workbench.url.fragment == "map"
        assert 'id="search-form"' in workbench.text
        assert 'href="/" aria-label="考古图志首页"' in workbench.text
