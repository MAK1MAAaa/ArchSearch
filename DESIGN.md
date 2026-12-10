# Design

## Source of truth

2026-12-10 · Active. 本文记录宣传首页与检索工作台的分工。依据包括 [README](README.md)、[工作台](src/archsearch/static/index.html)、[地图对照说明](docs/map-comparison.md)和 [MosMos 中文首页](https://mosmos.io/zh.html)。

## Brand

考古图志采用历史图志的编辑语气，沿用纸色、墨绿色、陶土色和现有徽记。照片注明实拍地点与作者，地图示例保留来源和年代。

## Product goals

首次访问者能在首屏理解产品用途，并进入工作台。首页展示双图对照、来源证据和可打开的遗址案例。检索、模型设置、地图操作和导出由工作台承载。

## Personas and jobs

学生、教师、历史爱好者可浏览案例，研究者可直接进入工作台并查阅原始资料。

## Information architecture

`/` 为宣传首页，`/explore` 为工作台。主导航链接到页内章节，案例直达现有遗址记录。旧根路径的工作台分享参数继续解析。

## Design principles

采用大型标题、实景照片和连续的功能章节建立阅读节奏。使用同一处遗址呈现位置、年代与来源之间的关系。

## Visual language

中文标题使用系统衬线字，正文使用系统无衬线字。页首采用暖纸色，双图章节使用深墨绿底和浅色地图。图片尺寸随屏宽变化，各章节用留白组织层次。

## Components

首页使用品牌导航、主要入口、带署名的图版和遗址链接。工作台沿用现有组件和样式。

## Accessibility

保留清晰的文档层级、跳转到正文的入口、可见键盘焦点与描述图片内容的替代文本。链接以可见文本区分用途，页面尊重减少动态效果的系统设置。

## Responsive behavior

桌面首屏采用双列排版。窄屏将简介、图片与案例依次堆叠，始终显示进入工作台的入口。

## Interaction states

首页可直接点击页内导航和同源工作台链接。图版和字体从本地加载，链接的悬停与焦点状态可辨识。

## Content voice

用简短中文描述可执行的研究动作。年代沿用对应资料的证据精度，代表点与疆域概略遵守现有工作台的表述。

## Implementation constraints

FastAPI 提供同源静态 HTML、CSS 和图片。首页渲染无需检索索引或外部服务。验收覆盖桌面、移动端、键盘、案例深链和旧分享链接。

## Open questions

当前可按既有产品与资料证据实施。
