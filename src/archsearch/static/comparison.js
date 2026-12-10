"use strict";
const ArchSearchComparison = (() => {
    "use strict";
    const latitudeLimit = 85.0511287798;
    const cameraTolerance = 1e-7;
    const providerTimeoutMs = 12000;
    function record(value) {
        return typeof value === "object" && value !== null && !Array.isArray(value);
    }
    function checkedApproval(value, key) {
        if (!record(value) || typeof value.number !== "string" || typeof value.source_url !== "string")
            return null;
        const number = value.number.normalize("NFKC");
        if (!/^GS\((?:19|20)\d{2}\)\d{1,8}号$/u.test(number))
            return null;
        try {
            const url = new URL(value.source_url);
            const official = ["tianditu.gov.cn", "mnr.gov.cn"].some(domain => url.hostname === domain || url.hostname.endsWith(`.${domain}`));
            return url.protocol === "https:" && official && !url.username && !url.password && !url.port
                && !decodeURIComponent(url.href).includes(key)
                ? { number: value.number, source_url: url.href } : null;
        }
        catch {
            return null;
        }
    }
    async function fetchMapJson(path) {
        const response = await fetch(path, { headers: { Accept: "application/json" }, signal: AbortSignal.timeout(providerTimeoutMs) });
        if (!response.ok)
            throw new Error("地图资源未能读取。");
        return response.json();
    }
    function settledCenter(latitude, longitude) {
        return [Math.max(-latitudeLimit, Math.min(latitudeLimit, latitude)), ArchSearchMapView.wrapLongitude(longitude, 0)];
    }
    function camera(map) {
        if (!map)
            return null;
        const center = map.getCenter();
        const [latitude, longitude] = settledCenter(center.lat, center.lng);
        return { center: [longitude, latitude], zoom: map.getZoom() };
    }
    function sharedZoom(zoom) { return Math.min(9, Math.max(1, zoom)); }
    function create({ modern, historical, initial, onSelect, onChanged, onEvidence }) {
        const byId = (id) => {
            const node = document.getElementById(id);
            if (!node)
                throw new Error(`对照地图控件不存在：${id}`);
            return node;
        };
        const optionalById = (id) => document.getElementById(id);
        const ui = {
            sync: optionalById("comparison-sync"), modernStatus: byId("comparison-modern-status"),
            modernBadge: optionalById("comparison-modern-badge"),
            attribution: optionalById("modern-map-attribution"), approval: optionalById("modern-map-approval"),
            reviewNumber: optionalById("modern-map-review-number"),
            warning: byId("tile-warning"), warningText: byId("tile-warning-text"),
            retryLand: byId("retry-modern-land"),
            evidence: optionalById("comparison-evidence"), evidenceTitle: optionalById("comparison-evidence-title"),
            evidenceDate: optionalById("comparison-evidence-date"), evidenceQuote: optionalById("comparison-evidence-quote"),
            evidenceSources: optionalById("comparison-evidence-sources"), evidenceOpen: optionalById("comparison-evidence-open"),
        };
        let displayed = modern ? "loading" : "unavailable";
        let approval = null;
        let sync = ui.sync ? initial.sync_centers : true;
        let syncing = false;
        let restoringCameras = false;
        let resizing = false;
        let activeDrag = null;
        const restoredZoom = sharedZoom(initial.history_view?.zoom ?? initial.modern_view?.zoom ?? historical?.getZoom() ?? modern?.getZoom() ?? 1);
        let alignedLegacyZoom = [initial.modern_view, initial.history_view].some(view => view !== null && view.zoom !== restoredZoom);
        let basemapPromise = null;
        let localLand = null;
        let official = null;
        let selected = null;
        let selectedMarker = null;
        let cameraActions = 0;
        let modernTouched = false, historicalTouched = false;
        let catalogueSignature = "";
        let candidateValues = [];
        const mapSizes = new Map();
        function recordMapSizes() {
            for (const map of [modern, historical])
                if (map) {
                    const size = map.getSize();
                    mapSizes.set(map, { x: size.x, y: size.y });
                }
        }
        recordMapSizes();
        const markers = new Map();
        const candidateLayer = historical && typeof L !== "undefined" ? L.layerGroup().addTo(historical) : null;
        let sourceRenderer = null;
        if (historical && typeof L !== "undefined") {
            const pane = historical.getPane("history-boundaries") ?? historical.createPane("history-boundaries");
            pane.style.zIndex = "350";
            sourceRenderer = L.canvas({ pane: "history-boundaries" });
        }
        const density = historical && sourceRenderer && typeof ArchSearchDensity !== "undefined"
            ? ArchSearchDensity.create({ map: historical, pane: "history-boundaries", renderer: sourceRenderer, cellSize: 128, cluster: false,
                onSelect: (id, opener) => onSelect(id, opener, { moveMap: false }) })
            : null;
        const catalogueLayer = density?.layer.addTo(historical) ?? null;
        if (modern) {
            for (const [name, order] of [["comparison-modern-land", 190], ["comparison-modern-tiles", 191], ["comparison-modern-labels", 200]]) {
                const pane = modern.getPane(name) ?? modern.createPane(name);
                pane.style.zIndex = String(order);
                pane.style.pointerEvents = "none";
            }
        }
        function changed() { render(); onChanged(); }
        function render() {
            if (ui.sync) {
                ui.sync.checked = sync;
                ui.sync.disabled = modern === null || historical === null;
            }
            ui.modernStatus.textContent = displayed === "tianditu" ? `天地图 · 矢量底图与中文注记${approval ? "" : " · 审图号待核验"}`
                : displayed === "natural" ? "本地自然轮廓 · 现代地理参照"
                    : displayed === "loading" ? "正在加载天地图；定位点可独立使用" : "现代底图暂不可用，定位点与资料仍保留";
            if (alignedLegacyZoom)
                ui.modernStatus.textContent += ` · 旧链接缩放已统一为 ${restoredZoom} 级，分别保留两图中心`;
            if (ui.modernBadge) {
                ui.modernBadge.textContent = displayed === "tianditu" ? "天地图"
                    : displayed === "natural" ? "本地自然轮廓" : displayed === "loading" ? "底图加载中" : "底图暂不可用";
                ui.modernBadge.dataset.basemap = displayed;
            }
            const official = displayed === "tianditu";
            const visibleApproval = official ? approval : null;
            if (ui.attribution)
                ui.attribution.hidden = !official;
            if (ui.approval) {
                ui.approval.textContent = visibleApproval ? `底图审图号 ${visibleApproval.number}` : official ? "审图号待核验" : "";
                if (visibleApproval)
                    ui.approval.href = visibleApproval.source_url;
                else
                    ui.approval.removeAttribute("href");
            }
            if (ui.reviewNumber) {
                ui.reviewNumber.textContent = visibleApproval?.number ?? "";
                ui.reviewNumber.hidden = !visibleApproval;
            }
            if (modern) {
                const container = modern.getContainer();
                const changedBasemap = container.dataset.basemap !== displayed;
                container.dataset.basemap = displayed;
                if (changedBasemap)
                    modern.fire("archsearch:basemapchange", { basemap: displayed });
            }
        }
        async function fallbackLand(map, reason) {
            approval = null;
            ui.warning.hidden = false;
            ui.warningText.textContent = reason;
            try {
                if (!localLand) {
                    const value = await fetchMapJson("/static/data/land.geojson");
                    const validate = ArchSearchHistory.validateCollection;
                    validate(value);
                    localLand = L.geoJSON(ArchSearchHistory.worldCopies(value), { pane: "comparison-modern-land", interactive: false,
                        attribution: "Natural Earth · Public Domain", style: { fillColor: "#eee9dc", fillOpacity: 1, color: "#9ca998", weight: 0.8 } }).addTo(map);
                }
                displayed = "natural";
                ui.warningText.textContent = `${reason}当前显示本地自然轮廓。`;
            }
            catch {
                displayed = "unavailable";
                ui.warningText.textContent = `${reason}本地自然轮廓也未能读取。`;
            }
        }
        function trackBasemap(task) {
            const pending = task.finally(() => {
                if (basemapPromise !== pending)
                    return;
                ui.retryLand.disabled = false;
                basemapPromise = null;
                changed();
            });
            basemapPromise = pending;
            return pending;
        }
        function mountTianditu(map, key, evidence) {
            const layers = [
                { name: "vec", pane: "comparison-modern-tiles", native: 18 },
                { name: "cva", pane: "comparison-modern-labels", native: 19 },
            ].map(({ name, pane, native }) => {
                const uri = `https://t{s}.tianditu.gov.cn/${name}_w/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0` +
                    `&LAYER=${name}&STYLE=default&TILEMATRIXSET=w&FORMAT=tiles&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}&tk=${encodeURIComponent(key)}`;
                return L.tileLayer(uri, { pane, subdomains: "01234567", minZoom: 1, maxNativeZoom: native, opacity: 0 });
            });
            official = layers;
            return new Promise(resolve => {
                const loadedTiles = new Set(), loadedLayers = new Set();
                let committed = false;
                const fail = () => {
                    if (official !== layers)
                        return;
                    official = null;
                    clearTimeout(timeout);
                    for (const layer of layers)
                        layer.remove();
                    if (!committed) {
                        resolve(false);
                        return;
                    }
                    displayed = "loading";
                    approval = null;
                    ui.retryLand.disabled = true;
                    render();
                    void trackBasemap(fallbackLand(map, "天地图瓦片未能加载。"));
                };
                const timeout = setTimeout(fail, providerTimeoutMs);
                try {
                    for (const layer of layers) {
                        layer.on("loading", () => {
                            loadedTiles.delete(layer);
                            loadedLayers.delete(layer);
                        });
                        layer.on("tileload", () => loadedTiles.add(layer));
                        layer.on("tileerror", fail);
                        layer.on("load", () => {
                            if (official !== layers || committed || !loadedTiles.has(layer))
                                return;
                            loadedLayers.add(layer);
                            if (loadedLayers.size !== layers.length)
                                return;
                            clearTimeout(timeout);
                            for (const current of layers)
                                current.setOpacity(1);
                            localLand?.remove();
                            localLand = null;
                            approval = evidence;
                            displayed = "tianditu";
                            ui.warning.hidden = true;
                            committed = true;
                            resolve(true);
                        });
                        layer.addTo(map);
                        if (official !== layers)
                            break;
                    }
                }
                catch {
                    fail();
                }
            });
        }
        function loadModernBasemap() {
            if (!modern || displayed === "tianditu")
                return Promise.resolve();
            if (basemapPromise)
                return basemapPromise;
            if (!localLand)
                displayed = "loading";
            ui.warning.hidden = true;
            ui.retryLand.disabled = true;
            render();
            return trackBasemap((async () => {
                try {
                    const config = await fetchMapJson("/api/maps/modern");
                    if (!record(config) || config.provider !== "tianditu" || typeof config.browser_key !== "string"
                        || !/^[A-Za-z0-9_-]{16,128}$/u.test(config.browser_key)) {
                        await fallbackLand(modern, "未配置可用的天地图浏览器端 Key。");
                        return;
                    }
                    if (await mountTianditu(modern, config.browser_key, checkedApproval(config.approval, config.browser_key)))
                        return;
                }
                catch { /* Keep credentials and upstream response details out of user-facing errors. */ }
                await fallbackLand(modern, "天地图暂未能加载。");
            })());
        }
        function applyCamera(map, center, zoom) {
            const actual = map.getCenter();
            const longitudeDelta = Math.abs(center[1] - actual.lng);
            if (Math.abs(center[0] - actual.lat) < cameraTolerance && longitudeDelta < cameraTolerance && zoom === map.getZoom())
                return;
            // Leaflet can resolve a same-zoom correction to a zero-pixel pan at the projection limit.
            const reset = Math.abs(actual.lat) > latitudeLimit + cameraTolerance || longitudeDelta > 180;
            const options = { animate: false, reset };
            map.setView(center, zoom, options);
        }
        function syncFrom(source, destination, copyCenter = sync) {
            if (syncing || restoringCameras)
                return;
            const actual = source.getCenter();
            const center = settledCenter(actual.lat, actual.lng);
            const zoom = sharedZoom(source.getZoom());
            syncing = true;
            try {
                applyCamera(source, center, zoom);
                if (destination) {
                    const other = destination.getCenter();
                    applyCamera(destination, copyCenter ? center : [other.lat, other.lng], zoom);
                }
            }
            finally {
                syncing = false;
            }
        }
        function hasSizeChanged(map) {
            const next = map.getSize(), previous = mapSizes.get(map);
            return previous !== undefined && (previous.x !== next.x || previous.y !== next.y);
        }
        function sizeChanged(map) {
            const changed = hasSizeChanged(map);
            const next = map.getSize();
            mapSizes.set(map, { x: next.x, y: next.y });
            return changed;
        }
        function invalidateSizes() {
            resizing = true;
            try {
                modern?.invalidateSize({ pan: true, animate: false });
                historical?.invalidateSize({ pan: true, animate: false });
            }
            finally {
                recordMapSizes();
                resizing = false;
            }
        }
        function prefersReducedMotion() {
            return typeof window !== "undefined" && typeof window.matchMedia === "function"
                && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        }
        function shouldAnimateZoom(map) {
            return map !== null && !prefersReducedMotion() && !Boolean(map._animatingZoom);
        }
        const animatingPartners = new Set();
        const partnerTimers = new Map();
        function clearPartnerAnimating(map) {
            animatingPartners.delete(map);
            const timer = partnerTimers.get(map);
            if (timer !== undefined) {
                clearTimeout(timer);
                partnerTimers.delete(map);
            }
        }
        function markPartnerAnimating(map) {
            clearPartnerAnimating(map);
            animatingPartners.add(map);
            partnerTimers.set(map, setTimeout(() => clearPartnerAnimating(map), 350));
        }
        function syncZoomAnim(source, destination, event) {
            if (syncing || restoringCameras || resizing || !destination || animatingPartners.has(source))
                return;
            const targetZoom = sharedZoom(event.zoom);
            const other = destination.getCenter();
            const targetCenter = sync ? settledCenter(event.center.lat, event.center.lng) : settledCenter(other.lat, other.lng);
            const longitudeDelta = Math.abs(targetCenter[1] - other.lng);
            if (Math.abs(targetCenter[0] - other.lat) < cameraTolerance && longitudeDelta < cameraTolerance && targetZoom === destination.getZoom())
                return;
            syncing = true;
            markPartnerAnimating(destination);
            try {
                destination.setView(targetCenter, targetZoom, { animate: shouldAnimateZoom(destination) });
            }
            finally {
                syncing = false;
            }
        }
        function syncLive(source, destination) {
            if (syncing || restoringCameras || resizing || !destination || animatingPartners.has(source) || animatingPartners.has(destination))
                return;
            if (activeDrag !== source && hasSizeChanged(source)) {
                sizeChanged(source);
                return;
            }
            const actual = source.getCenter();
            const zoom = sharedZoom(source.getZoom());
            const other = destination.getCenter();
            const targetCenter = sync
                ? [Math.max(-latitudeLimit, Math.min(latitudeLimit, actual.lat)), actual.lng]
                : [other.lat, other.lng];
            syncing = true;
            try {
                applyCamera(destination, targetCenter, zoom);
            }
            finally {
                syncing = false;
            }
        }
        function finishMove(source, destination) {
            if (animatingPartners.has(source)) {
                clearPartnerAnimating(source);
                return;
            }
            if (syncing || restoringCameras)
                return;
            if (resizing) {
                sizeChanged(source);
                return;
            }
            const resized = activeDrag !== source && sizeChanged(source);
            syncFrom(source, destination, sync && !resized);
            onChanged();
        }
        function positionSelection(coordinate) {
            syncing = true;
            try {
                for (const map of [modern, historical])
                    if (map) {
                        map.stop();
                        map.setView(settledCenter(coordinate[1], coordinate[0]), 4, { animate: shouldAnimateZoom(map) });
                    }
            }
            finally {
                syncing = false;
            }
            for (const map of [modern, historical])
                if (map)
                    sizeChanged(map);
            onChanged();
        }
        function restoreViews() {
            if ((initial.modern_view === null && initial.history_view === null) || modernTouched || historicalTouched)
                return;
            restoringCameras = true;
            try {
                for (const [map, view] of [[modern, initial.modern_view], [historical, initial.history_view]])
                    if (map) {
                        const actual = map.getCenter();
                        const center = view ? settledCenter(view.center[1], view.center[0]) : settledCenter(actual.lat, actual.lng);
                        map.setView(center, restoredZoom, { animate: false });
                    }
            }
            finally {
                restoringCameras = false;
            }
            for (const map of [modern, historical])
                if (map)
                    sizeChanged(map);
        }
        function attachMarker(id, title, coordinate, rank) {
            if (!historical || !candidateLayer)
                return null;
            const content = document.createElement("span");
            content.className = "site-marker";
            content.textContent = rank === null ? "选" : String(rank);
            content.setAttribute("aria-hidden", "true");
            const marker = L.marker([coordinate[1], ArchSearchMapView.wrapLongitude(coordinate[0], historical.getCenter().lng)], {
                icon: L.divIcon({ className: "site-marker-icon comparison-history-marker", html: content, iconSize: [30, 30], iconAnchor: [15, 15] }),
                keyboard: true, autoPanOnFocus: false, title,
            }).addTo(candidateLayer);
            const label = document.createElement("span");
            label.textContent = title;
            marker.bindTooltip(label, { direction: "top", offset: [0, -13] });
            marker.on("click", () => onSelect(id, marker.getElement() ?? null));
            const icon = marker.getElement();
            icon?.setAttribute("aria-label", `历史图${rank === null ? "选中地点" : `候选 ${rank}`}：${title}，打开来源资料`);
            icon?.addEventListener("keydown", (event) => { if (event.key === " " || event.key === "Enter") {
                event.preventDefault();
                event.stopPropagation();
                marker.fire("click");
            } });
            return marker;
        }
        function renderSelection() {
            for (const [id, marker] of markers) {
                const active = id === selected?.id;
                marker.getElement()?.classList.toggle("is-selected", active);
                marker.getElement()?.setAttribute("aria-pressed", String(active));
                marker.setZIndexOffset(active ? 1500 : 0);
            }
            density?.select(selected?.id ?? null);
            historical?.fire("archsearch:markerschange");
        }
        function setCandidates(values, fit = true) {
            candidateValues = values;
            candidateLayer?.clearLayers();
            selectedMarker = null;
            markers.clear();
            for (const value of values)
                if (ArchSearchMapView.locationStatus(value.repr_point) === "mapped" && value.repr_point) {
                    const marker = attachMarker(value.id, value.title, value.repr_point, value.rank);
                    if (marker)
                        markers.set(value.id, marker);
                }
            if (fit)
                fitCandidates();
            renderSelection();
        }
        function fitCandidates() {
            const maps = [modern, historical].filter((map) => map !== null);
            if (!maps.length)
                return;
            const coordinates = candidateValues.filter((item) => ArchSearchMapView.locationStatus(item.repr_point) === "mapped").map((item) => [item.repr_point[1], item.repr_point[0]]);
            syncing = true;
            try {
                let center = { lat: 20, lng: 0 }, zoom = 1;
                if (coordinates.length) {
                    const bounds = L.latLngBounds(ArchSearchMapView.wrapCoordinates(coordinates));
                    zoom = sharedZoom(Math.min(4, ...maps.map(map => map.getBoundsZoom(bounds, false, L.point(70, 70)))));
                    const reference = maps[0];
                    reference.stop();
                    reference.fitBounds(bounds, { maxZoom: zoom, padding: [35, 35], animate: false });
                    center = reference.getCenter();
                }
                for (const map of maps) {
                    map.stop();
                    map.setView(settledCenter(center.lat, center.lng), zoom, { animate: false });
                }
            }
            finally {
                syncing = false;
            }
            for (const map of maps)
                sizeChanged(map);
            onChanged();
        }
        function setCatalogue(values, visible) {
            const signature = visible ? JSON.stringify(values) : "hidden";
            if (signature === catalogueSignature)
                return;
            catalogueSignature = signature;
            if (!historical || !catalogueLayer || !density)
                return;
            density.setData(values);
            if (visible && !historical.hasLayer(catalogueLayer))
                catalogueLayer.addTo(historical);
            else if (!visible && historical.hasLayer(catalogueLayer))
                historical.removeLayer(catalogueLayer);
            renderSelection();
        }
        function setSelection(value, focus = false) {
            selectedMarker?.remove();
            selectedMarker = null;
            selected = value;
            if (ui.evidence)
                ui.evidence.hidden = value === null;
            ui.evidenceSources?.replaceChildren();
            if (ui.evidenceQuote)
                ui.evidenceQuote.textContent = "";
            if (!value) {
                renderSelection();
                return;
            }
            if (ui.evidenceTitle)
                ui.evidenceTitle.textContent = value.title;
            const phase = value.phase;
            if (phase) {
                const date = (year) => year === null ? "未提供" : ArchSearchHistory.formatYear(year);
                const dates = phase.start_year === phase.end_year ? date(phase.start_year) : `${date(phase.start_year)} — ${date(phase.end_year)}`;
                const exact = phase.precision === "exact_year" && phase.start_year !== null && phase.start_year !== 0 && phase.start_year === phase.end_year;
                const precision = exact ? "明确单年事件" : phase.precision === "approximate_year" ? "约略年份，不推断单年"
                    : phase.precision === "range" ? "区间年代，不选取任意一年" : phase.precision === "period" ? "时期描述，未确定单年" : "来源日期未明确单年";
                if (ui.evidenceDate)
                    ui.evidenceDate.textContent = `来源阶段：${phase.label} · ${dates} · ${precision}；实际背景见右图年份与联动状态。定位点不代表历史政治归属。`;
                if (ui.evidenceQuote)
                    ui.evidenceQuote.textContent = phase.sources[0]?.excerpt ?? "";
                if (ui.evidenceSources) {
                    for (const source of phase.sources) {
                        try {
                            const url = new URL(source.uri);
                            if (!["http:", "https:"].includes(url.protocol))
                                continue;
                            const link = document.createElement("a");
                            link.href = url.href;
                            link.textContent = source.title;
                            link.target = "_blank";
                            link.rel = "noopener noreferrer";
                            ui.evidenceSources.append(link);
                        }
                        catch { /* Invalid source links remain available in the original record. */ }
                    }
                }
            }
            else if (ui.evidenceDate) {
                ui.evidenceDate.textContent = `${value.status === "insufficient" ? "已核验但断代未确定" : "尚无经过核验的历史阶段"}；当前资料没有明确单年，实际背景见右图年份与联动状态。定位点不代表历史政治归属。`;
            }
            if (ui.evidenceQuote)
                ui.evidenceQuote.hidden = !ui.evidenceQuote.textContent;
            if (value.repr_point && ArchSearchMapView.locationStatus(value.repr_point) === "mapped") {
                if (!markers.has(value.id))
                    selectedMarker = attachMarker(value.id, value.title, value.repr_point, null);
                selectedMarker?.getElement()?.classList.add("is-selected");
                if (focus)
                    positionSelection(value.repr_point);
            }
            renderSelection();
        }
        function focusSelected({ preserveCamera = false } = {}) {
            if (preserveCamera || (modern === null && historical === null) || !selected?.repr_point || ArchSearchMapView.locationStatus(selected.repr_point) !== "mapped")
                return false;
            const coordinate = selected.repr_point;
            modernTouched = true;
            historicalTouched = true;
            cameraActions++;
            alignedLegacyZoom = false;
            render();
            positionSelection(coordinate);
            return modern !== null || historical !== null;
        }
        if (modern) {
            modern.on("zoomanim", (event) => syncZoomAnim(modern, historical, event));
            modern.on("drag move zoom", () => syncLive(modern, historical));
            modern.on("resize", () => { sizeChanged(modern); });
            modern.on("moveend", () => finishMove(modern, historical));
        }
        if (historical) {
            historical.on("zoomanim", (event) => syncZoomAnim(historical, modern, event));
            historical.on("drag move zoom", () => syncLive(historical, modern));
            historical.on("resize", () => { sizeChanged(historical); });
            historical.on("moveend", () => {
                for (const marker of [...markers.values(), ...(selectedMarker ? [selectedMarker] : [])]) {
                    const value = marker.getLatLng();
                    const longitude = ArchSearchMapView.wrapLongitude(value.lng, historical.getCenter().lng);
                    if (value.lng !== longitude)
                        marker.setLatLng([value.lat, longitude]);
                }
                finishMove(historical, modern);
            });
        }
        for (const [map, other, touch] of [
            [modern, historical, () => { modernTouched = true; cameraActions++; alignedLegacyZoom = false; render(); }],
            [historical, modern, () => { historicalTouched = true; cameraActions++; alignedLegacyZoom = false; render(); }],
        ]) {
            if (!map)
                continue;
            map.on("dragstart", () => {
                clearPartnerAnimating(map);
                activeDrag = map;
                recordMapSizes();
                other?.stop();
                touch();
            });
            map.on("dragend", () => {
                if (activeDrag === map)
                    activeDrag = null;
            });
            for (const event of ["pointerdown", "wheel", "keydown"])
                map.getContainer().addEventListener(event, touch, { passive: true });
        }
        ui.retryLand.addEventListener("click", () => { void loadModernBasemap(); });
        ui.sync?.addEventListener("change", () => {
            modernTouched = true;
            historicalTouched = true;
            cameraActions++;
            alignedLegacyZoom = false;
            sync = ui.sync?.checked ?? true;
            if (modern && historical)
                syncFrom(modern, historical);
            changed();
        });
        ui.evidenceOpen?.addEventListener("click", onEvidence);
        restoreViews();
        if (typeof ResizeObserver !== "undefined") {
            const observer = new ResizeObserver(() => { invalidateSizes(); });
            if (modern)
                observer.observe(modern.getContainer());
            if (historical)
                observer.observe(historical.getContainer());
        }
        render();
        if (modern)
            void loadModernBasemap();
        return {
            setCandidates, fitCandidates, setCatalogue, setSelection, focusSelected, invalidateSizes,
            getHistoricalRenderer: () => sourceRenderer,
            noteInteraction() { modernTouched = true; historicalTouched = true; cameraActions++; alignedLegacyZoom = false; render(); },
            actionVersion: () => cameraActions,
            restoreInitialViews: restoreViews,
            getMarker: (id) => markers.get(id) ?? null,
            state: () => ({ modern_basemap: "tianditu", sync_centers: sync, modern_view: camera(modern), history_view: camera(historical) }),
            snapshot: (view) => ({
                layout: (typeof window !== "undefined" && window.matchMedia("(max-width: 620px)").matches ? "stacked" : "side-by-side"), sync_centers: sync,
                modern: { role: "modern-location", basemap: displayed, view: camera(modern), approval: displayed === "tianditu" ? approval : null },
                historical: { role: "historical-polities", basemap: view ? "natural" : null, view: camera(historical),
                    year: view?.year ?? null, boundaries: view?.boundaries ?? false, frame_id: view?.frame_id ?? null, source_version: view?.source_version ?? null },
            }),
        };
    }
    return { create, camera };
})();
//# sourceMappingURL=comparison.js.map