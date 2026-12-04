# 现代边界线与国家范围

现代图使用本地陆地轮廓、陆地国界线和可点击的国家面。中国国家面统一包含台湾、香港、澳门，点击这三个地区会打开同一中国详情。台湾海峡保留为水域。历史图继续使用对应年份的疆域资料。

陆地国界线使用 Natural Earth 1:50m Admin 0 land boundary lines 5.1.0。香港 `1746708389` 和澳门 `1746705295` 在来源的中国视角 `FCLASS_CN` 字段中标为地区界线，构建时将两条线排除。其余 388 条保留原分类和坐标，其中 353 条国际边界使用实线，其余争议线、控制线和未定等线使用虚线。线层覆盖陆地国界，浅色外描边帮助辨认，点位仍可独立点击。[边界资料说明](https://www.naturalearthdata.com/downloads/50m-cultural-vectors/50m-admin-0-boundary-lines-2/)

中国国家面采用 Natural Earth 1:10m China POV 5.1.1 核验地区归属。台北位于上游 `CHN` 要素内，香港 `HKG`、澳门 `MAC` 与 `CHN` 共用主权代码 `CH1`。现有 1:110m 陆地几何用于中国及周边地区，港澳以 1:10m 资料补足可点击范围。源几何按同一中国要素展示，点击或悬停使用同一名称与来源。交互面只填色，国界描线由独立线层提供。[中国视角数据](https://www.naturalearthdata.com/downloads/10m-cultural-vectors/)

两组资料固定在 Natural Earth [`v5.1.2`](https://github.com/nvkelso/natural-earth-vector/tree/f1890d9f152c896d250a77557a5751a93d494776) 的同一提交，采用 Natural Earth 公有领域条款。当前图层用于本地研究，以陆地国界参照为范围。公开发布中国国界图所用的标准样图和审图要求见自然资源部规定。[Natural Earth 许可](https://www.naturalearthdata.com/about/terms-of-use/) · [公开地图内容表示规范](https://www.fmprc.gov.cn/web/wjb_673085/zzjg_673183/bjhysws_674671/bhflfg/dtdmxgfl/202303/P020230313585504979937.pdf)

## 可复现来源

源 URL、版本文件、处理记录和 SHA-256 分别见[陆地国界来源清单](../src/archsearch/static/data/modern-boundaries-source.json)和[交互面来源清单](../src/archsearch/static/data/modern-countries-source.json)。图层坐标和相邻世界副本的经度处理沿用原始几何。

在仓库根目录使用已有Node.js和pnpm环境执行：

```powershell
node --experimental-strip-types scripts/build-modern-boundaries.ts --download
pnpm build:modern-countries --download
```

首次下载保存在 `.archsearch/downloads/`。已有固定缓存时可省略 `--download`，也可用 `--source-cache <目录>` 指定缓存。构建校验源文件 SHA-256。运行网页直接使用仓库中的派生文件，CI 校验已提交的资产。

国界线和国家范围均有各自的加载状态与重试入口。研究导出记录实际显示的国界版本 `5.1.0-cn-regions-v2`。
