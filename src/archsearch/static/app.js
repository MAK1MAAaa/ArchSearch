"use strict";
(() => {
    "use strict";
    if (document.body.dataset.page === "judging") {
        void mountJudging();
        return;
    }
    function byId(id, expected) {
        const node = document.getElementById(id);
        if (!(node instanceof expected))
            throw new Error(`页面元素不存在或类型错误：${id}`);
        return node;
    }
    const ui = {
        basic: byId("mode-basic", HTMLInputElement),
        research: byId("mode-research", HTMLInputElement),
        experiment: byId("mode-experiment", HTMLInputElement),
        method: document.getElementById("experiment-method"),
        researchResult: byId("experiment-result", HTMLElement),
        form: byId("search-form", HTMLFormElement), query: byId("query", HTMLInputElement), searchButton: byId("search-button", HTMLButtonElement),
        buttonLabel: byId("search-button-label", HTMLSpanElement),
        examplesMenu: byId("workspace-examples", HTMLDetailsElement),
        preparationNote: byId("preparation-note", HTMLDivElement), preparationReason: byId("preparation-reason", HTMLParagraphElement),
        requestError: byId("request-error", HTMLDivElement), announcement: byId("announcement", HTMLParagraphElement),
        statusDot: byId("status-dot", HTMLSpanElement), settingsStatusDot: byId("settings-status-dot", HTMLSpanElement),
        runtimeLabel: byId("runtime-label", HTMLSpanElement),
        workspace: byId("workspace", HTMLElement),
        mapComparison: byId("map-comparison", HTMLDivElement),
        searchMotion: byId("search-motion", HTMLDivElement),
        searchPhrases: byId("search-phrases", HTMLDivElement),
        resultsPanel: byId("results-panel", HTMLDivElement), resultCount: byId("result-count", HTMLSpanElement),
        resultSummary: byId("result-summary", HTMLParagraphElement), activeMode: byId("active-mode", HTMLSpanElement),
        resultContext: byId("result-context", HTMLDListElement),
        enhancementQueriesDisclosure: byId("llm-result-queries", HTMLDetailsElement),
        enhancementQueries: byId("llm-result-query-list", HTMLOListElement),
        resultTools: byId("result-tools", HTMLDivElement), copyLink: byId("copy-search-link", HTMLButtonElement),
        exportResults: byId("export-results", HTMLButtonElement), toolsFeedback: byId("result-tools-feedback", HTMLParagraphElement),
        shareLinkPanel: byId("share-link-panel", HTMLDivElement), shareLink: byId("share-link", HTMLInputElement),
        list: byId("results-list", HTMLOListElement), empty: byId("results-empty", HTMLDivElement), emptyTitle: byId("empty-title", HTMLHeadingElement),
        emptyDescription: byId("empty-description", HTMLParagraphElement), loading: byId("loading-state", HTMLDivElement),
        detailPanel: byId("detail-panel", HTMLElement), detailContent: byId("detail-content", HTMLDivElement),
        detailDialog: byId("detail-dialog", HTMLDialogElement),
        exportSiteEvidence: byId("export-site-evidence", HTMLButtonElement),
        siteExportFeedback: byId("site-export-feedback", HTMLParagraphElement),
        openSelectedDetail: byId("open-selected-detail", HTMLButtonElement),
        tileWarning: byId("tile-warning", HTMLDivElement), tileWarningText: byId("tile-warning-text", HTMLSpanElement),
        mapEmptyLabel: byId("map-empty-label", HTMLDivElement), viewportCount: byId("viewport-count", HTMLElement),
        searchProgress: byId("search-progress", HTMLDivElement), progressLabel: byId("search-progress-label", HTMLParagraphElement),
        cancelSearch: byId("cancel-search", HTMLButtonElement), retryPanel: byId("retry-panel", HTMLDivElement),
        retrySearch: byId("retry-search", HTMLButtonElement), serviceError: byId("service-error", HTMLDivElement),
        selectionSummary: byId("selection-summary", HTMLParagraphElement), selectionActions: byId("selection-actions", HTMLDivElement),
        locateSelected: byId("locate-selected", HTMLButtonElement),
    };
    const state = {
        corpusReady: false, semanticReady: false, statusLoaded: false, searching: false,
        hasSearched: false, displayedMode: null, results: [], selectedId: null, selectedSite: null, selectionMarker: null, typeLabels: new Map(),
        completedSearch: null, restoringLink: false, detailOpener: null,
        searchController: null, detailController: null, searchSequence: 0,
        activeSearch: null, failedSearch: null, searchFeedback: null, statusError: null,
        map: null, markerLayer: null, markers: new Map(),
    };
    const initialUrl = new URL(window.location.href);
    const initialLink = ArchSearchResearch.parseLink(initialUrl);
    const initialView = ArchSearchResearch.parseView(initialUrl);
    const initialComparison = ArchSearchResearch.parseComparison(initialUrl);
    let pendingLink = initialView.error || initialComparison.error ? null : initialLink.request;
    let unresolvedSearchLink = pendingLink;
    let restoringSearchController = null;
    let linkError = initialLink.error ?? initialView.error ?? initialComparison.error;
    let invalidLink = linkError !== null;
    let pendingSelectionRestore = !invalidLink && initialView.selection.site !== null;
    // Old workbench URLs could record drifting centers even at the default world zoom.
    const hasStandaloneMapView = !invalidLink && !initialLink.request && !initialView.selection.site
        && ((initialView.view?.year ?? 117) !== 117 || !initialComparison.state.sync_centers
            || [initialComparison.state.modern_view, initialComparison.state.history_view].some((view) => (view?.zoom ?? 1) > 1));
    let currentLink = window.location.href;
    let runtimeRefresh = null;
    let mapView = null;
    let registeredAreas = null;
    let currentCorpusVersion = null;
    let verifiedDetail = null;
    let currentRegisteredAreasVersion = null;
    let historyView = null;
    let historyStatus;
    let selectedPhaseId = null;
    let restoringView = true;
    let initialStatePending = true;
    let llmView = null;
    let historicalMap = null;
    let mapComparison = null;
    const fieldLabels = {
        title: "地点名称", names: "别名", description: "原始描述", description_zh: "中文描述／译文", source_refs: "来源资格片段", types: "地点类型",
        periods: "原始时期", details: "原始补充记录", search_text: "检索文本",
    };
    const { primaryTypeLabels, confidenceLabels, certaintyLabels, sourceLabel, periodLabel, sourceYear } = ArchSearchResearch;
    function element(tag, className, text) {
        const node = document.createElement(tag);
        if (className)
            node.className = className;
        if (text !== undefined && text !== null)
            node.textContent = String(text);
        return node;
    }
    function strings(values) {
        return Array.isArray(values)
            ? values.filter((value) => typeof value === "string" && Boolean(value.trim()))
            : [];
    }
    function labelFromId(value) {
        if (typeof value !== "string")
            return "未提供";
        const tail = value.replace(/\/$/, "").split(/[\/#]/).pop() || value;
        return tail.replace(/[_-]/g, " ") || value;
    }
    function typeLabel(value) {
        return state.typeLabels.get(value) || primaryTypeLabels[value] || labelFromId(value);
    }
    function displayTitle(site) {
        return !site.title.trim() || site.title.trim().toLowerCase() === "untitled"
            ? `未命名地点 · #${site.id}` : site.title;
    }
    function hasSourceText(value) {
        return Boolean(value.trim()) && !["none", "null"].includes(value.trim().toLowerCase());
    }
    function chineseDescriptionLabel(site) {
        return ArchSearchResearch.descriptionLabel(site, "zh");
    }
    function sourceExcerpt(site) {
        const merimee = ArchSearchResearch.parseMerimeeSource(site);
        if (merimee) {
            const source = merimee.source_record;
            return { label: "来源 Commune · 原记录范围（完整原文见详情）", text: `${source.Commune_forme_editoriale}\n${merimee.scope.literal}`, lang: "fr" };
        }
        const minas = ArchSearchResearch.parseMinasSource(site);
        if (minas) {
            const classes = [...new Set(minas.map((row) => row.classe_subclasse))];
            const municipalities = [...new Set(minas.map((row) => row.municipio))];
            return { label: "原登记分类 · 来源行市镇", text: `${classes.join(" / ")}\n${municipalities.join(" / ")}`, lang: "pt-BR", structured: true };
        }
        if (site.description_zh && hasSourceText(site.description_zh))
            return { label: chineseDescriptionLabel(site), text: site.description_zh };
        if (site.description.startsWith("An ancient place, cited:") && hasSourceText(site.details)) {
            return { label: "目录补充原文", text: site.details };
        }
        if (hasSourceText(site.description))
            return { label: ArchSearchResearch.descriptionLabel(site, "en"), text: site.description };
        if (site.source_kind === "supplement" && hasSourceText(site.details))
            return { label: "来源结构化信息", text: site.details };
        if (hasSourceText(site.details))
            return { label: "补充记录原文", text: site.details };
        return { label: "原文状态", text: "当前导出未提供描述，请打开详情核验来源记录。" };
    }
    function selectedMethod() {
        if (ui.research.checked)
            return "agentic";
        return ui.experiment.checked ? ui.method.value : undefined;
    }
    function needsDialogue(method) {
        return method === "decompose" || method === "adaptive" || method === "agentic";
    }
    function restoreMethod(request) {
        if (request.method) {
            ui.experiment.checked = true;
            ui.method.value = request.method;
        }
        else {
            ui.basic.checked = true;
            llmView?.setRequested(request.enhance === true);
        }
        ui.method.hidden = !ui.experiment.checked;
    }
    function modeName(data) {
        if (data?.experiment)
            return ArchSearchResearch.methods[data.experiment.method];
        return data?.enhancement?.applied ? "LLM · RRF" : "语义检索";
    }
    function announce(message) {
        ui.announcement.textContent = message;
    }
    function focusWithinView(target) {
        const destination = target.closest("[hidden]") ? byId("workspace-toggle-sidebar", HTMLButtonElement) : target;
        if (destination.tabIndex < 0)
            destination.tabIndex = -1;
        destination.focus({ preventScroll: true });
        const bounds = destination.getBoundingClientRect();
        if (bounds.top < 0 || bounds.bottom > window.innerHeight) {
            destination.scrollIntoView({ block: "nearest", behavior: "instant" });
        }
    }
    function showError(message) {
        ui.requestError.textContent = message;
        ui.requestError.hidden = !message;
    }
    function renderServiceError() {
        const message = state.statusError ?? "";
        ui.serviceError.textContent = message;
        ui.serviceError.hidden = !message;
    }
    const DEFAULT_SEARCH_LIMIT = 10;
    function formRequest() {
        const method = selectedMethod();
        const query = ui.query.value.trim();
        const original = initialLink.request;
        const scope = original?.query === query ? {
            type: original.type, limit: original.limit, country: original.country, region: original.region,
            subdivision: original.subdivision,
        } : { type: null, limit: DEFAULT_SEARCH_LIMIT };
        return {
            query, mode: method === "bm25" ? "bm25" : "semantic", ...scope,
            ...(method ? { method } : llmView?.requestOptions()),
            ...(needsDialogue(method) ? { llm_revision: llmView?.getConfig()?.revision } : {}),
        };
    }
    function sameRequest(left, right) {
        return left.query === right.query && left.mode === right.mode && left.type === right.type && left.limit === right.limit
            && (left.country ?? null) === (right.country ?? null) && (left.region ?? null) === (right.region ?? null)
            && (left.subdivision ?? null) === (right.subdivision ?? null)
            && (left.enhance === true) === (right.enhance === true)
            && left.method === right.method && left.llm_revision === right.llm_revision;
    }
    function modeAvailable(mode) {
        return !state.restoringLink && state.corpusReady && (mode === "bm25" || state.semanticReady);
    }
    function safeLink(value, label, className) {
        try {
            if (typeof value !== "string")
                throw new Error("invalid URL");
            const url = new URL(value);
            if (url.protocol !== "https:" && url.protocol !== "http:")
                throw new Error("invalid protocol");
            const link = element("a", className, label);
            link.href = url.href;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            return link;
        }
        catch {
            return element("span", "muted", `${label}（链接未提供）`);
        }
    }
    function isRecord(value) {
        return typeof value === "object" && value !== null && !Array.isArray(value);
    }
    function errorMessage(error) {
        return error instanceof Error ? error.message : typeof error === "string" ? error : "未知错误";
    }
    function isAbortError(error) {
        return error instanceof Error && error.name === "AbortError";
    }
    async function readApi(path, options = {}) {
        const headers = new Headers(options.headers);
        headers.set("Accept", "application/json");
        const response = await fetch(path, { ...options, headers });
        let data;
        try {
            data = await response.json();
        }
        catch (error) {
            if (isAbortError(error))
                throw error;
            throw new Error(`服务返回了无法读取的响应（HTTP ${response.status}）。`);
        }
        if (!response.ok) {
            let detail = isRecord(data) ? data.detail || data.message : undefined;
            if (Array.isArray(detail)) {
                detail = detail.map((item) => isRecord(item) && typeof item.msg === "string" ? item.msg : "请求参数无效").join("；");
            }
            if (isRecord(detail))
                detail = detail.message || detail.reason;
            throw new Error(typeof detail === "string" ? detail : `请求未完成（HTTP ${response.status}）。`);
        }
        return { data: data, headers: response.headers };
    }
    async function api(path, options = {}) {
        return (await readApi(path, options)).data;
    }
    function updateSearchAvailability() {
        const method = selectedMethod();
        const available = modeAvailable(method === "bm25" ? "bm25" : "semantic");
        const enhancementReady = !!method || !llmView?.enabled() || llmView.ready();
        const samePending = state.searching && state.activeSearch !== null && sameRequest(state.activeSearch, formRequest());
        ui.searchButton.disabled = !available || !enhancementReady || samePending;
        ui.buttonLabel.textContent = state.searching ? samePending ? "检索中" : "更新检索" : method === "agentic" ? "开始研究" : "开始检索";
        ui.cancelSearch.disabled = !state.searching;
        ui.cancelSearch.hidden = !state.searching;
        ui.searchProgress.hidden = !state.searching && !state.searchFeedback;
        if (state.searching) {
            const status = needsDialogue(state.activeSearch?.method) ? "正在分析问题并核对本地资料。"
                : state.activeSearch?.enhance ? "正在扩展查询并检索本地资料。" : "正在检索本地资料。";
            const model = state.activeSearch?.mode === "bm25" ? "" : "首次语义检索可能需要加载本地模型。";
            const retained = state.completedSearch ? "上次结果仍可查看。" : "";
            ui.progressLabel.textContent = status + model + retained;
        }
        else
            ui.progressLabel.textContent = state.searchFeedback ?? "";
        ui.retryPanel.hidden = state.failedSearch === null;
        ui.retrySearch.disabled = state.failedSearch === null || state.searching || !modeAvailable(state.failedSearch.mode)
            || (state.failedSearch.enhance === true && !llmView?.ready());
        ui.retrySearch.title = state.failedSearch ? `恢复并重试：${state.failedSearch.query}` : "";
        ui.activeMode.textContent = modeName(state.completedSearch?.response);
        ui.preparationNote.hidden = !state.statusLoaded || state.semanticReady;
        document.querySelectorAll("[data-query-zh]").forEach((button) => {
            const query = button.dataset.queryZh;
            const label = button.querySelector(".example-label");
            if (label)
                label.textContent = button.dataset.label || query || "示例";
            button.disabled = !available || !enhancementReady;
            button.setAttribute("aria-label", `检索示例：${query || ""}`);
            button.lang = "zh-CN";
        });
    }
    function setStatusIndicator(variant, label) {
        const dotClass = variant ? `status-dot ${variant}` : "status-dot";
        ui.statusDot.className = dotClass;
        ui.settingsStatusDot.className = dotClass;
        ui.runtimeLabel.textContent = label;
        llmView?.setServiceStatus(label);
    }
    async function loadStatus() {
        setStatusIndicator("", "检查本地服务");
        try {
            const status = await api("/api/status");
            historyStatus = status.history;
            configureHistory();
            state.statusLoaded = true;
            state.corpusReady = Number(status.corpus?.count) > 0;
            currentCorpusVersion = typeof status.corpus?.version === "string" ? status.corpus.version : null;
            currentRegisteredAreasVersion = status.registered_areas?.version ?? null;
            registeredAreas?.setCorpusVersion(currentCorpusVersion, currentRegisteredAreasVersion);
            state.semanticReady = status.semantic?.ready === true;
            const runtimeText = state.semanticReady ? "本地语义检索就绪" : state.corpusReady ? "语义模型待准备" : "等待资料准备";
            setStatusIndicator(state.semanticReady ? "is-ready" : "is-warning", runtimeText);
            const reason = typeof status.semantic?.reason === "string" ? status.semantic.reason : "";
            ui.preparationReason.textContent = `${reason ? `${reason}。` : ""}请按 README 完成本地模型与索引准备，然后在右上角设置中刷新运行状态。`;
            state.statusError = state.corpusReady ? null : "本地资料集尚未准备。请先按 README 导入资料，再刷新运行状态。";
            announce(state.semanticReady ? "本地语义检索已就绪。" : "本地语义模型尚未就绪，请按 README 准备。");
        }
        catch (error) {
            state.statusLoaded = true;
            state.semanticReady = false;
            setStatusIndicator("is-warning", "服务连接失败");
            ui.preparationReason.textContent = "无法确认本地模型状态。请检查服务是否启动，再在右上角设置中刷新运行状态。";
            state.statusError = `运行状态检查失败：${errorMessage(error)}`;
        }
        finally {
            renderServiceError();
            updateSearchAvailability();
            updateSiteExportControl();
        }
    }
    async function loadFacets() {
        try {
            const facets = await api("/api/facets");
            if (!Array.isArray(facets.types) || !facets.types.length)
                return;
            const labels = new Map();
            for (const item of facets.types) {
                if (typeof item.id !== "string" || labels.has(item.id))
                    continue;
                labels.set(item.id, typeof item.label === "string" ? item.label : labelFromId(item.id));
            }
            if (labels.size)
                state.typeLabels = labels;
        }
        catch {
            /* Type labels fall back to built-in primary labels when facets are unavailable. */
        }
    }
    function refreshRuntime() {
        if (runtimeRefresh)
            return runtimeRefresh;
        const refreshButton = byId("refresh-status", HTMLButtonElement);
        refreshButton.disabled = true;
        const job = Promise.allSettled([loadStatus(), loadFacets(), llmView?.load()]).then(() => undefined).finally(() => {
            runtimeRefresh = null;
            refreshButton.disabled = false;
        });
        runtimeRefresh = job;
        return job;
    }
    function sourcePoint(site) {
        const coordinate = site.repr_point;
        if (!Array.isArray(coordinate) || coordinate.length !== 2)
            return null;
        const [lon, lat] = coordinate;
        return Number.isFinite(lon) && Number.isFinite(lat) && Math.abs(lon) <= 180 && Math.abs(lat) <= 90
            ? [lat, lon] : null;
    }
    function point(site) {
        return ArchSearchMapView.locationStatus(site.repr_point) === "mapped" ? sourcePoint(site) : null;
    }
    function coordinateLabel(site) {
        const coordinate = sourcePoint(site);
        if (!coordinate)
            return site.source_kind === "ats" ? "来源真实位置未知" : "当前资料无可核代表点";
        const [lat, lon] = coordinate;
        return `${Math.abs(lat).toFixed(3)}° ${lat >= 0 ? "N" : "S"} / ${Math.abs(lon).toFixed(3)}° ${lon >= 0 ? "E" : "W"}`;
    }
    function prefersReducedMotion() {
        return typeof window.matchMedia === "function" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    }
    function attachZoomSlider(map, zoomControl) {
        const container = zoomControl.getContainer();
        const zoomOut = container?.querySelector(".leaflet-control-zoom-out");
        if (!container || !zoomOut)
            return;
        const wrap = element("div", "map-zoom-slider-wrap");
        const slider = element("div", "map-zoom-slider");
        slider.setAttribute("role", "slider");
        slider.tabIndex = 0;
        slider.setAttribute("aria-label", "地图缩放级别");
        slider.setAttribute("aria-orientation", "vertical");
        const track = element("div", "map-zoom-slider-track");
        const fill = element("div", "map-zoom-slider-fill");
        const thumb = element("span", "map-zoom-slider-thumb");
        thumb.setAttribute("aria-hidden", "true");
        track.append(fill, thumb);
        slider.append(track);
        wrap.append(slider);
        container.insertBefore(wrap, zoomOut);
        L.DomEvent.disableClickPropagation(wrap);
        L.DomEvent.disableScrollPropagation(wrap);
        const syncSlider = (targetZoom) => {
            const min = map.getMinZoom();
            const max = map.getMaxZoom();
            const raw = typeof targetZoom === "number" && Number.isFinite(targetZoom) ? targetZoom : map.getZoom();
            const current = Math.max(min, Math.min(max, Math.round(raw)));
            const percent = max > min ? ((current - min) / (max - min)) * 100 : 0;
            slider.style.setProperty("--zoom-percent", `${percent.toFixed(2)}%`);
            slider.setAttribute("aria-valuemin", String(min));
            slider.setAttribute("aria-valuemax", String(max));
            slider.setAttribute("aria-valuenow", String(current));
            slider.setAttribute("aria-valuetext", `缩放级别 ${current} / ${max}`);
            slider.title = `拖动或按方向键调整缩放（当前 ${current} / ${max} 级）`;
        };
        const applyZoom = (targetZoom, animate = true) => {
            const min = map.getMinZoom();
            const max = map.getMaxZoom();
            const next = Math.max(min, Math.min(max, Math.round(targetZoom)));
            if (next === map.getZoom())
                return;
            mapComparison?.noteInteraction();
            const isAnimating = Boolean(map._animatingZoom);
            map.setZoom(next, { animate: animate && !prefersReducedMotion() && !isAnimating });
        };
        const applyFromClientY = (clientY, animate) => {
            const rect = track.getBoundingClientRect();
            if (rect.height <= 0)
                return;
            const ratio = 1 - Math.max(0, Math.min(1, (clientY - rect.top) / rect.height));
            const min = map.getMinZoom();
            const max = map.getMaxZoom();
            applyZoom(min + ratio * (max - min), animate);
        };
        let activePointerId = null;
        const stopDrag = (pointerId) => {
            if (activePointerId !== pointerId)
                return;
            activePointerId = null;
            slider.classList.remove("is-dragging");
            container.classList.remove("is-dragging");
            if (slider.hasPointerCapture(pointerId))
                slider.releasePointerCapture(pointerId);
        };
        slider.addEventListener("pointerdown", (event) => {
            if (event.pointerType === "mouse" && event.button !== 0)
                return;
            event.preventDefault();
            event.stopPropagation();
            activePointerId = event.pointerId;
            slider.setPointerCapture(event.pointerId);
            slider.classList.add("is-dragging");
            container.classList.add("is-dragging");
            applyFromClientY(event.clientY, true);
        });
        slider.addEventListener("pointermove", (event) => {
            if (activePointerId !== event.pointerId)
                return;
            event.preventDefault();
            applyFromClientY(event.clientY, false);
        });
        slider.addEventListener("pointerup", (event) => stopDrag(event.pointerId));
        slider.addEventListener("pointercancel", (event) => stopDrag(event.pointerId));
        slider.addEventListener("lostpointercapture", (event) => stopDrag(event.pointerId));
        slider.addEventListener("keydown", (event) => {
            if (["ArrowUp", "ArrowRight", "+", "="].includes(event.key)) {
                event.preventDefault();
                applyZoom(map.getZoom() + 1, true);
            }
            else if (["ArrowDown", "ArrowLeft", "-", "_"].includes(event.key)) {
                event.preventDefault();
                applyZoom(map.getZoom() - 1, true);
            }
            else if (event.key === "Home") {
                event.preventDefault();
                applyZoom(map.getMinZoom(), true);
            }
            else if (event.key === "End") {
                event.preventDefault();
                applyZoom(map.getMaxZoom(), true);
            }
        });
        map.on("zoomanim", (event) => syncSlider(event.zoom));
        map.on("zoom zoomend load", () => syncSlider());
        syncSlider();
    }
    function enhanceAttribution(map, extra) {
        const container = map.attributionControl?.getContainer();
        const parent = container?.parentElement;
        if (!container || !parent)
            return;
        const shell = element("details", "map-attribution-shell");
        const trigger = element("summary", "map-attribution-trigger", "© 来源");
        const panel = element("div", "map-attribution-panel");
        parent.insertBefore(shell, container);
        shell.append(trigger, panel);
        panel.append(container);
        if (extra)
            panel.append(extra);
        L.DomEvent.disableClickPropagation(shell);
        L.DomEvent.disableScrollPropagation(shell);
        shell.addEventListener("toggle", () => map.fire("archsearch:attributionchange"));
        shell.addEventListener("keydown", (event) => {
            if (event.key !== "Escape" || !shell.open)
                return;
            event.stopPropagation();
            shell.open = false;
            trigger.focus();
        });
    }
    function initializeMap() {
        if (typeof L === "undefined") {
            byId("map", HTMLDivElement).append(element("div", "map-unavailable", "地图组件未能加载。你仍可检索并阅读候选资料的原文与坐标。"));
            byId("history-map", HTMLDivElement).append(element("div", "map-unavailable", "历史地图组件未能加载；年代证据与原文仍可查阅。"));
            return;
        }
        const animateZoom = !prefersReducedMotion();
        const mapOptions = {
            zoomControl: false,
            zoomAnimation: animateZoom,
            zoomAnimationThreshold: 8,
            inertia: false,
            minZoom: 1,
            maxZoom: 9,
            worldCopyJump: true,
        };
        state.map = L.map("map", mapOptions).setView([20, 0], 1);
        historicalMap = L.map("history-map", mapOptions).setView([20, 0], 1);
        const historicalZoom = L.control.zoom({ position: "bottomleft" }).addTo(historicalMap);
        attachZoomSlider(historicalMap, historicalZoom);
        historicalMap.attributionControl?.setPrefix(false);
        enhanceAttribution(historicalMap);
        const modernZoom = L.control.zoom({ position: "bottomleft" }).addTo(state.map);
        attachZoomSlider(state.map, modernZoom);
        state.map.attributionControl?.setPrefix(false);
        enhanceAttribution(state.map, byId("modern-map-attribution", HTMLParagraphElement));
        state.markerLayer = L.layerGroup().addTo(state.map);
        state.map.on("moveend", () => {
            const marker = state.selectionMarker;
            const center = state.map?.getCenter().lng;
            if (marker && center !== undefined) {
                const location = marker.getLatLng();
                marker.setLatLng([location.lat, ArchSearchMapView.wrapLongitude(location.lng, center)]);
            }
        });
    }
    function configureHistory() {
        if (!historyView)
            return;
        historyView.configure(historyStatus);
        if (!restoringView)
            return;
        restoringView = false;
        if (initialView.view) {
            historyView.setBasemap(initialView.view.basemap, "site");
            historyView.setBoundaries(initialView.view.boundaries, "site");
            historyView.setYear(initialView.view.year, "site");
        }
    }
    function revealWorkspace(restoreCameras = true) {
        if (!ui.workspace.hidden)
            return;
        ui.workspace.hidden = false;
        positionSearchMotion();
        document.body.classList.remove("workbench-idle");
        ui.examplesMenu.open = false;
        document.querySelectorAll("[data-workbench-skip]").forEach((link) => { link.hidden = false; });
        ArchSearchWorkspace.measure();
        initializeMap();
        mapComparison = ArchSearchComparison.create({
            modern: state.map, historical: historicalMap, initial: initialComparison.state,
            onSelect: (id, opener, options) => { void selectSite(id, { fromMap: true, opener, moveMap: options?.moveMap ?? true, showDetail: options?.moveMap !== false }); },
            onChanged: saveViewLink,
            onEvidence: openCurrentDetail,
        });
        if (!restoreCameras)
            mapComparison.noteInteraction();
        historyView = ArchSearchHistory.create({
            map: historicalMap, tiles: null, fixedHistorical: true, automaticOnly: true, sharedRenderer: mapComparison.getHistoricalRenderer(),
            onCommittedView: saveViewLink,
            onUserAction: () => {
                restoringView = false;
                if (invalidLink) {
                    invalidLink = false;
                    linkError = null;
                }
            },
        });
        mapView = ArchSearchMapView.create({ map: state.map, countLabel: ui.viewportCount, scopeLabel: "现代图范围内" });
        registeredAreas = ArchSearchRegisteredAreas.create({
            map: state.map,
            onShow: () => {
                closeDetail(false);
                if (window.matchMedia("(max-width: 780px)").matches) {
                    byId("registered-areas-show", HTMLButtonElement).scrollIntoView({ block: "nearest", behavior: "instant" });
                    byId("map", HTMLDivElement).scrollIntoView({ block: "start", behavior: "instant" });
                }
            },
            onVisibilityChange: (visible) => { ui.detailPanel.classList.toggle("is-viewing-registered-area", visible); },
            getPadding: () => {
                return { topLeft: [24, 24], bottomRight: [24, 24] };
            },
        });
        ui.mapEmptyLabel.hidden = true;
        registeredAreas.setCorpusVersion(currentCorpusVersion, currentRegisteredAreasVersion);
        if (state.statusLoaded)
            configureHistory();
    }
    function fitMap() {
        if (!state.map)
            return;
        if (mapComparison) {
            mapComparison.fitCandidates();
            return;
        }
        const coordinates = state.results.map((result) => point(result.site)).filter((coordinate) => coordinate !== null);
        if (coordinates.length === 0) {
            state.map.setView([20, 0], 1);
        }
        else {
            state.map.fitBounds(L.latLngBounds(ArchSearchMapView.wrapCoordinates(coordinates)), { padding: [35, 35], maxZoom: 4, animate: false });
        }
    }
    function selectedResult() {
        return state.results.find((result) => result.site.id === state.selectedId);
    }
    function currentSelectedSite() {
        return state.selectedSite?.id === state.selectedId ? state.selectedSite : selectedResult()?.site ?? null;
    }
    function exportableDetail() {
        return verifiedDetail?.site.id === state.selectedId && verifiedDetail.corpusVersion === currentCorpusVersion ? verifiedDetail : null;
    }
    function setSiteExportFeedback(message) {
        ui.siteExportFeedback.textContent = message;
        ui.siteExportFeedback.hidden = !message;
    }
    function updateSiteExportControl() {
        const wasDisabled = ui.exportSiteEvidence.disabled;
        ui.exportSiteEvidence.disabled = exportableDetail() === null;
        if (verifiedDetail && currentCorpusVersion === null) {
            setSiteExportFeedback("工作区语料版本尚未确认。请刷新运行状态后再试。");
        }
        else if (verifiedDetail && verifiedDetail.corpusVersion !== currentCorpusVersion) {
            setSiteExportFeedback("语料版本已变化。请刷新页面后重新核对资料。");
        }
        else if (wasDisabled && !ui.exportSiteEvidence.disabled) {
            setSiteExportFeedback("");
        }
    }
    function resetSiteExport() {
        verifiedDetail = null;
        setSiteExportFeedback("");
        updateSiteExportControl();
    }
    function updateSelectionControls() {
        const index = state.results.findIndex((result) => result.site.id === state.selectedId);
        const selected = currentSelectedSite();
        ui.selectionSummary.textContent = selected
            ? index >= 0 ? `第 ${index + 1} / ${state.results.length} 条 · ${displayTitle(selected)}` : `已选遗址 · ${displayTitle(selected)}`
            : state.results.length ? `${state.results.length} 条候选，可逐条浏览或选择地图标记。` : "选择候选，查看地图与原始资料。";
        ui.selectionSummary.title = ui.selectionSummary.textContent;
        const hideActions = state.results.length === 0 && selected === null;
        const actionsOwnedFocus = ui.selectionActions.contains(document.activeElement);
        ui.selectionActions.hidden = hideActions;
        if (hideActions && actionsOwnedFocus) {
            ui.selectionSummary.tabIndex = -1;
            ui.selectionSummary.focus({ preventScroll: true });
        }
        const polar = selected && ArchSearchMapView.locationStatus(selected.repr_point) === "polar";
        ui.locateSelected.textContent = polar ? "查看极区位置" : "定位选中";
        ui.locateSelected.disabled = !selected || sourcePoint(selected) === null || (!state.map && !polar);
        ui.openSelectedDetail.disabled = selected === null;
        ui.locateSelected.title = selected && sourcePoint(selected) === null ? "当前资料无可核代表点，不添加遗址地图标记。" : "";
    }
    function positionSelectedSite(site) {
        const coordinate = point(site);
        if (!state.map || !coordinate)
            return;
        coordinate[1] = ArchSearchMapView.wrapLongitude(coordinate[1], state.map.getCenter().lng);
        state.map.stop();
        state.map.invalidateSize({ pan: true, animate: false });
        state.map.setView(coordinate, 4, { animate: false });
    }
    function updateComparisonSelection(site, focus) {
        const review = site.chronology;
        const phase = review?.phases.find((item) => item.id === selectedPhaseId) ?? review?.phases.find((item) => item.id === review.default_phase_id) ?? null;
        historyView?.setSelectionContext({ title: displayTitle(site), precision: phase?.precision ?? null,
            start_year: phase?.start_year ?? null, end_year: phase?.end_year ?? null });
        mapComparison?.setSelection({ id: site.id, title: displayTitle(site), repr_point: site.repr_point,
            status: review?.status ?? "not_reviewed", phase }, focus);
    }
    function locateCurrentSite() {
        const site = currentSelectedSite();
        if (!site)
            return;
        if (ArchSearchMapView.locationStatus(site.repr_point) === "polar") {
            closeDetail(false);
            announce(`该遗址坐标超出主地图 Web Mercator 投影范围（${coordinateLabel(site)}），主地图不夹取纬度。`);
            return;
        }
        if (!state.map || !point(site))
            return;
        closeDetail(false);
        ArchSearchWorkspace.revealMaps();
        positionSelectedSite(site);
        updateComparisonSelection(site, true);
        const marker = state.markers.get(site.id) ?? state.selectionMarker;
        marker?.openTooltip();
        ui.mapComparison.scrollIntoView({ block: "start", behavior: "instant" });
        marker?.getElement()?.focus({ preventScroll: true });
        announce(`已在地图定位 ${displayTitle(site)}。可按 Enter 或空格重新打开详情。`);
    }
    function renderMarkers() {
        if (!state.map || !state.markerLayer)
            return;
        state.markerLayer.clearLayers();
        state.markers.clear();
        for (const [index, result] of state.results.entries()) {
            const coordinate = point(result.site);
            if (!coordinate)
                continue;
            const markerContent = element("span", "site-marker", index + 1);
            markerContent.setAttribute("aria-hidden", "true");
            const marker = L.marker(coordinate, {
                icon: L.divIcon({ className: "site-marker-icon", html: markerContent, iconSize: [30, 30], iconAnchor: [15, 15] }),
                title: displayTitle(result.site),
                keyboard: true,
                autoPanOnFocus: false,
            }).addTo(state.markerLayer);
            marker.bindTooltip(element("span", null, displayTitle(result.site)), { direction: "top", offset: [0, -13] });
            marker.on("click", () => selectSite(String(result.site.id), { fromMap: true, showDetail: true }));
            const icon = marker.getElement();
            if (icon) {
                icon.setAttribute("aria-label", `候选 ${index + 1}：${displayTitle(result.site)}，打开资料详情`);
                icon.setAttribute("aria-pressed", "false");
                icon.addEventListener("keydown", (event) => {
                    if (event.key === " " || event.key === "Enter") {
                        event.preventDefault();
                        event.stopPropagation();
                        marker.fire("click");
                    }
                });
            }
            state.markers.set(String(result.site.id), marker);
        }
        mapComparison?.setCandidates(state.results.map((result, index) => ({ id: result.site.id, title: displayTitle(result.site), repr_point: result.site.repr_point, rank: index + 1 })), false);
        ui.mapEmptyLabel.hidden = true;
        fitMap();
    }
    function scoreLabel(score, data) {
        if (!Number.isFinite(score))
            return "未提供分数";
        const method = data.experiment?.method;
        if (method === "rerank")
            return `重排分数 ${score.toFixed(4)}`;
        if (data.enhancement?.applied || (method && method !== "semantic" && method !== "bm25"))
            return `RRF 分数 ${score.toFixed(5)}`;
        return `${data.mode === "bm25" ? "BM25" : "语义"}分数 ${score.toFixed(3)}`;
    }
    function renderExperiment(trace) {
        const pane = ui.researchResult;
        pane.replaceChildren();
        pane.hidden = !trace?.rounds;
        if (!trace?.rounds)
            return;
        const decisions = {
            direct: "直接检索", decomposed: "已拆解问题", sufficient: "模型判断证据充分", no_new_evidence: "未找到新证据",
            follow_up: "继续补查", single_round: "单轮检索结束",
            no_followup: "没有新的补查方向", round_limit: "已达轮次上限", no_evidence: "证据不足",
            model_error: "模型不可用", budget_exhausted: "请求额度不足", invalid_response: "模型输出无效",
            cancelled: "已取消", timeout: "已超时", request_limit: "已达请求上限", index_error: "检索中断",
        };
        const decisionLabel = (key) => key && Object.hasOwn(decisions, key) ? decisions[key] : "";
        const sources = new Map();
        for (const item of trace.evidence ?? []) {
            const record = element("details");
            const open = element("button", null, "资料档案");
            open.type = "button";
            open.addEventListener("click", () => { void selectSite(item.site_id, { opener: open, showDetail: true }); });
            record.append(element("summary", null, `〔${item.id}〕${item.title}`), element("blockquote", null, item.excerpt), open, safeLink(item.uri, `来源 · ${item.source_id}`));
            sources.set(item.id, record);
        }
        function evidenceLink(id) {
            const label = `〔${id}〕`;
            const source = sources.get(id);
            if (!source)
                return document.createTextNode(label);
            const link = element("button", null, label);
            link.type = "button";
            link.setAttribute("aria-label", `查看原文 ${label}`);
            link.addEventListener("click", () => {
                source.open = true;
                source.querySelector("summary")?.focus();
                source.scrollIntoView({ block: "nearest" });
            });
            return link;
        }
        if (trace.answer) {
            const answer = element("p", "research-answer");
            for (const part of trace.answer.split(/(〔E\d+〕)/u)) {
                answer.append(/^〔E\d+〕$/u.test(part) ? evidenceLink(part.slice(1, -1)) : document.createTextNode(part));
            }
            pane.append(element("strong", null, "模型回答 · 待核实"), answer);
        }
        else if (trace.method === "agentic") {
            pane.append(element("strong", null, trace.error ? "研究未完成" : "现有证据不足，暂不作答"));
        }
        if (trace.error)
            pane.append(element("p", "research-gap", trace.error));
        for (const gap of trace.gaps ?? [])
            pane.append(element("p", "research-gap", `待核实 · ${gap}`));
        pane.append(...sources.values());
        const time = (ms = 0) => `${Math.round(ms)} ms`;
        const log = element("details", "result-queries");
        const routes = {
            forced: "强制拆解", single_intent: "单一目标", multiple_parts: "并列条件",
            comparison: "比较问题", alias: "别名检索",
        };
        const route = trace.route_reason ? `${routes[trace.route_reason]} · ` : "";
        log.append(element("summary", null, `${route}${decisionLabel(trace.stop_reason) || "检索已停止"} · ${trace.rounds.length} 轮 · ${trace.attempts} 次请求`));
        if (trace.attempts)
            log.append(element("p", null, `${trace.local ? "本机" : "远程"} · ${trace.model} · 规划 ${time(trace.planning_ms)}`));
        trace.rounds.forEach((round, index) => {
            const decision = decisionLabel(round.decision);
            const title = element("strong", null, [`第 ${index + 1} 轮`, decision].filter(Boolean).join(" · "));
            const heading = element("p");
            heading.append(title, ` · 检索 ${time(round.elapsed_ms)} · 核验 ${time(round.verification_ms)}`);
            log.append(heading);
            const queries = element("ol");
            for (const query of round.queries)
                queries.append(element("li", null, query));
            log.append(queries);
            if (trace.method === "agentic" && round.verified_ids) {
                const verified = element("p", null, "累计核验通过 · ");
                if (round.verified_ids.length)
                    verified.append(...round.verified_ids.map(evidenceLink));
                else
                    verified.append("暂无");
                log.append(verified);
            }
            if (round.gaps.length)
                log.append(element("p", "research-gap", `待核实 · ${round.gaps.join(" / ")}`));
        });
        log.append(element("p", null, `检索合计 ${time(trace.retrieval_ms)} · 生成 ${time(trace.generation_ms)}`), element("p", null, `输入 / 输出 token · ${trace.input_tokens ?? "未知"} / ${trace.output_tokens ?? "未知"}`), element("p", null, `API 费用 · ${trace.api_cost_usd == null ? "未知" : trace.api_cost_usd + " 美元"}`));
        pane.append(log);
    }
    function renderResults(data, context) {
        const previousFocus = document.activeElement;
        const removedFocus = ui.list.contains(previousFocus) || ui.detailPanel.contains(previousFocus)
            || Array.from(state.markers.values()).some((marker) => marker.getElement()?.contains(previousFocus));
        const request = { query: data.query, mode: data.mode, ...context };
        const link = ArchSearchResearch.buildLink(new URL(window.location.href), request);
        closeDetail(false);
        historyView?.setSelectionContext(null);
        registeredAreas?.clear();
        state.results = Array.isArray(data.results) ? data.results : [];
        state.selectedId = null;
        state.selectedSite = null;
        resetSiteExport();
        state.selectionMarker?.remove();
        state.selectionMarker = null;
        mapComparison?.setSelection(null);
        selectedPhaseId = null;
        state.hasSearched = true;
        state.displayedMode = data.mode;
        ui.list.replaceChildren();
        ui.resultCount.textContent = String(state.results.length).padStart(2, "0");
        ArchSearchWorkspace.setSearchResultCount(state.results.length);
        ui.activeMode.textContent = modeName(data);
        renderExperiment(data.experiment);
        ui.enhancementQueries.replaceChildren();
        const enhanced = data.enhancement;
        if (enhanced?.queries.length) {
            enhanced.queries.forEach((query) => { ui.enhancementQueries.append(element("li", null, query)); });
            ui.enhancementQueriesDisclosure.hidden = false;
        }
        else {
            ui.enhancementQueriesDisclosure.open = false;
            ui.enhancementQueriesDisclosure.hidden = true;
        }
        const elapsed = Number.isFinite(data.elapsed_ms) ? `${Math.round(data.elapsed_ms)} ms` : "未提供";
        const totalCount = Number.isFinite(data.total_candidates) ? data.total_candidates.toLocaleString("zh-CN") : null;
        const totalScope = totalCount ? `${totalCount} 条资料` : "当前语料";
        const queryHighlight = element("strong", "result-query-highlight", `「${data.query}」`);
        if (state.results.length > 0) {
            const methodPhrase = data.experiment
                ? `使用 ${modeName(data)}，从 ${totalScope} 中选出 ${state.results.length} 条候选资料。`
                : enhanced?.applied
                    ? `通过 ${enhanced.model} 扩展检索并以 RRF 融合排序，从 ${totalScope} 中选出 ${state.results.length} 条候选资料。`
                    : enhanced
                        ? `完成本地语义检索，从 ${totalScope} 中选出 ${state.results.length} 条相近候选（${enhanced.model} 增强未完成，已回退原查询）。`
                        : `完成本地语义检索，从 ${totalScope} 中选出 ${state.results.length} 条相近候选。`;
            ui.resultSummary.replaceChildren(document.createTextNode("已围绕 "), queryHighlight, document.createTextNode(` ${methodPhrase}`));
        }
        else {
            const fallbackNote = enhanced && !enhanced.applied ? `（${enhanced.model} 增强未完成）` : "";
            ui.resultSummary.replaceChildren(document.createTextNode("已围绕 "), queryHighlight, document.createTextNode(` 完成检索，在 ${totalScope} 中未找到匹配候选${fallbackNote}。`));
        }
        const metaEntries = [
            ["检索方式", data.experiment || enhanced?.applied ? modeName(data) : "本地语义检索"],
            ["候选范围", totalCount ? `${totalCount} 条` : "本地语料"],
            [data.experiment?.method === "agentic" ? "问答总耗时" : "检索耗时", elapsed],
            ["语料版本", data.corpus_version],
        ];
        if (enhanced?.applied) {
            metaEntries.splice(1, 0, ["增强模型", enhanced.model], ["增强耗时", `${Math.round(enhanced.elapsed_ms)} ms`]);
        }
        if (context.type)
            metaEntries.splice(1, 0, ["地点类型", typeLabel(context.type)]);
        ui.resultContext.replaceChildren(...metaEntries.map(([label, value]) => {
            const item = element("div", "result-meta-item");
            item.append(element("dt", null, label), element("dd", null, value));
            return item;
        }));
        ui.resultContext.hidden = false;
        ui.empty.hidden = state.results.length > 0;
        if (state.results.length === 0) {
            ui.emptyTitle.textContent = "没有找到候选资料";
            ui.emptyDescription.textContent = "尝试调整问题或放宽类型筛选。当前语料为地中海罗马资料与全球历史遗址的策展样本。";
        }
        const viewCandidates = [];
        for (const [index, result] of state.results.entries()) {
            const site = result.site;
            const item = element("li", "result-item");
            const card = element("button", "result-card");
            card.type = "button";
            card.dataset.siteId = String(site.id);
            card.setAttribute("aria-pressed", "false");
            card.setAttribute("aria-label", `候选 ${index + 1}：${displayTitle(site)}，查看地图与原始证据`);
            const top = element("div", "result-topline");
            top.append(element("span", "result-rank", String(index + 1).padStart(2, "0")));
            const titleArea = element("div");
            titleArea.append(element("h3", "result-title", displayTitle(site)));
            titleArea.append(element("p", "result-type", strings(site.types).map(typeLabel).join(" · ") || "地点类型未提供"));
            top.append(titleArea, element("span", "result-arrow", "↗"));
            const excerpt = sourceExcerpt(site);
            const description = element("p", "result-description", excerpt.text);
            if (excerpt.structured)
                description.classList.add("result-source-fields");
            description.lang = excerpt.lang ?? (excerpt.label === "原文状态" || excerpt.label.startsWith("中文") ? "zh-CN" : "en");
            if (excerpt.lang === "fr" || excerpt.lang === "pt-BR")
                titleArea.querySelector("h3").lang = excerpt.lang;
            const metadata = element("div", "result-metadata");
            metadata.append(element("span", "result-coordinate", coordinateLabel(site)), element("span", "result-score", scoreLabel(result.score, data)));
            const viewHint = element("span", "result-view-hint");
            viewHint.hidden = true;
            card.append(top, element("p", "result-excerpt-label", excerpt.label), description, metadata, viewHint);
            card.addEventListener("click", () => selectSite(String(site.id), { opener: card }));
            const actions = element("div", "result-actions");
            const detail = element("button", "result-detail-button", "资料详情");
            detail.type = "button";
            detail.setAttribute("aria-label", `查看 ${displayTitle(site)} 的资料详情`);
            detail.addEventListener("click", () => { void selectSite(String(site.id), { opener: detail, showDetail: true }); });
            actions.append(detail);
            item.append(card, actions);
            ui.list.append(item);
            viewCandidates.push({ id: String(site.id), rank: index + 1, title: displayTitle(site), card, marker: null,
                hint: viewHint, locationStatus: ArchSearchMapView.locationStatus(site.repr_point) });
        }
        renderMarkers();
        for (const candidate of viewCandidates) {
            candidate.marker = state.markers.get(candidate.id) || null;
            const historical = mapComparison?.getMarker(candidate.id);
            if (historical)
                candidate.additionalMarkers = [historical];
        }
        mapView?.setCandidates(viewCandidates);
        updateSelectionControls();
        state.completedSearch = { request, response: data, link };
        if (unresolvedSearchLink && sameRequest(unresolvedSearchLink, request))
            unresolvedSearchLink = null;
        saveViewLink();
        ui.resultTools.hidden = false;
        ArchSearchWorkspace.activateResults({ focus: false });
        ui.copyLink.disabled = false;
        ui.toolsFeedback.textContent = "";
        ui.shareLinkPanel.hidden = true;
        ui.shareLink.value = state.completedSearch.link;
        if (removedFocus || (previousFocus instanceof HTMLButtonElement && previousFocus.disabled
            && previousFocus === ui.locateSelected)) {
            focusWithinView(ui.resultSummary);
        }
        announce(`检索完成，返回 ${state.results.length} 条候选资料。相似度分数并非相关概率，请核验来源。`);
    }
    async function copySearchLink() {
        saveViewLink();
        const copiedLink = currentLink;
        try {
            if (!navigator.clipboard?.writeText)
                throw new Error("Clipboard unavailable");
            await navigator.clipboard.writeText(copiedLink);
            if (currentLink !== copiedLink)
                return;
            ui.shareLinkPanel.hidden = true;
            ui.toolsFeedback.textContent = "已复制研究视图链接。复查时需要能访问同一服务。";
        }
        catch {
            if (currentLink !== copiedLink)
                return;
            ui.shareLink.value = copiedLink;
            ui.shareLinkPanel.hidden = false;
            ui.toolsFeedback.textContent = "未能自动复制。链接已选中，可按 Ctrl+C 或 Command+C 手动复制。";
            ui.shareLink.focus();
            ui.shareLink.select();
        }
    }
    function downloadJson(filename, report) {
        const download = element("a");
        const objectUrl = URL.createObjectURL(new Blob([JSON.stringify(report, null, 2)], { type: "application/json;charset=utf-8" }));
        try {
            download.href = objectUrl;
            download.download = filename;
            download.hidden = true;
            document.body.append(download);
            download.click();
        }
        finally {
            download.remove();
            window.setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
        }
    }
    function exportSearchResults() {
        const completed = state.completedSearch;
        if (!completed)
            return;
        try {
            const exportedAt = new Date().toISOString();
            const map = historyView?.getView() ?? null;
            const areas = registeredAreas?.getSnapshot() ?? null;
            const evidence = ArchSearchResearch.selectSearchExportEvidence({
                search: completed.response, selection: { site: state.selectedId, phase: selectedPhaseId },
                displayedSite: currentSelectedSite(), verifiedDetail,
                catalogue: null,
            });
            const report = ArchSearchResearch.createExport(completed.request, completed.response, exportedAt, map, evidence.selection, evidence.selectedSite, evidence.browse, evidence.spatial, areas, currentCorpusVersion, currentRegisteredAreasVersion, mapComparison?.snapshot(map) ?? null);
            downloadJson(`archsearch-${completed.request.mode}-${exportedAt.replace(/[:.]/g, "-")}.json`, report);
            const omitted = [];
            if (evidence.selectionStatus === "omitted")
                omitted.push("选中遗址资料");
            else if (evidence.phaseOmitted)
                omitted.push("选中阶段");
            if (areas && !report.registered_areas)
                omitted.push("登记范围");
            ui.toolsFeedback.textContent = [
                `已生成 ${completed.response.results.length} 条检索结果的 JSON 文件。`,
                ...(evidence.selectionStatus === "ranked" ? ["遗址附录采用检索时的记录。"] : []),
                ...(omitted.length ? [`已省略无法确认同版来源的${omitted.join("、")}。`] : []),
            ].join(" ");
        }
        catch {
            ui.toolsFeedback.textContent = "结果文件未能生成，请重试或检查浏览器的下载设置。";
        }
    }
    function exportSiteEvidence() {
        const evidence = exportableDetail();
        if (!evidence)
            return;
        try {
            const { site, corpusVersion } = evidence;
            const exportedAt = new Date().toISOString();
            const map = historyView?.getView() ?? null;
            const report = ArchSearchResearch.createSiteExport({
                exportedAt, corpusVersion, selection: { site: site.id, phase: selectedPhaseId }, selectedSite: site,
                map, comparison: mapComparison?.snapshot(map) ?? null, browse: null,
                spatial: null, registeredAreas: registeredAreas?.getSnapshot() ?? null,
                registeredAreasVersion: currentRegisteredAreasVersion,
            });
            const filenameId = site.id.replace(/[^a-zA-Z0-9_-]/g, "-");
            downloadJson(`archsearch-site-${filenameId}-${exportedAt.replace(/[:.]/g, "-")}.json`, report);
            setSiteExportFeedback("已生成资料 JSON，包含来源、年代证据和实际显示的地图状态。");
        }
        catch (error) {
            setSiteExportFeedback(`资料文件未能生成。${errorMessage(error)}`);
        }
    }
    function cancelLinkRestore() {
        pendingLink = null;
        unresolvedSearchLink = null;
        linkError = null;
        invalidLink = false;
        if (pendingSelectionRestore && ui.workspace.hidden && state.selectedId === initialView.selection.site) {
            state.detailController?.abort();
            state.selectedId = null;
        }
        pendingSelectionRestore = false;
        state.restoringLink = false;
        if (restoringSearchController && restoringSearchController === state.searchController)
            cancelCurrentSearch();
        updateSearchAvailability();
    }
    function prepareLinkedSearch(request) {
        if (request.method) {
            restoreMethod(request);
            state.searchFeedback = "已恢复实验条件，点击开始按钮运行本次实验。";
            return false;
        }
        if (request.mode !== "semantic") {
            showError("请在实验模式中选择 BM25 运行关键词检索。");
            return false;
        }
        llmView?.setRequested(request.enhance === true);
        if (request.enhance) {
            const config = llmView?.getConfig();
            if (!config?.model) {
                showError("LLM 增强链接已恢复；请先在模型设置中获取并应用模型，再主动检索。本次未改成基础检索。");
                llmView?.showSettings();
                return false;
            }
            request.llm_revision = config.revision;
        }
        if (!state.corpusReady || !state.semanticReady) {
            showError("链接中的检索条件已恢复；当前服务或语义模型尚未就绪。请查看运行状态，准备后手动检索。");
            return false;
        }
        return true;
    }
    async function finishLinkRestore() {
        const request = pendingLink;
        pendingLink = null;
        state.restoringLink = false;
        const actionVersion = historyView?.actionVersion() ?? 0;
        if (linkError) {
            showError(`分享链接未能恢复：${linkError}`);
            linkError = null;
            pendingSelectionRestore = false;
        }
        else if (request && prepareLinkedSearch(request)) {
            const search = runSearch(request, true);
            restoringSearchController = state.searchController;
            try {
                await search;
            }
            finally {
                restoringSearchController = null;
            }
        }
        updateSearchAvailability();
        if (pendingSelectionRestore && initialView.selection.site
            && (historyView?.actionVersion() ?? 0) === actionVersion) {
            await selectSite(initialView.selection.site, {
                phaseId: initialView.selection.phase,
                preserveYear: initialView.view !== null || actionVersion > 0,
                restoring: true,
            });
        }
        pendingSelectionRestore = false;
        saveViewLink();
    }
    let phraseTimer;
    let motionStarted = 0;
    function positionSearchMotion() {
        if (ui.workspace.hidden)
            return;
        const sidebarOverMaps = window.matchMedia("(max-width: 900px)").matches
            && !ArchSearchWorkspace.isSidebarCollapsed();
        const host = sidebarOverMaps ? ui.workspace : ui.mapComparison;
        if (ui.searchMotion.parentElement !== host)
            host.append(ui.searchMotion);
    }
    function updateSearchMotion(request, completed) {
        window.clearTimeout(phraseTimer);
        const motion = ui.searchMotion;
        const phrases = ui.searchPhrases;
        const reduced = prefersReducedMotion();
        const clear = () => {
            motion.hidden = true;
            motion.classList.remove("is-echo");
            phrases.replaceChildren();
        };
        // Quick searches can finish before the first paint. Echo the query over the
        // live maps briefly without holding back the response or capturing clicks.
        if (!reduced && completed && !motion.hidden && performance.now() - motionStarted < 400) {
            motion.classList.add("is-echo");
            phraseTimer = window.setTimeout(clear, 850);
            return;
        }
        clear();
        if (!request || reduced)
            return;
        const words = ArchSearchResearch.searchPhrases(request.query);
        if (!words.length)
            return;
        motionStarted = performance.now();
        motion.hidden = false;
        let index = 0;
        const advance = () => {
            if (phrases.childElementCount === 2)
                phrases.firstElementChild?.remove();
            phrases.append(element("span", null, words[index]));
            index = (index + 1) % words.length;
            if (words.length > 1)
                phraseTimer = window.setTimeout(advance, 1900);
        };
        advance();
    }
    function setLoading(value, reason) {
        const focusWasInProgress = !value && ui.searchProgress.contains(document.activeElement);
        updateSearchMotion(value ? state.activeSearch : null, reason === "completed");
        state.searching = value;
        ui.resultsPanel.setAttribute("aria-busy", String(value));
        ui.form.classList.toggle("is-searching", value);
        ui.loading.hidden = !value || state.results.length > 0;
        if (value && state.results.length === 0)
            ui.empty.hidden = true;
        if (!value)
            ui.empty.hidden = state.results.length > 0;
        updateSearchAvailability();
        if (!focusWasInProgress)
            return;
        if (reason === "cancelled")
            focusWithinView(ui.query);
        else if (!ui.retrySearch.disabled)
            focusWithinView(ui.retrySearch);
        else if (!ui.requestError.hidden)
            focusWithinView(ui.requestError);
        else if (!ui.searchProgress.hidden)
            focusWithinView(ui.progressLabel);
        else
            focusWithinView(ui.resultSummary);
    }
    async function search(event) {
        exampleIntent.invalidate();
        if (event)
            event.preventDefault();
        cancelLinkRestore();
        mapComparison?.noteInteraction();
        const request = formRequest();
        if (!request.query) {
            if (state.searching)
                cancelCurrentSearch();
            ui.query.focus();
            return;
        }
        await runSearch(request);
    }
    function invalidateSearch() {
        ++state.searchSequence;
        state.searchController?.abort();
        state.searchController = null;
        state.activeSearch = null;
    }
    function cancelCurrentSearch() {
        if (!state.searching)
            return;
        const idle = ui.workspace.hidden;
        if (idle && initialLink.request && window.location.search) {
            // The linked site would otherwise open after the aborted search settles.
            pendingSelectionRestore = false;
            unresolvedSearchLink = null;
            restoringView = false;
            replaceViewLink(ArchSearchResearch.buildLink(initialUrl, null));
        }
        invalidateSearch();
        state.failedSearch = null;
        const feedback = state.completedSearch ? "已取消本次等待，保留上次结果与地图。" : "已取消本次等待，可以调整问题后重新检索。";
        state.searchFeedback = idle ? null : feedback;
        showError("");
        if (!idle && !state.completedSearch) {
            ui.emptyTitle.textContent = "本次检索已取消";
            ui.emptyDescription.textContent = "调整研究问题后可重新检索；取消只停止等待，不会清除已有资料。";
        }
        setLoading(false, "cancelled");
        announce(feedback);
    }
    async function runSearch(request, restoring = false) {
        ArchSearchWorkspace.activateResults({ focus: false });
        if (state.searching && state.activeSearch && sameRequest(state.activeSearch, request))
            return;
        invalidateSearch();
        const sequence = state.searchSequence;
        state.failedSearch = null;
        state.searchFeedback = null;
        showError("");
        if (!modeAvailable(request.mode)) {
            state.searchFeedback = "当前检索方式尚未就绪，请查看准备指引或手动选择可用方式。";
            setLoading(false);
            announce(state.searchFeedback);
            return;
        }
        let remoteTarget;
        if (request.enhance === true || needsDialogue(request.method)) {
            const config = llmView?.getConfig();
            if (!config?.model || request.llm_revision !== config.revision) {
                showError(config?.model ? "模型配置已经改变，请按当前已应用模型重新发起检索。" : "请先在设置中获取并应用对话模型。");
                llmView?.showSettings();
                setLoading(false);
                return;
            }
            if (needsDialogue(request.method)) {
                const endpoint = new URL(config.base_url);
                const local = ["localhost", "[::1]"].includes(endpoint.hostname) || /^127(?:\.\d{1,3}){3}$/u.test(endpoint.hostname);
                if (!local) {
                    if (!window.confirm(`允许本次向 ${config.base_url} 的 ${config.model} 发送研究问题、检索词和必要的证据摘录吗？最多 5 次模型请求，可能产生费用。`)) {
                        setLoading(false);
                        return;
                    }
                    remoteTarget = { provider: config.provider, base_url: config.base_url, model: config.model };
                }
            }
        }
        if (!document.body.classList.contains("workbench-idle"))
            ui.examplesMenu.open = false;
        const controller = new AbortController();
        state.searchController = controller;
        state.activeSearch = { ...request };
        const focusProgress = document.activeElement === ui.searchButton || document.activeElement === ui.retrySearch;
        setLoading(true);
        if (focusProgress) {
            focusWithinView(ui.progressLabel);
        }
        announce(ui.progressLabel.textContent ?? "");
        let completed = false;
        try {
            const { method, llm_revision, ...conditions } = request;
            const data = await api(method ? "/api/experiments" : "/api/search", {
                method: "POST", signal: controller.signal,
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(method ? { method, search: conditions, llm_revision,
                    allow_remote: !!remoteTarget, remote_target: remoteTarget } : request),
            });
            if (sequence !== state.searchSequence)
                return;
            if (data.query !== request.query || data.mode !== request.mode || data.experiment?.method !== method)
                throw new Error("检索响应与本次查询或方式不一致，保留原成功结果。");
            ArchSearchResearch.validateSubdivisionResponse(request, data);
            const enhancement = ArchSearchResearch.validateEnhancement(request, data.enhancement);
            if (enhancement)
                data.enhancement = enhancement;
            revealWorkspace(restoring);
            renderResults(data, { type: request.type, limit: request.limit, country: request.country, region: request.region,
                ...(method ? { method } : {}),
                ...(request.subdivision ? { subdivision: request.subdivision } : {}),
                ...(request.enhance ? { enhance: true, llm_revision: request.llm_revision } : {}) });
            completed = true;
        }
        catch (error) {
            if (isAbortError(error) || sequence !== state.searchSequence)
                return;
            state.failedSearch = { ...request };
            const retained = state.completedSearch ? "已保留上次结果与地图。" : "请检查本地服务后重试。";
            showError(`本次检索未完成：${errorMessage(error)} ${retained}`);
            announce("本次检索失败，请查看错误说明。");
            if (!state.completedSearch) {
                ui.emptyTitle.textContent = "本次检索未完成";
                ui.emptyDescription.textContent = "上方保留了错误说明。检查本地语义模型与服务后可点击重试。";
            }
        }
        finally {
            if (sequence === state.searchSequence) {
                state.searchController = null;
                state.activeSearch = null;
                setLoading(false, completed ? "completed" : undefined);
            }
        }
    }
    function retryFailedSearch() {
        const request = state.failedSearch;
        if (!request || state.searching)
            return;
        ui.query.value = request.query;
        restoreMethod(request);
        void runSearch(request);
    }
    function detailSection(title, content, className = "detail-section") {
        const section = element("section", className);
        section.append(element("h4", null, title));
        if (typeof content === "string")
            section.append(element("p", null, content));
        else
            section.append(content);
        return section;
    }
    function detailDisclosure(label, body, className = "", meta) {
        const details = element("details", className ? `detail-disclosure ${className}` : "detail-disclosure");
        const summary = element("summary", "detail-disclosure-trigger");
        summary.append(element("span", "detail-disclosure-title", label));
        if (meta)
            summary.append(element("span", "detail-disclosure-meta", meta));
        const panel = element("div", "detail-disclosure-body");
        if (Array.isArray(body))
            panel.append(...body);
        else
            panel.append(body);
        details.append(summary, panel);
        return details;
    }
    function chipList(values, fallback) {
        if (!values.length)
            return element("p", "detail-empty-text", fallback);
        const list = element("ul", "detail-chips");
        for (const value of values)
            list.append(element("li", "detail-chip", value));
        return list;
    }
    function fact(label, value) {
        const row = element("div", "detail-fact");
        row.append(element("dt", null, label), element("dd", null, value));
        return row;
    }
    function specRow(label, content) {
        const row = element("div", "detail-spec-row");
        row.append(element("dt", null, label));
        const dd = element("dd");
        if (typeof content === "string")
            dd.textContent = content;
        else if (Array.isArray(content))
            dd.append(...content);
        else
            dd.append(content);
        row.append(dd);
        return row;
    }
    function evidenceList(evidence) {
        const list = element("div", "evidence-list");
        for (const item of evidence) {
            const row = element("article", "evidence-item");
            const resource = item.resource_type === "Name" ? "名称记录" : "位置记录";
            const topline = element("div", "evidence-topline");
            topline.append(element("p", "evidence-title", `${resource} · ${periodLabel(item.period_id)}`), element("span", "evidence-range", `${sourceYear(item.start)} — ${sourceYear(item.end)}`));
            const sub = element("p", "evidence-sub", `把握：${sourceLabel(item.confidence, confidenceLabels)} · 关联：${sourceLabel(item.association_certainty, certaintyLabels)}`);
            const links = element("div", "evidence-links");
            links.append(safeLink(item.resource_uri, "原始记录 ↗"), safeLink(item.period_uri, "时期定义 ↗"));
            row.append(topline, sub, links);
            list.append(row);
        }
        return list;
    }
    function replaceViewLink(link) {
        currentLink = link;
        try {
            window.history.replaceState(null, "", link);
        }
        catch { /* Copy remains available. */ }
    }
    function saveViewLink() {
        ui.exportResults.disabled = state.completedSearch === null;
        if (ui.workspace.hidden || initialStatePending || invalidLink || pendingSelectionRestore || unresolvedSearchLink)
            return;
        const link = ArchSearchResearch.buildLink(new URL(window.location.href), state.completedSearch?.request ?? null, historyView?.getView() ?? null, { site: state.selectedId, phase: selectedPhaseId }, null, mapComparison?.state() ?? null);
        replaceViewLink(link);
        if (state.completedSearch && state.completedSearch.link !== link)
            state.completedSearch = { ...state.completedSearch, link };
        ui.shareLink.value = link;
        ui.resultTools.hidden = !state.completedSearch && !state.selectedSite && historyView?.getView() == null;
        ui.copyLink.disabled = false;
    }
    function phaseContent(site) {
        const review = site.chronology;
        const content = element("div", "chronology-content");
        if (!review) {
            content.append(element("p", "detail-empty-text", "当前资料尚无断代核验记录。"));
            return content;
        }
        const reviewLabel = {
            reviewed: "已有来源支持的阶段", insufficient: "已核验，断代未确定", not_reviewed: "断代尚未核验",
        };
        const header = element("div", "chronology-header");
        const statusWrap = element("div", "chronology-status-group");
        statusWrap.append(element("span", `chronology-status-badge is-${review.status}`, reviewLabel[review.status]));
        if (review.reviewed_at)
            statusWrap.append(element("span", "chronology-reviewed-at", `核验于 ${review.reviewed_at}`));
        header.append(statusWrap);
        content.append(header);
        if (review.note)
            content.append(element("p", "chronology-lead", review.note));
        if (review.phases.length) {
            const phaseList = element("ol", "phase-timeline");
            for (const phase of review.phases) {
                const current = phase.id === (selectedPhaseId ?? review.default_phase_id);
                const item = element("li", current ? "phase-node is-current" : "phase-node");
                const dot = element("span", "phase-node-dot");
                dot.setAttribute("aria-hidden", "true");
                const body = element("div", "phase-node-body");
                const phaseHeader = element("div", "phase-header");
                const phaseMain = element("div", "phase-header-main");
                phaseMain.append(element("h5", null, phase.label), element("span", "phase-kind-badge", ArchSearchResearch.phaseKinds[phase.kind]));
                if (current)
                    phaseMain.append(element("span", "phase-current-badge", "当前阶段"));
                const dates = phase.start_year === null && phase.end_year === null ? "来源未给出可换算年份" : phase.start_year === phase.end_year
                    ? sourceYear(phase.start_year) : `${sourceYear(phase.start_year)} — ${sourceYear(phase.end_year)}`;
                phaseHeader.append(phaseMain, element("span", "phase-dates", `${ArchSearchResearch.phasePrecision[phase.precision]} · ${dates}`));
                body.append(phaseHeader);
                if (phase.note)
                    body.append(element("p", "phase-note", phase.note));
                if (phase.sources.length) {
                    const sources = element("div", "phase-sources");
                    for (const source of phase.sources) {
                        const quoteWrap = element("div", "phase-source-entry");
                        const evidence = element("blockquote", "phase-evidence", source.excerpt);
                        evidence.lang = "en";
                        const cite = element("div", "phase-source-cite");
                        cite.append(safeLink(source.uri, `${source.title} ↗`, "phase-source-link"), element("span", "phase-source-meta", `${source.publisher} · ${source.license ?? "许可见原始来源"} · ${source.revision ?? "版本未提供"}`));
                        quoteWrap.append(evidence, cite);
                        sources.append(quoteWrap);
                    }
                    body.append(sources);
                }
                item.append(dot, body);
                phaseList.append(item);
            }
            content.append(phaseList);
            content.append(element("p", "detail-footnote-note", "历史图仅按明确单年自动联动；区间、约略或未知年代保留参考背景，各阶段不视为连续生命周期。"));
        }
        if (review.method) {
            content.append(detailDisclosure("查看断代核验方式", element("p", "detail-note", review.method), "chronology-audit"));
        }
        return content;
    }
    function followPhase(phase) {
        const year = ArchSearchResearch.automaticPhaseYear(phase);
        if (year !== null)
            historyView?.setYear(year, "site", { selectionOwned: true });
        else
            historyView?.retainBackground("所选阶段仅有区间或约略年代，历史图保留最后成功背景，不推定单年。");
        const site = currentSelectedSite();
        if (site)
            updateComparisonSelection(site, false);
    }
    function minasSourceContent(rows) {
        const content = element("div", "minas-source-records");
        const labels = {
            processo_ano: "原登记案号／年份字段",
            denominacao: "原登记简称（不作为整体别名）",
            denominacao_completa: "原登记完整名称",
            categoria: "原登记类别代码",
            classe_subclasse: "原登记分类／子类",
            municipio: "原来源行市镇（全文保留）",
            distrito: "原来源行地区字段",
            ato_legal: "原法律文书字段",
            livro_de_tombo: "原登记簿字段",
        };
        content.append(element("p", "detail-note", `${rows.length} 条来源行对应当前同一登记整体，葡萄牙语原值完整保留；登记、法律和簿册字段不转换成建造或使用年代。`));
        if (rows.some((row) => ArchSearchResearch.minasSourceFields.some((field) => row[field] === "0"))) {
            content.append(element("p", "detail-note minas-zero-note", "原值“0”按原文保留，不统一解释为缺失、年份或保护状态。"));
        }
        for (const row of rows) {
            const record = element("section", "minas-source-record");
            record.append(element("h5", "minas-record-heading", `来源行 ${row.record_index}`));
            const fields = element("dl", "minas-source-fields");
            for (const key of ArchSearchResearch.minasSourceFields) {
                const group = element("div");
                group.append(element("dt", null, `${labels[key]} · ${key}`));
                const value = element("dd", null, row[key]);
                value.lang = "pt-BR";
                if (row[key] === "") {
                    const empty = element("span", "minas-empty-value", "原值为空字符串");
                    empty.lang = "zh-CN";
                    value.append(empty);
                }
                group.append(value);
                fields.append(group);
            }
            record.append(fields);
            content.append(record);
        }
        return content;
    }
    function merimeeSourceContent(site, source) {
        const content = element("div", "merimee-source");
        const record = source.source_record;
        content.append(element("p", "detail-note", "名录包含曾受或现受保护记录，保护限定部分与完整建筑不等同，保护文书日期不作为历史阶段。"));
        const scope = element("section", "merimee-protection");
        scope.append(element("h5", null, "原文保护范围 · Precision_de_la_protection"));
        const protection = element("p", "merimee-protection-text", record.Precision_de_la_protection || "原字段为空字符串；请核对下方范围依据与官方来源。");
        protection.lang = record.Precision_de_la_protection ? "fr" : "zh-CN";
        scope.append(protection);
        if (source.scope.source_field !== "Precision_de_la_protection") {
            scope.append(element("h5", null, `范围依据原字段 · ${source.scope.source_field}`));
            const literal = element("p", "merimee-protection-text", source.scope.literal || "原字段为空字符串");
            literal.lang = source.scope.literal ? "fr" : "zh-CN";
            scope.append(literal);
        }
        if (record.Observations !== "" && source.scope.source_field !== "Observations") {
            scope.append(element("h5", null, "保护说明／变更原文 · Observations"));
            const observations = element("p", "merimee-protection-text", record.Observations);
            observations.lang = "fr";
            scope.append(observations);
        }
        content.append(scope);
        const fields = element("dl", "merimee-source-fields");
        const selectedFields = [
            ["Reference", "原名录记录编号"],
            ["Typologie_de_la_protection", "原保护类型字段"],
            ["Date_et_typologie_de_la_protection", "原保护日期／类型字段（非历史阶段）"],
            ["Commune_forme_editoriale", "来源 Commune（全文保留）"],
            ["Region", "来源原 Region"],
            ["coordonnees_au_format_WGS84", "原 WGS84 坐标字段"],
        ];
        for (const [key, label] of selectedFields) {
            const group = element("div");
            group.append(element("dt", null, `${label} · ${key}`));
            const value = element("dd", null, record[key] || "原值为空字符串");
            value.lang = record[key] ? "fr" : "zh-CN";
            if (!record[key])
                value.classList.add("merimee-empty-value");
            group.append(value);
            fields.append(group);
        }
        content.append(fields, element("p", "detail-footnote-note", "原 Region 与现代国家／地区分别保留；来源 Commune 不拆分；仅采用已核公开坐标，原坐标为空时保留缺失。"));
        const contextFields = ["Description_de_l_edifice", "Historique"];
        if (contextFields.some((key) => record[key] !== "")) {
            const proseNodes = [];
            for (const key of contextFields) {
                if (record[key] === "")
                    continue;
                proseNodes.push(element("h5", "merimee-prose-heading", key === "Historique" ? "来源历史原文 · Historique" : "来源建筑描述 · Description_de_l_edifice"));
                const paragraph = element("p", "merimee-protection-text", record[key]);
                paragraph.lang = "fr";
                proseNodes.push(paragraph);
            }
            content.append(detailDisclosure("阅读法文建筑描述与历史原文", proseNodes, "merimee-prose", "FR"));
        }
        const raw = element("pre", "merimee-raw", site.details);
        raw.lang = "fr";
        const original = detailDisclosure("查看完整原始记录", raw, "merimee-original", "78 个字段");
        original.dataset.siteId = site.id;
        const previous = ui.detailContent.querySelector(".merimee-original");
        original.open = previous?.dataset.siteId === site.id && previous.open;
        content.append(original);
        return content;
    }
    let activeDetailTab = null;
    function renderDetail(site, matchedFields = []) {
        const focusWasInContent = ui.detailContent.contains(document.activeElement);
        const minas = ArchSearchResearch.parseMinasSource(site);
        const merimee = ArchSearchResearch.parseMerimeeSource(site);
        const sourceNames = {
            pleiades: "Pleiades", global: "策展档案", unesco: "UNESCO DataHub", ats: "南极历史名录", supplement: "官方文化补充",
        };
        const reviewStatus = site.chronology?.status ?? "not_reviewed";
        const reviewBadges = {
            reviewed: "已有来源阶段", insufficient: "断代未确定", not_reviewed: "尚未核验",
        };
        const hero = element("header", "detail-hero");
        const eyebrowRow = element("div", "detail-eyebrow-row");
        const badgeGroup = element("div", "detail-badges");
        badgeGroup.append(element("span", "detail-badge is-source", sourceNames[site.source_kind] ?? "SOURCE"), element("span", `detail-badge is-chronology is-${reviewStatus}`, reviewBadges[reviewStatus]));
        eyebrowRow.append(badgeGroup, element("code", "detail-id-chip", site.id));
        const title = element("h3", null, displayTitle(site));
        title.id = "detail-title";
        if (minas)
            title.lang = "pt-BR";
        else if (merimee)
            title.lang = "fr";
        hero.append(eyebrowRow, title);
        if (displayTitle(site) !== site.title) {
            const sourceTitle = element("p", "detail-source-title", site.title || "未提供");
            if (minas)
                sourceTitle.lang = "pt-BR";
            else if (merimee)
                sourceTitle.lang = "fr";
            hero.append(sourceTitle);
        }
        const phases = site.chronology?.phases ?? [];
        const activePhase = phases.find((phase) => phase.id === (selectedPhaseId ?? site.chronology?.default_phase_id)) ?? null;
        const quickDate = activePhase && (activePhase.start_year !== null || activePhase.end_year !== null)
            ? activePhase.start_year === activePhase.end_year ? sourceYear(activePhase.start_year) : `${sourceYear(activePhase.start_year)} — ${sourceYear(activePhase.end_year)}`
            : reviewBadges[reviewStatus];
        const quickFacts = element("dl", "detail-quick-facts");
        quickFacts.append(fact("代表坐标", coordinateLabel(site)), fact("断代阶段", quickDate), fact("地点类型", strings(site.types).slice(0, 3).map(typeLabel).join(" · ") || "未提供"));
        if (site.geography) {
            const regionSummary = site.source_kind === "ats"
                ? "南极洲（不作主权归属标注）"
                : site.geography.countries.join(" · ") || site.geography.regions.join(" · ") || "来源未明确";
            quickFacts.append(fact("来源地区", regionSummary));
        }
        hero.append(quickFacts);
        const editorial = site.source_kind === "supplement" && !site.id.startsWith("wd:") && !site.id.startsWith("auth:sg-nhb:") && !minas && !merimee;
        // Tab 1: Overview & Chronology (human-first reading flow)
        const overviewPanel = element("div", "detail-tab-panel");
        overviewPanel.id = "detail-tabpanel-overview";
        overviewPanel.setAttribute("role", "tabpanel");
        overviewPanel.setAttribute("aria-labelledby", "detail-tab-overview");
        const showOriginalDesc = !merimee && (!minas || hasSourceText(site.description));
        const showChineseDesc = Boolean(site.description_zh && hasSourceText(site.description_zh));
        if (showOriginalDesc || showChineseDesc) {
            const overview = element("section", "detail-block detail-overview");
            const buildBlock = (heading, textValue, lang) => {
                const block = element("div", "detail-lang-block");
                block.append(element("h4", "detail-block-eyebrow", heading));
                const body = element("p", "detail-description", textValue);
                body.lang = lang;
                block.append(body);
                return block;
            };
            const container = showOriginalDesc && showChineseDesc ? element("div", "detail-bilingual") : overview;
            if (showChineseDesc)
                container.append(buildBlock(chineseDescriptionLabel(site), site.description_zh, "zh-CN"));
            if (showOriginalDesc) {
                const descText = hasSourceText(site.description) ? site.description : "当前导出未提供描述。";
                const descLang = hasSourceText(site.description) ? (minas ? "pt-BR" : "en") : "zh-CN";
                const descTitle = editorial ? ArchSearchResearch.descriptionLabel(site, "en") : "来源描述原文";
                container.append(buildBlock(descTitle, descText, descLang));
            }
            if (container !== overview)
                overview.append(container);
            overview.append(element("p", "detail-provenance-caption", minas ? "葡萄牙语原登记字段，未生成历史摘要或中文别名。" : merimee ? "法文原名录记录与保护范围，未生成历史摘要或中文别名。" : editorial ? "摘要依据所列来源整理，不冒充官方原文；逐条原文见“来源与许可”页签。" : "来源原文保留原语言，未由模型生成摘要。"));
            overviewPanel.append(overview);
        }
        if (merimee) {
            overviewPanel.append(detailSection("保护范围与原名录要点", merimeeSourceContent(site, merimee), "detail-block"));
        }
        overviewPanel.append(detailSection("历史年代与证据", phaseContent(site), "detail-block"));
        // Tab 2: Spatial & Archival Spec Sheet (single clean catalog table)
        const archivePanel = element("div", "detail-tab-panel");
        archivePanel.id = "detail-tabpanel-archive";
        archivePanel.setAttribute("role", "tabpanel");
        archivePanel.setAttribute("aria-labelledby", "detail-tab-archive");
        const specList = element("dl", "detail-spec-list");
        const precisionLabel = sourceLabel(site.location_precision, { precise: "精确", rough: "概略" });
        const positionStatus = ArchSearchMapView.locationStatus(site.repr_point);
        const coordNodes = [
            element("div", "detail-spec-inline", `${coordinateLabel(site)} · ${site.source_kind === "pleiades" ? "原始精度" : "定位精度"}：${precisionLabel}`),
            element("p", "detail-spec-hint", positionStatus === "polar"
                ? "原坐标超出主地图 Web Mercator 投影范围；主地图不夹取纬度。"
                : positionStatus === "unknown"
                    ? (site.source_kind === "supplement"
                        ? "未采用公开代表点，不以近邻或行政中心替代；公开多边形范围另列于下方。"
                        : "来源未给出遗址真实位置，不绘制地图标记。")
                    : site.location_precision === "rough"
                        ? "rough 表示应在某范围内寻找地点；代表点可能仅为范围中心，不等同于发掘坐标。"
                        : "WGS84 代表点按来源标签展示，不等同于实测发掘坐标。"),
        ];
        specList.append(specRow("空间与坐标", coordNodes));
        if (site.geography) {
            const geography = site.geography;
            const geoSummary = [
                site.source_kind === "ats" ? "南极洲（不作主权归属标注）" : (geography.countries.join(" · ") || "国家／地区未明确"),
                geography.regions.map((region) => region === "antarctica" ? "南极洲（独立区域分类）" : region).join(" · "),
            ].filter(Boolean).join(" / ");
            const geoNodes = [
                element("div", "detail-spec-inline", geoSummary),
                element("p", "detail-spec-hint", `${geography.note} 名录可用定位点：${geography.point_count}（不代表历史政治归属）。`),
                safeLink(geography.source.uri, `${geography.source.title} ↗`, "detail-inline-link"),
            ];
            specList.append(specRow("名录地区与分区", geoNodes));
        }
        specList.append(specRow("名称与别名", chipList(strings(site.names), "原始资料未提供其他名称。")));
        specList.append(specRow("来源类型", chipList(strings(site.types).map((value) => primaryTypeLabels[value]
            ? `${typeLabel(value)}（${value}）` : value), "原始资料未提供类型。")));
        const periodNodes = [chipList(strings(site.periods).map(periodLabel), "原始资料未提供时期标签。")];
        if (strings(site.periods).length) {
            periodNodes.push(element("p", "detail-spec-hint", "标签来自名称或位置记录，不直接视为持续使用或建造年代。"));
        }
        specList.append(specRow("原始时期标签", periodNodes));
        const fields = strings(matchedFields).map((field) => fieldLabels[field] || field);
        if (state.results.some((result) => result.site.id === site.id)) {
            specList.append(specRow("词面匹配字段", [
                chipList(fields, "无字词片段直接重叠（由多语言语义向量召回）。"),
                element("p", "detail-spec-hint", "仅展示词面重叠，不解释语义向量排序依据。"),
            ]));
        }
        else {
            specList.append(specRow("打开方式", "通过研究链接直接打开（无本次检索排序分数）。"));
        }
        specList.append(specRow("资料贡献者", chipList(strings(site.contributors), "当前导出未提供，请在原始来源核验。")));
        if (!merimee && !minas && hasSourceText(site.details)) {
            const detailParagraph = element("p", "detail-spec-prose", site.details);
            detailParagraph.lang = site.id.startsWith("auth:fr-merimee:") ? "fr" : "en";
            specList.append(specRow(site.source_kind === "supplement" ? "结构化补充" : "原始补充记录", detailParagraph));
        }
        archivePanel.append(detailSection("档案规格与空间信息", specList, "detail-block"));
        if (minas) {
            archivePanel.append(detailSection("葡萄牙语原登记行", minasSourceContent(minas), "detail-block"));
        }
        if (registeredAreas)
            archivePanel.append(registeredAreas.element);
        // Tab 3: Sources, Licenses & Period Evidence
        const sourcesPanel = element("div", "detail-tab-panel");
        sourcesPanel.id = "detail-tabpanel-sources";
        sourcesPanel.setAttribute("role", "tabpanel");
        sourcesPanel.setAttribute("aria-labelledby", "detail-tab-sources");
        const sourceRefs = site.source_refs ?? [];
        const sources = element("div", "detail-sources-list");
        for (const [idx, source] of sourceRefs.entries()) {
            const row = element("article", "detail-source-row");
            const num = element("span", "detail-source-num", String(idx + 1).padStart(2, "0"));
            const body = element("div", "detail-source-body");
            body.append(safeLink(source.uri, `${source.title} ↗`, "detail-source-card-link"), element("p", "detail-source-meta", `${source.publisher} · ${source.license ?? "许可见原始来源"} · ${source.revision ?? "版本未提供"}`));
            if (site.source_kind === "supplement" && source.excerpt.trim()) {
                const excerpt = element("blockquote", "detail-source-excerpt", source.excerpt);
                excerpt.lang = "en";
                body.append(excerpt);
            }
            row.append(num, body);
            sources.append(row);
        }
        sourcesPanel.append(detailSection("来源与开放许可", sourceRefs.length ? sources : "当前资料未附带来源列表，请通过底部链接核验。", "detail-block"));
        const evidence = Array.isArray(site.period_evidence) ? site.period_evidence : [];
        if (evidence.length) {
            const roman = evidence.filter((item) => item.period_id === "roman");
            const other = evidence.filter((item) => item.period_id !== "roman");
            const evidenceSection = detailSection("入选分期依据", element("p", "evidence-summary", `名称或位置记录中有 ${roman.length} 条 roman 分期关联（前 30 — 公元 300 年）。`), "detail-block");
            evidenceSection.append(element("p", "detail-footnote-note", "下方起止年份属于整条原始记录，可能跨越多个分期，不视为该遗址的确切断代。"));
            evidenceSection.append(evidenceList(roman));
            if (other.length) {
                evidenceSection.append(detailDisclosure("查看其他时期关联", evidenceList(other), "evidence-more", `${other.length} 条`));
            }
            sourcesPanel.append(evidenceSection);
        }
        // Segmented tab navigation
        const tabDefs = [
            { id: "overview", label: "概览与年代", panel: overviewPanel },
            { id: "archive", label: "空间与档案", panel: archivePanel },
            { id: "sources", label: `来源与许可${sourceRefs.length ? ` · ${sourceRefs.length}` : ""}`, panel: sourcesPanel },
        ];
        const selectedTab = activeDetailTab?.siteId === site.id ? activeDetailTab.tab : "overview";
        activeDetailTab = { siteId: site.id, tab: selectedTab };
        const tablist = element("div", "detail-tabs");
        tablist.setAttribute("role", "tablist");
        tablist.setAttribute("aria-label", "档案详情分区");
        const tabButtons = [];
        const activateTab = (next, moveFocus = false) => {
            activeDetailTab = { siteId: site.id, tab: next };
            tabDefs.forEach((def, idx) => {
                const isCurrent = def.id === next;
                const btn = tabButtons[idx];
                btn.setAttribute("aria-selected", String(isCurrent));
                btn.tabIndex = isCurrent ? 0 : -1;
                btn.classList.toggle("is-active", isCurrent);
                def.panel.hidden = !isCurrent;
                if (isCurrent && moveFocus)
                    btn.focus({ preventScroll: true });
            });
        };
        for (const [idx, def] of tabDefs.entries()) {
            const btn = element("button", "detail-tab", def.label);
            btn.type = "button";
            btn.id = `detail-tab-${def.id}`;
            btn.dataset.tab = def.id;
            btn.setAttribute("role", "tab");
            btn.setAttribute("aria-controls", def.panel.id);
            btn.addEventListener("click", () => activateTab(def.id));
            btn.addEventListener("keydown", (event) => {
                if (event.key === "ArrowRight") {
                    event.preventDefault();
                    activateTab(tabDefs[(idx + 1) % tabDefs.length].id, true);
                }
                else if (event.key === "ArrowLeft") {
                    event.preventDefault();
                    activateTab(tabDefs[(idx - 1 + tabDefs.length) % tabDefs.length].id, true);
                }
                else if (event.key === "Home") {
                    event.preventDefault();
                    activateTab(tabDefs[0].id, true);
                }
                else if (event.key === "End") {
                    event.preventDefault();
                    activateTab(tabDefs[tabDefs.length - 1].id, true);
                }
            });
            tabButtons.push(btn);
            tablist.append(btn);
        }
        activateTab(selectedTab);
        const footer = element("footer", "detail-footer");
        footer.append(element("p", "detail-footnote-note", "引用时保留地点编号、原始链接、版本与贡献者；不同来源遵循各自许可。"), safeLink(site.source_uri, "查看原始资料 ↗", "detail-source-link"));
        ui.detailContent.replaceChildren(hero, tablist, overviewPanel, archivePanel, sourcesPanel, footer);
        if (focusWasInContent && !ui.detailPanel.hidden)
            ui.detailPanel.focus({ preventScroll: true });
    }
    function markSelection(id) {
        for (const card of Array.from(ui.list.querySelectorAll(".result-card"))) {
            const selected = card.dataset.siteId === id;
            card.classList.toggle("is-selected", selected);
            card.setAttribute("aria-pressed", String(selected));
            if (selected) {
                const scrollPanel = document.getElementById("workspace-results-view");
                if (!scrollPanel || scrollPanel.closest("[hidden]"))
                    continue;
                const listBounds = scrollPanel.getBoundingClientRect();
                const cardBounds = card.getBoundingClientRect();
                if (cardBounds.top < listBounds.top)
                    scrollPanel.scrollTop -= listBounds.top - cardBounds.top;
                else if (cardBounds.bottom > listBounds.bottom)
                    scrollPanel.scrollTop += cardBounds.bottom - listBounds.bottom;
            }
        }
        for (const [markerId, marker] of state.markers) {
            const selected = markerId === id;
            marker.getElement()?.classList.toggle("is-selected", selected);
            marker.getElement()?.setAttribute("aria-pressed", String(selected));
            marker.setZIndexOffset(selected ? 1000 : 0);
        }
    }
    function presentSelection(site, matchedFields, fresh, moveMap = true) {
        state.selectedSite = site;
        const previousIcon = state.selectionMarker?.getElement();
        const markerOpenedDetail = previousIcon !== undefined && state.detailOpener === previousIcon;
        state.selectionMarker?.remove();
        state.selectionMarker = null;
        const coordinate = point(site);
        if (!state.markers.has(site.id) && state.map && coordinate) {
            coordinate[1] = ArchSearchMapView.wrapLongitude(coordinate[1], state.map.getCenter().lng);
            const content = element("span", "site-marker is-selected", "选");
            content.setAttribute("aria-hidden", "true");
            const marker = L.marker(coordinate, {
                icon: L.divIcon({ className: "site-marker-icon is-selected", html: content, iconSize: [30, 30], iconAnchor: [15, 15] }),
                keyboard: true, autoPanOnFocus: false, title: displayTitle(site), zIndexOffset: 2000,
            }).addTo(state.map);
            marker.bindTooltip(element("span", null, displayTitle(site)));
            marker.on("click", () => { void selectSite(site.id, { opener: marker.getElement() ?? null, showDetail: true }); });
            const icon = marker.getElement();
            if (markerOpenedDetail)
                state.detailOpener = icon ?? null;
            icon?.setAttribute("aria-label", `已选遗址：${displayTitle(site)}，打开资料详情`);
            icon?.addEventListener("keydown", (event) => {
                if (event.key === " " || event.key === "Enter") {
                    event.preventDefault();
                    event.stopPropagation();
                    marker.fire("click");
                }
            });
            state.selectionMarker = marker;
        }
        renderDetail(site, matchedFields);
        registeredAreas?.select(site.id, displayTitle(site));
        updateComparisonSelection(site, fresh && moveMap);
        updateSelectionControls();
        if (fresh) {
            ui.detailDialog.scrollTop = 0;
            ui.detailPanel.scrollTop = 0;
            if (moveMap) {
                positionSelectedSite(site);
            }
            const rank = state.results.findIndex((item) => item.site.id === site.id);
            announce(`${rank < 0 ? "已选择遗址" : `已选择第 ${rank + 1} / ${state.results.length} 条`}：${displayTitle(site)}，可打开资料详情核验来源。`);
        }
        saveViewLink();
    }
    async function selectSite(id, { fromMap = false, preserveYear = false, phaseId = null, opener = null, restoring = false, moveMap = true, showDetail = false, } = {}) {
        closeDetail(false);
        if (restoring && (initialComparison.state.modern_view !== null || initialComparison.state.history_view !== null
            || (mapComparison?.actionVersion() ?? 0) > 0))
            moveMap = false;
        if (!restoring) {
            cancelLinkRestore();
            mapComparison?.noteInteraction();
        }
        if (!restoring)
            historyView?.retainBackground("正在核对所选资料年代，保留最后成功历史背景。");
        const result = state.results.find((item) => item.site.id === id);
        const known = result?.site ?? (state.selectedSite?.id === id ? state.selectedSite : null);
        state.detailOpener = opener ?? (fromMap
            ? state.markers.get(id)?.getElement() ?? null
            : Array.from(ui.list.querySelectorAll(".result-card")).find((card) => card.dataset.siteId === id) ?? null);
        state.detailController?.abort();
        const controller = new AbortController();
        state.detailController = controller;
        const userVersion = historyView?.actionVersion() ?? 0;
        const cameraVersion = mapComparison?.actionVersion() ?? 0;
        state.selectedId = id;
        state.selectedSite = known;
        resetSiteExport();
        selectedPhaseId = null;
        markSelection(id);
        registeredAreas?.select(id, known ? displayTitle(known) : id);
        const canLocateImmediately = known ? point(known) !== null : opener?.dataset.locationStatus === "mapped";
        if (!showDetail && moveMap && !restoring && canLocateImmediately)
            ArchSearchWorkspace.revealMaps();
        let initialPhase;
        const choosePhase = (site) => {
            const phases = site.chronology?.phases ?? [];
            if (phaseId !== null && !phases.some((phase) => phase.id === phaseId)) {
                showError("链接中的阶段已失效；现展示遗址默认阶段，保留地图年份，请核对语料版本。");
                preserveYear = true;
            }
            selectedPhaseId = phases.some((phase) => phase.id === phaseId) ? phaseId : site.chronology?.default_phase_id ?? null;
            initialPhase = phases.find((phase) => phase.id === selectedPhaseId);
            if (initialPhase && !preserveYear && (historyView?.actionVersion() ?? 0) === userVersion)
                followPhase(initialPhase);
            else if (!initialPhase && !preserveYear)
                historyView?.retainBackground("所选资料没有已核验的明确年份；历史图保留最后成功背景。");
        };
        if (known) {
            revealWorkspace(restoring);
            choosePhase(known);
            presentSelection(known, result?.matched_fields ?? [], true, moveMap);
            if (!showDetail && moveMap && !restoring) {
                if (window.matchMedia("(max-width: 780px)").matches)
                    ui.mapComparison.scrollIntoView({ block: "start", behavior: "instant" });
                (state.markers.get(id) ?? state.selectionMarker)?.getElement()?.focus({ preventScroll: true });
            }
        }
        else {
            mapComparison?.setSelection(null);
            historyView?.setSelectionContext({ title: id, precision: "loading", start_year: null, end_year: null });
            state.selectionMarker?.remove();
            state.selectionMarker = null;
            const loadingTitle = element("h3", null, "正在读取来源资料");
            loadingTitle.id = "detail-title";
            ui.detailContent.replaceChildren(loadingTitle, element("p", "detail-note", id), ...(registeredAreas ? [registeredAreas.element] : []));
            updateSelectionControls();
        }
        if (showDetail)
            ArchSearchWorkspace.openDetail(state.detailOpener);
        const phaseAtRequest = selectedPhaseId;
        try {
            const { data: site, headers } = await readApi(`/api/sites/${encodeURIComponent(id)}`, { signal: controller.signal });
            if (state.detailController !== controller || state.selectedId !== id || controller.signal.aborted)
                return;
            if (!isRecord(site) || site.id !== id)
                throw new Error("详情返回的遗址编号与当前选择不一致。");
            revealWorkspace(restoring);
            if (!known || JSON.stringify(site) !== JSON.stringify(known)) {
                if (!known)
                    choosePhase(site);
                else if (selectedPhaseId === phaseAtRequest) {
                    selectedPhaseId = site.chronology?.phases.some((phase) => phase.id === selectedPhaseId) ? selectedPhaseId : site.chronology?.default_phase_id ?? null;
                    const phase = site.chronology?.phases.find((item) => item.id === selectedPhaseId);
                    if (!initialPhase && phase && !preserveYear && (historyView?.actionVersion() ?? 0) === userVersion)
                        followPhase(phase);
                }
                const untouched = (mapComparison?.actionVersion() ?? 0) === cameraVersion && (historyView?.actionVersion() ?? 0) === userVersion;
                presentSelection(site, result?.matched_fields ?? [], !known && untouched, moveMap && untouched);
            }
            const corpusVersion = headers.get("X-ArchSearch-Corpus-Version");
            if (corpusVersion)
                verifiedDetail = { site, corpusVersion };
            else
                setSiteExportFeedback("未能确认资料语料版本。请重启本地服务并重新打开资料。");
            updateSiteExportControl();
        }
        catch (error) {
            if (isAbortError(error) || controller.signal.aborted || state.detailController !== controller || state.selectedId !== id)
                return;
            registeredAreas?.clear();
            setSiteExportFeedback("完整资料未能读取。重新选择遗址后可再试导出。");
            if (known)
                ui.detailContent.append(element("p", "detail-loading", "详情刷新失败，当前显示检索时返回的原始资料。"));
            else {
                state.selectedId = null;
                state.selectedSite = null;
                selectedPhaseId = null;
                historyView?.setSelectionContext(null);
                mapComparison?.setSelection(null);
                const failedTitle = element("h3", null, "资料未能读取");
                failedTitle.id = "detail-title";
                ui.detailContent.replaceChildren(failedTitle, element("p", "detail-note", errorMessage(error)));
                showError(`遗址资料未能恢复：${errorMessage(error)}。地图与检索快照保持不变。`);
                if (restoring)
                    invalidLink = true;
                updateSelectionControls();
                saveViewLink();
            }
        }
        finally {
            if (state.detailController === controller && restoring) {
                pendingSelectionRestore = false;
                saveViewLink();
            }
        }
    }
    function closeDetail(returnFocus = true) {
        ArchSearchWorkspace.closeDetail({ restoreFocus: returnFocus });
    }
    function openCurrentDetail(event) {
        const site = currentSelectedSite();
        if (!site)
            return;
        // WebKit can leave focus on the page body when a button is clicked.
        const opener = event?.currentTarget instanceof HTMLElement ? event.currentTarget : ui.openSelectedDetail;
        renderDetail(site, selectedResult()?.matched_fields ?? []);
        registeredAreas?.select(site.id, displayTitle(site));
        ArchSearchWorkspace.openDetail(opener);
    }
    const exampleIntent = ArchSearchResearch.createExampleIntent();
    for (const control of [ui.basic, ui.research, ui.experiment, ui.method]) {
        control.addEventListener("change", () => {
            ui.method.hidden = !ui.experiment.checked;
            state.searchFeedback = null;
            cancelLinkRestore();
        });
    }
    ui.form.addEventListener("submit", search);
    ui.form.addEventListener("input", (event) => {
        exampleIntent.invalidate();
        if (event.target === ui.query && !state.searching)
            state.searchFeedback = null;
        cancelLinkRestore();
        if (event.target === ui.query && !ui.query.value.trim() && state.searching)
            cancelCurrentSearch();
    });
    byId("llm-enhance", HTMLInputElement).addEventListener("change", () => {
        exampleIntent.invalidate();
        cancelLinkRestore();
    });
    document.querySelectorAll("[data-query-zh]").forEach((button) => {
        button.addEventListener("click", () => {
            exampleIntent.invalidate();
            ui.query.value = button.dataset.queryZh || "";
            updateSearchAvailability();
            if (!document.body.classList.contains("workbench-idle"))
                ui.examplesMenu.open = false;
            ui.query.focus();
            void search();
        });
    });
    byId("refresh-status", HTMLButtonElement).addEventListener("click", refreshRuntime);
    ui.copyLink.addEventListener("click", copySearchLink);
    ui.exportResults.addEventListener("click", exportSearchResults);
    ui.exportSiteEvidence.addEventListener("click", exportSiteEvidence);
    ui.cancelSearch.addEventListener("click", cancelCurrentSearch);
    ui.retrySearch.addEventListener("click", retryFailedSearch);
    ui.locateSelected.addEventListener("click", locateCurrentSite);
    ui.openSelectedDetail.addEventListener("click", openCurrentDetail);
    window.addEventListener("archsearch:detailclose", () => {
        ui.detailPanel.hidden = true;
    });
    window.addEventListener("archsearch:workspacechange", () => {
        positionSearchMotion();
        mapComparison?.invalidateSizes();
    });
    if (pendingLink) {
        state.restoringLink = true;
        ui.query.value = pendingLink.query;
        if (pendingLink.method)
            restoreMethod(pendingLink);
    }
    llmView = ArchSearchLlm.create({ onChange: () => { updateSearchAvailability(); } });
    llmView.setRequested(pendingLink?.enhance === true);
    if (hasStandaloneMapView)
        revealWorkspace();
    updateSelectionControls();
    updateSearchAvailability();
    refreshRuntime().then(finishLinkRestore).finally(() => { mapComparison?.restoreInitialViews(); initialStatePending = false; saveViewLink(); });
})();
async function mountJudging() {
    const J = ArchSearchJudging;
    const el = (id) => document.getElementById(id);
    const button = (id) => el(id);
    const message = (error) => error instanceof Error ? error.message : "读取本地标注失败。";
    const reload = () => location.reload();
    async function request(method, body) {
        const response = await fetch(method === "POST" ? "/api/judging/confirm" : "/api/judging", {
            method, headers: body ? { "Content-Type": "application/json" } : {},
            body: body ? JSON.stringify(body) : undefined,
        });
        const data = await response.json();
        if (!response.ok) {
            if (response.status === 409)
                button("refresh").hidden = false;
            throw new Error(typeof data.detail === "string" ? data.detail : "标注请求失败，请检查输入。");
        }
        return data;
    }
    let pool;
    try {
        pool = await request("GET");
    }
    catch (error) {
        el("load-message").textContent = message(error);
        button("reload-pool").hidden = false;
        button("reload-pool").onclick = reload;
        return;
    }
    const rows = J.entries(pool.queries);
    const nav = el("query-list");
    const selectQuery = el("query-select");
    const selectItem = el("candidate-select");
    const form = el("mark-form");
    const fields = el("mark-fields");
    const grades = Array.from(form.querySelectorAll('input[name="grade"]'));
    const evidence = el("evidence");
    const assessor = el("assessor");
    const progress = el("progress");
    const finalize = button("finalize");
    const dialog = el("review-dialog");
    const output = el("save-state");
    const article = document.querySelector("article");
    const number = (n) => String(n).padStart(2, "0");
    const first = (group) => rows.findIndex(row => row.group === group);
    let current = Math.max(0, J.nextPending(rows));
    let saveTimer = 0;
    let saving = null;
    let navigating = false;
    let quoted = "";
    function status(text, error = false) {
        output.value = text;
        output.toggleAttribute("data-error", error);
    }
    function draft() {
        const grade = grades.find(input => input.checked);
        return {
            assessor: assessor.value.trim(), evidence: evidence.value,
            relevance: grade ? Number(grade.value) : null,
        };
    }
    function dirty() {
        return !fields.disabled && J.changed(pool, rows[current].candidate, draft());
    }
    function renderTotals() {
        let count = 0;
        pool.queries.forEach((query, i) => {
            const done = query.candidates.filter(J.marked).length;
            count += done;
            const ratio = done + "/" + query.candidates.length;
            const link = nav.children[i];
            link.setAttribute("aria-current", String(rows[current].group === i));
            link.lastElementChild.textContent = ratio;
            selectQuery.options[i].textContent = number(i + 1) + "　" + query.query_zh + "　" + ratio;
        });
        el("progress-count").textContent = count + " / " + rows.length;
        progress.value = count;
        const { query, index } = rows[current];
        query.candidates.forEach((item, i) => {
            selectItem.options[i].textContent = (J.marked(item) ? "已标 " : "资料 ") + number(i + 1) + " / " + query.candidates.length;
        });
        selectItem.selectedIndex = index;
        finalize.disabled = pool.confirmed || count !== rows.length || !assessor.value.trim() || dirty();
        finalize.textContent = pool.confirmed ? "已确认" : "确认全部标注";
        button("clear-grade").disabled = draft().relevance === null;
        el("scores").hidden = !pool.confirmed || !pool.comparison;
    }
    function showScores() {
        const body = el("score-rows");
        const names = {
            ...ArchSearchResearch.methods,
            bm25_xlang: "BM25 + 跨语言", semantic_xlang: "E5 + 跨语言",
            hybrid_xlang: "Hybrid · RRF + 跨语言",
            hybrid_zh_only: "Hybrid · 仅中文扩展",
            rerank_zh_only: "Hybrid · 仅中文扩展 + 重排",
            decompose_v3: "仅中文扩展 + 强制拆解 + 重排",
            adaptive_v3: "仅中文扩展 + 自适应检索 + 重排",
            joint_v3: "仅中文扩展 + 联合约束 + 重排",
            agentic_single: "Agentic RAG · 单轮核验",
            agentic: "Agentic RAG · 多轮核验",
        };
        const format = (value, digits) => value == null ? "—" : value.toFixed(digits);
        const cost = (value) => value == null ? "—" : value === 0 ? "0" : Number(value.toPrecision(5)).toString();
        body.replaceChildren();
        for (const row of pool.comparison ?? []) {
            const tr = document.createElement("tr");
            const method = names[row.method] ?? row.method;
            for (const value of [method, row.language === "zh" ? "中文" : "英文", String(row.evaluated_queries),
                format(row.recall_at_5, 4), format(row.ndcg_at_10, 4), format(row.p95_elapsed_ms, 1),
                cost(row.api_cost_per_query_usd), format(row.end_to_end_p95_ms ?? null, 1), cost(row.total_api_cost_per_query_usd)]) {
                tr.insertCell().textContent = value;
            }
            body.append(tr);
        }
    }
    function setSource(link, url) {
        const safe = J.sourceURL(url);
        link.removeAttribute("href");
        if (safe)
            link.href = safe;
        link.hidden = !safe;
    }
    function sourceLink(title, uri) {
        const link = document.createElement("a");
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = title + " ↗";
        setSource(link, uri);
        return link;
    }
    function appendExcerpt(parent, ref) {
        const quote = document.createElement("blockquote");
        quote.dir = "auto";
        quote.textContent = ref.excerpt;
        parent.append(sourceLink(ref.title, ref.uri), quote);
    }
    function renderFacts(item) {
        const facts = el("site-facts");
        facts.replaceChildren();
        for (const [key, value] of J.facts(item)) {
            const label = document.createElement("dt");
            label.textContent = key;
            const content = document.createElement("dd");
            content.dir = "auto";
            content.textContent = value;
            facts.append(label, content);
        }
        const chronology = el("chronology");
        chronology.replaceChildren();
        function disclosure(title) {
            const panel = document.createElement("details");
            const summary = document.createElement("summary");
            summary.textContent = title;
            panel.append(summary);
            chronology.append(panel);
            return panel;
        }
        if (item.period_evidence?.length) {
            const { periodLabel, sourceLabel, confidenceLabels, certaintyLabels } = ArchSearchResearch;
            const list = document.createElement("ul");
            for (const record of item.period_evidence) {
                const row = document.createElement("li");
                const heading = document.createElement("strong");
                const resource = record.resource_type === "Name" ? "名称记录" : "位置记录";
                heading.textContent = resource + " · 关联时期 " + periodLabel(record.period_id);
                row.append(heading);
                const range = J.yearRange(record.start, record.end);
                if (range) {
                    const dates = document.createElement("div");
                    dates.textContent = resource + "范围：" + range;
                    row.append(dates);
                }
                const certainty = document.createElement("div");
                certainty.textContent = [
                    record.confidence && "把握程度：" + sourceLabel(record.confidence, confidenceLabels),
                    record.association_certainty && "关联程度：" + sourceLabel(record.association_certainty, certaintyLabels),
                ].filter(Boolean).join(" · ");
                row.append(certainty, sourceLink("原始记录", record.resource_uri), sourceLink("时期定义", record.period_uri));
                list.append(row);
            }
            disclosure("时期关联证据 · " + item.period_evidence.length).append(list);
        }
        for (const phase of item.phases ?? []) {
            const panel = disclosure(["历史阶段", ArchSearchResearch.phaseKinds[phase.kind], phase.label, ArchSearchResearch.phasePrecision[phase.precision],
                J.yearRange(phase.start_year, phase.end_year)].filter(Boolean).join(" · "));
            for (const ref of phase.sources)
                appendExcerpt(panel, ref);
        }
    }
    function render() {
        const { query, group, candidate: item } = rows[current];
        el("query-id").textContent = "查询 " + number(group + 1) + " / " + pool.queries.length;
        el("query-zh").textContent = query.query_zh;
        el("query-en").textContent = query.query_en;
        el("site-title").textContent = item.title || "未命名资料";
        el("site-id").textContent = "ID · " + item.site_id;
        setSource(el("source"), item.source_uri);
        renderFacts(item);
        const seen = new Set();
        for (const key of ["description", "details", "description_zh"]) {
            const value = item[key]?.trim() ?? "";
            const visible = value && !/^(?:none|null)$/i.test(value) && !seen.has(value);
            el(key).textContent = visible ? (key === "description_zh" ? "中文说明 · " : "") + value : "";
            el(key).hidden = !visible;
            seen.add(value);
        }
        el("excerpts").replaceChildren();
        for (const ref of item.excerpts)
            appendExcerpt(el("excerpts"), ref);
        article.scrollTop = 0;
        quoted = "";
        button("quote").disabled = true;
        fields.disabled = assessor.disabled = pool.confirmed;
        button("edit").hidden = !pool.confirmed;
        button("prev").disabled = current === 0;
        button("next").disabled = current === rows.length - 1;
        grades.forEach(input => input.checked = Number(input.value) === item.relevance);
        evidence.value = item.evidence;
        assessor.value = pool.assessor;
        status(pool.confirmed ? "已由标注人确认" : J.marked(item) ? "已保存" : item.evidence ? "依据已暂存" : "待标注");
        selectItem.replaceChildren(...query.candidates.map(() => new Option()));
        selectQuery.selectedIndex = group;
        renderTotals();
        const active = nav.children[group];
        if (active.offsetTop < nav.scrollTop || active.offsetTop + active.offsetHeight > nav.scrollTop + nav.clientHeight) {
            nav.scrollTop = active.offsetTop - nav.clientHeight / 3;
        }
    }
    // Serialize revisioned writes. An edit made mid-request must use the returned revision.
    async function flush() {
        clearTimeout(saveTimer);
        if (fields.disabled)
            return true;
        if (saving)
            return saving;
        saving = (async () => {
            button("retry").hidden = true;
            while (dirty()) {
                const { query, candidate } = rows[current];
                const values = draft();
                if (values.relevance !== null && !values.evidence.trim()) {
                    status("请填写判断依据或清除评分。", true);
                    return false;
                }
                status("正在保存…");
                try {
                    const state = await request("PUT", {
                        revision: pool.revision, query_id: query.query_id, site_id: candidate.site_id, ...values,
                    });
                    Object.assign(pool, state);
                    candidate.relevance = values.relevance;
                    candidate.evidence = values.evidence;
                    renderTotals();
                    status(J.marked(values) ? "已保存" : "草稿已保存");
                }
                catch (error) {
                    status(message(error), true);
                    button("retry").hidden = !button("refresh").hidden;
                    return false;
                }
            }
            return true;
        })();
        try {
            return await saving;
        }
        finally {
            saving = null;
        }
    }
    function edited() {
        if (fields.disabled)
            return;
        clearTimeout(saveTimer);
        button("clear-grade").disabled = draft().relevance === null;
        finalize.disabled = true;
        if (!dirty() && !saving) {
            status("无待保存更改");
            renderTotals();
            return;
        }
        status("待保存");
        saveTimer = window.setTimeout(() => { void flush(); }, 550);
    }
    async function move(target, pending = false) {
        if (navigating || target < 0 || target >= rows.length)
            return;
        navigating = true;
        try {
            if (!await flush()) {
                selectQuery.selectedIndex = rows[current].group;
                selectItem.selectedIndex = rows[current].index;
                if (!evidence.value.trim())
                    evidence.focus();
                return;
            }
            const destination = pending ? J.nextPending(rows, current) : target;
            if (destination < 0) {
                status(pool.assessor ? "全部已标注，请复核并确认。" : "全部已标注，请填写标注人。");
                (pool.assessor ? finalize : assessor).focus();
                return;
            }
            current = destination;
            render();
            if (pending)
                article.focus();
        }
        finally {
            navigating = false;
        }
    }
    pool.queries.forEach((query, group) => {
        const link = document.createElement("button");
        link.type = "button";
        for (const label of [number(group + 1), query.query_zh, ""]) {
            const part = document.createElement("span");
            part.textContent = label;
            link.append(part);
        }
        link.onclick = () => switchQuery(group);
        nav.append(link);
        selectQuery.add(new Option());
    });
    function switchQuery(group) {
        const pending = rows.findIndex(row => row.group === group && !J.marked(row.candidate));
        void move(pending < 0 ? first(group) : pending);
    }
    selectQuery.onchange = () => switchQuery(selectQuery.selectedIndex);
    selectItem.onchange = () => { void move(first(rows[current].group) + selectItem.selectedIndex); };
    button("prev").onclick = () => { void move(current - 1); };
    button("next").onclick = () => { void move(current + 1); };
    button("clear-grade").onclick = () => {
        grades.forEach(input => input.checked = false);
        edited();
    };
    form.oninput = assessor.oninput = edited;
    button("retry").onclick = () => { void flush(); };
    button("refresh").onclick = reload;
    form.onsubmit = event => {
        event.preventDefault();
        if (!J.marked(draft())) {
            status("请选择相关程度并填写判断依据。", true);
            if (!draft().evidence.trim())
                evidence.focus();
            else
                grades[0].focus();
            return;
        }
        void move(current, true);
    };
    document.addEventListener("selectionchange", () => {
        const selection = window.getSelection();
        if (selection && !selection.isCollapsed && el("passage").contains(selection.anchorNode)
            && el("passage").contains(selection.focusNode)) {
            quoted = selection.toString().trim();
            button("quote").disabled = !quoted;
        }
    });
    button("quote").onclick = () => {
        if (quoted) {
            evidence.value = [evidence.value.trim(), quoted].filter(Boolean).join("\n");
            quoted = "";
            button("quote").disabled = true;
            evidence.focus();
            edited();
        }
    };
    document.addEventListener("keydown", event => {
        if (dialog.open || fields.disabled || event.isComposing || event.altKey || event.repeat)
            return;
        if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
            event.preventDefault();
            form.requestSubmit();
        }
        else if (!event.ctrlKey && !event.metaKey && /^[012]$/.test(event.key)
            && !(event.target instanceof Element && event.target.matches("textarea,select,input:not([type=radio])"))) {
            event.preventDefault();
            grades[Number(event.key)].click();
        }
    });
    window.addEventListener("beforeunload", event => {
        if (saving || dirty()) {
            event.preventDefault();
            event.returnValue = true;
        }
    });
    function openDialog(edit) {
        el("review-title").textContent = edit ? "重新编辑标注" : "确认全部标注";
        el("review-message").textContent = edit
            ? "保存新的判断后，现有确认将失效。修改完成后需要重新确认。"
            : pool.assessor + "，请确认已逐条复核全部 " + rows.length + " 项评分及原文依据。";
        button("accept").textContent = edit ? "开始修改" : "确认并查看对照";
        dialog.returnValue = "";
        dialog.showModal();
    }
    button("edit").onclick = () => openDialog(true);
    finalize.onclick = () => openDialog(false);
    dialog.onclose = async () => {
        if (dialog.returnValue !== "accept")
            return;
        if (pool.confirmed) {
            fields.disabled = assessor.disabled = false;
            button("edit").hidden = true;
            el("scores").hidden = true;
            status("修改后需重新确认");
            return;
        }
        if (dirty() || saving || navigating)
            return;
        navigating = finalize.disabled = fields.disabled = assessor.disabled = true;
        try {
            Object.assign(pool, await request("POST", {
                revision: pool.revision, assessor: pool.assessor,
            }));
            render();
            showScores();
            el("scores").scrollIntoView({ block: "nearest" });
        }
        catch (error) {
            status(message(error), true);
            fields.disabled = assessor.disabled = false;
            renderTotals();
        }
        finally {
            navigating = false;
        }
    };
    progress.max = rows.length;
    el("load-state").hidden = true;
    el("ledger").hidden = false;
    showScores();
    render();
}
//# sourceMappingURL=app.js.map