# 考古图志 · ArchSearch

用中文检索全球文化遗址，在现代地图与历史疆域图上对照同一地点，回到来源原文核查年代与位置。检索和历史地图可在本机离线运行，默认使用 CPU。

**12,980 条资料** · **248 个国家和地区** · **7 个资料分组** · **史前至近现代**

[快速开始](#快速开始) · [双图对照](docs/map-comparison.md) · [模型配置](docs/llm-search.md) · [资料来源](docs/system-guide.md#sources) · [远程访问](docs/system-guide.md#remote)

![工作台检索“寻找佛教石窟”，左侧列出候选资料，右侧对照现代位置和历史疆域](src/archsearch/static/landing/workbench.webp)

## 快速开始

### 已经准备过数据

在项目根目录执行以下命令即可启动，无需重复构建索引。

```sh
uv run --no-sync archsearch serve
```

打开 [首页](http://127.0.0.1:8000/) 或直接进入 [检索工作台](http://127.0.0.1:8000/explore)。保持终端运行，按 `Ctrl+C` 停止服务。

### 首次运行

需要 Python 3.12 和 [uv](https://docs.astral.sh/uv/)。前端已编译，运行应用无需安装 Node.js 或配置 GPU。

```sh
git clone https://github.com/MAK1MAAaa/ArchSearch.git
cd ArchSearch
uv sync --locked
uv run --no-sync archsearch prepare
uv run --no-sync archsearch prepare-history
uv run --no-sync archsearch serve
```

首次准备需要联网。`prepare` 下载固定版本的多语言 E5 模型并生成向量，看到 `"ready": true` 即已完成。`prepare-history` 单独下载历史疆域资料并建立本地时间索引。首次语义查询还会加载模型，后续查询复用同一个实例。

### 更新数据或排查启动问题

| 情况 | 操作 |
| --- | --- |
| 拉取了新的遗址资料 | 运行 `uv run --no-sync archsearch prepare`，然后重启服务。仅更新遗址资料时无需重跑 `prepare-history`。 |
| 语义检索或历史地图不可用 | 先查看 [服务状态](http://127.0.0.1:8000/api/status)，按提示准备对应资源。 |
| 需要从头计算所有向量 | 运行 `uv run --no-sync archsearch prepare --force`。 |
| 在 Mac 上访问 Windows 服务 | 按[远程访问指南](docs/system-guide.md#remote)配置 Tailscale Serve。 |

启动时逐批校验资料与来源清单，已核对的前序记录只计算一次指纹。`prepare` 会校验现有模型与索引。内容未变化时直接复用向量，原有文档及顺序不变时只编码末尾新增的资料。旧文档发生改变、模型版本不匹配或索引损坏时会全量重建。

默认缓存目录为 `.archsearch/`。如需更换目录，请将 `--home` 放在子命令前，并在准备和启动时使用同一路径，例如 `uv run --no-sync archsearch --home D:/ArchSearchData serve`。

## 从问题到来源

1. **输入研究问题。** 试试“寻找佛教石窟”或“寻找罗马浴场”。工作台标题、搜索框和示例依次浮现。等待时，罗盘下方会轮播本次问题中的短语，便于确认正在检索的内容。短语不参与排序，系统开启“减少动态效果”后会关闭动画。
2. **对照两张地图。** 选择候选或地图编号，现代与历史视图同步定位。只有资料记载了可核验的明确单年事件，历史图才自动切换到对应年份。区间或未知年代保留参考背景。
3. **核查并保存。** 打开遗址档案，查看来源原文、年代证据、位置精度与许可。可复制研究链接，或将检索快照和单处遗址档案导出为 JSON。

<details>
<summary>查看双图对照与遗址档案截图</summary>

![莎士比亚墓的现代位置与公元 1616 年历史疆域概略](src/archsearch/static/landing/compare.webp)

![遗址档案中的位置、年代与来源信息](src/archsearch/static/landing/evidence.webp)

</details>

## 可选配置

基础检索使用本地 `intfloat/multilingual-e5-small`，无需 LLM 或 API Key。准备完成后，语义检索、历史疆域和自然地理轮廓均可离线使用。

| 功能 | 如何启用 |
| --- | --- |
| [天地图现代底图](docs/modern-boundaries.md) | 在根目录 `.env` 中设置 `ARCHSEARCH_TIANDITU_BROWSER_KEY`，使用获授权的浏览器端 Key。瓦片需要联网，未配置或加载失败时显示本地 Natural Earth 自然轮廓。 |
| [LLM 查询增强](docs/llm-search.md) | 在工作台“设置”中填写 OpenAI 兼容服务的 Base URL 和可选 API Key，获取模型列表、选择并应用模型，再开启增强。也可通过 `.env` 接入本地 Ollama。 |

开启增强后，查询会发送给所选模型做改写和多语种扩展，再由本地检索并融合排序。遗址原文、年代和坐标均来自资料记录。页面中应用的模型配置仅保存在当前服务内存中。持久配置可参考 [`.env.example`](.env.example)，请勿提交真实凭据。

## 数据与使用边界

当前语料为 `global-v30`。相对上一版新增 **3,646 条**有代表点和可核验来源的资料，分布在 143 个已有来源国家和地区，其中中国新增 2,200 条。详见[本轮来源与重建记录](docs/system-guide.md#公共文化点位补充)。

- **位置**　12,584 条资料的代表点可在常规地图显示，另有 3 条位于极区、393 条缺少代表点。代表点用于定位，不能据此推断精确发掘坐标。
- **年代**　名录收录年份不能直接当作建造年份。历史图展示 Cliopatria 的历史政权疆域概略，采用现代自然地理轮廓作参照，不根据点位推定历史政治归属。
- **来源与许可**　资料来自 Pleiades、UNESCO、Wikidata、南极条约秘书处及各地文化遗产登记机构等。引用或再利用时，请查阅档案中的来源、版本及对应许可。详见[资料与许可](docs/system-guide.md#sources)和[地图图层说明](docs/map-comparison.md)。

## 开发与验证

后端使用 Python 3.12 和 FastAPI，前端使用 TypeScript 和 Leaflet。开发前端需要 Node.js 24 与 pnpm 11.25.0。修改 [TypeScript 源码](src/archsearch/frontend/) 后运行构建，并同步提交生成的 JavaScript 和 source map。

```sh
uv sync --locked --dev
uv run --no-sync ruff check .
uv run --no-sync mypy src
uv run --no-sync pytest
pnpm install --frozen-lockfile
pnpm typecheck
pnpm build
pnpm test:frontend
pnpm test:workflows
```

`uv run --no-sync archsearch coverage` 输出覆盖统计。`uv run --no-sync archsearch evaluate` 对比 BM25 与 E5 的中英文检索排名和耗时，未经人工确认相关性标注时指标保持 `null`。更多接口、重建步骤与评测方法见[使用与维护指南](docs/system-guide.md#development)。
