# 台湾 iCulture 地方古迹续补

采用 iCulture 古迹类数据的批量目录及逐件详情，新增 50 处公开登记古迹，涉及金门、新竹县、新竹市、南投、基隆、桃园、云林、屏东、宜兰、澎湖、嘉义县、嘉义市和花莲。保留原始繁体名称、简体别名、登记号和二级来源索引。

代表经纬度取两份官方原件完全一致的值，发布者未提供点位精度。锁港南北石塔共用一个登记代表点，旧草岭隧道采用石城南口附近的名录点，鹿谷圣迹亭采用现存修复后的构筑物。适用开放政府资料授权条款 1.0，署名文化部 iCulture。[类别目录](https://data.gov.tw/dataset/10046) · [详情目录](https://data.gov.tw/dataset/10043) · [使用条款](https://data.gov.tw/license)

```powershell
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort taiwan_local_monuments_second_intake
```
