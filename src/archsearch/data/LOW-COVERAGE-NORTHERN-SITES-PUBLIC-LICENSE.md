# 奥兰群岛、直布罗陀和斯瓦尔巴低覆盖遗产点位

本批补充 11 处。奥兰群岛收录卡斯特尔霍尔姆城堡、维塔比约恩监狱博物馆、博马尔松德要塞遗迹和埃克勒邮政海关楼。直布罗陀收录摩尔浴场、摩尔城堡、大围攻隧道的地面访客地点及帕森斯洛奇炮台。斯瓦尔巴收录朗伊尔城现存教堂、旧索道中心和三号矿地面设施。参观范围按运营方公布的开放区域及预约安排登记。[奥兰博物馆](https://www.museum.ax/) · [直布罗陀国家博物馆](https://www.gibmuseum.gi/visit-us) · [斯瓦尔巴运营方](https://gruve3.no/gruve-3)

索道中心和三号矿采用挪威文化遗产数据管理方 Riksantikvaren／Geonorge 的公开地面遗产对象。将原始 EPSG:4326 轴序转成经度、纬度，从选定公开地面几何计算内部代表点，保留四位小数并复验仍落在对应地物内。署名须保留 Riksantikvaren 和来源目录，适用 NLOD 1.0。卡斯特尔霍尔姆城堡采用具名 GeoNames RDF 代表点，适用 CC BY 4.0。其他点取 Wikidata 原始坐标，适用 CC0。各资料保存独立原档和实际地标范围，断代保留未知。[挪威遗产数据目录](https://data.norge.no/en/datasets/6ed8400f-4504-31fa-a57d-77651bf51a4e/kulturminner-lokaliteter-enkeltminner-og-sikringssoner) · [Wikidata 许可](https://www.wikidata.org/wiki/Wikidata:Licensing) · [GeoNames 署名条款](https://www.geonames.org/about.html)

```powershell
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_northern_sites_public
```
