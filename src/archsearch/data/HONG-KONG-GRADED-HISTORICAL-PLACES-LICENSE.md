# 香港评级历史建筑与遗址代表点

本批采用香港特别行政区政府古物咨询委员会的逐项历史建筑评估和评级名录，核对香港特别行政区政府古物古迹办事处在 Common Spatial Data Infrastructure (CSDI) Portal 发布的评级建筑轮廓。覆盖西贡、离岛、北区、元朗、大埔、油尖旺、深水埗、东区、九龙城、观塘和中西区的 28 处历史地点。[评估与评级名录](https://www.aab.gov.hk/en/historic-buildings/search-for-information-on-individual-buildings/index.html)

在核对一致的 WGS84 具名轮廓内部取代表点。坪洲旧石灰厂只定位现存办公和用餐建筑，同址组团按来源范围记录。完整几何、评估文档及图像保留在原发布机构，资料记录保留逐项来源及原件 SHA-256。香港特别行政区政府及资料提供机构拥有 CSDI 原数据的知识产权，坐标取自 CSDI，适用其发布条款。[CSDI 使用条款](https://portal.csdi.gov.hk/csdi-webpage/doc/TNC)

```powershell
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort hong_kong_graded_historical_places
```
