# 考古图志 · ArchSearch

本地运行的全球文化遗址语义检索与历史双图对照系统。内置可追溯的公开遗址语料（当前版本 `global-v30`，共 `12,719` 条资料、覆盖 `248` 个国家／地区与 `7` 个资料分组，跨越史前至近现代），通过本地多语言向量模型完成语义发现，并在常开同步的现代底图与历史政权疆域图上对照同一地点，沿原始来源核验年代与地理记录。

- 本地同源 FastAPI 服务与静态前端，基础检索与历史疆域图准备完成后可完全离线运行。
- 首页与工作台共用本地柱廊图标和页眉定位规则，切换页面时徽标位置保持一致。浏览器也可直接请求 `/favicon.ico`。
- 所有遗址记录均保留可追溯出处与原始许可；检索排序仅用于资料发现，不代替人工核验原文。
- 新增点位的来源、核验记录与重建方式见[公共文化点位补充](docs/system-guide.md#公共文化点位补充)。

---

## 界面实景

### 研究工作台（检索与中文概要）

![考古图志工作台实景：检索“寻找佛教石窟”后的中文结果概要、10 条候选资料与莫高窟公元 366 年双图对照](src/archsearch/static/landing/workbench.webp)

### 现代与历史双图对照

![莎士比亚墓在现代天地图与公元 1616 年历史政权疆域图上的双图对照](src/archsearch/static/landing/compare.webp)

### 遗址档案弹窗（ARCHIVE DOSSIER）

![莎士比亚墓的新版遗址档案弹窗：四列核心指标、三页签切换、中英对照描述与纵向年代时间轴](src/archsearch/static/landing/evidence.webp)

---

## 核心特性

### 1. 宣传首页（`/`）

- **可翻页的遗址图版**　用箭头切换罗马历史中心、敦煌莫高窟和马丘比丘，也可以按 `Tab` 聚焦图版后用方向键翻页。点击图注可在工作台定位。插画由 AI 绘制，坐标为名录代表点。
- **实景导览**　[首屏](docs/landing-hero.webp)下方依次展示研究工作台、双图对照与遗址档案。点击实景图放大，窄屏可横向滑动，按 `Esc` 关闭。精选遗址可直接进入工作台。
- **无脚本首页**　使用本地图片和服务端语料统计，动效遵循系统的“减少动态效果”偏好。页尾的使用方法、资料范围、来源与许可可分别展开查看。
- **旧链接兼容**　携带检索或地图视图参数的根路径旧分享链接会自动 `307` 重定向至 `/explore`。

### 2. 检索工作台（`/explore`）

- **首屏聚焦与中文示例**：初始进入时居中呈现“寻找一处遗址”检索框，并在搜索框下方直接展开中文示例标签；发起查询后自动展开左侧资料面板与右侧双图，示例收拢至“开始检索”左侧的“示例”下拉按钮中。默认返回 `10` 条相近候选。
- **结构化中文概要与研究导出**：左侧资料栏支持展开／收起（收起时入口显示结果数）并在桌面端拖动分隔条调宽（`280–580 px`）；结果概要区以中文摘要与四项元信息呈现检索方式、候选范围、耗时与语料版本，启用 LLM 增强时在同一概要区内可展开核对本次实际检索查询。支持一键“复制研究链接”与“导出本次结果”（JSON，按当次语料版本核验附录）。
- **全流程可中断检索**：检索进度、取消本次检索与失败后的按原条件重试均位于检索区；等待返回期间可继续修改问题并重新提交。

### 3. 常开同步双图

- **常开双图同步**：现代位置地图与历史政权疆域概略保持常开实时同步平移与同级缩放；选择候选或点击标记定位时统一使用区域视图。
- **克制的地图控件与角标**：两图缩放 `+ / −` 与滑块统一置于左侧上下居中，未悬停或操作时自动收起；现代地图审图号（如 `GS(2026)4921号`）、右上角正方形指南针与两图右下角 `© 来源` 默认半透明显示，悬停即可清晰查看。
- **明确单年联动**：历史地图仅在所选遗址存在已核验的明确单年事件时切换对应年份；区间或未知年代保留参考背景并明确标注背景年不能视为遗址断代。
- **干净点位与疆域查询**：地图默认不绘制全库背景圆点或聚合方框，圆形编号代表检索排名；点击遗址标记查阅档案，点击历史政权疆域可查看政权原名与来源。

### 4. 遗址档案弹窗（`ARCHIVE DOSSIER · 遗址档案`）

- **暖石色核心指标栏**：顶部四列对齐展示代表坐标、断代阶段、地点类型与来源地区。
- **三页签分栏阅读**：按 `概览与年代`、`空间与档案`、`来源与许可` 分区组织信息，取代多级嵌套折叠。
- **双语对照与纵向年表**：无边框双栏对照中文摘要与英文原文出处，下方以纵向时间轴逐条列出事件、日期精度与原文依据；支持在地图上按需叠加官方登记多边形范围，并可点击顶部“导出资料 JSON”单独保存当前遗址的来源、年代证据与实际地图视图。

### 5. 极简设置与状态指示

- 工作台顶部导航左侧保留品牌首页入口，右侧仅以状态指示灯 +“设置”按钮呈现本地服务状态。
- 点击“设置”打开弹窗，可查看并刷新本地服务运行状态，配置 OpenAI 兼容 API（Base URL、可选 API Key、模型选择）及切换“启用 LLM 增强”；配置只保存在当前服务内存中，关闭弹窗即返回工作台。

---

## 快速开始

### 环境要求

- **运行应用与基础检索**：Python `3.12`（`>=3.12,<3.13`）与 `uv`。无需 Node.js、pnpm 或 GPU。
- **前端源码开发与构建（可选）**：Node.js `24` 与 `pnpm@11.25.0`。

### 首次安装与准备数据

在仓库根目录执行（Windows PowerShell、macOS 与 Linux 命令一致）：

```bash
uv sync --locked --dev
uv run --no-sync archsearch prepare
uv run --no-sync archsearch prepare-history
uv run --no-sync archsearch serve
```

说明：

- `prepare` 首次运行需联网下载固定版本的语义模型 **`intfloat/multilingual-e5-small`**（CPU）并构建本地向量索引；`prepare-history` 准备固定版本的 Cliopatria 历史政权疆域本地缓存。
- 模型、向量索引、历史疆域缓存与评测输出默认存放在仓库根目录的 `.archsearch/`（可通过环境变量 `ARCHSEARCH_HOME` 或 `--home` 参数指定目录），均不提交 Git。
- 准备完成后，`serve` 运行期强制设置 `HF_HUB_OFFLINE=1`，只读取本地文件；基础语义检索与历史疆域图均可完全离线使用。
- 启动时按来源清单校验语料并复用相同记录编码；模型加载期间可先打开工作台并在“设置”中刷新运行状态。更新语料后重新执行 `prepare` 并重启服务即可。

### 日常启动

数据准备完成后，直接启动本地服务：

```bash
uv run --no-sync archsearch serve
```

可选参数：`--host`（默认 `127.0.0.1`）、`--port`（默认 `8000`）、`--home`（默认 `.archsearch`）。

启动后在浏览器访问：

- 宣传首页：<http://127.0.0.1:8000/>
- 检索工作台：<http://127.0.0.1:8000/explore>
- 服务与模型状态接口：<http://127.0.0.1:8000/api/status>

保持终端运行即可使用，按 `Ctrl+C` 停止服务。

---

## 配置说明（`.env`）

项目支持在仓库根目录创建 `.env` 文件（可从 [`.env.example`](.env.example) 复制，真实凭据不得提交 Git）或通过同名进程环境变量配置可选能力；进程环境变量优先级高于 `.env`。

### 1. 天地图现代底图（可选）

| 变量名 | 说明 |
| --- | --- |
| `ARCHSEARCH_TIANDITU_BROWSER_KEY` | 获授权的**浏览器端**天地图 Key，需在天地图开发者控制台为实际访问地址配置域名／主机授权（切勿填入服务端 Key）。 |
| `ARCHSEARCH_TIANDITU_APPROVAL_NUMBER` | 可选，自定义审图号；与下方 URL 同时留空时自动使用已核验的国家门户审图号 `GS(2026)4921号`。 |
| `ARCHSEARCH_TIANDITU_APPROVAL_URL` | 可选，对应审图号的官方来源地址（仅限 `tianditu.gov.cn` 或 `mnr.gov.cn` 的 HTTPS 地址）。 |

未配置 Key、处于离线状态或瓦片加载失败时，现代地图会自动明确显示本地 Natural Earth 自然轮廓，基础检索与历史疆域图不受影响。天地图配置与标准样图核对见[天地图现代底图说明](docs/modern-boundaries.md)。

### 2. LLM 查询增强（可选）

基础检索始终由本地 **`intfloat/multilingual-e5-small`**（CPU）完成。开启 **LLM 增强**后，仅将用户查询发送给所选模型做改写与多语种扩展，再将改写结果与本地语义检索以 RRF 融合排序；资料原文、年代证据与地图坐标均不由模型生成。

- **在工作台页面配置（OpenAI 兼容 API）**：点击右上角“设置”，填写 `Base URL`（通常以 `/v1` 结尾）与可选 `API Key`，获取并选择模型后点击“应用所选模型”，打开“启用 LLM 增强”开关即可生效。页面修改仅保留在当前服务内存中，不写入浏览器存储、分享链接或导出文件，重启服务后恢复读取 `.env`。
- **通过根目录 `.env` 预配置**：

| 变量名（`.env`） | 进程环境变量别名 | 说明 |
| --- | --- | --- |
| `provider` | `ARCHSEARCH_LLM_PROVIDER` | 默认 `openai`（页面配置固定使用 OpenAI 兼容 API；后端 `.env` 仍兼容 `ollama`）。 |
| `base_url` | `ARCHSEARCH_LLM_BASE_URL` | OpenAI 兼容服务地址，例如 `https://api.example.com/v1`。 |
| `api_keys` | `ARCHSEARCH_LLM_API_KEYS` | 严格 JSON 字符串列表（最多 8 个不重复 Key），如 `["key1","key2"]`，仅在 `HTTP 401/403/429` 时按顺序轮换；未设复数项时兼容单 Key `apikey` / `ARCHSEARCH_LLM_API_KEY`。 |
| `model` | `ARCHSEARCH_LLM_MODEL` | 启动时默认应用的模型名称。 |

若 `.env` 中的 LLM 配置格式有误，基础检索与地图仍会正常启动，终端与设置弹窗会给出排查提示；此时仍可在设置弹窗中临时应用当前会话模型。详细配置优先级、多 Key 轮换与接口说明见[LLM 查询增强说明](docs/llm-search.md)。

> 检索提示：可直接尝试搜索“寻找莎士比亚的坟墓”或“寻找佛教石窟”，选择候选后对照现代位置与历史疆域。中文专名仍可能存在漏检，模型改写也可能误译专名，请始终展开核对本次实际检索查询及来源原文。

---

## CLI 命令一览

所有命令均通过 `uv run --no-sync archsearch [--home PATH] <command>` 执行：

| 命令 | 作用 |
| --- | --- |
| `prepare` | 联网下载固定版本 E5 模型并构建本地语义向量索引。 |
| `prepare-history` | 下载并准备固定版本 Cliopatria 历史政权疆域本地缓存。 |
| `coverage` | 离线输出当前本地语料的来源、国家／地区覆盖与未知位置统计 JSON。 |
| `serve [--host HOST] [--port PORT]` | 启动本地同源 FastAPI 网页与 API 服务（默认 `127.0.0.1:8000`）。 |
| `evaluate [--qrels PATH] [--queries PATH] [--output PATH]` | 对双语查询集运行离线评测并输出排名、耗时与（已人工标注时的）评测指标。未提供已确认人工标注前，评测指标保持为 `null`。 |

---

## 项目结构

```text
.
├── src/archsearch/
│   ├── api.py                  # FastAPI 应用、页面模板装配与全部 /api/* 路由
│   ├── cli.py                  # archsearch CLI 入口（prepare / prepare-history / coverage / serve / evaluate）
│   ├── config.py               # 模型版本、路径与地点类型标签契约
│   ├── corpus.py / *_data.py   # 全球与各地区可追溯遗址语料装载与校验
│   ├── index.py / search.py    # 本地 E5 向量索引与检索排序
│   ├── llm.py / env_config.py  # LLM 查询改写、RRF 融合与安全 .env 解析
│   ├── history.py              # Cliopatria 历史疆域本地缓存与年份查询
│   ├── evaluation.py           # 双语离线评测报告生成
│   ├── templates/              # 共享页眉、导航、设置入口与三章式使用说明模板
│   ├── frontend/               # TypeScript 前端源码（app.ts、research.ts、map-view.ts 等）
│   ├── static/                 # 首页与工作台 HTML/CSS、编译后的 JS/source map、Leaflet 1.9.4 与首页实景 WebP
│   └── data/                   # 随仓库分发的可追溯遗址数据与对应许可说明
├── scripts/                    # 前端测试、工作流测试与现代边界构建脚本
├── tests/                      # Python 后端、接口、前端页面与语料测试
├── docs/                       # 系统指南、地图对照、LLM 增强、天地图说明及 archive/ 历史批次验收归档
├── pyproject.toml              # Python 3.12 依赖与 ruff / mypy / pytest 配置
└── package.json                # Node 24 + pnpm TypeScript 构建与前端测试脚本
```

---

## 开发与验证

### 后端检查

```bash
uv run --no-sync ruff check .
uv run --no-sync mypy src
uv run --no-sync pytest
```

### 前端构建与测试

修改前端逻辑时只编辑 `src/archsearch/frontend/` 下的 TypeScript 源码，不手工修改编译生成的 `src/archsearch/static/*.js` 或 `.js.map`，也不修改 `src/archsearch/static/vendor/leaflet/` 中的原版第三方资源；改动源码后须重新编译并同步提交对应静态产物：

```bash
pnpm install --frozen-lockfile
pnpm typecheck
pnpm build
pnpm test:frontend
pnpm test:workflows
```

CI 阶段不下载模型或全量归档数据；真实语义模型检索、天地图底图加载与浏览器交互在本地运行环境中验证。

---

## 数据边界、来源与许可

- **位置精度**：地图标记为地点代表点，`precise` / `rough` 不承诺米级精度或发掘坐标；未知位置与仅含来源多边形的记录不伪造代表点。
- **断代与疆域**：断代严格区分“有来源支持的阶段”“已核验，断代未确定”和“断代尚未核验”；列入世界遗产年份不视为遗址建造年。Natural Earth 仅提供现代海岸线与自然地理参照，Cliopatria 历史政权疆域概略存在概略范围与争议，不能据代表点自动判定历史政治归属。
- **主要资料与组件来源**：
  - 遗址资料：Pleiades（CC BY 3.0）、UNESCO（CC BY-SA 3.0 IGO）、DataHub（CC BY-SA 4.0）、Wikidata（CC0）、ATS 南极历史资料（CC BY 4.0）、NPS 政府登记事实、香港特区政府／古迹办 CSDI、新加坡 National Heritage Board（Singapore Open Data Licence 1.0）、巴西米纳斯吉拉斯州 Iepha-MG（CC BY 4.0）、圭亚那国家信托名录及各地公开文化登记来源。
  - 地图与组件：天地图、Natural Earth（公有领域）、Cliopatria（CC BY 4.0）、Leaflet `1.9.4`。具体记录的版本与许可均以对应遗址档案中的原始来源条目为准。

---

## 延伸文档

| 文档 | 内容说明 |
| --- | --- |
| [使用与开发指南](docs/system-guide.md) | 全量资料来源批次、全球覆盖说明、[前端开发与持续集成](docs/system-guide.md#前端开发与持续集成)、[检索与 API](docs/system-guide.md#检索与-api)、[可复现评测](docs/system-guide.md#可复现评测)、[开发验证](docs/system-guide.md#验证)及[Windows 运行与 Mac 远程访问](docs/system-guide.md#windows运行mac展示)。 |
| [现代与历史地图对照](docs/map-comparison.md) | 双图同步机制、图层图例、明确单年年代联动逻辑与莎士比亚墓案例。 |
| [天地图现代底图](docs/modern-boundaries.md) | 天地图浏览器端 Key 配置、审图号展示与标准样图核对。 |
| [LLM 查询增强与模型配置](docs/llm-search.md) | 查询改写与 RRF 融合机制、`.env` 多 Key 轮换、配置优先级与相关接口。 |
