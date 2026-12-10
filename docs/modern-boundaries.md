# 天地图现代底图

现代图使用天地图的 Web Mercator 矢量底图 `vec_w` 和中文注记 `cva_w`。两层负责现代境界和地名。遗址点仍按其来源坐标叠加。历史图继续使用 Cliopatria 年度疆域和本地自然轮廓，双图保持常开同步平移与同级缩放。[天地图地图服务文档](https://lbs.tianditu.gov.cn/server/MapService.html)

2026 年 12 月 7 日核对天地图国家门户。首页地图把矢量底图与中文注记合用，标注 `GS（2026）4921号`。两种瓦片均成功加载后，现代图左下角常显对应的底图审图号，右上角为正方形指南针，右下角 `© 来源` 可展开查看天地图完整署名与审图依据；审图号、指南针与 `© 来源` 在默认静止状态下呈统一半透明样式，悬停、聚焦或展开时恢复完全不透明，以减少对地图画面的遮挡。该号码对应天地图底图。工程应用中的遗址专题叠加、历史地图及对外发布另按适用的地图审核规定处理。[天地图国家门户](https://www.tianditu.gov.cn/) · [天地图版权声明](https://www.tianditu.gov.cn/about/copyright) · [地图审核管理规定](https://www.fmprc.gov.cn/web/wjb_673085/zzjg_673183/bjhysws_674671/bhflfg/dtdmxgfl/202303/P020230313586143347764.pdf)

## 本地配置

用开发者控制台获取供浏览器使用的应用 Key，并按实际打开的本机或远程域名配置授权。打开项目本地 `.env`，设置 `ARCHSEARCH_TIANDITU_BROWSER_KEY` 后重启 `archsearch serve`。该 Key 会交给浏览器直接请求官方瓦片，适用于浏览器应用的受限凭据。请将密钥保留在忽略的 `.env` 或进程环境中。[天地图应用授权](https://lbs.tianditu.gov.cn/authorization/authorization.html)

可通过 `ARCHSEARCH_TIANDITU_APPROVAL_NUMBER` 和 `ARCHSEARCH_TIANDITU_APPROVAL_URL` 同时指定有官方出处的底图审图号和证据链接。两项均未设置时使用上述国家门户对应的底图审图号。提供不完整或无效的审图依据时，页面显示“审图号待核验”。

未配置获授权的 Key、离线或任一瓦片层失败时，现代图使用只含自然地理的本地轮廓，并提供重试。地图导出按当前可见来源记录底图与审图信息。分享链接保存相机、年份和选择，接收方使用其运行环境的天地图配置。

## 对照标准样图

用自然资源部《公开地图内容表示规范》和中国全图界线版 `GS(2023)2762` 对照在线瓦片。两者分别是表示规范和标准样图。动态底图的审图号取自天地图的电子地图服务。[公开地图内容表示规范](https://www.fmprc.gov.cn/web/wjb_673085/zzjg_673183/bjhysws_674671/bhflfg/dtdmxgfl/202303/P020230313585504979937.pdf) · [自然资源部中国全图界线版](https://bzdt.ch.mnr.gov.cn/browse.html?picId=4o28b0625501ad13015501ad2bfc2192)

已查看公开发布的《中国国界线标准样图》及南海诸岛附图，确认主国界、台湾岛、海南岛、海岸线和南海诸岛的对照范围。港澳的细部表示按适用比例尺查阅规范。[政府公开附件中的国界标准样图及南海诸岛附图](https://fdi.swt.fujian.gov.cn/uploadfiles/file/20240904/1725417261979732.pdf#page=26)

在天地图国家门户的电子地图，6 级视野确认了香港特别行政区、澳门特别行政区、台湾省及南海四大群岛的注记。7 级视野确认了台湾海峡、钓鱼岛、赤尾屿及曾母暗沙，南海视野可见海上断续线。[天地图国家门户](https://www.tianditu.gov.cn/)

| 核对视图 | 核对项 |
| --- | --- |
| 中国全图 | 平移检查各陆地国界，分别定位西部、北部、东北和西南，比较线位和表示方式。 |
| 台湾及邻近海域 | 检查台湾岛与大陆的国家级表示，放大核对钓鱼岛、赤尾屿等注记。 |
| 珠江口 | 放大检查香港、澳门采用特别行政区表示，核对适用比例尺与注记。 |
| 南海诸岛 | 从海南以南向南核对东沙、西沙、中沙、南沙及曾母暗沙等，并检查黄岩岛和海上相关表示。 |

本机预览已使用应用授权的浏览器端 Key 核对真实瓦片。4 至 8 级视野抽查了中国全景、西部及东北陆界、港澳台、钓鱼岛和赤尾屿、南海四大群岛、黄岩岛与曾母暗沙。桌面及 390 px 视口均能看到天地图署名和底图审图号；最新实景见 [workbench.webp](../src/archsearch/static/landing/workbench.webp)、[compare.webp](../src/archsearch/static/landing/compare.webp) 与下方 390 px 移动端对照图。服务端与前端自动测试另使用隔离样例验证失败回退。

![390px 移动端天地图底图、审图号与历史疆域双图对照](mobile-compare.webp)

当前离线现代图仅保留 Natural Earth 自然陆地轮廓（[land-source.json](../src/archsearch/static/data/land-source.json)），旧版未接入现行页面的 Natural Earth 政治线与交互国家面已从仓库移除。[Natural Earth 许可](https://www.naturalearthdata.com/about/terms-of-use/)
