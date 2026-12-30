import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from fastapi.testclient import TestClient

from archsearch.api import create_app
from archsearch.domain import Geography, Site, SourceReference


class LocalAssets(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.assets: list[str] = []
        self.elements: list[dict[str, str | None]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        self.elements.append(values)
        if tag in {"script", "img"} and values.get("src"):
            self.assets.append(str(values["src"]))
        if tag == "link" and values.get("rel") in {"stylesheet", "icon"}:
            self.assets.append(str(values["href"]))


def test_frontend_assets_are_served_locally_without_a_model(
    tmp_path: Path, sample_sites: list[Site],
) -> None:
    with TestClient(create_app(home=tmp_path, sites=sample_sites)) as client:
        for route in ("/", "/explore", "/judging"):
            page = client.get(route)
            assert page.status_code == 200
            assert "考古图志" in page.text
            assets = LocalAssets()
            assets.feed(page.text)
            assert "/static/favicon.ico" in assets.assets
            for uri in assets.assets:
                assert uri.startswith("/static/")
                response = client.get(uri)
                assert response.status_code == 200, uri
                assert response.content
        icon = client.get("/favicon.ico", follow_redirects=False)
        assert icon.status_code == 200 and icon.headers["content-type"] == "image/x-icon"
        assert icon.content.startswith(b"\x00\x00\x01\x00")
        assert icon.content == client.get("/static/favicon.ico").content
        head = client.head("/favicon.ico", follow_redirects=False)
        assert head.status_code == 200 and not head.content
        assert client.get("/api/status").json()["semantic"]["ready"] is False
        assert client.get("/static/vendor/leaflet/images/marker-icon.png").status_code == 200


def test_landing_controls_and_deep_links_resolve(
    tmp_path: Path, sample_sites: list[Site], shipped_corpus: list[Site],
) -> None:
    page = LocalAssets()
    with TestClient(create_app(home=tmp_path, sites=sample_sites)) as client:
        page.feed(client.get("/").text)

    ids = [item["id"] for item in page.elements if "id" in item]
    assert len(ids) == len(set(ids))
    radios = [item for item in page.elements if item.get("name") == "plate"]
    assert len(radios) >= 2 and sum("checked" in item for item in radios) == 1
    assert all(item.get("type") == "radio" and item.get("aria-label") for item in radios)
    labels = [item["for"] for item in page.elements if "for" in item]
    assert all(labels.count(item["id"]) == 2 for item in radios)
    previews = {item["id"] for item in page.elements if "popover" in item}
    assert previews and previews == {
        item["popovertarget"] for item in page.elements if "popovertarget" in item
    }

    sites = {site.id: site for site in shipped_corpus}
    linked = set()
    for item in page.elements:
        url = urlsplit(item.get("href") or "")
        if not url.netloc and url.fragment:
            assert url.fragment in ids
        query = parse_qs(url.query)
        if url.path == "/explore" and "site" in query:
            site = sites[query["site"][0]]
            assert site.repr_point is not None
            if "phase" in query:
                assert query["phase"][0] in {phase.id for phase in site.chronology.phases}
            linked.add(site.id)
    assert len(linked) >= len(radios)


def test_opening_overlays_focuses_noninteractive_content(
    tmp_path: Path, sample_sites: list[Site],
) -> None:
    with TestClient(create_app(home=tmp_path, sites=sample_sites)) as client:
        for path in ("/", "/explore"):
            page = LocalAssets()
            page.feed(client.get(path).text)
            targets = [item for item in page.elements if "autofocus" in item]
            assert all(item.get("tabindex") == "-1" for item in targets)
            if path == "/":
                previews = [item for item in page.elements if "popover" in item]
                assert previews and targets == previews
            else:
                assert {item["id"] for item in targets} == {"detail-panel", "llm-settings-title"}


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


def test_only_landing_shows_navigation_and_complete_reference(
    tmp_path: Path, sample_sites: list[Site],
) -> None:
    with TestClient(create_app(home=tmp_path, sites=sample_sites)) as client:
        landing = client.get("/").text
        workbench = client.get("/explore").text
        for page in (landing, workbench):
            assert "ARCHSEARCH" in page
            assert 'href="/" aria-label="考古图志首页"' in page
            assert "<!-- site:" not in page
        assert 'aria-label="首页导航"' in landing and 'href="/#reference"' in landing
        assert 'id="reference-usage"' in landing and "先发现，再核验。" in landing
        assert 'id="reference-limits"' in landing and "分数与匹配" in landing
        assert 'id="reference-sources"' in landing and "Singapore Open Data Licence 1.0" in landing
        assert 'class="site-header-action" href="/explore">进入工作台' in landing
        assert "<script" not in landing
        assert 'class="site-nav"' not in workbench
        assert 'class="site-header-action"' not in workbench
        assert 'id="workspace-reference"' not in workbench
        assert 'id="reference-sources"' not in workbench
        assert 'id="mode-explanation"' not in workbench
        assert 'id="example-hint"' not in workbench
        assert 'id="search-filters"' not in workbench
        assert 'id="type-filter"' not in workbench
        assert 'id="limit-filter"' not in workbench
        assert 'id="comparison-sync"' not in workbench
        assert 'id="fit-map"' not in workbench
        assert 'id="previous-result"' not in workbench
        assert 'id="next-result"' not in workbench
        assert 'class="map-density-note"' not in workbench
        assert 'class="result-tools-description"' not in workbench
        assert 'id="llm-result-note"' not in workbench
        assert '<select id="llm-provider"' not in workbench
        assert 'OpenAI 兼容 API' in workbench
        assert workbench.index('id="workspace-examples"') < workbench.index('id="search-button"')
        assert 'id="llm-provider-note"' not in workbench
        assert 'id="llm-feedback"' not in workbench
        assert 'class="llm-method-note"' not in workbench
        assert 'class="llm-security-note"' not in workbench
        assert 'value="ollama"' not in workbench
        assert 'value="openai"' in workbench
        assert re.search(
            r'<details\b(?=[^>]*\bid="workspace-examples")[^>]*\sopen(?:\s|>)', workbench,
        )
        assert 'id="llm-open-settings"' not in landing
        assert 'id="status-dot"' not in landing
        assert 'id="llm-open-settings" class="site-header-settings"' in workbench
        assert 'href="/judging"' in workbench
        judging = client.get("/judging").text
        assert 'href="/explore"' in judging
        assert client.get("/static/judging.html").text == judging
        assert 'id="status-dot"' in workbench and 'id="settings-status-dot"' in workbench
        assert 'id="refresh-status"' in workbench and 'id="query"' in workbench
        header_match = re.search(r"<header\b[^>]*>([\s\S]*?)</header>", workbench)
        assert header_match is not None
        assert 'id="llm-open-settings"' in header_match[1]
        assert 'id="status-dot"' in header_match[1]
        assert 'id="runtime-label"' not in header_match[1]
        assert 'id="llm-active-model"' not in header_match[1]
        dialog_match = re.search(
            r'<dialog\b[^>]*id="llm-settings"[^>]*>([\s\S]*?)</dialog>', workbench,
        )
        assert dialog_match is not None
        assert 'id="refresh-status"' in dialog_match[1]
        assert 'id="runtime-label"' in dialog_match[1]
        assert 'id="llm-active-model"' in dialog_match[1]
        assert re.search(r'<body\b[^>]*\bclass="[^"]*\bworkbench-idle\b', workbench)
        assert re.search(r'<section\b(?=[^>]*\bid="workspace")[^>]*\shidden(?:\s|>)', workbench)
        assert client.get("/static/landing.html").text == landing
        assert client.get("/static/index.html").text == workbench


def test_landing_corpus_figures_follow_current_catalogue(
    tmp_path: Path, sample_sites: list[Site],
) -> None:
    source = SourceReference(
        id="landing-geography", title="Fixture membership", uri="https://example.org/catalogue",
        publisher="Fixture source", license="CC0",
    )
    sample_sites[0] = sample_sites[0].model_copy(update={"geography": Geography(
        countries=["CN", "JP"], regions=["asia-pacific"], source=source,
    )})
    with TestClient(create_app(home=tmp_path, sites=sample_sites)) as client:
        coverage = client.get("/api/coverage").json()
        period = client.get("/api/status").json()["corpus"]["period"]
        figures = {
            "corpus-records": f"{coverage['total']:,}",
            "corpus-countries": f"{len(coverage['countries']):,}",
            "corpus-regions": f"{len(coverage['regions']):,}",
            "corpus-period": period,
        }
        landing = client.get("/").text
        for element_id, value in figures.items():
            match = re.search(rf'id="{element_id}">([^<]+)', landing)
            assert match is not None and match[1].strip() == value
