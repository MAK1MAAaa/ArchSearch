<h1 align="center">
  <img src="src/archsearch/static/favicon.ico" width="52" alt=""><br>
  ArchSearch · 考古图志
</h1>

<p align="center">
  本地运行的全球遗址检索与历史地图工作台
</p>

<p align="center">
  <strong>12,980</strong> 条资料 · <strong>248</strong> 个国家和地区 · <strong>7</strong> 个分组
</p>

<p align="center">
  <a href="#快速开始">快速开始</a> ·
  <a href="#检索示例">检索示例</a> ·
  <a href="#检索实验与标注">检索实验与标注</a> ·
  <a href="docs/heldout-study.md">泛化实验</a> ·
  <a href="#数据与许可">数据来源</a> ·
  <a href="#参与开发">贡献</a> ·
  <a href="docs/system-guide.md">文档</a>
</p>

![考古图志首页，罗马斗兽场示意插画与遗址检索入口](docs/readme-hero.webp)

输入“寻找佛教石窟”，就能查到英文名为 *Wanfotang Grottoes, Yixian* 的义县万佛堂石窟。选中一条结果，现代地图和历史疆域图会同步定位。打开遗址档案，可以核对原文、年代证据和位置精度，导出 JSON 或复制研究链接。

本实验分支实现了从 BM25、多语种 E5 到带引用回答的 Agentic RAG。可从[系统架构](#从问题到证据)了解检索和证据核验流程，或查看[双语对照实验](docs/heldout-study.md)，了解哪些改动在独立问题上仍然有效。

## 快速开始

需要 **Python 3.12** 和 [uv](https://docs.astral.sh/uv/)。前端已编译，默认使用 CPU，无需 Node.js、GPU 或 API Key。

```sh
git clone --branch experiment/retrieval-benchmark https://github.com/MAK1MAAaa/ArchSearch.git
cd ArchSearch
uv sync --locked
uv run --no-sync archsearch prepare
uv run --no-sync archsearch prepare-history
uv run --no-sync archsearch serve
```

首次准备需要联网。`prepare` 下载多语言 E5 模型并构建向量索引，输出 `"ready": true` 表示检索已就绪。`prepare-history` 下载历史疆域资料并建立时间索引。准备完成后，基础检索、历史疆域和自然地理轮廓均可离线使用。

打开 [本地首页](http://127.0.0.1:8000/) 或 [检索工作台](http://127.0.0.1:8000/explore)。首次查询会加载模型，后续查询复用同一个实例。按 `Ctrl+C` 停止服务。

**再次启动**时，在项目根目录运行一条命令即可。

```sh
uv run --no-sync archsearch serve
```

<details>
<summary>更新资料、迁移缓存或排查启动问题</summary>

| 情况 | 操作 |
| --- | --- |
| 拉取了新版遗址资料 | 运行 `uv run --no-sync archsearch prepare`，然后重启服务。仅更新遗址资料时无需重跑 `prepare-history`。 |
| 检索或历史图不可用 | 查看 [服务状态](http://127.0.0.1:8000/api/status)，按提示准备对应资源。 |
| 需要重新计算全部向量 | 运行 `uv run --no-sync archsearch prepare --force`。 |
| 更换缓存目录 | 默认目录为 `.archsearch/`。将 `--home` 放在子命令前，例如 `uv run --no-sync archsearch --home D:/ArchSearchData serve`。准备和启动时使用同一路径。 |

`prepare` 会校验已有索引。原有文档和顺序不变时，只编码末尾新增的资料。旧文档发生改变、模型版本不匹配或索引损坏时会全量重建。详见[索引维护指南](docs/system-guide.md#development)。

</details>

## 检索示例

启动本地服务后，可以直接打开这两个研究案例。首次检索时点击“取消本次检索”，会留在工作台首页并保留输入内容。已有结果时取消新检索，原列表和地图保持不变。

| 案例 | 可以核查什么 |
| --- | --- |
| [寻找佛教石窟](http://127.0.0.1:8000/explore?q=寻找佛教石窟&mode=semantic&limit=10&site=wd%3AQ43286&phase=wd-Q43286-1) | 链接预选了敦煌莫高窟。查看公元 366 年始建的原文依据，再与检索返回的其他石窟对照。 |
| [莎士比亚墓](http://127.0.0.1:8000/explore?site=auth%3Agb-shakespeare%3Agrave&phase=burial-1616) | 在今天的斯特拉特福定位墓址。点击地图上方的“查看详情”，核对 1616 年安葬事件的原文出处。 |

只有资料明确记载单年事件时，历史图才会自动切换年份。区间、约略或未知年代会保留当前背景。打开档案后可用 `Tab` 浏览操作项，按 `Esc` 关闭并返回入口。

<details>
<summary>查看工作台、双图对照与遗址档案实景</summary>

**本地检索**　离线使用 Natural Earth 自然地理轮廓，对照莫高窟的位置与公元 366 年的历史疆域。

![在 12,980 条资料中检索佛教石窟，双图同步定位莫高窟](src/archsearch/static/landing/workbench.webp)

**核查来源**　从莎士比亚墓的双图对照进入遗址档案，查阅安葬日期和教堂登记原文。

![斯特拉特福的现代位置与公元 1616 年的历史政权疆域概略](src/archsearch/static/landing/compare.webp)

![莎士比亚墓档案中的位置、安葬年代和来源记录](src/archsearch/static/landing/evidence.webp)

</details>

## 可选配置

| 功能 | 配置方式 |
| --- | --- |
| [现代底图](docs/modern-boundaries.md) | 在根目录 `.env` 中设置 `ARCHSEARCH_TIANDITU_BROWSER_KEY`，使用获授权的浏览器端 Key。天地图瓦片需要联网，未配置或加载失败时显示本地 Natural Earth 轮廓。 |
| [LLM 查询增强](docs/llm-search.md) | 在工作台“设置”中填写 OpenAI 兼容服务地址和可选 API Key，获取并应用模型后开启增强。也可通过 `.env` 接入本地 Ollama。 |
| [跨设备访问](docs/system-guide.md#remote) | 在 Windows 主机运行服务，通过 Tailscale Serve 从 Mac 访问。 |

基础检索使用本地 `intfloat/multilingual-e5-small`。开启增强后，查询会发送给所选模型做改写和多语种扩展，候选资料仍从本地检索。页面中应用的配置只保存在当前服务内存中。持久配置见 [`.env.example`](.env.example)，请勿提交真实凭据。

## 检索实验与标注

在 20 对开发题和 40 对独立测试题上对比 16 种方法。**自适应路由将 80 条独立测试输入的查询规划调用从 80 次降至 26 次，减少 67.5%。** 该计数只覆盖规划阶段。AI 标注下，仅为中文查询补充英文译文在两套题上均改善了 Hybrid 排序，重排在开发集上的优势没有延续到独立测试。两组强制拆解共出现 8 次规划失败，人工确认仍待完成，详见[复测范围与限制](docs/heldout-study.md#复测与标注状态)。

可复测的 [40 对独立中英文题本](benchmarks/heldout-v1/README.md) 随仓库提供，含冻结译文、评分细则和 V1–V5 参数指纹。用 `pnpm benchmark:check` 检查冻结输入，再按 [16 组对照与消融命令](docs/retrieval-experiments.md#独立测试集) 分开运行开发集和测试集。标注台通过 `--judging-queries` 绑定测试问题，使用独立数据目录保留两套判断。

### 从问题到证据

```mermaid
flowchart TD
    UI["检索工作台 · FastAPI"] --> Q["原始问题与筛选条件"]
    CLI["离线评测 · 冻结题本"] --> Q
    Q --> B["BM25 词项索引"]
    Q --> D["多语种 E5 向量索引"]
    B --> H["Hybrid · RRF 融合"]
    D --> H
    H --> R["排序结果"]
    H --> C["可选 Cross-Encoder 重排前 50 条"]
    C --> R
    R --> L["资料列表与原始出处"]
    R --> V{"智能研究 · 原文能否支持查询条件"}
    V -->|"有缺口且预算允许"| F["保留原问题与限定词，补查缺口"]
    F --> Q
    V -->|"有可用证据"| A["生成带引用的陈述"]
    V -->|"无可用证据"| G["返回证据缺口"]
    A --> T["逐句核对来源，保留有据陈述"]
    L -.-> P["离线合并候选，按意图和资料去重"]
    V -.-> P
    P --> J["盲标与人工复核"]
    J --> M["确认后复算 Recall 和 nDCG，附实测延迟"]
```

图中展示混合检索与智能研究的路径。单独运行 BM25 或 E5 时，直接使用该路排名。V4 对照组在检索前决定是否规划子查询，V5 根据首轮原文判断下一步。一次研究最多 3 轮、5 次模型请求、90 秒。

工作台默认用 E5 做普通检索。选择“实验模式”可在 BM25、E5、Hybrid、Hybrid + 重排、查询拆解、自适应检索和 Agentic RAG 之间切换，每次运行一个方法。“智能研究”直接运行 Agentic RAG，点击回答中的引用编号可展开原文和出处。

Hybrid 使用本地 BM25 与 E5。重排另需本地 Cross-Encoder。查询拆解、自适应检索与智能研究需要在[模型设置](docs/llm-search.md)中应用对话模型。默认只允许本机对话服务。向其他服务发送问题和必要摘录前，工作台会逐次征得确认。

V1 对原始 20 对中英文问题分别运行 BM25 与多语种 E5。准备好本地索引后，在项目根目录生成候选池并启动服务。

```sh
uv run --no-sync archsearch evaluate
uv run --no-sync archsearch serve
```

从工作台右上角进入[标注台](http://127.0.0.1:8000/judging)。V1.1 在原文旁展示资料类型、别名、时期、来源国家或地区标签及已有中文描述。展开年代证据可核对名称或位置的时期关联，以及有出处的历史阶段。时期关联不能单独证明建筑的建造年代或持续使用时间。标注台从本地语料读取这些字段，旧候选池无需重建，检索方法、排名和分数仍然隐藏。

对照双语问题和证据，用 `0`、`1`、`2` 选择无关、部分相关、高度相关。填写依据后按 `Ctrl+Enter` 或点击“保存并继续”。进度自动保存在本机，重新打开可继续未完成的判断。使用 AI 预标时请保留模型来源、原文引证和未确认状态，单独保存各版标注与运行报告，以便区分标注变化和排序变化。

人工逐项复核、填写标注人并确认后，页面显示四组基线的 Recall@5、nDCG@10、P95 延迟和外部 API 费用。确认前正式指标保持 `null`。Recall@5 只针对已判相关资料。详见[验收与报告导出](docs/system-guide.md#可复现评测)。

V2 的 Hybrid 以 RRF 融合 BM25 和 E5 完整排名。下例将新排名单独保存，重启服务后只需补判新增资料。已有同名评测输出会被替换，请为需要保留的每批实验选独立文件名。

```sh
uv run --no-sync archsearch evaluate --include hybrid --output .archsearch/reports/hybrid.json
uv run --no-sync archsearch serve --judging-report hybrid.json
```

使用 `evaluate --expansions <冻结译文.json>` 可一次运行 BM25、E5、Hybrid 三种方法各自的原查询和跨语言扩展组。三种方法共享逐题独立生成的译文，评测过程只读取本地文件。Hybrid 扩展组按检索通道存储名次贡献，一次性融合四路结果。按[跨语言消融步骤](docs/retrieval-experiments.md#跨语言消融)补齐六组并集中的新候选，再用同一份标注比较结果。

V3 在上述命令中增加 `--zh-rerank-ablation`，保留 V2 全部对照，并单独测量仅扩展中文查询、Cross-Encoder 重排及两者叠加的效果。重排使用原问题对 Hybrid 前 50 条打分。需事先准备本地重排模型。详见[中文扩展与重排消融](docs/retrieval-experiments.md#中文扩展与重排消融)。

V4 的自适应检索先在本地识别问题结构。单一目标直接走 Hybrid，跳过规划模型。比较、别名和并列条件会触发规划，最多补充两条检索词。工作台显示路由原因、实际子查询和模型请求次数。评测时用 `--v4-ablation --expansions <冻结译文.json>`，在普通 Hybrid 和 V3 仅中文扩展加重排两种设置下分别对照直接检索、强制拆解和自适应检索。详见[V4 路由消融](docs/retrieval-experiments.md#v4-路由消融)。

V5 智能研究先用完整问题检索，核验原文后仅针对缺口追加检索，最多三轮。补查保留原问题和筛选条件。工作台显示逐轮决策、缺口、核验证据和逐句引用。模型会复核每条陈述与引用的对应关系，证据不足时可部分回答或拒答。使用 `--v5-ablation --expansions <冻结译文.json>` 可在相同的中文扩展与重排配置下比较 V3、V4、联合约束、单轮问答和多轮问答。详见[V5 检索与问答消融](docs/retrieval-experiments.md#v5-检索与问答消融)。

[五阶段实验指南](docs/retrieval-experiments.md)给出本地重排模型的准备命令、预算和计费规则、冻结排名的离线复算步骤，以及回答的独立人工核验方法。

## 数据与许可

当前语料 [`global-v30`](docs/system-guide.md#公共文化点位补充) 覆盖史前至近现代，汇集 Pleiades、UNESCO、Wikidata、南极条约秘书处及各地文化遗产登记机构等来源。248 个国家和地区按来源标签统计。

- **位置精度**　12,584 条资料有可在主图显示的代表点，另有 3 条位于极区、393 条缺少代表点。代表点只用于定位，不能据此推断精确发掘坐标。
- **年代证据**　名录收录年份不能直接当作建造年份。[历史图](docs/map-comparison.md) 展示 Cliopatria 的历史政权疆域概略，以现代自然地理轮廓作参照。点位落在某个范围内，不能单独证明其历史归属。
- **引用与再利用**　请从档案的“来源与许可”页签核对原始链接、版本和许可条件。各批资料的授权范围见[来源清单](docs/system-guide.md#sources)。仓库目前未声明统一的代码许可证。

## 参与开发

[FastAPI 后端](src/archsearch/api.py) 同源提供网页与接口。[前端源码](src/archsearch/frontend/) 使用 TypeScript 和 Leaflet。开发前端需要 **Node.js 24** 和 **pnpm 11.25.0**。

- [报告问题](https://github.com/MAK1MAAaa/ArchSearch/issues/new)时，请附上复现步骤、检索词或遗址编号，并移除凭据。
- 补充或纠正遗址资料时，请附可核查的原始出处，区分代表点、年代证据和推测。
- 修改前端后，请运行构建并一并提交生成的 JavaScript 和 source map。模型、索引、评测输出和本地配置留在本机。

<details>
<summary>运行本地检查</summary>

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

</details>

`uv run --no-sync archsearch coverage` 输出资料覆盖统计。`uv run --no-sync archsearch evaluate` 对比 BM25 和 E5 的中英文检索排名与耗时。人工确认相关性标注前，评测指标保持 `null`。详见[开发、重建、评测与 API](docs/system-guide.md#development)。
