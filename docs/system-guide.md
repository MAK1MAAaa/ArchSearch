# 考古图志 · 使用与维护指南

安装和日常启动见[项目 README](../README.md)。本指南保留详细操作、来源批次、重建、接口与维护说明。除“本地阶段汇报”明确要求进入材料目录外，所有终端命令均在仓库根目录执行；示例中的`src/`、`scripts/`及`.archsearch/`仍是仓库根相对路径。

目录：[当前范围](#scope) · [地图与浏览](#usage) · [资料与许可](#sources) · [开发、重建与评测](#development) · [远程访问](#remote) · [界面实景与汇报](#appendix)

<a id="scope"></a>

## 当前范围

当前语料 `global-v30` 共 12,980 条，覆盖 248 个来源国家／地区标签和 7 个资料分组，详见[公共文化点位补充](#公共文化点位补充)。工作台前端以本地 CPU 运行 `intfloat/multilingual-e5-small` 执行中文／多语种语义检索，并可在右上角“设置”中接入 OpenAI 兼容 API 进行查询改写与 RRF 排名融合（后端接口及离线评测继续保留 BM25 基线，`.env` 亦兼容原生 Ollama）。模型设置、启动和实际限制见[LLM查询增强说明](llm-search.md)，生成内容不替代来源证据。

### 公共文化点位补充

`global-v30` 相对上一版新增 3646 条代表点，分布于 143 个已有来源国家／地区标签。收录依据为逐项公开遗产或考古材料及可复核的代表位置。来源原件的版本、访问日期、校验值与点位角色随记录保存。新增记录仅提供地点与来源，不推定遗址存续年代。

如原站限制自动访问，明德卢光明圣母教堂可另查[梵蒂冈新闻网的周年展览报道](https://www.vaticannews.va/pt/africa/news/2023-04/a-igreja-o-espaco-e-as-suas-gentes-exposicao-no-mindelo.html)。圣诞岛旧神社台阶与旧图书馆礼拜堂可对照[澳大利亚遗产数据库第 105246 号记录](https://www.environment.gov.au/cgi-bin/ahdb/search.pl?mode=place_detail;place_id=105246)。

阿斯马拉剧院、罗马电影院、卡皮托尔电影院及犹太会堂可对照[世界遗产中心保存的申报文件](https://whc.unesco.org/document/155767)（PDF 第 38、56、85、66 页）。其他可交叉核对的资料包括阿斯马拉犹太会堂的[African Synagogues 建筑档案](https://www.africansynagogues.org/html/countries/eritrea/eritrea1.html)、马达加斯加安布希扎图武纪念碑的[当地纪念活动记录](https://www.2424.mg/evenements-commemoration-de-linsurrection-de-1947-au-mausolee-andrianaivo-et-a-ambohijatovo/)、毛里求斯路易港圣路易主教座堂的[建堂史](https://lexpress.mu/node/75690)。

- 84 处。河北省古建筑、石刻及近现代史迹。[来源与许可](../src/archsearch/data/HEBEI-REGISTERED-HISTORIC-PLACES-LICENSE.md)
- 114 处。六安七县区历史建筑、桥梁与纪念物。[来源与许可](../src/archsearch/data/LUAN-HISTORIC-ARCHITECTURE-AND-MONUMENTS-LICENSE.md)
- 116 处。上海五批历史建筑名录中的建筑与街坊。[来源与许可](../src/archsearch/data/SHANGHAI-REGISTERED-HISTORIC-BUILDINGS-LICENSE.md)
- 100 处。甘肃、青海的考古调查与发掘地点。[来源与许可](../src/archsearch/data/ARCHAEOLOGICAL-RECORDS-GANSU-QINGHAI-LICENSE.md)
- 100 处。河南、山西的考古调查与发掘地点。[来源与许可](../src/archsearch/data/ARCHAEOLOGICAL-RECORDS-HENAN-SHANXI-LICENSE.md)
- 91 处。山东、内蒙古、河北、辽宁、吉林、黑龙江和北京的考古调查与发掘地点。[来源与许可](../src/archsearch/data/ARCHAEOLOGICAL-RECORDS-NORTH-NORTHEAST-LICENSE.md)
- 63 处。陕西、新疆、宁夏的考古调查与发掘地点。[来源与许可](../src/archsearch/data/ARCHAEOLOGICAL-RECORDS-SHAANXI-XINJIANG-NINGXIA-LICENSE.md)
- 110 处。长江流域、西南及东南地区的考古调查与发掘地点。[来源与许可](../src/archsearch/data/ARCHAEOLOGICAL-RECORDS-SOUTH-YANGTZE-LICENSE.md)
- 26 处。挪威木板教堂。[来源与许可](../src/archsearch/data/NORWEGIAN-STAVE-CHURCHES-LICENSE.md)
- 57 处。奥地利、匈牙利与斯洛伐克的新石器时代环沟。[来源与许可](../src/archsearch/data/CENTRAL-EUROPEAN-RONDELS-LICENSE.md)
- 18 处。斯洛伐克城堡、庄园和宗教建筑。[来源与许可](../src/archsearch/data/SLOVAK-CASTLES-AND-MANORS-LICENSE.md)
- 16 处。也门古商路及古城遗址。[来源与许可](../src/archsearch/data/YEMENI-INCENSE-ROUTES-AND-HISTORIC-TOWNS-LICENSE.md)
- 42 处。孟加拉国三角洲遗址与莫卧儿时期建筑。[来源与许可](../src/archsearch/data/BANGLADESH-DELTA-AND-MUGHAL-SITES-LICENSE.md)
- 52 处。中非考古记录中的遗址与遗存。[来源与许可](../src/archsearch/data/CENTRAL-AFRICAN-EXCAVATION-RECORDS-LICENSE.md)
- 21 处。北非古代聚落、农庄及宗教建筑。[来源与许可](../src/archsearch/data/NORTH-AFRICA-ANCIENT-PLACES-LICENSE.md)
- 38 处。非洲南部聚落、岩棚与冶金遗址。[来源与许可](../src/archsearch/data/SOUTHERN-AFRICAN-SETTLEMENTS-AND-SHELTERS-LICENSE.md)
- 33 处。西非考古文献中的聚落与冶金遗存。[来源与许可](../src/archsearch/data/WEST-AFRICAN-ARCHAEOLOGICAL-RECORDS-LICENSE.md)
- 23 处。尼加拉瓜莱昂历史建筑与宗教遗址。[来源与许可](../src/archsearch/data/NICARAGUAN-LEON-HERITAGE-LICENSE.md)
- 16 处。格陵兰五地登记历史建筑。[来源与许可](../src/archsearch/data/GREENLAND-REGISTERED-HISTORIC-BUILDINGS-LICENSE.md)
- 35 处。法属波利尼西亚传统祭祀与聚落遗址。[来源与许可](../src/archsearch/data/POLYNESIAN-CEREMONIAL-SITES-LICENSE.md)
- 91 处。北京市全国重点和市级文物保护单位。[来源与许可](../src/archsearch/data/BEIJING-MUNICIPAL-CULTURAL-HERITAGE-REGISTERS-LICENSE.md)
- 22 处。云南江川与河南襄城文保名录坐标。[来源与许可](../src/archsearch/data/JIANGCHUAN-XIANGCHENG-HERITAGE-COORDINATES-LICENSE.md)
- 30 处。重庆市全国重点与市级文物保护单位。[来源与许可](../src/archsearch/data/CHONGQING-NATIONAL-AND-MUNICIPAL-REGISTERS-LICENSE.md)
- 77 处。湖北省全国重点与省级文物保护单位。[来源与许可](../src/archsearch/data/HUBEI-CULTURAL-HERITAGE-REGISTERS-LICENSE.md)
- 70 处。六省区全国重点文物保护单位名录补录。[来源与许可](../src/archsearch/data/NATIONAL-REGISTERS-SOUTH-EAST-AND-NORTH-LICENSE.md)
- 31 处。南京文保名录中的历史建筑与遗址。[来源与许可](../src/archsearch/data/NANJING-HERITAGE-PLACES-AND-ARCHITECTURE-LICENSE.md)
- 40 处。天津历史建筑、纪念设施与文化地标。[来源与许可](../src/archsearch/data/TIANJIN-PROTECTED-BUILDINGS-AND-CULTURAL-SITES-LICENSE.md)
- 20 处。新疆阿克苏地区与伊犁河谷文保名录点位。[来源与许可](../src/archsearch/data/XINJIANG-HERITAGE-PROTECTION-SCHEDULE-LICENSE.md)
- 13 处。文莱、老挝、马尔代夫及斐济的宗教建筑、文物馆舍与纪念地标。[来源与许可](../src/archsearch/data/ASIA-PACIFIC-CULTURAL-LANDMARKS-LICENSE.md)
- 8 处。白俄罗斯防御型教堂、木教堂及朝鲜佛寺。[来源与许可](../src/archsearch/data/BELARUSIAN-CHURCHES-AND-KOREAN-TEMPLES-LICENSE.md)
- 10 处。巴拿马城与加拉加斯的历史建筑、遗迹及纪念物。[来源与许可](../src/archsearch/data/PANAMA-CITY-AND-CARACAS-HISTORIC-ARCHITECTURE-LICENSE.md)
- 42 处。多瑙河、黎凡特及中西亚古代聚落与考古遗址。[来源与许可](../src/archsearch/data/DANUBE-LEVANT-AND-ASIAN-GAZETTEER-LICENSE.md)
- 5 处。纽埃田野调查记录的土丘、石台与围址。[来源与许可](../src/archsearch/data/NIUE-EARTHWORKS-FIELD-SURVEY-LICENSE.md)
- 3 处。贾维斯岛、豪兰岛及纳瓦萨岛的历史矿区。[来源与许可](../src/archsearch/data/OUTLYING-ISLAND-MINING-LANDSCAPES-LICENSE.md)
- 12 处。非洲城市公共建筑、纪念物与传统市场。[来源与许可](../src/archsearch/data/AFRICAN-CIVIC-HERITAGE-AND-MARKETS-LICENSE.md)
- 19 处。非洲文化景观、聚落遗址及历史纪念地。[来源与许可](../src/archsearch/data/AFRICAN-CULTURAL-LANDSCAPES-AND-MONUMENTS-LICENSE.md)
- 14 处。马拉维、乍得、几内亚与毛里塔尼亚的考古调查地点。[来源与许可](../src/archsearch/data/AFRICAN-FIELDWORK-LOCALITIES-LICENSE.md)
- 9 处。西撒哈拉、摩洛哥、毛里塔尼亚与喀麦隆的考古调查地点。[来源与许可](../src/archsearch/data/ATLANTIC-SAHARA-AND-SAHEL-FIELD-SITES-LICENSE.md)
- 18 处。努比亚、非洲之角及其他非洲古代遗址。[来源与许可](../src/archsearch/data/NUBIAN-AND-AFRICAN-ANCIENT-SITES-LICENSE.md)
- 22 处。赞比亚国家古迹公告中的遗址、历史建筑与纪念地。[来源与许可](../src/archsearch/data/ZAMBIAN-NATIONAL-MONUMENTS-LICENSE.md)
- 13 处。圣赫勒拿历史环境名录与特里斯坦群岛文化场馆。[来源与许可](../src/archsearch/data/SOUTH-ATLANTIC-HERITAGE-REGISTER-LICENSE.md)
- 14 处。太平洋岛屿的聚落、海洋考古与纪念场所。[来源与许可](../src/archsearch/data/PACIFIC-SETTLEMENTS-AND-MARITIME-ARCHAEOLOGY-LICENSE.md)
- 1 处。布韦岛梅特奥尔角历史地质考察区。[来源与许可](../src/archsearch/data/BOUVET-METEOR-RESEARCH-LANDSCAPE-LICENSE.md)
- 7 处。科科斯群岛的登记住宅与早期墓地。[来源与许可](../src/archsearch/data/COCOS-REGISTERED-HOUSES-AND-GRAVES-LICENSE.md)
- 7 处。太平洋与印度洋岛屿的聚落、航海和历史活动点。[来源与许可](../src/archsearch/data/PACIFIC-AND-INDIAN-OCEAN-HISTORICAL-PLACES-LICENSE.md)
- 15 处。加勒比海岛屿的墓地、历史建筑与纪念场所。[来源与许可](../src/archsearch/data/CARIBBEAN-ISLAND-BUILDINGS-AND-MEMOIRS-LICENSE.md)
- 35 处。吉林、辽宁与福建全国重点文物保护单位补录。[来源与许可](../src/archsearch/data/NATIONAL-REGISTERS-JILIN-LIAONING-FUJIAN-LICENSE.md)
- 50 处。内蒙古、西藏与新疆全国重点文物保护单位补录。[来源与许可](../src/archsearch/data/NATIONAL-REGISTERS-WESTERN-REGIONS-LICENSE.md)
- 12 处。黑龙江省城乡历史文化保护传承体系规划附表。[来源与许可](../src/archsearch/data/HEILONGJIANG-HERITAGE-PLAN-LICENSE.md)
- 7 处。宁夏、海南与贵州地方文保资料补录。[来源与许可](../src/archsearch/data/REGIONAL-HERITAGE-NINGXIA-HAINAN-GUIZHOU-LICENSE.md)
- 76 处。中国传统村落名录 · 宁夏、黑龙江、海南、贵州与江苏。[来源与许可](../src/archsearch/data/TRADITIONAL-VILLAGE-REGISTER-SOUTHWEST-AND-OTHER-PROVINCES-LICENSE.md)
- 97 处。中国传统村落名录 · 广西与江西。[来源与许可](../src/archsearch/data/TRADITIONAL-VILLAGE-REGISTER-GUANGXI-JIANGXI-LICENSE.md)
- 110 处。中国传统村落名录 · 吉林、辽宁与福建。[来源与许可](../src/archsearch/data/TRADITIONAL-VILLAGE-REGISTER-JILIN-LIAONING-FUJIAN-LICENSE.md)
- 29 处。中国传统村落名录 · 内蒙古、西藏与新疆。[来源与许可](../src/archsearch/data/TRADITIONAL-VILLAGE-REGISTER-WESTERN-REGIONS-LICENSE.md)
- 25 处。保加利亚与南高加索的考古遗址和宗教建筑。[来源与许可](../src/archsearch/data/BULGARIA-AND-CAUCASUS-ANCIENT-PLACES-LICENSE.md)
- 13 处。根西岛及摩纳哥历史建筑、遗迹与馆舍。[来源与许可](../src/archsearch/data/GUERNSEY-MONACO-BUILDINGS-AND-MONUMENTS-LICENSE.md)
- 8 处。卡塔尔历史清真寺与宫殿。[来源与许可](../src/archsearch/data/QATAR-HISTORIC-MOSQUES-AND-PALACE-LICENSE.md)
- 17 处。非洲大湖区陶器遗址和维多利亚湖北岸考古调查地点。[来源与许可](../src/archsearch/data/GREAT-LAKES-CERAMIC-AND-SURVEY-SITES-LICENSE.md)
- 14 处。比绍、圣多美和明德卢的城市建筑与历史广场。[来源与许可](../src/archsearch/data/LUSOPHONE-AFRICAN-URBAN-HERITAGE-LICENSE.md)
- 9 处。南苏丹历史传教站聚落与教堂。[来源与许可](../src/archsearch/data/SOUTH-SUDAN-HISTORIC-MISSIONS-LICENSE.md)
- 44 处。西非河谷及高原考古调查遗址。[来源与许可](../src/archsearch/data/WEST-AFRICAN-RIVER-AND-PLATEAU-SITES-LICENSE.md)
- 17 处。加勒比海岛屿的公共建筑与宗教遗产。[来源与许可](../src/archsearch/data/CARIBBEAN-CIVIC-AND-RELIGIOUS-SITES-LICENSE.md)
- 6 处。诺福克岛金斯敦建筑与阿瑟谷水磨遗迹。[来源与许可](../src/archsearch/data/NORFOLK-ISLAND-KINGSTON-HISTORIC-BUILDINGS-LICENSE.md)
- 10 处。南大洋考察站、圣诞岛及美属萨摩亚历史地标。[来源与许可](../src/archsearch/data/SOUTHERN-ISLANDS-SCIENCE-AND-COMMUNITY-LANDMARKS-LICENSE.md)
- 55 处。湖南与四川全国重点文物保护单位补录。[来源与许可](../src/archsearch/data/NATIONAL-REGISTERS-HUNAN-SICHUAN-LICENSE.md)
- 38 处。山东、广东与青海全国重点文物保护单位补录。[来源与许可](../src/archsearch/data/NATIONAL-REGISTERS-SHANDONG-GUANGDONG-QINGHAI-LICENSE.md)
- 14 处。海南、宁夏建筑与文化地点补录。[来源与许可](../src/archsearch/data/HAINAN-AND-NINGXIA-HISTORIC-PLACES-LICENSE.md)
- 95 处。吉林省文物保护单位名录 · 吉林、白山、通化、延边。[来源与许可](../src/archsearch/data/JILIN-PUBLIC-REGISTER-POINTS-EAST-LICENSE.md)
- 116 处。吉林省文物保护单位名录 · 长春、四平、辽源、白城、松原。[来源与许可](../src/archsearch/data/JILIN-PUBLIC-REGISTER-POINTS-WEST-LICENSE.md)
- 36 处。辽宁省盘山、朝阳及桓仁文保名录。[来源与许可](../src/archsearch/data/LIAONING-PANSHAN-CHAOYANG-HUANREN-LICENSE.md)
- 11 处。辽宁、山东地方文物保护范围资料。[来源与许可](../src/archsearch/data/LOCAL-HERITAGE-COORDINATES-LIAONING-SHANDONG-LICENSE.md)
- 24 处。中国传统村落名录 · 湖南与四川。[来源与许可](../src/archsearch/data/TRADITIONAL-VILLAGE-REGISTER-HUNAN-SICHUAN-LICENSE.md)
- 96 处。中国传统村落名录 · 青海、山东、广东与云南。[来源与许可](../src/archsearch/data/TRADITIONAL-VILLAGE-REGISTER-QINGHAI-SHANDONG-GUANGDONG-YUNNAN-LICENSE.md)
- 16 处。哥斯达黎加四城建筑与历史公共空间。[来源与许可](../src/archsearch/data/COSTA-RICAN-HISTORIC-WALKING-ROUTES-LICENSE.md)
- 20 处。古巴四城的历史建筑与广场。[来源与许可](../src/archsearch/data/CUBAN-HISTORIC-BUILDINGS-AND-SQUARES-LICENSE.md)
- 17 处。不丹宗堡、尼泊尔王宫与寺院。[来源与许可](../src/archsearch/data/BHUTAN-NEPAL-TEMPLES-AND-HISTORIC-PRECINCTS-LICENSE.md)
- 9 处。塔吉克斯坦旧石器遗址与帕米尔岩画。[来源与许可](../src/archsearch/data/TAJIK-PALAEOLITHIC-AND-PAMIR-ROCK-ART-SITES-LICENSE.md)
- 17 处。索马里沿海贸易、马约特考古发现与塔那那利佛历史建筑。[来源与许可](../src/archsearch/data/INDIAN-OCEAN-ARCHAEOLOGY-AND-URBAN-HERITAGE-LICENSE.md)
- 22 处。毛里求斯与塞舌尔的工业遗存和城镇纪念地。[来源与许可](../src/archsearch/data/MAURITIUS-AND-SEYCHELLES-HISTORIC-PLACES-LICENSE.md)
- 18 处。南非与莫桑比克的聚落和岩棚考古记录。[来源与许可](../src/archsearch/data/SOUTH-AFRICAN-AND-MOZAMBICAN-FIELD-SITES-LICENSE.md)
- 18 处。蒙特塞拉特历史聚落与美洲岛屿建筑、纪念地。[来源与许可](../src/archsearch/data/MONTSERRAT-AND-AMERICAN-ISLAND-LANDMARKS-LICENSE.md)
- 12 处。巴哈马历史建筑与伯利兹玛雅遗址。[来源与许可](../src/archsearch/data/BAHAMIAN-LANDMARKS-AND-BELIZE-MAYA-CENTRES-LICENSE.md)
- 15 处。巴哈马灯塔与历史社区、伯利兹文化遗存。[来源与许可](../src/archsearch/data/BAHAMIAN-LIGHTS-VILLAGES-AND-BELIZE-HERITAGE-LICENSE.md)
- 52 处。云南省全国重点文物保护单位补录。[来源与许可](../src/archsearch/data/NATIONAL-REGISTERS-YUNNAN-LICENSE.md)
- 10 处。海南、黑龙江、青海及新疆的老街与古城。[来源与许可](../src/archsearch/data/HISTORIC-DISTRICTS-AND-CITY-SITES-LICENSE.md)
- 11 处。中国历史文化名镇 · 天津、重庆、广西与贵州。[来源与许可](../src/archsearch/data/HISTORIC-TOWN-REGISTERS-LICENSE.md)
- 6 处。宁夏城址与海南历史建筑。[来源与许可](../src/archsearch/data/NINGXIA-WALLED-SITES-AND-HAINAN-BUILT-HERITAGE-LICENSE.md)
- 3 处。重庆黔江两镇文物点档案。[来源与许可](../src/archsearch/data/CHONGQING-QIANJIANG-TOWN-HERITAGE-RECORDS-LICENSE.md)
- 36 处。智利安第斯古址、历史城防和沿海遗址。[来源与许可](../src/archsearch/data/CHILE-CMN-ARCHAEOLOGY-AND-FORTS-LICENSE.md)
- 46 处。智利北部高地与中南部历史教堂。[来源与许可](../src/archsearch/data/CHILE-CMN-CHURCHES-AND-MISSIONS-LICENSE.md)
- 47 处。智利交通、工矿和历史公共建筑。[来源与许可](../src/archsearch/data/CHILE-CMN-INDUSTRIAL-AND-CIVIC-LANDMARKS-LICENSE.md)
- 27 处。芬兰山堡和城堡遗址。[来源与许可](../src/archsearch/data/FINNISH-VARK-HILLFORTS-AND-CASTLES-LICENSE.md)
- 21 处。芬兰历史铁厂和教堂遗址。[来源与许可](../src/archsearch/data/FINNISH-VARK-IRONWORKS-AND-CHURCH-SITES-LICENSE.md)
- 27 处。芬兰湖区与内陆岩画遗址。[来源与许可](../src/archsearch/data/FINNISH-VARK-ROCK-PAINTINGS-LICENSE.md)
- 13 处。伊拉克与沙特阿拉伯的祖拜达古道遗存。[来源与许可](../src/archsearch/data/IRAQ-SAUDI-DARB-ZUBAYDAH-ROUTE-LICENSE.md)
- 26 处。立陶宛山堡与聚落遗址群的山堡组分。[来源与许可](../src/archsearch/data/LITHUANIA-KVR-HILLFORTS-LICENSE.md)
- 9 处。厄瓜多尔基多历史建筑及纺织厂旧址。[来源与许可](../src/archsearch/data/QUITO-HISTORIC-CHURCHES-PALACE-AND-MILL-LICENSE.md)
- 10 处。沙特阿拉伯史前石构遗迹与古坝。[来源与许可](../src/archsearch/data/SAUDI-STONE-STRUCTURES-AND-ANCIENT-DAMS-LICENSE.md)
- 14 处。贝宁历史线路、纪念地与阿斯马拉城市文化遗产。[来源与许可](../src/archsearch/data/BENIN-HISTORIC-ROUTE-AND-ASMARA-LANDMARKS-LICENSE.md)
- 14 处。几内亚、冈比亚和科摩罗的历史聚落与文化遗存。[来源与许可](../src/archsearch/data/GUINEA-GAMBIA-COMOROS-HISTORIC-PLACES-LICENSE.md)
- 1 处。瓦努阿图维拉港历史教堂。[来源与许可](../src/archsearch/data/PORT-VILA-CHURCH-ARCHIVE-LICENSE.md)
- 1 处。布韦岛奥拉夫峰历史考察区。[来源与许可](../src/archsearch/data/BOUVET-OLAVTOPPEN-EXPEDITIONS-LICENSE.md)
- 7 处。伯利兹玛雅遗址、纪念地和文化建筑。[来源与许可](../src/archsearch/data/BELIZE-MAYA-PLAZAS-AND-CULTURAL-LANDMARKS-LICENSE.md)
- 5 处。太平洋岛屿纪念地与教育史旧址。[来源与许可](../src/archsearch/data/PACIFIC-MEMORIALS-AND-EDUCATIONAL-HISTORY-LICENSE.md)
- 14 处。浙江省全国重点文物保护单位补录。[来源与许可](../src/archsearch/data/NATIONAL-REGISTERS-ZHEJIANG-LICENSE.md)
- 32 处。中国传统村落名录 · 海南、宁夏、黑龙江、天津、重庆和浙江。[来源与许可](../src/archsearch/data/TRADITIONAL-VILLAGE-REGISTER-HAINAN-NINGXIA-HEILONGJIANG-TIANJIN-CHONGQING-ZHEJIANG-LICENSE.md)
- 11 处。湖南与新疆文物名录及石窟、古城档案。[来源与许可](../src/archsearch/data/HUNAN-XINJIANG-LOCAL-ARCHIVES-LICENSE.md)
- 1 处。湖南道县玉蟾岩遗址。[来源与许可](../src/archsearch/data/HUNAN-YUCHANYAN-CAVE-RECORD-LICENSE.md)
- 30 处。巴尔干半岛及周边、中亚与阿富汗的考古遗址。[来源与许可](../src/archsearch/data/BALKAN-AND-CENTRAL-ASIAN-ARCHAEOLOGICAL-PLACES-LICENSE.md)
- 22 处。欧洲小国、马恩岛、泽西岛与马尔代夫的文化遗产和纪念地。[来源与许可](../src/archsearch/data/ISLAND-AND-SMALL-STATE-HERITAGE-LICENSE.md)
- 4 处。赤道几内亚文化馆舍与雷博拉教堂旧址。[来源与许可](../src/archsearch/data/BIOKO-CULTURAL-BUILDINGS-LICENSE.md)
- 19 处。利比里亚历史聚落、圣多美庄园与吉布提城市遗产。[来源与许可](../src/archsearch/data/LIBERIA-SAO-TOME-DJIBOUTI-PLACES-LICENSE.md)
- 34 处。阿尔及利亚、摩洛哥和突尼斯的古聚落与考古遗址。[来源与许可](../src/archsearch/data/MAGHREB-ANCIENT-SETTLEMENTS-AND-MONUMENTS-LICENSE.md)
- 25 处。拉脱维亚公开登记的山堡遗址。[来源与许可](../src/archsearch/data/LATVIAN-REGISTERED-HILLFORTS-LICENSE.md)
- 15 处。拉脱维亚各地历史教堂。[来源与许可](../src/archsearch/data/LATVIAN-REGIONAL-HISTORIC-CHURCHES-LICENSE.md)
- 28 处。拉脱维亚湖堡、中世纪城堡和历史建筑。[来源与许可](../src/archsearch/data/LATVIAN-CASTLE-SITES-AND-HISTORIC-ARCHITECTURE-LICENSE.md)
- 20 处。斐济地方史中的村落、公共建筑与海事遗迹。[来源与许可](../src/archsearch/data/FIJIAN-HISTORY-PUBLIC-PLACES-LICENSE.md)
- 5 处。斐济莱武卡、雷瓦、楠迪与拉奇拉奇的历史地标。[来源与许可](../src/archsearch/data/FIJI-COASTAL-HERITAGE-LANDMARKS-LICENSE.md)
- 2 处。赫德岛海难遗物发现区和考察队登顶地。[来源与许可](../src/archsearch/data/HEARD-ISLAND-MARITIME-FINDS-AND-EXPEDITION-LICENSE.md)
- 2 处。瑙鲁博埃公墓纪念地与艾沃大学旧校区。[来源与许可](../src/archsearch/data/NAURU-BOE-COMMEMORATIONS-AND-AIWO-CAMPUS-LICENSE.md)

`global-v29` 相对上一版新增 361 条代表点，分布于 81 个已有来源国家／地区标签。收录依据为逐项公开遗产或考古材料及可复核的代表位置。来源原件的版本、访问日期、校验值与点位角色随记录保存。新增条目的断代状态为证据不足，暂不触发切年。

- 33 处。宁波海曙、江北不可移动文物。[来源与许可](../src/archsearch/data/NINGBO-HERITAGE-PLACES-LICENSE.md)
- 29 处。太原、平遥与大同历史建筑及遗址。[来源与许可](../src/archsearch/data/SHANXI-HERITAGE-PLACES-LICENSE.md)
- 18 处。绍兴越城文化遗产。[来源与许可](../src/archsearch/data/SHAOXING-HERITAGE-PLACES-LICENSE.md)
- 28 处。扬州、潮州、洛阳与成都古迹。[来源与许可](../src/archsearch/data/FOUR-CITIES-HERITAGE-PLACES-LICENSE.md)
- 17 处。非洲城市古迹、历史建筑与纪念地。[来源与许可](../src/archsearch/data/AFRICAN-URBAN-LANDMARKS-AND-MONUMENTS-LICENSE.md)
- 13 处。非洲历史建筑、图书馆与博物馆。[来源与许可](../src/archsearch/data/AFRICAN-ARCHITECTURE-AND-MUSEUMS-LICENSE.md)
- 53 处。波多黎各与美属维尔京群岛在册古迹。[来源与许可](../src/archsearch/data/CARIBBEAN-REGISTER-LANDMARKS-LICENSE.md)
- 22 处。库拉索登记庄园。[来源与许可](../src/archsearch/data/CURACAO-PLANTATION-HOUSES-LICENSE.md)
- 17 处。太平洋、加勒比和中美洲的聚落、工业与交通遗产。[来源与许可](../src/archsearch/data/ISLAND-AND-COASTAL-LANDMARKS-LICENSE.md)
- 22 处。法罗群岛历史教堂。[来源与许可](../src/archsearch/data/FAROESE-CHURCHES-LICENSE.md)
- 19 处。卡塔尔、东帝汶、圣马丁与梵蒂冈的遗存和纪念建筑。[来源与许可](../src/archsearch/data/HISTORIC-PLACES-AND-PUBLIC-MONUMENTS-LICENSE.md)
- 5 处。南大西洋与印度洋的历史考察区和种植园旧址。[来源与许可](../src/archsearch/data/HISTORIC-EXPEDITION-AND-PLANTATION-AREAS-LICENSE.md)
- 29 处。安道尔、荷兰与马恩岛的历史建筑与古桥。[来源与许可](../src/archsearch/data/ANDORRAN-DUTCH-MANX-HERITAGE-LICENSE.md)
- 10 处。阿拉伯半岛、中亚及缅甸的历史聚落和考古遗址。[来源与许可](../src/archsearch/data/ASIAN-TENTATIVE-HERITAGE-PLACES-LICENSE.md)
- 24 处。非洲历史建筑与纪念地。[来源与许可](../src/archsearch/data/AFRICAN-HISTORIC-BUILDINGS-AND-SITES-LICENSE.md)
- 22 处。加勒比与太平洋历史地点。[来源与许可](../src/archsearch/data/CARIBBEAN-AND-PACIFIC-HISTORIC-PLACES-LICENSE.md)

`global-v28` 相对上一版新增 79 条代表点，分布于 24 个已有来源国家／地区标签。收录依据为逐项公开遗产或考古材料及可复核的代表位置。来源原件的版本、访问日期、校验值与点位角色随记录保存。新增条目的断代状态为证据不足，暂不触发切年。

- 23 处。沈阳与济南的文物保护单位。[来源与许可](../src/archsearch/data/SHENYANG-JINAN-HERITAGE-LICENSE.md)
- 8 处。非洲与平壤的文化遗存和纪念建筑。[来源与许可](../src/archsearch/data/AFRICAN-AND-PYONGYANG-LANDMARKS-LICENSE.md)
- 11 处。大洋洲、加勒比及中美洲的历史建筑与纪念地点。[来源与许可](../src/archsearch/data/ISLAND-AND-CENTRAL-AMERICAN-HERITAGE-LICENSE.md)
- 28 处。瑞士国家文化财产名录中的古迹与考古遗存。[来源与许可](../src/archsearch/data/SWISS-INVENTORY-HISTORIC-PLACES-LICENSE.md)
- 9 处。亚非欧预备名单中的聚落、岩画、绿洲与宗教建筑。[来源与许可](../src/archsearch/data/TENTATIVE-LIST-SITES-AND-COMPONENTS-LICENSE.md)

`global-v27` 相对上一版新增 125 条代表点，分布于 40 个已有来源国家／地区标签。收录依据为逐项公开遗产或考古材料及可复核的代表位置。来源原件的版本、访问日期、校验值与点位角色随记录保存。新增条目的断代状态为证据不足，暂不触发切年。

- 24 处。陕西西安文保遗址与历史建筑。[来源与许可](../src/archsearch/data/SHAANXI-XIAN-HISTORIC-PLACES-LICENSE.md)
- 13 处。陕西汉中、宝鸡、延安和榆林历史遗址。[来源与许可](../src/archsearch/data/SHAANXI-REGIONAL-HISTORIC-PLACES-LICENSE.md)
- 15 处。甘肃、青海与西藏历史建筑。[来源与许可](../src/archsearch/data/WESTERN-CHINA-HISTORIC-BUILDINGS-LICENSE.md)
- 11 处。冰岛草皮农庄与教堂。[来源与许可](../src/archsearch/data/ICELAND-TURF-BUILDINGS-LICENSE.md)
- 8 处。克罗地亚普拉古城遗迹。[来源与许可](../src/archsearch/data/CROATIA-PULA-OLD-TOWN-LICENSE.md)
- 5 处。尼泊尔传统聚落与马尔代夫历史建筑。[来源与许可](../src/archsearch/data/NEPAL-MALDIVES-HISTORIC-PLACES-LICENSE.md)
- 4 处。查戈斯群岛旧聚落与赫德岛历史岸段。[来源与许可](../src/archsearch/data/INDIAN-OCEAN-WORKING-LANDSCAPES-LICENSE.md)
- 21 处。非洲和亚洲历史遗址及纪念建筑。[来源与许可](../src/archsearch/data/AFRICA-ASIA-MONUMENTS-AND-SITES-LICENSE.md)
- 18 处。大洋洲、加勒比及美洲历史地标。[来源与许可](../src/archsearch/data/PACIFIC-CARIBBEAN-AMERICAN-LANDMARKS-LICENSE.md)
- 4 处。布韦岛考察区与非洲、亚洲城市地标。[来源与许可](../src/archsearch/data/POLAR-SURVEY-AND-URBAN-MEMORIALS-LICENSE.md)
- 2 处。托克劳历史校区与社区旅馆。[来源与许可](../src/archsearch/data/TOKELAU-COMMUNITY-HISTORY-LICENSE.md)

`global-v26` 相对上一版新增 1167 条代表点，分布于 188 个已有来源国家／地区标签。收录依据为逐项公开遗产或考古材料及可复核的代表位置。来源原件的版本、访问日期、校验值与点位角色随记录保存。新增条目的断代状态为证据不足，暂不触发切年。

- 20 处。天津、河北与东北文物代表点。[来源与许可](../src/archsearch/data/CHINA-NORTH-AND-NORTHEAST-REGISTERED-HERITAGE-LICENSE.md)
- 28 处。香港评级历史建筑与遗址代表点。[来源与许可](../src/archsearch/data/HONG-KONG-GRADED-HISTORICAL-PLACES-LICENSE.md)
- 6 处。卡塔尔与沙特阿拉伯历史遗址。[来源与许可](../src/archsearch/data/GULF-HISTORICAL-SITES-LICENSE.md)
- 7 处。佛得角与卢旺达公开文化遗址。[来源与许可](../src/archsearch/data/CABO-VERDE-AND-RWANDA-HERITAGE-LICENSE.md)
- 11 处。美属萨摩亚、波多黎各、冰岛、马耳他与圣马力诺遗址。[来源与许可](../src/archsearch/data/PACIFIC-ATLANTIC-AND-EUROPE-HERITAGE-LICENSE.md)
- 22 处。湖南、湖北与重庆文物代表点。[来源与许可](../src/archsearch/data/CHINA-MIDDLE-YANGTZE-REGISTERED-HERITAGE-LICENSE.md)
- 7 处。澳门历史城区具名遗产地点。[来源与许可](../src/archsearch/data/MACAO-HISTORIC-CENTRE-ROUTE-SITES-LICENSE.md)
- 15 处。中南美洲、加勒比及欧洲低覆盖遗址。[来源与许可](../src/archsearch/data/AMERICAS-AND-EUROPE-LOW-COVERAGE-HERITAGE-LICENSE.md)
- 10 处。莫桑比克、塞拉利昂与加纳历史遗址。[来源与许可](../src/archsearch/data/MOZAMBIQUE-SIERRA-LEONE-GHANA-HISTORICAL-SITES-LICENSE.md)
- 6 处。阿联酋、科威特与塔吉克斯坦历史建筑。[来源与许可](../src/archsearch/data/EMIRATES-KUWAIT-TAJIKISTAN-HISTORICAL-SITES-LICENSE.md)
- 8 处。四川、浙江和江西具名文物地点。[来源与许可](../src/archsearch/data/CHINA-SICHUAN-ZHEJIANG-JIANGXI-REGISTERED-HERITAGE-LICENSE.md)
- 10 处。岛屿及巴尔干等低覆盖地区具名遗产地点。[来源与许可](../src/archsearch/data/ISLANDS-BALKANS-AND-OTHER-LOW-COVERAGE-HERITAGE-LICENSE.md)
- 6 处。多哥、乌干达、莱索托和塔吉克斯坦遗产地点。[来源与许可](../src/archsearch/data/TOGO-UGANDA-LESOTHO-TAJIKISTAN-HISTORICAL-SITES-LICENSE.md)
- 4 处。西非和马达加斯加具名遗产地点。[来源与许可](../src/archsearch/data/WEST-AFRICA-AND-MADAGASCAR-HISTORICAL-SITES-LICENSE.md)
- 21 处。台湾公开文化资产具名地点。[来源与许可](../src/archsearch/data/TAIWAN-REGISTERED-PUBLIC-HERITAGE-EXTENSION-LICENSE.md)
- 12 处。青海、宁夏、内蒙古和吉林具名文物地点。[来源与许可](../src/archsearch/data/CHINA-NORTHWEST-AND-NORTHERN-REGISTERED-HERITAGE-LICENSE.md)
- 3 处。博茨瓦纳弗朗西斯敦具名历史地点。[来源与许可](../src/archsearch/data/BOTSWANA-FRANCISTOWN-PUBLIC-HISTORICAL-SITES-LICENSE.md)
- 8 处。美洲和太平洋低覆盖地区具名遗产地点。[来源与许可](../src/archsearch/data/LOW-COVERAGE-AMERICAN-AND-PACIFIC-LANDMARKS-LICENSE.md)
- 8 处。塞舌尔及非洲内陆、东北部具名遗产地点。[来源与许可](../src/archsearch/data/SEYCHELLES-CENTRAL-AND-EASTERN-AFRICAN-HISTORICAL-SITES-LICENSE.md)
- 22 处。云南、贵州、甘肃和西藏具名文物地点。[来源与许可](../src/archsearch/data/CHINA-SOUTHWEST-AND-GANSU-REGISTERED-HERITAGE-LICENSE.md)
- 9 处。太平洋、印度洋和加勒比具名历史地点。[来源与许可](../src/archsearch/data/PACIFIC-AND-INDIAN-OCEAN-PUBLIC-HISTORIC-LOCALITIES-LICENSE.md)
- 13 处。东地中海及亚洲低覆盖地区具名遗产地点。[来源与许可](../src/archsearch/data/EASTERN-MEDITERRANEAN-AND-ASIAN-HERITAGE-LICENSE.md)
- 7 处。西非、中非及南部非洲低覆盖地区具名历史地点。[来源与许可](../src/archsearch/data/WEST-AND-CENTRAL-AFRICA-LOW-COVERAGE-HISTORICAL-PLACES-LICENSE.md)
- 3 处。南苏丹具名历史地点。[来源与许可](../src/archsearch/data/SOUTH-SUDAN-PUBLIC-HISTORICAL-PLACES-LICENSE.md)
- 27 处。台湾公开文化资产登记点位第二批。[来源与许可](../src/archsearch/data/TAIWAN-REGISTERED-PUBLIC-HERITAGE-SECOND-EXTENSION-LICENSE.md)
- 16 处。新疆、广西和海南具名文物地点。[来源与许可](../src/archsearch/data/CHINA-XINJIANG-GUANGXI-HAINAN-REGISTERED-HERITAGE-LICENSE.md)
- 6 处。澳门海上丝绸之路游径具名遗产地点。[来源与许可](../src/archsearch/data/MACAO-MARITIME-SILK-ROAD-ROUTE-SITES-LICENSE.md)
- 8 处。加勒比及东帝汶具名历史地点。[来源与许可](../src/archsearch/data/CARIBBEAN-AND-TIMOR-LESTE-HISTORICAL-PLACES-LICENSE.md)
- 11 处。安道尔、海峡群岛、马恩岛和安圭拉具名遗产地点。[来源与许可](../src/archsearch/data/ANDORRA-CHANNEL-ISLANDS-AND-ANGUILLA-HISTORICAL-PLACES-LICENSE.md)
- 14 处。南部非洲及几内亚具名历史地点。[来源与许可](../src/archsearch/data/SOUTHERN-AND-WEST-AFRICA-PUBLIC-HERITAGE-PLACES-LICENSE.md)
- 7 处。吉布提、乍得和科摩罗具名历史地点。[来源与许可](../src/archsearch/data/DJIBOUTI-CHAD-AND-COMOROS-HISTORICAL-PLACES-LICENSE.md)
- 6 处。孟加拉国、老挝和不丹具名遗产地点。[来源与许可](../src/archsearch/data/BANGLADESH-LAOS-BHUTAN-PUBLIC-HERITAGE-SITES-LICENSE.md)
- 21 处。福建、广东具名文物地点。[来源与许可](../src/archsearch/data/CHINA-FUJIAN-GUANGDONG-PUBLIC-HERITAGE-LICENSE.md)
- 15 处。天津、江苏、浙江和上海具名文物地点。[来源与许可](../src/archsearch/data/CHINA-TIANJIN-JIANGSU-ZHEJIANG-SHANGHAI-PUBLIC-HERITAGE-LICENSE.md)
- 14 处。海湾、高加索及中亚具名遗产地点。[来源与许可](../src/archsearch/data/GULF-CAUCASUS-CENTRAL-ASIA-PUBLIC-HERITAGE-LICENSE.md)
- 4 处。不丹宗堡及斯里兰卡亚帕胡瓦遗址。[来源与许可](../src/archsearch/data/BHUTAN-SRILANKA-PUBLIC-FORTIFICATIONS-LICENSE.md)
- 1 处。老挝休安欣石屋遗址。[来源与许可](../src/archsearch/data/LAOS-HEUAN-HIN-PUBLIC-HERITAGE-LICENSE.md)
- 6 处。安提瓜、多米尼克、开曼和阿鲁巴具名历史地点。[来源与许可](../src/archsearch/data/EASTERN-CARIBBEAN-ARCHAEOLOGICAL-AND-HISTORIC-PLACES-LICENSE.md)
- 10 处。非洲低覆盖地区具名公共遗产地点。[来源与许可](../src/archsearch/data/AFRICA-ADDITIONAL-LOW-COVERAGE-HISTORICAL-SITES-LICENSE.md)
- 10 处。澳门历史教育建筑游径具名地点。[来源与许可](../src/archsearch/data/MACAO-HISTORIC-EDUCATION-ROUTE-SITES-LICENSE.md)
- 29 处。香港历史建筑评级与开放空间数据点位第二批。[来源与许可](../src/archsearch/data/HONG-KONG-GRADED-HERITAGE-PUBLIC-SITES-SECOND-LICENSE.md)
- 9 处。河南、山东和河北具名文物与考古地点。[来源与许可](../src/archsearch/data/CHINA-HENAN-SHANDONG-HEBEI-PUBLIC-ARCHAEOLOGICAL-SITES-LICENSE.md)
- 7 处。格陵兰、法罗、南大西洋和库克群岛具名遗产。[来源与许可](../src/archsearch/data/GREENLAND-FAROE-SOUTH-ATLANTIC-PACIFIC-HERITAGE-LICENSE.md)
- 4 处。瑞士、克罗地亚和匈牙利具名考古与历史地点。[来源与许可](../src/archsearch/data/CENTRAL-EUROPE-ADDITIONAL-ARCHAEOLOGICAL-AND-HISTORIC-PLACES-LICENSE.md)
- 7 处。辽宁、吉林和黑龙江具名考古及文物地点。[来源与许可](../src/archsearch/data/CHINA-LIAONING-JILIN-HEILONGJIANG-ARCHAEOLOGICAL-SITES-LICENSE.md)
- 31 处。台湾公开登录古迹代表点第三批。[来源与许可](../src/archsearch/data/TAIWAN-PUBLIC-REGISTERED-HERITAGE-THIRD-LICENSE.md)
- 8 处。肯尼亚、布基纳法索、阿尔及利亚、利比亚和坦桑尼亚公开遗产。[来源与许可](../src/archsearch/data/AFRICA-KENYA-BURKINA-ALGERIA-LIBYA-TANZANIA-HERITAGE-LICENSE.md)
- 7 处。非洲低覆盖地区具名建筑与文化地点。[来源与许可](../src/archsearch/data/LOW-COVERAGE-AFRICAN-BUILT-AND-CULTURAL-HERITAGE-LICENSE.md)
- 7 处。斯洛文尼亚公开考古展区及斐济文化村落。[来源与许可](../src/archsearch/data/SLOVENIA-ARCHAEOLOGICAL-PARKS-AND-FIJI-CULTURAL-PLACES-LICENSE.md)
- 2 处。尼泊尔贾纳基神庙和马累开斋节清真寺。[来源与许可](../src/archsearch/data/NEPAL-JANAKI-AND-MALE-EID-PUBLIC-HERITAGE-LICENSE.md)
- 8 处。南大西洋及太平洋岛屿具名历史地点。[来源与许可](../src/archsearch/data/SOUTH-ATLANTIC-AND-PACIFIC-HISTORICAL-LANDMARKS-LICENSE.md)
- 10 处。甘肃、宁夏、青海和西藏的考古及建筑遗产。[来源与许可](../src/archsearch/data/CHINA-GANSU-NINGXIA-QINGHAI-TIBET-PUBLIC-ARCHAEOLOGICAL-HERITAGE-LICENSE.md)
- 4 处。加蓬、中非共和国与莱索托公共遗产地点。[来源与许可](../src/archsearch/data/AFRICA-GABON-CENTRAL-AFRICAN-REPUBLIC-LESOTHO-PUBLIC-HERITAGE-LICENSE.md)
- 3 处。缅甸因瓦和勃固历史建筑及宫址。[来源与许可](../src/archsearch/data/MYANMAR-INWA-BAGO-PUBLIC-HERITAGE-LICENSE.md)
- 8 处。巴巴多斯、尼维斯、格林纳达与圣文森特公开遗产。[来源与许可](../src/archsearch/data/CARIBBEAN-BARBADOS-NEVIS-GRENADA-SAINT-VINCENT-PUBLIC-HERITAGE-LICENSE.md)
- 2 处。荷兰马伊德斯洛特和洛维斯坦城堡。[来源与许可](../src/archsearch/data/NETHERLANDS-RCE-MUIDERSLOT-AND-LOEVESTEIN-LICENSE.md)
- 11 处。阿富汗、伊拉克公开文化遗产地点。[来源与许可](../src/archsearch/data/IRAQ-AFGHANISTAN-PUBLIC-HERITAGE-LICENSE.md)
- 11 处。湖北、重庆和四川公开考古与建筑遗产。[来源与许可](../src/archsearch/data/CHINA-HUBEI-CHONGQING-SICHUAN-PUBLIC-ARCHAEOLOGICAL-HERITAGE-LICENSE.md)
- 19 处。山西公开登记寺院、戏台和考古地点。[来源与许可](../src/archsearch/data/CHINA-SHANXI-REGISTERED-ARCHAEOLOGICAL-HERITAGE-LICENSE.md)
- 10 处。新喀里多尼亚、法属波利尼西亚、瓦努阿图及瓦利斯和富图纳遗产。[来源与许可](../src/archsearch/data/PACIFIC-NEW-CALEDONIA-POLYNESIA-VANUATU-WALLIS-FUTUNA-LICENSE.md)
- 14 处。波黑与塞浦路斯的考古和历史建筑点位。[来源与许可](../src/archsearch/data/BOSNIA-CYPRUS-PUBLIC-ARCHITECTURE-AND-ARCHAEOLOGY-LICENSE.md)
- 6 处。匈牙利、波黑、白俄罗斯和荷兰公开城堡及宫址。[来源与许可](../src/archsearch/data/CONTINENTAL-EUROPE-PUBLIC-CASTLE-PROPERTIES-LICENSE.md)
- 8 处。海地、特立尼达和多巴哥、美属维尔京群岛及库拉索公开遗产。[来源与许可](../src/archsearch/data/CARIBBEAN-HAITI-TRINIDAD-VIRGIN-ISLANDS-CURACAO-PUBLIC-HERITAGE-LICENSE.md)
- 14 处。苗栗、南投、澎湖和花莲公开登记古迹。[来源与许可](../src/archsearch/data/TAIWAN-MIAOLI-HUALIEN-NANTOU-PENGHU-PUBLIC-MONUMENTS-LICENSE.md)
- 13 处。香港大屿山、西贡及周边评级历史建筑第三批。[来源与许可](../src/archsearch/data/HONG-KONG-LANTAU-SAI-KUNG-GRADED-HERITAGE-LICENSE.md)
- 1 处。科科斯群岛西岛澳航旧客舍。[来源与许可](../src/archsearch/data/COCOS-WEST-ISLAND-FORMER-QANTAS-HUTS-LICENSE.md)
- 2 处。凯尔盖朗墓地岛和风之圣母小教堂。[来源与许可](../src/archsearch/data/TAAF-KERGUELEN-CHAPEL-AND-CEMETERY-LANDSCAPE-LICENSE.md)
- 10 处。古巴、多米尼加与英属维尔京群岛具名历史遗产。[来源与许可](../src/archsearch/data/CARIBBEAN-CUBA-DOMINICAN-REPUBLIC-BRITISH-VIRGIN-HERITAGE-LICENSE.md)
- 15 处。亚美尼亚、格鲁吉亚和哈萨克斯坦公开考古与建筑遗产。[来源与许可](../src/archsearch/data/ARMENIA-GEORGIA-KAZAKHSTAN-PUBLIC-ARCHAEOLOGICAL-HERITAGE-LICENSE.md)
- 7 处。四川阆中和渠县汉阙及历史建筑。[来源与许可](../src/archsearch/data/CHINA-SICHUAN-LANGZHONG-AND-QUXIAN-PUBLIC-HERITAGE-LICENSE.md)
- 10 处。洪都拉斯、圭亚那、委内瑞拉和蒙特塞拉特历史遗产。[来源与许可](../src/archsearch/data/AMERICAS-HONDURAS-GUYANA-VENEZUELA-MONTSERRAT-PUBLIC-HERITAGE-LICENSE.md)
- 2 处。瑙鲁艾沃历史运动场和帕劳安加尔旧灯塔。[来源与许可](../src/archsearch/data/NAURU-PALAU-PUBLIC-HISTORIC-LANDMARKS-LICENSE.md)
- 4 处。南乔治亚四处历史捕鲸岸站。[来源与许可](../src/archsearch/data/SOUTH-GEORGIA-HISTORIC-WHALING-SHORE-STATIONS-LICENSE.md)
- 3 处。文莱公开记录的具名历史陵墓。[来源与许可](../src/archsearch/data/BRUNEI-NAMED-HISTORIC-MAUSOLEUM-PLACES-LICENSE.md)
- 4 处。科威特历史旧宅及尼日尔村落和公共遗产。[来源与许可](../src/archsearch/data/KUWAIT-NIGER-PUBLIC-HISTORIC-LANDMARKS-LICENSE.md)
- 8 处。江西九江、龙南及赣州公开历史遗址。[来源与许可](../src/archsearch/data/CHINA-JIANGXI-JIUJIANG-GANZHOU-PUBLIC-HERITAGE-LICENSE.md)
- 9 处。东加勒比、诺福克岛与科科斯群岛历史场所。[来源与许可](../src/archsearch/data/CARIBBEAN-NORFOLK-COCOS-PUBLIC-HISTORIC-PLACES-LICENSE.md)
- 6 处。斯里兰卡六处考古城堡及宗教遗址。[来源与许可](../src/archsearch/data/SRI-LANKA-PUBLIC-ARCHAEOLOGICAL-PLACES-LICENSE.md)
- 14 处。北京历史桥梁、建筑与考古场所。[来源与许可](../src/archsearch/data/CHINA-BEIJING-PUBLIC-ARCHAEOLOGY-AND-HISTORIC-PLACES-LICENSE.md)
- 7 处。图瓦卢和基里巴斯历史聚落及公共遗产。[来源与许可](../src/archsearch/data/TUVALU-KIRIBATI-LOW-COVERAGE-HISTORIC-LOCALITIES-LICENSE.md)
- 7 处。海南琼海、儋州及海口等公开历史场所。[来源与许可](../src/archsearch/data/CHINA-HAINAN-PUBLIC-HISTORIC-PLACES-LICENSE.md)
- 7 处。列支敦士登、摩纳哥及圣马力诺遗产场所。[来源与许可](../src/archsearch/data/LIECHTENSTEIN-MONACO-SAN-MARINO-HISTORIC-PLACES-LICENSE.md)
- 9 处。毛里求斯、塞内加尔与刚果（布）公开历史地点。[来源与许可](../src/archsearch/data/MAURITIUS-SENEGAL-CONGO-PUBLIC-HISTORIC-PLACES-LICENSE.md)
- 4 处。泽西历史防御建筑及水磨坊。[来源与许可](../src/archsearch/data/JERSEY-PUBLIC-FORTS-AND-WATERMILL-LICENSE.md)
- 9 处。爱沙尼亚国家登记城堡、塔楼和庄园主楼。[来源与许可](../src/archsearch/data/ESTONIA-PUBLIC-HISTORIC-REGISTER-LICENSE.md)
- 8 处。巴哈马与百慕大公共历史建筑和遗产景观。[来源与许可](../src/archsearch/data/BAHAMAS-BERMUDA-PUBLIC-HISTORIC-PLACES-LICENSE.md)
- 15 处。布隆迪、厄立特里亚与约旦考古和历史建筑。[来源与许可](../src/archsearch/data/BURUNDI-ERITREA-JORDAN-PUBLIC-HISTORIC-PLACES-LICENSE.md)
- 9 处。安徽宣城、安庆及亳州的具名文保遗址。[来源与许可](../src/archsearch/data/CHINA-ANHUI-XUANCHENG-ANQING-BOZHOU-HERITAGE-LICENSE.md)
- 9 处。牙买加公共历史建筑与危地马拉玛雅遗址。[来源与许可](../src/archsearch/data/JAMAICA-GUATEMALA-PUBLIC-HISTORIC-AND-MAYA-SITES-LICENSE.md)
- 6 处。斯瓦尔巴和扬马延的历史房屋、矿镇与海岸遗迹。[来源与许可](../src/archsearch/data/SVALBARD-JAN-MAYEN-PUBLIC-HERITAGE-LICENSE.md)
- 20 处。蒙古、巴基斯坦与菲律宾公共考古和历史地点。[来源与许可](../src/archsearch/data/MONGOLIA-PAKISTAN-PHILIPPINES-PUBLIC-HERITAGE-LICENSE.md)
- 9 处。巴拉圭历史铁路、教堂与公共建筑。[来源与许可](../src/archsearch/data/PARAGUAY-PUBLIC-RAILWAY-AND-TOWN-HERITAGE-LICENSE.md)
- 10 处。湖南永州、怀化和邵阳历史建筑与遗址。[来源与许可](../src/archsearch/data/CHINA-HUNAN-YONGZHOU-HUAIHUA-SHAOYANG-HERITAGE-LICENSE.md)
- 2 处。赫德岛历史湾岸与几内亚比绍博拉马教堂。[来源与许可](../src/archsearch/data/HEARD-ISLAND-GUINEA-BISSAU-LOW-COVERAGE-LICENSE.md)
- 7 处。开曼群岛、格林纳达及圣文森特历史地点。[来源与许可](../src/archsearch/data/CAYMAN-GRENADA-SAINT-VINCENT-ISLANDS-HERITAGE-LICENSE.md)
- 6 处。乌兹别克斯坦与叙利亚考古遗址和历史建筑。[来源与许可](../src/archsearch/data/UZBEKISTAN-SYRIA-PUBLIC-ARCHAEOLOGY-LICENSE.md)
- 12 处。赤道几内亚、几内亚比绍、斯威士兰、圣多美和普林西比及柬埔寨历史地点。[来源与许可](../src/archsearch/data/EQUATORIAL-GUINEA-BISSAU-ESWATINI-SAO-TOME-CAMBODIA-HERITAGE-LICENSE.md)
- 4 处。西撒哈拉四处有出版资料的历史建筑。[来源与许可](../src/archsearch/data/WESTERN-SAHARA-PUBLIC-ARCHITECTURAL-HERITAGE-LICENSE.md)
- 7 处。重庆黔江、石柱、丰都等地公共历史地点。[来源与许可](../src/archsearch/data/CHINA-CHONGQING-QIANJIANG-SHIZHU-FENGDU-HERITAGE-LICENSE.md)
- 10 处。苏里南与萨尔瓦多公共历史建筑。[来源与许可](../src/archsearch/data/SURINAME-EL-SALVADOR-HISTORIC-PUBLIC-BUILDINGS-LICENSE.md)
- 2 处。梵蒂冈凯旋大道古罗马墓地与圣伯多禄广场。[来源与许可](../src/archsearch/data/VATICAN-PUBLIC-ARCHAEOLOGY-AND-SQUARE-LICENSE.md)
- 14 处。乌兹别克斯坦和叙利亚具名考古与历史地标。[来源与许可](../src/archsearch/data/UZBEKISTAN-SYRIA-DOCUMENTED-HISTORICAL-LANDMARKS-LICENSE.md)
- 3 处。皮特凯恩与马绍尔群岛公共历史地点。[来源与许可](../src/archsearch/data/PITCAIRN-MARSHALL-PUBLIC-HISTORIC-PLACES-LICENSE.md)
- 11 处。黑龙江齐齐哈尔、依兰和绥芬河公共文保地点。[来源与许可](../src/archsearch/data/CHINA-HEILONGJIANG-QIQIHAR-YILAN-SUIFENHE-HERITAGE-LICENSE.md)
- 2 处。圣诞岛旧电影院与平城安国寺。[来源与许可](../src/archsearch/data/CHRISTMAS-ISLAND-PHYONGSONG-PUBLIC-HISTORY-LICENSE.md)
- 9 处。阿鲁巴历史公共建筑与工业遗产。[来源与许可](../src/archsearch/data/ARUBA-PUBLIC-HISTORICAL-CIVIC-SITES-LICENSE.md)
- 11 处。科特迪瓦、冈比亚与科威特公共历史地点。[来源与许可](../src/archsearch/data/COTE-DIVOIRE-GAMBIA-KUWAIT-PUBLIC-HISTORICAL-SITES-LICENSE.md)
- 9 处。圣诞岛与马耳他公共历史及考古地点。[来源与许可](../src/archsearch/data/CHRISTMAS-ISLAND-MALTA-PUBLIC-HISTORICAL-SITES-LICENSE.md)
- 13 处。吉林长春、龙井、吉林市及辉南公共历史地点。[来源与许可](../src/archsearch/data/CHINA-JILIN-CHANGCHUN-LONGJING-HISTORICAL-SITES-LICENSE.md)
- 7 处。中国澳门列编历史园林、寺庙与关闸拱门。[来源与许可](../src/archsearch/data/MACAO-PROTECTED-GARDENS-AND-TEMPLES-LICENSE.md)
- 6 处。福克兰群岛斯坦利公共建筑、纪念物与海事遗迹。[来源与许可](../src/archsearch/data/FALKLAND-PUBLIC-STANLEY-AND-MARITIME-HERITAGE-LICENSE.md)
- 6 处。马里巴马科有公报登记的公共纪念地。[来源与许可](../src/archsearch/data/MALI-BAMAKO-REGISTERED-PUBLIC-MEMORIALS-LICENSE.md)
- 6 处。英属维尔京群岛和瓦努阿图公共历史场所。[来源与许可](../src/archsearch/data/BRITISH-VIRGIN-ISLANDS-VANUATU-HISTORIC-LANDSCAPES-LICENSE.md)
- 8 处。比利时佛兰德尔登记历史建筑与考古地点。[来源与许可](../src/archsearch/data/BELGIUM-FLEMISH-HISTORIC-PROPERTIES-LICENSE.md)
- 9 处。中国宁夏与青海具名历史建筑和城墙遗存。[来源与许可](../src/archsearch/data/CHINA-NINGXIA-QINGHAI-PUBLIC-HISTORICAL-PLACES-LICENSE.md)
- 13 处。圣马力诺、摩纳哥与黑山历史公共地点。[来源与许可](../src/archsearch/data/SAN-MARINO-MONACO-MONTENEGRO-PUBLIC-HISTORICAL-SITES-LICENSE.md)
- 6 处。北马其顿与塞拉利昂考古和公共历史建筑。[来源与许可](../src/archsearch/data/NORTH-MACEDONIA-SIERRA-LEONE-PUBLIC-HISTORICAL-SITES-LICENSE.md)
- 5 处。库克群岛公共历史建筑与航空史地点。[来源与许可](../src/archsearch/data/COOK-ISLANDS-HISTORIC-TOWN-AND-AVIATION-SITES-LICENSE.md)
- 7 处。中国西藏文保建筑、遗址与传统盐业地点。[来源与许可](../src/archsearch/data/CHINA-TIBET-REGISTERED-PUBLIC-HISTORICAL-SITES-LICENSE.md)
- 8 处。摩尔多瓦具名城市历史建筑和修道院。[来源与许可](../src/archsearch/data/MOLDOVA-PUBLIC-HISTORICAL-PLACES-LICENSE.md)
- 8 处。乌拉圭官方历史建筑与遗址。[来源与许可](../src/archsearch/data/URUGUAY-REGISTERED-HISTORIC-PROPERTIES-LICENSE.md)
- 5 处。玻利维亚考古景观与历史建筑。[来源与许可](../src/archsearch/data/BOLIVIA-ARCHAEOLOGICAL-LANDSCAPES-AND-HISTORIC-BUILDINGS-LICENSE.md)
- 9 处。中国内蒙古多伦旧城文物点位。[来源与许可](../src/archsearch/data/CHINA-INNER-MONGOLIA-DUOLUN-REGISTERED-SITES-LICENSE.md)
- 7 处。多哥与乌干达公共历史建筑和景观。[来源与许可](../src/archsearch/data/TOGO-UGANDA-PUBLIC-HISTORICAL-SITES-LICENSE.md)
- 5 处。中国内蒙古磴口与乌海公开历史遗址。[来源与许可](../src/archsearch/data/CHINA-INNER-MONGOLIA-DENGKOU-WUHAI-PUBLIC-HERITAGE-LICENSE.md)
- 6 处。马来西亚历史堡垒与公开考古园区。[来源与许可](../src/archsearch/data/MALAYSIA-PUBLIC-FORTS-ARCHAEOLOGICAL-PARKS-LICENSE.md)
- 2 处。阿尔巴尼亚菲尼克和哈德里亚诺波利斯考古遗址。[来源与许可](../src/archsearch/data/ALBANIA-FINIQ-HADRIANOPOLIS-ARCHAEOLOGICAL-SITES-LICENSE.md)
- 4 处。阿根廷布宜诺斯艾利斯受保护历史建筑与地点。[来源与许可](../src/archsearch/data/ARGENTINA-BUENOS-AIRES-PROTECTED-HISTORICAL-SITES-LICENSE.md)

`global-v25` 依次追加已复核的公共文化点位。新坐标标为来源代表点。本轮优先覆盖基线中主图代表点较少的来源地区，并单独补充中国遗址。

- 补录中国大陆 11 个省级地区的 47 处公开考古遗址、历史建筑和文化场所。[来源与许可](../src/archsearch/data/CHINA-ARCHAEOLOGICAL-AND-HISTORIC-PLACES-LICENSE.md)
- 根据澳门文化局的不动产名录补录澳门半岛、氹仔和路环的 11 处遗址及历史建筑。[来源与许可](../src/archsearch/data/MACAO-IMMOVABLE-HERITAGE-PUBLIC-LICENSE.md)
- 补录非洲、美洲和欧洲 16 个低覆盖地区的 19 处考古遗址、历史地标和纪念地。[来源与许可](../src/archsearch/data/LOW-COVERAGE-HISTORIC-INVENTORIES-LICENSE.md)
- 补录中国内陆 9 个省级地区的 22 处考古与历史场所。[来源与许可](../src/archsearch/data/CHINA-INLAND-PUBLIC-HERITAGE-LICENSE.md)
- 补录亚洲、欧洲、美洲及大洋洲的 36 处低覆盖地区考古与公共文化遗址。[来源与许可](../src/archsearch/data/LOW-COVERAGE-HERITAGE-ARCHAEOLOGY-LICENSE.md)
- 补录中国 8 个省级地区的 33 处区域考古遗址和历史场所。[来源与许可](../src/archsearch/data/CHINA-REGIONAL-ARCHAEOLOGICAL-AND-HISTORIC-SITES-LICENSE.md)
- 补录 28 处低覆盖地区的具名公共文化遗址，涉及海岛、非洲及地中海。[来源与许可](../src/archsearch/data/LOW-COVERAGE-NAMED-CULTURAL-SITES-LICENSE.md)
- 补录中国 9 个省级地区的 26 处考古遗址与历史场所。[来源与许可](../src/archsearch/data/CHINA-ARCHAEOLOGY-PARKS-AND-HERITAGE-LICENSE.md)
- 补录亚洲、非洲、欧洲与美洲 33 处具名考古遗址和历史地点。[来源与许可](../src/archsearch/data/LOW-COVERAGE-EXCAVATED-AND-HISTORIC-PLACES-LICENSE.md)
- 补录河北、江苏、贵州、甘肃、云南、内蒙古、青海和新疆共 45 处考古遗址及历史场所。[来源与许可](../src/archsearch/data/CHINA-NORTHERN-AND-REGIONAL-HERITAGE-LICENSE.md)
- 补录香港 14 处评级历史建筑及公共遗址，采用官方库存代表点。[来源与许可](../src/archsearch/data/HONG-KONG-GRADED-HERITAGE-EXTENSION-LICENSE.md)
- 补录太平洋和非洲 5 个低覆盖地区的历史机场、公共建筑及遗址。[来源与许可](../src/archsearch/data/LOW-COVERAGE-PACIFIC-AND-ATLANTIC-HERITAGE-LICENSE.md)
- 补录青海、甘肃、宁夏、西藏、海南、黑龙江、吉林及辽宁的 36 处考古遗址和历史场所。[来源与许可](../src/archsearch/data/CHINA-PUBLIC-ARCHAEOLOGY-NORTHWEST-AND-OTHER-REGIONS-LICENSE.md)
- 补录台湾 iCulture 名录续批 50 处古迹，并记录历史建筑、遗址群及隧道的代表位置。[来源与许可](../src/archsearch/data/TAIWAN-LOCAL-MONUMENTS-SECOND-INTAKE-LICENSE.md)
- 为 16 个低覆盖来源地区补录 20 处遗址，包括北极采石场、旧采矿聚落、旧议会建筑及历史庙宇。[来源与许可](../src/archsearch/data/SPARSE-CULTURAL-SITES-ARCTIC-AND-REGIONAL-LICENSE.md)
- 补录澳门半岛、氹仔及路环的 23 处被评定不动产。[来源与许可](../src/archsearch/data/MACAO-IMMOVABLE-HERITAGE-SECOND-INTAKE-LICENSE.md)
- 为 7 个最低覆盖岛屿来源地区补录各一处经过核验的公共历史场所。[来源与许可](../src/archsearch/data/PRIORITY-ISLAND-HISTORIC-SITES-LICENSE.md)
- 补录欧亚与非洲 17 个低覆盖来源地区的 19 处历史场所和考古遗址。[来源与许可](../src/archsearch/data/SPARSE-HISTORIC-MONUMENTS-AND-CULTURAL-SITES-LICENSE.md)
- 补录中国 45 处地区文物、古城遗址和历史窑址，逐条记录遗产证据和代表点范围。[来源与许可](../src/archsearch/data/CHINA-REGIONAL-PROTECTED-ARCHAEOLOGY-LICENSE.md)
- 补录西非、加勒比与中美洲 7 处遗址和公共历史场所。[来源与许可](../src/archsearch/data/LOW-COVERAGE-TRANSBORDER-AND-PUBLIC-HERITAGE-LICENSE.md)
- 补录贵州、重庆、安徽、河南的 37 处考古遗址与文物点位。[来源与许可](../src/archsearch/data/CHINA-SOUTHWEST-ANHUI-AND-HENAN-HERITAGE-LICENSE.md)
- 补录香港 33 处评级庙宇和公共建筑，从发布的场所轮廓取代表点。[来源与许可](../src/archsearch/data/HONG-KONG-HISTORIC-TEMPLES-AND-CIVIC-BUILDINGS-LICENSE.md)
- 补录南亚、太平洋及加勒比 12 处遗址和历史场所。[来源与许可](../src/archsearch/data/LOW-COVERAGE-SOUTH-ASIAN-AND-ISLAND-ARCHAEOLOGY-LICENSE.md)
- 补录中国 6 个省级地区的 12 处公开考古遗址和历史建筑。[来源与许可](../src/archsearch/data/CHINA-PUBLIC-ARCHAEOLOGY-AND-HISTORIC-PROPERTIES-LICENSE.md)
- 补录台湾古迹开放目录第三批 39 处资料。[来源与许可](../src/archsearch/data/TAIWAN-LOCAL-MONUMENTS-THIRD-INTAKE-LICENSE.md)
- 补录欧洲、非洲、亚洲、加勒比及中美洲的 26 处遗址和历史建筑。[来源与许可](../src/archsearch/data/LOW-COVERAGE-SITE-ARCHAEOLOGY-AND-LANDMARKS-LICENSE.md)
- 补录台湾 6 处有公开考古或展示资料的遗址，逐条记录代表点的实际范围。[来源与许可](../src/archsearch/data/TAIWAN-PUBLIC-ARCHAEOLOGICAL-PRECINCTS-LICENSE.md)
- 补录西亚、欧洲、太平洋和加勒比 9 处文化遗产和历史场所。[来源与许可](../src/archsearch/data/LOW-COVERAGE-COASTAL-AND-BUILT-HERITAGE-LICENSE.md)
- 补录重庆、北京、天津和上海的 18 处考古遗址与历史建筑。[来源与许可](../src/archsearch/data/CHINA-LOWER-YANGTZE-BOHAI-AND-CHONGQING-HERITAGE-LICENSE.md)
- 根据公开文保登记补录台东的 7 处铁路、公共、工业与宗教建筑。[来源与许可](../src/archsearch/data/TAITUNG-REGISTERED-HISTORIC-BUILDINGS-LICENSE.md)
- 补录低覆盖地区 11 处历史聚落、岩画公园和登记建筑。[来源与许可](../src/archsearch/data/LOW-COVERAGE-LANDSCAPES-AND-LISTED-PREMISES-LICENSE.md)
- 补录浙江、山东、吉林、湖北和湖南的 27 处考古遗址与历史场所。[来源与许可](../src/archsearch/data/CHINA-EASTERN-AND-MIDDLE-YANGTZE-PUBLIC-HERITAGE-LICENSE.md)
- 补录太平洋、加勒比及中美洲 8 处公开历史地点与考古遗址。[来源与许可](../src/archsearch/data/LOW-COVERAGE-ISLAND-PUBLIC-HISTORY-AND-ARCHAEOLOGY-LICENSE.md)
- 补录非洲、东南亚、地中海与黎凡特 7 处具名公开遗产。[来源与许可](../src/archsearch/data/LOW-COVERAGE-AFRICAN-LEVANTINE-AND-URBAN-HERITAGE-LICENSE.md)
- 补录南美和加勒比 6 个低覆盖国家的 7 处遗址与历史场所。[来源与许可](../src/archsearch/data/LOW-COVERAGE-AMERICAS-ARCHAEOLOGICAL-AND-PUBLIC-HERITAGE-LICENSE.md)
- 补录中国帝陵、区域考古地点和文保建筑 28 处，区分联合登记的组成和实际点位。[来源与许可](../src/archsearch/data/CHINA-REGISTERED-MAUSOLEUMS-AND-REGIONAL-SITES-LICENSE.md)
- 补录低覆盖地区的岛屿与城镇遗产 7 处，记录盐田、指定建筑和其他保护对象范围。[来源与许可](../src/archsearch/data/LOW-COVERAGE-ISLAND-AND-TOWN-HERITAGE-LICENSE.md)
- 补录低覆盖非洲地区的历史聚落和设施 3 处。[来源与许可](../src/archsearch/data/LOW-COVERAGE-AFRICAN-SETTLEMENTS-AND-MONUMENTS-LICENSE.md)
- 补录低覆盖非洲和加勒比历史景观及考古遗址。[来源与许可](../src/archsearch/data/LOW-COVERAGE-AFRICAN-AND-CARIBBEAN-LANDSCAPES-LICENSE.md)
- 补录青海、甘肃、宁夏和海南 21 处登记文化点位，保留整分地点参照和城垣代表点角色。[来源与许可](../src/archsearch/data/CHINA-NORTHWEST-AND-HAINAN-ARCHAEOLOGICAL-HERITAGE-LICENSE.md)
- 补录澎湖、金门、马祖和宜兰 32 处开放登记古迹，保留联合登记、迁移及独立点位证据。[来源与许可](../src/archsearch/data/TAIWAN-ISLAND-AND-YILAN-REGISTERED-HERITAGE-LICENSE.md)
- 补录非洲、亚洲与美洲低覆盖地区 9 处文化遗址和历史建筑。[来源与许可](../src/archsearch/data/LOW-COVERAGE-AFRICAN-ASIAN-AND-AMERICAN-HERITAGE-LICENSE.md)
- 补录广西与福建 14 处文物遗址，区分原址展陈及多地点保护组。[来源与许可](../src/archsearch/data/CHINA-GUANGXI-AND-FUJIAN-REGISTERED-SITES-LICENSE.md)
- 补录西非和中部非洲 7 处历史地点及考古遗址。[来源与许可](../src/archsearch/data/LOW-COVERAGE-WEST-AND-CENTRAL-AFRICAN-HERITAGE-LICENSE.md)
- 补录萨赫勒、尼罗河与太平洋低覆盖地区的 7 处文化地点。[来源与许可](../src/archsearch/data/LOW-COVERAGE-SAHEL-NILE-AND-PACIFIC-HERITAGE-LICENSE.md)
- 补录海南、宁夏、广西、江西与福建 17 处历史遗址和登记建筑。[来源与许可](../src/archsearch/data/CHINA-NINGXIA-HAINAN-FUJIAN-JIANGXI-HERITAGE-LICENSE.md)
- 补录非洲、太平洋和加勒比等低覆盖地区的 15 处文化地点。[来源与许可](../src/archsearch/data/LOW-COVERAGE-AFRICAN-AND-ISLAND-HERITAGE-LICENSE.md)
- 补录云南低覆盖州县 18 处具名登记遗址，保留原址、组团和重建关系。[来源与许可](../src/archsearch/data/CHINA-YUNNAN-REGIONAL-REGISTERED-HERITAGE-LICENSE.md)
- 补录奥兰、牙买加、尼日利亚和荷属圣马丁 12 处历史地点。[来源与许可](../src/archsearch/data/LOW-COVERAGE-PARISHES-AND-HERITAGE-SITES-LICENSE.md)
- 补录加勒比和太平洋低覆盖岛屿 7 处历史地点。[来源与许可](../src/archsearch/data/LOW-COVERAGE-ISLAND-HISTORICAL-LOCALITIES-LICENSE.md)
- 补录吉林、青海和陕西 11 处登记遗址，保留公开地理中心和原址范围说明。[来源与许可](../src/archsearch/data/CHINA-JILIN-QINGHAI-SHAANXI-REGISTERED-HERITAGE-LICENSE.md)
- 补录台湾中南部 37 处登记遗址，按登记对象和物体实址核对。[来源与许可](../src/archsearch/data/TAIWAN-CENTRAL-AND-SOUTHERN-REGISTERED-HERITAGE-LICENSE.md)
- 补录科摩罗、安哥拉和不丹 3 处历史地点并保留位置精度。[来源与许可](../src/archsearch/data/COMOROS-ANGOLA-AND-BHUTAN-HISTORICAL-SITES-LICENSE.md)
- 补录青海、甘肃、宁夏与西藏 16 处登记遗址，保留成组遗产和采样扇区的定位范围。[来源与许可](../src/archsearch/data/CHINA-NORTHWEST-TIBETAN-REGISTERED-HERITAGE-LICENSE.md)
- 补录非洲六个低覆盖国家和地区 10 处历史地点。[来源与许可](../src/archsearch/data/AFRICA-ATLANTIC-LOW-COVERAGE-HISTORICAL-SITES-LICENSE.md)
- 补录加勒比海与太平洋 4 处历史地点，核对公开历史原址。[来源与许可](../src/archsearch/data/CARIBBEAN-AND-PACIFIC-LOW-COVERAGE-HISTORICAL-PLACES-LICENSE.md)
- 补录四川、重庆和贵州 7 处公开考古地点，区分各自遗址及展示设施。[来源与许可](../src/archsearch/data/CHINA-SOUTHWEST-ARCHAEOLOGICAL-RESEARCH-SITES-LICENSE.md)
- 补录新疆、内蒙古及贵州 10 处登记遗址，保留原址与修复说明。[来源与许可](../src/archsearch/data/CHINA-XINJIANG-INNER-MONGOLIA-GUIZHOU-REGISTERED-HERITAGE-LICENSE.md)
- 补录文昌和海口 3 处独立登记建筑和院落。[来源与许可](../src/archsearch/data/HAINAN-PUBLIC-REGISTERED-HERITAGE-LICENSE.md)
- 补录湖北 10 处公开考古地点，采用省政府公报及考古资料可复核的代表点。[来源与许可](../src/archsearch/data/HUBEI-PRE-AND-EARLY-HISTORIC-ARCHAEOLOGICAL-PLACES-LICENSE.md)
- 补录布隆迪、阿塞拜疆和厄立特里亚 4 处历史地点。[来源与许可](../src/archsearch/data/BURUNDI-AZERBAIJAN-AND-ERITREA-HISTORICAL-HERITAGE-LICENSE.md)
- 补录大西洋和加勒比岛屿 4 处公开登记历史地点。[来源与许可](../src/archsearch/data/ATLANTIC-AND-CARIBBEAN-ISLAND-REGISTERED-PLACES-LICENSE.md)
- 补录卢森堡与摩尔多瓦 10 处登记遗址，采用国家开放几何或独立考古地点。[来源与许可](../src/archsearch/data/LUXEMBOURG-AND-MOLDOVA-REGISTERED-HERITAGE-LICENSE.md)
- 补录约旦、阿曼、巴基斯坦、阿富汗、伊拉克、厄立特里亚、哈萨克斯坦、吉尔吉斯斯坦 10 处历史地点。[来源与许可](../src/archsearch/data/CENTRAL-ASIA-AND-OTHER-LOW-COVERAGE-HERITAGE-LICENSE.md)
- 补录基里巴斯、库克群岛、百慕大、蒙特塞拉特等 8 个低覆盖岛屿地区。[来源与许可](../src/archsearch/data/PACIFIC-AND-ATLANTIC-LOW-COVERAGE-HISTORICAL-SITES-LICENSE.md)
- 补录直布罗陀 6 处历史建筑，采用政府保护范围与开放具名建筑的共同位置。[来源与许可](../src/archsearch/data/GIBRALTAR-PUBLIC-REGISTERED-BUILDINGS-LICENSE.md)
- 补录坦桑尼亚、利比亚、叙利亚与几内亚 6 处，以历史建筑或古城整体尺度定位。[来源与许可](../src/archsearch/data/LOW-COVERAGE-AFRICAN-AND-SYRIAN-HISTORICAL-PLACES-LICENSE.md)
- 补录大西洋及加勒比海 8 处公共历史地点。[来源与许可](../src/archsearch/data/ATLANTIC-REGIONAL-HERITAGE-LOW-COVERAGE-LICENSE.md)
- 为基线仅有 9 个代表点的 10 个国家或地区补录 12 处考古遗址、历史建筑及公共史迹。维多利亚瀑布大桥保留两处来源地理关联，共用一条资料和一个代表点。[来源与许可](../src/archsearch/data/LOW-COVERAGE-ARCHAEOLOGY-AND-CIVIC-SITES-LICENSE.md)
- 补录台湾 iCulture 名录中的 40 处公开登记古迹，分布在 12 个来源县市或城市。[来源与许可](../src/archsearch/data/TAIWAN-ICULTURE-LOCAL-MONUMENTS-LICENSE.md)

- 补录美属本土外小岛的中途岛历史康乐区代表点。[来源与许可](../src/archsearch/data/SPARSE-MIDWAY-PUBLIC-HISTORY-LICENSE.md)
- 补录安圭拉历史礼拜堂与布韦岛历史海岸景观。[来源与许可](../src/archsearch/data/SPARSE-ISLAND-CHAPEL-AND-HISTORIC-SHORE-LICENSE.md)
- 补录 8 个低覆盖地区的历史城镇、景观和馆舍。[来源与许可](../src/archsearch/data/SPARSE-MARKET-TOWNS-AND-MUSEUMS-LICENSE.md)
- 补录 5 处考古公园、河岸文化景观和历史地标。[来源与许可](../src/archsearch/data/SPARSE-PARK-AND-RIVER-HERITAGE-LICENSE.md)
- 补录 7 个低覆盖地区的历史建筑与文化景观。[来源与许可](../src/archsearch/data/SPARSE-ARCHITECTURE-AND-LANDSCAPES-LICENSE.md)
- 补录 9 个低覆盖国家和地区的 10 处遗址与公共历史地标。[来源与许可](../src/archsearch/data/SPARSE-LANDMARKS-AND-CIVIC-HERITAGE-LICENSE.md)
- 补录 8 个低覆盖岛屿地区的 9 处公开遗产。[来源与许可](../src/archsearch/data/SPARSE-ISLAND-PUBLIC-HERITAGE-LICENSE.md)
- 补录 11 处低覆盖国家和地区的公开遗址及馆舍。[来源与许可](../src/archsearch/data/SPARSE-PUBLIC-REMAINS-AND-MUSEUMS-LICENSE.md)
- 八处低覆盖地区公开历史建筑与遗址。[来源与许可](../src/archsearch/data/SPARSE-HISTORIC-PUBLIC-BUILDINGS-AND-SITES-LICENSE.md)
- 十处低覆盖地区历史场址与公共遗产。[来源与许可](../src/archsearch/data/SPARSE-GLOBAL-HISTORIC-PRECINCTS-LICENSE.md)
- 七处太平洋和文莱公共历史地点。[来源与许可](../src/archsearch/data/SPARSE-PACIFIC-PUBLIC-CULTURAL-SITES-LICENSE.md)
- 十处低覆盖地区市民纪念地、博物馆和考古遗址。[来源与许可](../src/archsearch/data/SPARSE-CIVIC-MONUMENTS-AND-PUBLIC-HERITAGE-LICENSE.md)
- Verified historic public museums and archaeological locations in twelve low-coverage areas。[来源与许可](../src/archsearch/data/SPARSE-PUBLIC-MUSEUMS-AND-ARCHAEOLOGY-LICENSE.md)
- Verified historic cultural buildings, archaeological parks and historical settlements in six low-coverage areas。[来源与许可](../src/archsearch/data/SPARSE-HISTORIC-CULTURAL-FACILITIES-LICENSE.md)
- Verified historic civic sites, public landmarks and cultural landscapes in fifteen low-coverage areas。[来源与许可](../src/archsearch/data/SPARSE-COASTAL-CIVIC-HERITAGE-LICENSE.md)
- Verified historic public venues, settlements and cultural landscapes from ten low-coverage areas。[来源与许可](../src/archsearch/data/SPARSE-GLOBAL-PUBLIC-LANDMARKS-LICENSE.md)
- Verified historic public buildings, settlements and cultural landscapes in fifteen low-coverage African countries。[来源与许可](../src/archsearch/data/SPARSE-AFRICAN-PUBLIC-INVENTORIES-LICENSE.md)
- Verified island, Mediterranean and African historic sites from seven low-coverage areas。[来源与许可](../src/archsearch/data/SPARSE-ISLAND-MEDITERRANEAN-HERITAGE-LICENSE.md)
- Public historical sites in six African and five Eurasian seven-point regions。[来源与许可](../src/archsearch/data/SPARSE-AFRICAN-CENTRAL-EURASIAN-REGISTERS-LICENSE.md)
- Historic building and landscape records in six island and European territories。[来源与许可](../src/archsearch/data/SPARSE-ISLAND-HISTORIC-REGISTERS-LICENSE.md)
- Public archaeological landscapes and historic buildings in eleven seven-point regions。[来源与许可](../src/archsearch/data/SPARSE-ATLANTIC-EUROPE-PUBLIC-REGISTERS-LICENSE.md)
- 十个低覆盖国家和地区的公共遗产、历史建筑与考古景观。[来源与许可](../src/archsearch/data/SPARSE-PUBLIC-INSTITUTIONAL-SITE-REGISTERS-LICENSE.md)
- Public African heritage landmarks and four Heard Island historic landscapes。[来源与许可](../src/archsearch/data/SPARSE-AFRICAN-HEARD-HERITAGE-LICENSE.md)
- Public historical Caribbean sites and verified heritage landmarks on other low-coverage islands。[来源与许可](../src/archsearch/data/SPARSE-CARIBBEAN-ISLAND-PUBLIC-HERITAGE-LICENSE.md)
- Norfolk, Christmas Island, Mauritian and Chagos cultural heritage records。[来源与许可](../src/archsearch/data/SPARSE-INDIAN-PACIFIC-ISLAND-REGISTERS-LICENSE.md)
- 约旦、沙特阿拉伯及赞比亚低覆盖地区补录 7 处古迹和文化景观，保留官方档案、地理来源与独立审查。[来源与许可](../src/archsearch/data/SPARSE-ARABIAN-ZAMBIAN-HERITAGE-LICENSE.md)
- 九个太平洋低覆盖地区各补一处可追溯历史点位，保留公共名录与开放地图授权。[来源与许可](../src/archsearch/data/SPARSE-PACIFIC-PUBLIC-LANDSCAPES-LICENSE.md)
- 西撒哈拉、福克兰群岛和赫德岛补录 13 处历史聚落、考古景观与岸段，逐项核验正式资料。[来源与许可](../src/archsearch/data/SPARSE-SAHARAN-SOUTH-ATLANTIC-HERITAGE-LICENSE.md)
- 补录加勒比与帕尔米拉环礁 10 处历史建筑和文化景观，优先覆盖安圭拉及美国本土外小岛屿。[来源与许可](../src/archsearch/data/SPARSE-PUBLIC-ISLAND-HERITAGE-LICENSE.md)
- 补录卡塔尔、科威特、苏丹与法属南部领地考古遗址和历史景观 10 处，保留原始调查地理证据。[来源与许可](../src/archsearch/data/SPARSE-PUBLIC-ARCHAEOLOGICAL-LANDSCAPES-LICENSE.md)
- 太平洋低覆盖地区补录 5 处旧址、历史建筑与考古景观，核实官方历史依据和开放点位来源。[来源与许可](../src/archsearch/data/SPARSE-PACIFIC-HISTORIC-PLACES-LICENSE.md)
- 布韦岛补录独立核验的历史考察岸段和旧科研地点 3 处，保留原始报告与极地地名来源。[来源与许可](../src/archsearch/data/SPARSE-BOUVET-EXPEDITION-SITES-LICENSE.md)
- 南部与印度洋低覆盖地区补录 14 处历史岛屿、岸段和聚落景观，保留原始调查和登记来源。[来源与许可](../src/archsearch/data/SPARSE-SOUTHERN-INDIAN-LANDSCAPES-LICENSE.md)
- 大西洋、非洲和阿拉伯半岛低覆盖地区补录 9 处公开遗址，保留政府名录、原始档案与地理数据来源。[来源与许可](../src/archsearch/data/SPARSE-ATLANTIC-AFRICAN-ARABIAN-HERITAGE-LICENSE.md)
- 太平洋与印度洋低覆盖地区补录 4 处遗址，保留原始地理数据、历史来源与坐标复核信息。[来源与许可](../src/archsearch/data/SPARSE-PACIFIC-INDIAN-HERITAGE-LICENSE.md)
- 赫德岛、南乔治亚六处可核验历史岸段与考察遗产。[来源与许可](../src/archsearch/data/SPARSE-SOUTHERN-ISLAND-HERITAGE-LICENSE.md)
- 格罗德诺与利基萨历史教堂。[来源与许可](../src/archsearch/data/LOW-COVERAGE-HISTORIC-CHURCH-SITES-LICENSE.md)
- 低覆盖地区名录遗产与公共历史建筑。[来源与许可](../src/archsearch/data/LOW-COVERAGE-CATALOGUED-PUBLIC-HERITAGE-LICENSE.md)
- 低覆盖非洲地区历史聚落与建筑。[来源与许可](../src/archsearch/data/LOW-COVERAGE-AFRICAN-SETTLEMENTS-AND-BUILDINGS-LICENSE.md)
- 低覆盖岛屿地区的公共遗产与历史聚落。[来源与许可](../src/archsearch/data/LOW-COVERAGE-ISLAND-GARDENS-AND-PUBLIC-SITES-LICENSE.md)
- 低覆盖地区历史聚落、场所与公共构筑物。[来源与许可](../src/archsearch/data/LOW-COVERAGE-HISTORIC-COMMUNITIES-AND-STRUCTURES-LICENSE.md)
- 补充低覆盖国家和地区的公共文化遗产、历史构筑物和原址，共 11 处。[来源与许可](../src/archsearch/data/LOW-COVERAGE-CIVIC-AND-CULTURAL-HERITAGE-LICENSE.md)
- 补充奥兰、百慕大、巴哈马、斐济及其他低覆盖地区的历史建筑、聚落与文化场所，共 11 处。[来源与许可](../src/archsearch/data/LOW-COVERAGE-HERITAGE-BUILDINGS-AND-PLACES-LICENSE.md)
- 补足此前没有新增且只有 6 个代表点的伊拉克、北马其顿和叙利亚，并补充其他低覆盖地区的公共遗址和历史原址，共 15 处。[来源与许可](../src/archsearch/data/LOW-COVERAGE-PUBLIC-HERITAGE-SITES-LICENSE.md)
- 优先补充本轮尚少有新增且只有 6 个代表点的地区，共 18 处公开历史建筑、文化景观与考古场所。[来源与许可](../src/archsearch/data/LOW-COVERAGE-PUBLIC-HERITAGE-PRECINCTS-LICENSE.md)
- 补充瑙鲁、托克劳、荷属圣马丁等低覆盖地区有公开依据的历史聚落、建筑和文化景观，共 5 处。[来源与许可](../src/archsearch/data/LOW-COVERAGE-PLACES-AND-LANDSCAPES-PUBLIC-LICENSE.md)
- 新增 30 处低覆盖地区的公共建筑与历史景观，附遗产公告、调查及可核对的代表位置。[来源与许可](../src/archsearch/data/LOW-COVERAGE-PUBLIC-LANDSCAPES-LICENSE.md)
- 为布韦岛和赫德岛补充历史海岸代表点，并加入 18 处具名公共历史遗址，保留原始出处、位置尺度与许可。[来源与许可](../src/archsearch/data/LOW-COVERAGE-REMOTE-AND-CIVIC-PUBLIC-LICENSE.md)
- 补充太平洋岛屿、查戈斯群岛、非洲、西亚与中亚、加勒比和中美洲的 35 处公开遗址，保留独立核对的代表尺度、出处与许可。[来源与许可](../src/archsearch/data/LOW-COVERAGE-PUBLIC-PLACES-LICENSE.md)
- 低覆盖地区遗址与历史城镇补充包收录 30 处，为最后仍有 4 个代表点的四个来源地区补录新址，同时加入古堡、组团建筑和考古景观。[来源与许可](../src/archsearch/data/LOW-COVERAGE-REGIONAL-SITES-PUBLIC-LICENSE.md)
- 低覆盖地区地方文化补充包收录 44 处，涵盖城镇、宗教建筑、考古遗址、传统生产景观及海岛历史地点。[来源与许可](../src/archsearch/data/LOW-COVERAGE-LOCAL-CULTURE-PUBLIC-LICENSE.md)
- 低覆盖地区考古与历史遗产补充包收录 41 处，以原先仅有 3 至 4 个代表点的地区为主，覆盖罗马庄园、矿业建筑、航海和考古遗址。[来源与许可](../src/archsearch/data/LOW-COVERAGE-REGIONAL-HERITAGE-PUBLIC-LICENSE.md)
- 海岛和历史文化景观补充包收录 19 处，为仍只有 3 个代表点的七个来源地区各增加一处，覆盖宗教建筑、历史聚落、军营和文化景观。[来源与许可](../src/archsearch/data/LOW-COVERAGE-ISLANDS-AND-LANDSCAPES-PUBLIC-LICENSE.md)
- 全球低覆盖地区续补历史场所 42 条。[来源与许可](../src/archsearch/data/LOW-COVERAGE-GLOBAL-FOLLOWUP-PUBLIC-LICENSE.md)
- 欧洲低覆盖地区和朝鲜半岛历史遗址 27 条。[来源与许可](../src/archsearch/data/LOW-COVERAGE-EUROPE-AND-KOREA-PUBLIC-LICENSE.md)
- 大西洋、非洲和太平洋低覆盖地区史迹 33 条。[来源与许可](../src/archsearch/data/LOW-COVERAGE-ATLANTIC-AFRICA-PACIFIC-PUBLIC-LICENSE.md)
- 赫德岛、查戈斯群岛及其他低覆盖岛屿、非洲和加勒比史迹 22 条。[来源与许可](../src/archsearch/data/LOW-COVERAGE-ISLANDS-AND-HERITAGE-PUBLIC-LICENSE.md)
- 优先补录的全球低覆盖地区文化遗址 43 条。[来源与许可](../src/archsearch/data/LOW-COVERAGE-GLOBAL-PRIORITY-PUBLIC-LICENSE.md)
- 爱尔兰国家古迹署目录 90 条。 [来源与许可](../src/archsearch/data/IRELAND-NMS-LICENSE.md)
- 西班牙安达卢西亚 DERA／RECA 点图层 23 条。 [来源与许可](../src/archsearch/data/ANDALUCIA-RECA-LICENSE.md)
- 台湾 iCulture 公开国定古迹 54 条。 [来源与许可](../src/archsearch/data/TAIWAN-ICULTURE-LICENSE.md)
- 墨西哥 SIC 与 INAH 对照的公开考古遗址 124 条。 [来源与许可](../src/archsearch/data/MEXICO-SIC-LICENSE.md)
- 芬兰文物局 VARK 公共遗址 11 条。 [来源与许可](../src/archsearch/data/FINLAND-VARK-LICENSE.md)
- 威尔士政府 Cadw 公共古迹 111 条。 [来源与许可](../src/archsearch/data/WALES-CADW-LICENSE.md)
- 泰国美术厅与旅游局名录对照的公开古迹 17 条。 [来源与许可](../src/archsearch/data/THAILAND-FAD-LICENSE.md)
- 南非及肯尼亚公共文化点位 8 条。 [来源与许可](../src/archsearch/data/AFRICA-VISIT-LICENSE.md)
- 苏格兰历史环境局 Properties in Care 点位 31 条。 [来源与许可](../src/archsearch/data/SCOTLAND-HES-LICENSE.md)
- 波多黎各及美属维尔京群岛公共点位 7 条。 [来源与许可](../src/archsearch/data/CARIBBEAN-NRHP-LICENSE.md)
- 秘鲁文化部公开文化点位 9 条。 [来源与许可](../src/archsearch/data/PERU-PUBLIC-LICENSE.md)
- 印度考古调查局公开文化点位 46 条。 [来源与许可](../src/archsearch/data/INDIA-ASI-LICENSE.md)
- 斯里兰卡旅游发展局公开文化点位 4 条。 [来源与许可](../src/archsearch/data/SRI-LANKA-PUBLIC-LICENSE.md)
- 孟加拉国、尼泊尔及巴基斯坦公共文化点位 13 条。 [来源与许可](../src/archsearch/data/SOUTH-ASIA-PUBLIC-LICENSE.md)
- 哥斯达黎加、巴拿马及哥伦比亚公共文化点位 9 条。 [来源与许可](../src/archsearch/data/CENTRAL-AMERICA-PUBLIC-LICENSE.md)
- 智利及阿根廷公共文化点位 8 条。 [来源与许可](../src/archsearch/data/SOUTHERN-PUBLIC-LICENSE.md)
- 新西兰公共文化点位 25 条。 [来源与许可](../src/archsearch/data/NEW-ZEALAND-PUBLIC-LICENSE.md)
- 埃及旅游与文物部名录 19 条。 [来源与许可](../src/archsearch/data/EGYPT-PUBLIC-LICENSE.md)
- 越南与柬埔寨公共文化点位 28 条。 [来源与许可](../src/archsearch/data/SOUTHEAST-PUBLIC-LICENSE.md)
- 加勒比 11 个独立国家公共文化点位 28 条。 [来源与许可](../src/archsearch/data/CARIBBEAN-ISLANDS-LICENSE.md)
- 突尼斯遗产主管部门公共考古点位 8 条。 [来源与许可](../src/archsearch/data/TUNISIA-PUBLIC-LICENSE.md)
- 摩洛哥文化与遗产机构公共点位 8 条。 [来源与许可](../src/archsearch/data/MOROCCO-PUBLIC-LICENSE.md)
- 伯利兹、危地马拉、洪都拉斯与萨尔瓦多公共点位 25 条。 [来源与许可](../src/archsearch/data/NORTH-CENTRAL-PUBLIC-LICENSE.md)
- 汤加、萨摩亚、斐济与瓦努阿图公共文化点位 8 条。 [来源与许可](../src/archsearch/data/PACIFIC-ISLANDS-PUBLIC-LICENSE.md)
- 坦桑尼亚及乌干达公共文化点位 13 条。 [来源与许可](../src/archsearch/data/EAST-AFRICA-PUBLIC-LICENSE.md)
- 肯尼亚国家博物馆公开文化点位 6 条。 [来源与许可](../src/archsearch/data/KENYA-PUBLIC-LICENSE.md)
- 乌拉圭及巴拉圭公共文化点位 16 条。 [来源与许可](../src/archsearch/data/RIVER-PLATE-PUBLIC-LICENSE.md)
- 哈萨克斯坦及乌兹别克斯坦公共考古点位 11 条。 [来源与许可](../src/archsearch/data/CENTRAL-ASIA-PUBLIC-LICENSE.md)
- 英格兰国家遗产名录与 English Heritage 对照的公共点位 29 条。 [来源与许可](../src/archsearch/data/ENGLAND-NHLE-LICENSE.md)
- 厄瓜多尔、玻利维亚、巴西及圭亚那公共文化点位 11 条。 [来源与许可](../src/archsearch/data/CENTRAL-SOUTH-PUBLIC-LICENSE.md)
- 挪威国家遗产登记对照的公共文化点位 8 条。 [来源与许可](../src/archsearch/data/NORWAY-ASKELADDEN-LICENSE.md)
- 日本公共聚落、古坟群及历史城址 20 条。 [来源与许可](../src/archsearch/data/JAPAN-PUBLIC-LICENSE.md)
- 纳米比亚、博茨瓦纳、津巴布韦及赞比亚公共文化点位 10 条。 [来源与许可](../src/archsearch/data/SOUTHERN-AFRICA-PUBLIC-LICENSE.md)
- 印度尼西亚爪哇以外的公共文化点位 19 条。 [来源与许可](../src/archsearch/data/INDONESIA-ISLANDS-PUBLIC-LICENSE.md)
- 吉尔吉斯斯坦、塔吉克斯坦公共文化点位 8 条。 [来源与许可](../src/archsearch/data/KYRGYZ-TAJIK-PUBLIC-LICENSE.md)
- 北爱尔兰社区事务部 DfC 国家管理公共文化点位 60 条。 [来源与许可](../src/archsearch/data/NORTHERN-IRELAND-DFC-LICENSE.md)
- 塞内加尔、贝宁及多哥公共文化点位 13 条。 [来源与许可](../src/archsearch/data/FRANCOPHONE-WEST-PUBLIC-LICENSE.md)
- 加纳及尼日利亚公共文化点位 10 条。 [来源与许可](../src/archsearch/data/GHANA-NIGERIA-PUBLIC-LICENSE.md)
- 菲律宾及马来西亚砂拉越、沙巴公共文化点位 21 条。 [来源与许可](../src/archsearch/data/PH-EAST-MY-PUBLIC-LICENSE.md)
- 爱沙尼亚及拉脱维亚公共文化点位 25 条。 [来源与许可](../src/archsearch/data/BALTIC-PUBLIC-LICENSE.md)
- 阿尔巴尼亚及北马其顿公共文化点位 17 条。 [来源与许可](../src/archsearch/data/BALKAN-PUBLIC-LICENSE.md)
- 阿曼、巴林及卡塔尔公共文化点位 11 条。 [来源与许可](../src/archsearch/data/GULF-PUBLIC-LICENSE.md)
- 格鲁吉亚及亚美尼亚公共文化点位 20 条。 [来源与许可](../src/archsearch/data/CAUCASUS-PUBLIC-LICENSE.md)
- 立陶宛公共文化点位 12 条。 [来源与许可](../src/archsearch/data/LITHUANIA-PUBLIC-LICENSE.md)
- 丹麦公共文化点位 14 条。 [来源与许可](../src/archsearch/data/DENMARK-PUBLIC-LICENSE.md)
- 蒙古公共文化点位 8 条。 [来源与许可](../src/archsearch/data/MONGOLIA-PUBLIC-LICENSE.md)
- 葡萄牙公共考古点位 17 条。 [来源与许可](../src/archsearch/data/PORTUGAL-PUBLIC-LICENSE.md)
- 摩尔多瓦及罗马尼亚公共文化点位 20 条。 [来源与许可](../src/archsearch/data/DANUBE-PUBLIC-LICENSE.md)
- 太平洋、加勒比及大西洋岛国与地区公共文化点位 11 条。 [来源与许可](../src/archsearch/data/ISLANDS-SECOND-PUBLIC-LICENSE.md)
- 韩国江原公共文化点位 21 条。 [来源与许可](../src/archsearch/data/KOREA-GANGWON-PUBLIC-LICENSE.md)
- 保加利亚与塞尔维亚公共文化点位 19 条。 [来源与许可](../src/archsearch/data/BULGARIA-SERBIA-PUBLIC-LICENSE.md)
- 卢旺达公共文化点位 4 条。 [来源与许可](../src/archsearch/data/RWANDA-PUBLIC-LICENSE.md)
- 老挝与不丹公共文化点位 15 条。 [来源与许可](../src/archsearch/data/LAOS-BHUTAN-PUBLIC-LICENSE.md)
- 阿尔及利亚公共文化点位 5 条。 [来源与许可](../src/archsearch/data/ALGERIA-PUBLIC-LICENSE.md)
- 瑞典公共文化点位 28 条。 [来源与许可](../src/archsearch/data/SWEDEN-PUBLIC-LICENSE.md)
- 波兰公共文化点位 20 条。 [来源与许可](../src/archsearch/data/POLAND-PUBLIC-LICENSE.md)
- 佛得角、喀麦隆公共文化点位各 4 条。 [来源与许可](../src/archsearch/data/CABO-CAMEROON-PUBLIC-LICENSE.md)
- 哥伦比亚公共文化点位 5 条，委内瑞拉 4 条。 [来源与许可](../src/archsearch/data/COLOMBIA-VENEZUELA-PUBLIC-LICENSE.md)
- 中国考古遗址公园公开点位 6 条。 [来源与许可](../src/archsearch/data/CHINA-ARCHPARKS-PUBLIC-LICENSE.md)
- 安纳托利亚中东部公共文化点位 13 条。 [来源与许可](../src/archsearch/data/ANATOLIA-INLAND-PUBLIC-LICENSE.md)
- 莫桑比克公共文化点位 3 条，安哥拉 5 条。 [来源与许可](../src/archsearch/data/MOZAMBIQUE-ANGOLA-PUBLIC-LICENSE.md)
- 捷克公共文化点位 28 条。 [来源与许可](../src/archsearch/data/CZECH-PUBLIC-LICENSE.md)
- 塞拉利昂公共文化点位 2 条，利比里亚 1 条，冈比亚和塞内加尔各 3 条。 [来源与许可](../src/archsearch/data/WEST-AFRICAN-COASTAL-PUBLIC-LICENSE.md)
- 河姆渡、钓鱼城、遵义会址及什邡堂邛窑公开点位 4 条。 [来源与许可](../src/archsearch/data/CHINA-REGIONAL-PUBLIC-LICENSE.md)
- 玻利维亚公共文化点位 4 条，阿根廷 6 条。 [来源与许可](../src/archsearch/data/BOLIVIA-ARGENTINA-PUBLIC-LICENSE.md)
- 澳大利亚北领地公共文化点位 9 条，西澳 8 条。 [来源与许可](../src/archsearch/data/AUSTRALIA-NT-WA-PUBLIC-LICENSE.md)
- 萨赫勒公共文化点位 3 条，分布于毛里塔尼亚和马里。 [来源与许可](../src/archsearch/data/SAHEL-PUBLIC-LICENSE.md)
- 东喜马拉雅及邻近区域公共文化点位 8 条，分布于不丹和印度。 [来源与许可](../src/archsearch/data/EAST-HIMALAYA-PUBLIC-LICENSE.md)
- 印度洋公共文化点位 8 条，分布于毛里求斯、塞舌尔、马达加斯加和马尔代夫。 [来源与许可](../src/archsearch/data/INDIAN-OCEAN-PUBLIC-LICENSE.md)
- 美国西南部公共考古点位 14 条，分布于亚利桑那、新墨西哥、科罗拉多和犹他。 [来源与许可](../src/archsearch/data/US-SOUTHWEST-PUBLIC-LICENSE.md)
- 澳大利亚南澳、新南威尔士、昆士兰、维多利亚、塔斯马尼亚及首都领地公共文化点位 23 条。 [来源与许可](../src/archsearch/data/AUSTRALIA-STATES-PUBLIC-LICENSE.md)
- 阿塞拜疆公共文化点位 5 条，覆盖巴库、占贾和纳希切万。 [来源与许可](../src/archsearch/data/AZERBAIJAN-PUBLIC-LICENSE.md)
- 阿鲁巴和库拉索公共文化点位 3 条。 [来源与许可](../src/archsearch/data/ARUBA-CURACAO-PUBLIC-LICENSE.md)
- 斯洛伐克公共文化点位 9 条，奥地利 5 条。 [来源与许可](../src/archsearch/data/SLOVAKIA-AUSTRIA-PUBLIC-LICENSE.md)
- 苏里南公共文化点位 1 条，厄瓜多尔 2 条。 [来源与许可](../src/archsearch/data/NORTHERN-SOUTH-AMERICA-PUBLIC-LICENSE.md)
- 北大西洋公共文化点位 3 条，分布于法罗群岛、格陵兰和冰岛。 [来源与许可](../src/archsearch/data/NORTH-ATLANTIC-PUBLIC-LICENSE.md)
- 斯里兰卡内陆公共考古点位 2 条。 [来源与许可](../src/archsearch/data/SRI-LANKA-INLAND-PUBLIC-LICENSE.md)
- 低覆盖岛屿公共文化点位 12 条，分布于圣赫勒拿岛、诺福克岛、新喀里多尼亚、瑙鲁和法属波利尼西亚。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-ISLANDS-PUBLIC-LICENSE.md)
- 印度洋及太平洋低覆盖地区文化点位 12 条，分布于科科斯（基林）群岛、圣诞岛、瓦利斯和富图纳、基里巴斯、所罗门群岛、库克群岛和巴布亚新几内亚。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-INDOPACIFIC-PUBLIC-LICENSE.md)
- 加勒比低覆盖地区公共文化点位 5 条，分布于特克斯和凯科斯群岛、圣尤斯特歇斯岛和荷属圣马丁。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-CARIBBEAN-PUBLIC-LICENSE.md)
- 非洲低覆盖地区和阿森松岛公共文化点位 8 条。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-AFRICA-PUBLIC-LICENSE.md)
- 香港已评级历史地点新增 12 个公开代表点。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-HONG-KONG-PUBLIC-LICENSE.md)
- 太平洋低覆盖地区文化地点新增 8 条，含皮特凯恩和托克劳首个代表点。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-PACIFIC-HERITAGE-PUBLIC-LICENSE.md)
- 马恩岛、泽西岛和根西岛新增 9 处来源点。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-CROWN-ISLANDS-PUBLIC-LICENSE.md)
- 奥兰群岛、直布罗陀和斯瓦尔巴新增 11 处来源点。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-NORTHERN-SITES-PUBLIC-LICENSE.md)
- 非洲低覆盖地区续补13处，包含科考遗址、原址博物馆和纪念地。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-AFRICA-FOLLOWUP-PUBLIC-LICENSE.md)
- 太平洋低覆盖地区续补6处，保留两地同名瓦伊图普教堂的独立身份。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-PACIFIC-FOLLOWUP-PUBLIC-LICENSE.md)
- 大西洋与东南亚低覆盖地区补充8处，新增两个来源地理标签。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-ATLANTIC-ASIA-PUBLIC-LICENSE.md)
- 欧洲四个低覆盖小国补充14处历史建筑、原址博物馆和城堡遗址。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-EUROPE-MICROSTATES-PUBLIC-LICENSE.md)
- 非洲及南大西洋续补5处原址和公开外观，记录可核对的参访条件。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-AFRICA-ORIGINAL-SITES-PUBLIC-LICENSE.md)
- 法罗群岛、格陵兰和库拉索补充12处历史建筑和原址文化景点。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-FAROE-GREENLAND-CURACAO-PUBLIC-LICENSE.md)
- 卡塔尔与阿联酋补充7处，覆盖历史市场、宅邸、堡区和具名岛屿。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-GULF-PUBLIC-LICENSE.md)
- 新纳入两个美国本土外小岛屿历史档案点、两处太平洋历史聚落及尼日尔原址博物馆园区。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-ISLAND-ARCHIVES-SAHEL-PUBLIC-LICENSE.md)
- 收录安圭拉首个目录点位，及加勒比、卢森堡和科威特共8处。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-ATLANTIC-LUX-GULF-PUBLIC-LICENSE.md)
- 补充蒙特塞拉特、英属维尔京群岛和法属南部领地的首批4个历史代表点。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-REMOTE-LANDMARKS-PUBLIC-LICENSE.md)
- 补充非洲低覆盖地区6处历史建筑与具名聚落，包括科摩罗纽姆巴朱。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-AFRICAN-REGIONAL-PUBLIC-LICENSE.md)
- 补充澳门氹仔和路环6处原址文化地点，并增加澳门来源地理标签。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-MACAO-PUBLIC-LICENSE.md)
- 补充海地雅克堡、西撒哈拉原教堂和一处南大西洋历史灯塔。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-RARE-HERITAGE-PUBLIC-LICENSE.md)
- 为安圭拉、蒙特塞拉特、英属维尔京群岛和南乔治亚补充各自第二处历史点位。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-ATLANTIC-ISLAND-FOLLOWUP-PUBLIC-LICENSE.md)
- 补充帕劳、图瓦卢、莱索托和乍得的5个原址点位，注明公开访客定位。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-PACIFIC-AFRICA-SITES-PUBLIC-LICENSE.md)
- 补充赤道几内亚、几内亚比绍和加蓬的历史农庄、纪念物和原址博物馆。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-AFRICA-SMALL-COUNTRIES-PUBLIC-LICENSE.md)
- 补充格林纳达、圣文森特和格林纳丁斯、阿鲁巴、马尔代夫和海地的历史原址。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-CARIBBEAN-MALDIVES-PUBLIC-LICENSE.md)
- 补充冰岛原址草皮农舍和历史泉池、吉布提历史港城及斯威士兰原址博物馆。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-ICELAND-DJIBOUTI-ESWATINI-PUBLIC-LICENSE.md)
- 补充非洲低覆盖地区古堡、旧城区、公共纪念物和马尔代夫历史清真寺。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-AFRICA-MALDIVES-PUBLIC-LICENSE.md)
- 补充赫德岛旧考察站历史档案、根西三处史前古迹和霍尼亚拉纪念雕塑的历史位置。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-SUBANTARCTIC-GUERNSEY-SALOMONS-PUBLIC-LICENSE.md)
- 补充查戈斯旧聚落、低覆盖群岛的历史建筑和村落、圣马力诺两处历史教堂及多米尼克罗索座堂。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-ISLANDS-SAN-MARINO-DOMINICA-PUBLIC-LICENSE.md)
- 补充皮特凯恩、圣诞岛、利比里亚和南苏丹的独立历史原址。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-PITCAIRN-CHRISTMAS-LIBERIA-SUDAN-PUBLIC-LICENSE.md)
- 补充诺福克岛纪念碑、马里戈旧监狱、文莱原址清真寺与维拉港历史公园。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-NORFOLK-BRUNEI-VANUATU-SAINT-MARTIN-PUBLIC-LICENSE.md)
- 补充班吉历史博物馆、安圭拉旧法院和法属圣马丁两处独立历史原址，附适用许可。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-CENTRAL-AFRICA-CARIBBEAN-FOLLOWUP-PUBLIC-LICENSE.md)
- 为布韦岛补充档案可证的两处历史考察物资站位置及来源。 [来源与许可](../src/archsearch/data/LOW-COVERAGE-BOUVET-ARCHIVE-PUBLIC-LICENSE.md)

需要重建时使用仓库中的冻结复核文件。准备语义索引时可复用本地 E5 模型。

```powershell
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort ireland_nms
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort andalucia_reca
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort taiwan_iculture
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort mexico_sic
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort finland_vark
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort wales_cadw
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort thailand_fad
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort africa_visit
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort scotland_hes
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort caribbean_nrhp
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort peru_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort india_asi
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort india_asi_next
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sri_lanka_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort south_asia_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort central_america_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort southern_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort new_zealand_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort egypt_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort southeast_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort caribbean_islands_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort tunisia_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort morocco_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort north_central_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort pacific_islands_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort east_africa_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort kenya_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort river_plate_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort central_asia_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort england_nhle
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort central_south_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort norway_askeladden
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort japan_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort southern_africa_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort indonesia_islands_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort kyrgyz_tajik_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort northern_ireland_dfc
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort francophone_west_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort ghana_nigeria_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort ph_east_my_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_islands_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_indopacific_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_caribbean_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_africa_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_hong_kong_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_pacific_heritage_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_crown_islands_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_northern_sites_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_africa_followup_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_pacific_followup_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_atlantic_asia_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_europe_microstates_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_africa_original_sites_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_faroe_greenland_curacao_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_gulf_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_island_archives_sahel_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_atlantic_lux_gulf_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_remote_landmarks_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_african_regional_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_macao_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_rare_heritage_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_atlantic_island_followup_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_pacific_africa_sites_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_africa_small_countries_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_caribbean_maldives_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_iceland_djibouti_eswatini_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_africa_maldives_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_subantarctic_guernsey_salomons_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_islands_san_marino_dominica_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_pitcairn_christmas_liberia_sudan_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_norfolk_brunei_vanuatu_saint_martin_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_central_africa_caribbean_followup_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_bouvet_archive_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_global_priority_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_islands_and_heritage_public
uv run --no-sync python -X utf8 -m archsearch.subdivisions --rebuild
uv run --no-sync archsearch prepare
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_atlantic_africa_pacific_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_europe_and_korea_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_global_followup_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_islands_and_landscapes_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_regional_heritage_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_local_culture_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_regional_sites_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_public_places
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_remote_and_civic_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_public_landscapes
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_places_and_landscapes_public
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_public_heritage_precincts
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_public_heritage_sites
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_heritage_buildings_and_places
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_civic_and_cultural_heritage
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_historic_communities_and_structures
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_island_gardens_and_public_sites
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_african_settlements_and_buildings
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_catalogued_public_heritage
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_historic_church_sites
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_southern_island_heritage
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_pacific_indian_heritage
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_atlantic_african_arabian_heritage
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_southern_indian_landscapes
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_bouvet_expedition_sites
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_pacific_historic_places
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_public_archaeological_landscapes
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_public_island_heritage
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_saharan_south_atlantic_heritage
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_pacific_public_landscapes
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_arabian_zambian_heritage
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_indian_pacific_island_registers
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_caribbean_island_public_heritage
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_african_heard_heritage
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_public_institutional_site_registers
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_atlantic_europe_public_registers
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_island_historic_registers
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_african_central_eurasian_registers
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_island_mediterranean_heritage
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_african_public_inventories
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_global_public_landmarks
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_coastal_civic_heritage
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_historic_cultural_facilities
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_public_museums_and_archaeology
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_civic_monuments_and_public_heritage
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_pacific_public_cultural_sites
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_global_historic_precincts
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_historic_public_buildings_and_sites
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_public_remains_and_museums
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_island_public_heritage
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_landmarks_and_civic_heritage
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_architecture_and_landscapes
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_park_and_river_heritage
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_market_towns_and_museums
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_island_chapel_and_historic_shore
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort sparse_midway_public_history
```

代表点不是实测发掘坐标，来源地区不是历史主权判断。断代和定位缺失继续保留未知；未经确认的人工相关性标注不得变成评测指标。各批来源范围、历史计数和许可分别保留，历史截图不代表当前总数。

<a id="usage"></a>

## 地图与浏览使用

首页（`/`）使用本地图片和纯 CSS 动效。点击图版下方的左右箭头，或按 `Tab` 聚焦后使用方向键，可切换罗马历史中心、敦煌莫高窟、马丘比丘。点击地名进入工作台。图版为 AI 示意插画，坐标为相应的名录代表点。罗马图版展示斗兽场，链接和坐标对应罗马历史中心整体。

工作台（`#workbench`）、双图对照（`#compare`）与遗址档案（`#evidence`）均配有实景图。点击图片放大，在窄屏中可滑动查看，按 `Esc` 或点击关闭按钮返回。可从精选遗址（`#places`）打开地点，也可以到使用说明（`#reference`）展开各章，查阅资料范围、来源及许可。按页尾的“回到顶部”返回首屏。

### 阅读结果与证据

检索工作台（`/explore`）内置 11 项中文示例：`港口遗址`、`罗马浴场`、`乡村别墅`、`古代剧场`、`佛教石窟`、`莎士比亚墓`、`工业遗产`、`南美考古`、`李鄭屋漢墓`、`新加坡古迹`、`巴西文化遗址`。这些示例用于快速体验跨语种语义发现与双图对照，不代表总体检索效果；原固定 20 对双语问题及各批次独立诊断查询继续保留于离线评测，全部未确认人工相关性标注。

结果栏顶部的中文概要区（`.result-overview`）以中文说明与 2×2 元信息网格展示本次查询、检索方式、候选范围、耗时与语料版本；开启 LLM 增强时，模型名称、增强耗时、RRF 融合说明及可展开的“查看本次实际检索查询”列表统一合并在该概要区内（不再渲染独立提示框）。改写输入或请求失败后，旧结果仍与原来的查询上下文对应；不同查询的语义或 RRF 分数均不是相关概率，不能直接跨查询数值比较。

目录式描述优先展示可用的原始补充记录，并注明原文来源；`Untitled` 显示为“未命名地点 · #编号”，详情继续保留来源标题。空补充字段和字面值 `None` / `null` 明确标为未提供，不生成中文历史摘要，也不改变规范化语料及索引文本。

原 500 条详情保留入选所需的 `roman` 分期依据，其他时期关联可在遗址档案中查阅。起止年份属于整条名称或位置记录，可能跨越多个时期，不能当作单个分期的边界或遗址建造年代。负年显示为公元前，正年显示为公元；缺失值和 0 保持明确的来源状态。`confidence` 与 `association_certainty` 提供中文释义并保留原值，推断类注明“无同时代证据”，依据[官方置信词表](https://pleiades.stoa.org/vocabularies/attestation-confidence)；`precise` / `rough` 遵循[官方GIS字段定义](https://atlantides.org/downloads/pleiades/gis/)，不承诺米级误差或发掘坐标，概略代表点可能只是一个范围的中心。新增全球资料另外展示权威出处、Wikidata 身份与代表点来源。

“原文字词匹配字段”仅说明词面重叠，不解释语义模型的排序依据。首页 `#reference` 的三个独立章节完整说明发现、阅读、核验三步方法，以及语料范围、断代三态、多标签类型计数、代表点与检索分数的阅读边界。

### 检索与地图交互

工作台初始以居中态呈现“寻找一处遗址”检索框，并在下方直接展开示例标签（初始隐藏“示例”按钮），默认返回 10 条相近候选（前端已移除筛选下拉与条数选择器，保持界面简洁；后端接口仍保留筛选参数）。首次查询成功后自动展开左侧资料面板与右侧双图，示例收拢为位于“开始检索”左侧的“示例”下拉按钮。本地服务状态刷新、OpenAI 兼容 API 模型配置及 LLM 增强开关统一收进右上角带状态指示灯的“设置”弹窗，顶部入口仅展示指示灯与“设置”字样；弹窗支持关闭按钮、`Escape` 和遮罩关闭并返回原入口，不因关闭自动应用草稿或开启增强。手机端保持紧凑布局，设置内容在弹窗内滚动。

工作区展开后左侧为可收起、可拖动调宽（`280–580 px`，亦支持键盘聚焦分隔条用方向键及 `Home` / `End` 调节）的资料面板，聚焦展示 `RESULTS / 候选资料` 概要、研究工具（“复制研究链接”“导出本次结果”）与候选列表；收起后双图铺满工作区，且顶部入口显示当前结果数量。宽度与收起状态保存在本机，旧版宽度偏好兼容；无查询目录接口（`/api/sites`、`/api/catalogue`）继续由后端提供并兼容旧分享链接中的目录参数。

窄屏首次默认收起资料面板，两图上下排列。检索完成后，收起的面板入口显示结果数，点击即可展开阅读；主动定位有主图代表点的候选会自动收起面板返回双图。遗址详情采用独立 `ARCHIVE DOSSIER · 遗址档案` 弹窗，关闭后回到仍可见的入口。详见[双图操作与年代状态](map-comparison.md)。

双图区域左右并列呈现“现代位置”与“历史政权疆域概略”。现代图优先加载天地图官方矢量底图与中文注记，历史图使用本地 Natural Earth 参照与 Cliopatria 历史疆域（默认参考年为公元 117 年）。两图**保持常开同步平移与同级缩放**（共同 1—9 级），主动定位统一使用 4 级区域视图。两图缩放 `+ / −` 与滑块统一置于左侧上下居中并在移开后自动收起；现代图左下角审图号（如 `GS(2026)4921号`）、右上角正方形指南针与两图右下角 `© 来源` 均默认半透明，悬停、聚焦或展开时清晰可见。历史复合政体以无填色虚线绘制，点击可查看来源原名、适用时段和许可。[双图操作与年代状态](map-comparison.md) · [天地图配置与标准样图核对](modern-boundaries.md)

地图上方“图层与说明”默认收起，包含现代底图说明、历史疆域图例、来源及适用范围说明（不设同步开关）。候选操作栏显示当前选中序号、总数、地点名以及“查看详情”和“定位选中”两个操作按钮（已移除“全部点位”“上一条”“下一条”）。标题旁状态徽章常显底图与实际成功背景年，悬停或聚焦可展开联动详情。

主动点击或键盘确认遗址时，默认历史阶段的明确单年自动切图；约略年份、区间、时期及断代未知只展示来源证据，并保留最后成功的历史背景，不挑选任意年份。遗址档案弹窗列出全部来源阶段供阅读；旧分享链接的已保存年份与阶段仍可恢复。悬停或聚焦预览不切年。来源早于公元前 3400 年等超出覆盖的阶段保持真实日期并提示“该年份无可用疆域数据”，保留成功地图，不夹到最近年份。

右图状态提示比较来源年代与实际成功背景年，保留参考背景时明确说明“不能视为该遗址年代”。当前仅有 33 条默认阶段为明确单年，其他资料保留最后成功的背景年。旧链接指定不同背景、请求失败或超范围时会分别展示实际背景年及来源年代。新检索清除所选资料后同步清除旧语境。旧 15／4 级双图链接按历史缩放对齐并提示尺度已调整。

年份请求采用 200 毫秒防抖、请求取消与响应身份检查。切换到另一处资料会取消前一处尚未提交的年份；旧成功或旧失败响应都不能回写新视图。失败时错误提示与当前地图年份分开展示，疆域及年份标签保持最后成功状态。遗址标记在疆域之上，位置仅供参照，不自动判断历史政治归属。跨日期变更线的结果按最短经度弧定位，显示副本保持源坐标不变，列表和地图范围统计仍对应原候选。

顶部检索区在请求期间显示进度和“取消本次检索”，资料面板收起时仍可操作。首次语义检索可能需要加载本地模型。相同条件只提交一次，改写问题后可主动重提。取消会停止浏览器等待并保留上次的列表、地图、链接和导出快照。已经开始的服务端计算可能仍会完成。

请求失败后可在顶部点击“按原条件重试”，按失败时的查询条件重新发起检索。清空问题会结束对旧请求的等待。右上角“设置”弹窗内的“刷新状态”按钮会重新检查后端运行状态与模型就绪状态，模型准备完成后刷新即可解锁检索。

列表卡片点击或键盘确认会选中并定位两张地图；卡片中的“资料详情”、地图编号标记及候选栏“查看详情”均打开新版 `ARCHIVE DOSSIER · 遗址档案` 弹窗。“定位选中”关闭详情、将同一代表点重新定位到两张地图并聚焦现代标记。

悬停或用键盘聚焦结果卡片、地图标记，会同时预览对应的卡片与标记，并显示地点提示；焦点预览优先于鼠标。预览保留原来的选中项，不主动移动地图、滚动列表或请求详情；点击或 `Enter` / 空格才选择资料。重合点位也可以通过列表逐条预览与选择。

地图下方显示“当前地图范围内 X / 本次返回 N”，按代表点中心是否落在现代图容器内计算，详情弹窗不参与范围计算；列表为范围外地点提示“当前地图范围外”，无有效标记时说明无可用代表点。平移、缩放和调整窗口大小会更新提示，仍保留原始排名和全部返回候选，不提交新的检索。

新版遗址档案弹窗顶部吸顶栏提供“导出资料 JSON”与关闭按钮，主体依次为徽章与遗址 ID、暖石色四列对齐核心指标条（代表坐标、断代阶段、地点类型、来源地区）以及 `概览与年代`、`空间与档案`、`来源与许可` 三页签分区，包含无边框中英对照正文、纵向历史年代时间轴、来源公开登记范围多边形控制及可追溯原文链接。支持 `Escape`、关闭按钮及点击遮罩关闭，焦点返回实际打开按钮；关闭不清除选中项或已经主动显示的来源范围。晚到的详情响应不会重新打开已关闭的弹窗。

页面开头提供键盘可见的检索、资料面板和地图快捷入口。地图聚焦后可用方向键平移、加减键缩放，再按 `Tab` 到标记，用 `Enter` 或空格打开档案弹窗。在输入框用 `Enter` 提交会继续保留输入焦点；用提交或重试按钮发起时，焦点移至进度说明，再按 `Tab` 可到取消按钮。焦点仍在等待区域时，成功后移至结果入口，失败后移至重试或错误提示，取消后回到输入框；用户已移到其他可用控件时保留当前焦点。

### 全球覆盖与完整目录

全球扩充使用 [UNESCO DataHub `whc001`](https://data.unesco.org/explore/dataset/whc001/) 的2026-11-02固定快照，采用 **CC BY-SA 4.0**。1273条来源记录中991条文化遗产、42条混合遗产入选，240条纯自然遗产排除；与原99个名录ID去重后新增934条，另保留原500条和非名录的Teouma资料。原600条的原文、坐标和历史阶段不覆盖改写。官方快照及其元数据SHA256随 `catalogue_manifest.json` 冻结，数据更新时拒绝静默换源。

这批名录记录保留来源的中文描述与六语名称；806条新增记录有官方中文描述，该批缺失翻译或英文原文时如实留空，不自动补写。新934条均标为“断代尚未核验”，不把世界遗产列入年份变成建造年代。原149处有来源支持阶段、451处证据不足的断代核验结果保持不变。

以下记录全库目录、来源省／地区与范围过滤的数据契约与接口能力（当前精简版 `/explore` 界面聚焦语义检索与双图对照，上述无查询目录及多维过滤由后端 `/api/sites`、`/api/catalogue`、`/api/subdivisions` 接口及前端助手模块持续支持并兼容旧分享链接）：

原界面中“全库浏览”提供覆盖统计、互相联动的国家／地区与来源分区下拉、原始单点／聚合点层及每页50条的可键盘操作目录。目录按标题排序，未提交查询也可浏览。点击有主图坐标的普通目录条目可定位双图。无主图坐标、极区和固定范围条目直接打开资料详情，关闭后焦点返回原条目。点击全库来源圆点可保留当前视角。编号标记属于当前检索候选，“选”标记对应独立选中的地点。

目录国家／地区条件用于下一次主动提交的检索；浏览、翻页和切换图层时，已有成功检索的条件与排名保持不变。查询参数 `country/region` 保存成功检索的过滤。`browse_country/browse_region/browse_subdivision/browse_chronology/browse_offset/browse_bbox/points` 单独保存最后成功目录范围及即时点层开关。目录请求失败时保留成功列表与点层，分享和导出也保留该成功范围。无查询的目录与地图链接可以直接恢复遗址；模型缺失时保留待恢复查询，用户操作优先于晚到的初始化恢复。

“断代状态”按已有来源阶段、已核验但断代未确定、尚未核验三类过滤。当前全库已有来源阶段的156条中，2条未采用代表点，仍可在目录中打开。条件与国家、分区、省区和固定地图范围取交集，并同步筛两张主图的全库背景点。已有检索排名、选中地点与当前历史背景保留。南极独立示意继续展示其完整目录。已有来源阶段涵盖不同的时间精度，只有明确单年阶段在主动选中遗址时自动切年。

国家／地区来自现代名录成员字段，不按代表点或历史疆域推断。跨国遗产计入各关联国家，各国计数不可相加作为总数。501条尚无来源地理标签，593条没有国家标签（另含来源未归类的耶路撒冷和91条南极资料）；两项是不同指标。各资料保留其原代表点或空值，地图另显示名录源定位记录；`point_count`不代表已逐一核验的组成遗址数。两处来源缺失定位点的世界遗产记录保留独立Wikidata证据，其中1567明确使用一个关联组成部分定位，不称为整体中心。

离线查看覆盖与来源分母：

```powershell
uv run --no-sync archsearch coverage
```

输出包括12980条来源统计、248个可筛国家／地区、7个资料分组、三态断代计数（156条已核验、9527条证据不足、3297条尚未核验），以及固定世界遗产名录覆盖1033／1033和ATS历史名录91／91。代表点单独统计为12584条主图可显示、3条极区点和393条暂无采用代表点；空值包含来源真实位置未知、地址披露限制、仅有登记范围或尚未采纳可信数字点等不同情况，以逐条说明为准。三个来源组共1239个身份、5851条来源点、5546个不同坐标、305次同身份重合；补绘原代表点后为16987个逻辑点，原始点列完整保留，并按当前视口和缩放，在所需的世界副本中显示单点或聚合；聚合数字表示定位点数，不是遗址数量。新加坡77个、Mérimée既有442个及122个扩充提供者点以参考代表点保存，新墓使用明确注明角色的教堂参考点，不增加上述三组源点序列计数；Iepha-MG新增133项无来源坐标，不生成地图点。海牙源175行及NPS156个源身份的审核结果单列，不作为新增或完整全球分母。完整来源缓存不进Git；可从固定归档重新生成派生文件：

```powershell
uv run --no-sync python -m archsearch.catalogue_data --rebuild --download
```

默认缓存为 `.archsearch/downloads/unesco-datahub-v1/`；可用 `--source-cache <目录>` 指定已有固定快照。下载内容必须匹配冻结SHA，官方数据改版后应保留本地快照或明确更新来源版本。派生资料的署名、加工与同方式共享条款见 [名录资料许可](../src/archsearch/data/CATALOGUE_LICENSE.md)。覆盖及浏览器验收见 [全球覆盖记录](archive/global-coverage.md)。

### 来源省／地区浏览

先选来源分区可缩小国家／地区选项，先选国家／地区也会缩小来源分区选项。下拉计数按两项的来源成员关系统计，包含未采用代表点的资料；省区与固定地图范围继续分别作用于目录和点层。保存过的零交集链接会保留原条件并显示0条，可清除任一项继续浏览。

Canada 目录支持13个来源省／地区：992个加拿大对象都有经过独立代理核对的整体位置依据，共993条关联。Pimachiowin Aki 同时关联 Manitoba 和 Ontario，因此各省计数有重叠，不能相加当作遗址总数。原始英文省名及 `Québec` 原文保留；这些是现代来源的目录字段，不是省界、古代政治归属或发掘位置。

先选择国家／地区，再选择来源省／地区，可在无需模型的目录及完整点层中浏览；下一次主动检索在排序前应用该条件。目录切换保留已成功的检索排名、选中资料与历史地图年份。没有采用省区索引的国家仍可按国家浏览，不表示其实际地理位置未知。同对象的完整来源点列随对象筛入，不依据点坐标猜测省区；启用独立地图矩形后仍按原有点范围规则处理。

分享链接与版本2导出分别保存实际成功的检索条件和目录条件，包含来源省区版本。请求失败、被取消或返回旧版本时保留上一次成功视图。分享链接指定的有效遗址与阶段可独立恢复。缺少模型、检索条件不可用或检索失败时，页面保留查询提示及有效的遗址选择。用户在自动恢复期间编辑查询或选中其他遗址时，优先保留当前操作。旧链接继续可用。

遗址详情顶部的“导出资料 JSON”生成独立的遗址快照。从无查询目录、地图点位或检索结果打开详情都可使用。文件以 `export_kind: "site-evidence"`、`schema_version: 1` 标识，保存语料版本、选中遗址的原始字段、来源署名与所选阶段，以及实际显示的现代图、历史图和已成功应用的目录范围。已显示且版本相符的登记范围随文件保存。没有代表点时保留空值。结果栏的“导出本次结果”继续使用版本2检索格式。

读取所选遗址并确认详情与工作区的语料版本一致后，可导出资料。详情响应头为 `X-ArchSearch-Corpus-Version`。地图年份尚在请求中时，文件分别保存最后成功显示的年份和所选阶段。详情加载失败或地图范围尚未恢复时，按钮暂不可用。

地区索引 `source-subdivisions-v13` 与12980条语料身份及来源国家字段绑定，完整保留既有202个选项、1836条关联和证据，独立于共享检索文本和E5向量保存。加拿大原993条整体省区关联、香港139条来源要素地区关联及巴西133条原登记市镇关联保持不变，角色分别说明。v5中的449项Mérimée原市镇关联及全部旧179个选项、1714条关联和证据顺序完整保留；v6依据独立的extension来源合同追加122条GF／YT／PM原记录关联与23个全文选项，合计202个选项、1836条关联、1834个不同对象。多市镇值不拆分，同COG的不同原拼写不自动合并，原Region不被现代统计区域覆盖。新加坡没有来源区级字段，不补造行政区。单独重建地区侧车无需下载模型；缺失或损坏时仅禁用该条件，清除条件后基础目录和检索仍可用。

```powershell
# 使用随代码分发的冻结复核字段重建，不联网
uv run --no-sync python -m archsearch.subdivisions --rebuild
```

接口包括 `GET /api/subdivisions?country=CA`（也可用HK）和 `GET /api/sites/{id}/subdivisions`；`GET /api/sites`、`GET /api/catalogue` 与 `POST /api/search` 支持成对的 `country=CA`／`subdivision=CA:ontario`，或`country=HK`／`subdivision=HK:southern`。地区标识是项目命名空间，不是ISO行政区代码。索引状态见 `/api/status.subdivisions`。[来源与加工](../src/archsearch/data/SUBDIVISIONS-LICENSE.md)、[加拿大地区验收](archive/subdivisions-validation.md)及[香港扩充验收](archive/hong-kong-validation.md)说明各批版本。

### 串联遗产的完整源定位记录

`world-locations-v1`使用同一份固定DataHub快照，将1033条文化／混合遗产的5632条定位记录单独保存。1031条有源点，868／1567两条源数组为空，继续使用已有独立证据的代表点。源记录共有5327个不同坐标，305次重合全部发生于同一遗产内部；原始顺序、重合记录和`components_list`名称／编号保留。名称和编号只是来源标签，编号可能重复，身份使用遗产ID＋原始序号，不按编号或坐标合并遗产。

全库点层保留源点，并补绘与源点不重合的原代表点；原99条Wikidata代表点不替换。仅在绘图时合并同一遗产同坐标圆点，跨遗产的同址记录仍保留各自身份。地图点击源点可选中同一遗产，再由“查看详情”打开弹窗，保留两图视角和检索排名；仍遵循遗产主条目的已有阶段年代联动，不为单个源点推断年代。切换资料会取消旧资料尚未提交的年份，旧响应不会覆盖新选择。没有固定地图范围时，目录选择与“定位选中”使用原代表点；固定范围后目录选择保留主图视角，主动“定位选中”仍使用原代表点。目录始终是一条遗产一条记录，来源定位点不是新增遗址或精确发掘点。

地域筛选仍按整条遗产的来源成员字段作用，跨国遗产的全部源点保留，不按坐标推定各点所属国家。检索排序、候选编号和范围提示继续使用原代表点，完整源点由全库图层单独展示。详情可展开原始序号、名称、编号与坐标，导出`spatial`附上最后成功的源点版本及独立选中遗产的完整序列，保留重复。

源点侧车随代码分发，运行期不访问外部数据。丢失或损坏时明确提示准备指引，全库层退回原代表点，基础检索仍可用；修复后重启服务。从固定源缓存重建：

```powershell
uv run --no-sync python -m archsearch.spatial_data --rebuild
# 仅在缺少固定原档时联网下载；上游内容变化会被SHA校验拒绝
uv run --no-sync python -m archsearch.spatial_data --rebuild --download
```

默认原档目录与UNESCO名录重建共用，可用 `--source-cache <目录>` 指定。`world_locations.json`与清单绑定源文件、1033个身份和原始点序列；完整下载缓存不入Git。此批不改1625条文本、原坐标、阶段或语义索引合同，无需为地图源点重新下载模型。[源点许可](../src/archsearch/data/SPATIAL-LICENSE.md)与[完整验收记录](archive/source-locations-validation.md)保留来源、加工及实际浏览器结果。

### 按当前地图范围浏览

将主图移到目标地区，点击“按当前地图范围浏览”，即可把当前可见矩形固定为目录条件；再次点击更新范围，“清除地图范围”移除矩形条件。平移或缩放不会自动修改已固定的条件，范围与目录国家／地区、来源分区取交集，API另支持类型交集。范围只作用于目录与主图全库点层，不进入检索请求，不改变已有候选、排名、年份或选中资料；南极定位示意仍为独立的全量视图。

只要原代表点或任一来源定位点落入矩形，该遗产就入选一次。全库点层只绘制范围内的匹配点，详情和导出仍保存完整原始点序列。例如Manaus的Teatro Amazonas来源点可以选入Amazonia Theaters，即使它的原代表点位于Belém；点击目录保留地图视角，主动“定位选中”仍可能移到范围外的原代表点。没有任何可用点的资料在范围条件启用时不入选，清除条件后恢复；此规则不按坐标推断国家或历史政治归属。

范围为WGS84的`west,south,east,north`闭区间，西界大于东界表示跨日期变更线，±180°按同一经线处理；经度跨度达到一周时使用`-180…180`。只规范化捕获的地图显示副本，不改写资料坐标。范围固定后保留经纬度文字，分享链接以`browse_bbox`保存。无效、重复或零面积范围会明确报错，须主动清除或重新捕获，不会静默恢复成全库成功状态；有效检索仍可独立恢复。错误范围尚未解决时保留原地址，暂停研究视图复制与导出，避免用原错误链接冒充当前检索；明确恢复目录后重新启用。

目录响应核对范围、资料版本、定位版本及匹配方式后才替换成功快照；取消、晚到响应、失败或版本不一致均保留之前的成功范围、列表和点层。源定位侧车不可用时明确退回仅原代表点匹配，响应及导出声明`representative-only`，不扩大范围。版本2导出的`browse`保存实际成功的`bbox`、`spatial_match_mode`和`spatial_version`。该功能批次未修改当时1689条语料、检索文档或E5索引；原历史说明中升级3116条语料时须重新`prepare`，当前完整语料的准备步骤见[项目 README](../README.md)。[范围浏览验收](archive/map-bounds-validation.md)记录接口、故障与真实浏览器结果。

以下各资料批次记录其冻结来源及当时增量，历史验收文件保留当时语料计数；当前完整语料、地图点数和索引要求见[当前范围](#scope)、本指南覆盖统计与[项目 README](../README.md)。

### 保存与复查检索

完成一次检索后，可在结果上方复制检索链接或导出本次结果JSON；成功的零结果也可以保存。两项操作始终使用最近一次成功请求的完整快照，改写输入、正在等待的新请求或请求失败不会混入旧结果。

检索链接用`q`、`mode`、`type`、`limit`保存条件，新增`year`、`basemap`、`boundaries`、`site`和`phase`保存成功地图视图与选择。旧检索链接继续可用，地图切换成功或改变选择后同步地址栏。重新打开时，页面先检查本地服务与类型，再按原条件检索一次，恢复选中遗址、阶段与显式保存的地图年份；保存年份优先于阶段默认年。非法或重复参数、未知类型会提示并停止自动检索；阶段失效会明确提示并保留年份。模型未就绪时保留条件，准备后需手动提交，不会替换为BM25或放宽类型。加载期间修改表单会取消待恢复的自动检索。链接支持界面的10/20/50条上限，不包含结果数据或模型；复查仍受服务和语料版本影响。

复制失败时显示并选中链接，可用Ctrl+C或Command+C手动复制。从`127.0.0.1`页面复制的地址仅指向访问者自己的设备；在Mac与Windows之间复查时，应从可访问的Tailscale Serve地址打开页面再复制链接。

导出使用 `schema_version: 2`，包含 UTC 时间、最近一次成功的检索请求和 API 响应，以 `response.corpus_version` 核验随附的资料。即使当前服务已换版或正在读取详情，仍可保存原排名。`selected_site` 优先采用同语料版本的详情，也可使用原排名中的同一遗址。采用原候选时，只有当前显示的阶段内容与原记录一致才随文件保存。缺少同版记录时，选中遗址和阶段字段为 `null`。当前语料的详情仍可通过“导出资料 JSON”单独保存。

`browse` 和 `spatial` 随同版、已成功提交的目录保存。定位序列另外核对组合定位版本与所选遗址身份，保留原始代表点、来源序列、重复记录与署名。`registered_areas` 还要求范围正在显示，且遗址身份、语料和来源范围版本都匹配。下载提示列出省略的附录。`map` 保存最后成功显示的年份、底图、疆域开关、帧 ID 与疆域版本，尚无成功画面时为 `null`。双图快照保存实际视角。JSON 由浏览器在本地生成。

界面放大了原文和关键辅助文字，窄屏保留两行摘录。打开资料详情后焦点进入详情区域，手机上同步滚动到详情；来源内容未变化时保留阅读状态，晚到的详情刷新不会让正在阅读的键盘焦点落到页面外层。关闭后重开同一地点时，已取消或过期的详情请求不会写入新详情或错误提示。地图标记可用Enter或空格打开；关闭或按Escape返回触发的结果卡片或地图标记，长资料的关闭按钮保持可见。

### 本地历史地图数据服务

首次联网准备历史政权疆域概略，之后运行期仅查询本地SQLite：

```powershell
uv run --no-sync archsearch prepare-history
uv run --no-sync archsearch serve
```

固定使用 [Cliopatria v0.2.1](https://github.com/Seshat-Global-History-Databank/cliopatria/releases/tag/v0.2.1)，提交 `5f433377139a6eeaeacbdc894b70f8805b72c8b5`，归档SHA256为 `e10a4e429fca708788ff9e7572a95fce801fae55852d217cffabc1c59cd4eed4`。准备命令校验下载和结构，在临时数据库完整构建及验证后原子发布；有效缓存直接复用，失败不替换旧库。完整归档保存在 `.archsearch/downloads/`，数据库为 `.archsearch/history/cliopatria-v0.2.1.sqlite3`，均不进Git。使用自定义目录时仍将 `--home <目录>` 放在子命令前。

API允许公元前3400年至公元2024年，负数表示公元前，不提供0年；按来源 `FromYear ≤ year ≤ ToYear` 闭区间查询，保留原始字段与有效区间，不插值。来源的6条终年0记录在查询中止于公元前1年，原值及转换说明保留。13797条来源中仅13412条POLITY参与索引，排除385条RELATION；复合政体通过原始Components识别，不能视为成员主权归属推断。16个来源退化环保留并计数，未宣称通过完整拓扑质量认证。

`GET /api/history/boundaries?year=117` 返回GeoJSON及 `metadata.year/valid_from/valid_to/frame_id/source/normalization`；117与126年为相同活动疆域帧，127年发生变化。响应支持gzip、ETag和304重验，服务缓存限制为4帧且最多32MiB；ETag包含请求年，帧ID表示相同活动集合。`Cache-Control: private, no-cache`允许保存并要求复查，普通检索API保持 `no-store`。缺失或损坏的历史缓存返回503及 `prepare-history` 指引，基础检索继续可用；`/api/status.history`提供就绪状态、版本、年份范围和变化时点。

本地 [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) 1:110m陆地轮廓随应用分发，`static/data/land-source.json`记录固定提交、SHA256和公有领域许可。它是现代自然地理参照，未重建古海岸，也不提供现代国界。Cliopatria遵循CC BY 4.0，保留 James S. Bennett、Cliopatria贡献者和Seshat署名、来源及加工说明。疆域是来源中的历史重建，空间和时间精度不一，不等于逐年精确实测国界。

界面、Leaflet、Natural Earth 轮廓和已准备的历史疆域均在本地。断网时现代图显示陆地轮廓，历史图与点位联动继续工作。联网时现代图可通过授权的浏览器端 Key 使用天地图。语义模型未准备时，页面提供准备指引，待准备完成后可在右上角“设置”中刷新状态解锁语义检索（后端接口仍保留 BM25 基线）。

<a id="sources"></a>

## 资料与来源批次

### 语料构成

当前语料 `global-v30` 共12980条：保留原500条Pleiades、100条已策展全球资料、934条文化／混合遗产名录记录及91条南极条约秘书处（ATS）正式历史遗址或纪念物，另有38处国家补充、26处北方／岛屿／内陆补充、11处南美文化遗址、95处海牙文化财产名录中的文化原址或历史建筑、5处非洲文化资料、7处太平洋／非洲内陆文化资料、133处NPS太平洋登记文化资料、59处澳大利亚国家遗产名录文化对象、977处加拿大历史文化资料、140项香港整体古迹、77项新加坡NHB古迹、133项巴西Iepha-MG文化登记资料，以及Mérimée既有449项加勒比／留尼汪名录范围、122项法属圭亚那／马约特／圣皮埃尔和密克隆名录范围、1处经来源核验的莎士比亚墓、7处圭亚那文化资料及前述公共文化点位。覆盖248个来源国家／地区标签和7个资料分组，其中南极为独立分类，不作主权归属标注。地图保留世界遗产5632条、海牙107条和NPS112条可绘来源定位记录，它们不增加遗址条目数。提供本地多语言语义检索、全库目录、原文证据与历史地图联动；这不是全球所有遗址或所有国家与属地的完整清单。

### 通用来源与分发许可

数据来自 [Pleiades v4.1](https://github.com/isawnyu/pleiades.datasets/releases/tag/v4.1)，采用 CC BY 3.0，地点详情保留贡献者与来源。`roman` 指 [罗马早期帝国](https://pleiades.stoa.org/vocabularies/time-periods/roman)。坐标是代表点，不能视为精确发掘坐标。模型和全量下载缓存不提交到 Git。

本项目进行了地理范围筛选、HTML转纯文本、字段规范化和索引加工；引用原始资料应遵循 [Pleiades引用规范](https://pleiades.stoa.org/help/how-to-cite-pleiades)。源模型遵循官方模型卡所载许可。首版定位为资料发现入口，未加入训练、聊天问答、账号或路线规划。

Leaflet 1.9.4 按 BSD-2-Clause 许可本地分发，许可位于 `src/archsearch/static/vendor/leaflet/LICENSE`。本地自然轮廓采用 Natural Earth 公有领域资料。在线现代底图按天地图应用授权使用。[天地图配置与来源](modern-boundaries.md)

### 法属圭亚那、马约特与圣皮埃尔和密克隆资料

`merimee-extension-v1`追加同一固定Mérimée发布中的122项来源限定文化名录范围：French Guiana（GF）90、Mayotte（YT）16、Saint Pierre and Miquelon（PM）16。原3775条全部字段、顺序及共享检索文本保持不变，既有449项Mérimée资料不覆盖改写。原123行中，Susky岩棚`PA97300012`按明确来源关联到Mamilipann整体`PA97300021`，保留组成处置，不重复新增，也不把组成记录的点或简称移给整体。

原COG经INSEE2026和UN M49原行对照，分别关联GF、YT、PM，未从法国发布机构继承逐行FR归属。GF采用拉丁美洲与加勒比项目分组，YT采用非洲，PM依据Northern America采用欧洲与北美项目分组；原Region及Departement另行保留。这是现代统计区域浏览，不表示历史政治归属。

新增23个带统计区域命名空间的原`Commune_forme_editoriale`全文选项，不是23个经项目裁定的行政实体。`Montsinéry-Tonnegrande`与`Montsinéry-Tonnégrande`虽同为原COG97313，仍分别保留原拼写选项，不自动纠错、合并或拆分组合地名。`source-subdivisions-v6`绑定本批独立来源合同，逐值保留旧179个选项、1714条关联及全部证据顺序；当前合计202个混合角色的来源地区选项、1836条关联、1834个不同资料对象。地区条件由用户选择，不是模型自动解析中文地点。

122项均采用原WGS84公开参考点，仅转换原纬度／经度顺序；生成方法和精度未说明，`location_precision`保持`null`，不生成中心点。原法文标题、完整78字段、限定保护范围及Observations保留；没有新增别名或历史阶段，保护／修改日期不自动跳转历史年份。部分范围与较大对象可能重叠，不声称122项是空间互斥的完整遗址。

资料采用[Licence Ouverte / Open Licence2.0](https://www.data.gouv.fr/pages/legal/licences/etalab-2-0)，保留法国文化部、原字段署名、固定来源、取得日2026-11-05及加工说明，不延伸至链接照片和第三方内容。本批有独立的来源事实、复核报告及派生文件校验，不修改既有449项的冻结来源合同。见[本批来源与许可](../src/archsearch/data/MERIMEE-EXTENSION-LICENSE.md)及[本批验收](archive/merimee-extension-validation.md)。

```powershell
# 从随仓库分发的已复核事实离线重建；普通安装不需要原网页缓存
uv run --no-sync python -m archsearch.merimee_extension_data --rebuild
uv run --no-sync python -m archsearch.subdivisions --rebuild
# 升级后重建12980×384索引，再启动或重启服务；固定模型可离线复用
uv run --no-sync archsearch prepare
uv run --no-sync archsearch serve
# 仅在持有完整固定来源缓存时执行
uv run --no-sync python -m archsearch.merimee_extension_data --verify-source-cache .archsearch/qa/global-v18
uv run --no-sync archsearch evaluate --queries src/archsearch/data/queries-merimee-extension.json --output .archsearch/reports/evaluation-merimee-extension.json
```

新增20对中英文诊断查询，尚无确认的人工相关性标注，Recall@5、nDCG@10等指标保持`null`。六个预定目标的中文查询在全库BM25及E5中均未进入Top10，含原法文专名的英文对照均第1。用户预先知道目标所在区域并手选GF／YT／PM后，六题中文E5依次为第3、2、7、2、4、1，中文BM25仍未进入Top10；这不是盲测或自动区域识别。YT、PM各只有16条本批资料，小候选集合的排名不等于准确率。可用原法文专名BM25和国家／地区、来源市镇目录直接浏览，资料扩充仍未解决全库中文专名漏检。

### 圭亚那文化遗址与年代证据

`guyana-named-places-v1` 增加7条国家信托机构资料。圭亚那（GY）目录由1条增至8条。保留了斯塔布鲁克市场现厅1886年开放、西兰迪亚堡1744年竣工、圣乔治座堂1894年祝圣与1763年起义纪念碑1976年揭幕等事件。凯克欧弗阿尔堡约1616年的建筑记录，以及拿骚堡1629至1630年的迁址记录，分别保留约略和区间精度。岩刻群保留断代未确定。来源详情中可核对各事件的摘录与范围。[来源与许可](../src/archsearch/data/GUYANA-LICENSE.md)

在“全库浏览”选择“拉丁美洲与加勒比”和“圭亚那”，可逐条查看。已有源身份、原文、代表点和检索文本由清单校验。离线重建规范化资料并更新本地索引后重启服务。

```powershell
uv run --no-sync python -m archsearch.target_data --guyana
uv run --no-sync archsearch prepare
```

### 加勒比与留尼汪文化资料及地区浏览

`merimee-overseas-v1`依据法国文化部Mérimée固定发布，新增449项来源限定的文化名录范围；原3326条全部字段、顺序和共享检索文本保持不变。原450行中，一条“参见另一市镇”指引关联完整记录，不重复新增。范围分别关联Guadeloupe112、Saint Barthélemy7、Saint Martin (French Part)1、Martinique124、Réunion205；这些是现代统计区域目录，不是国家主权或历史政治归属判断。

原`Guadeloupe`分组包含7条现关联BL与1条现关联MF的记录。目录以原COG经INSEE2026及UN M49映射，保留原Region、Departement及原市镇字段，未从发布机构推导逐行FR归属。在“全库探索”选择上述国家／地区后，可按82个带现代统计区域命名空间的原`Commune_forme_editoriale`市镇选项浏览（77种不同原串）；跨市镇原值保持一个组合选项。该批地区索引版本为`source-subdivisions-v5`；其449项关联和82个选项已由后续v6逐值保留，原加拿大、香港、巴西定义及成员证据保持不变。

442项采用提供者公开WGS84原点，仅转换经纬顺序；7项无点保持未知，没有生成市镇中心。原发布未说明定位方法或测量精度，精度保留`null`。这些是来源参考位置，不是发掘坐标、复合整体中心或保护边界；原有多来源定位点及范围图层保持不变。

详情优先显示法文保护范围、原市镇、原分组与观察记录，并可展开完整78字段。部分记录仅涉及立面、屋顶、烟囱或庭院；名录包含曾经或当前受保护对象，不将原标题自动扩大为全建筑现行保护。保护、撤销、更新和建筑世纪原值不生成历史阶段，选择本批对象不自动跳转历史年份。没有生成中文别名。

资料按[Licence Ouverte / Open Licence2.0](https://www.data.gouv.fr/pages/legal/licences/etalab-2-0)保留法国文化部、数据集、取得日2026-11-05及加工说明；外链照片和附件不在本批许可声明内。具体冻结来源、精度和范围限制见[来源说明](../src/archsearch/data/MERIMEE-LICENSE.md)，本地实际结果见[本批验收](archive/merimee-validation.md)。

```powershell
# 更新后重建12980×384索引，并重启服务；固定模型可离线复用
uv run --no-sync archsearch prepare
uv run --no-sync archsearch serve
# 只从随仓库分发的冻结复核事实离线重建
uv run --no-sync python -m archsearch.merimee_data --rebuild
uv run --no-sync python -m archsearch.subdivisions --rebuild
# 可选：持有完整固定来源缓存时校验，普通安装不需要
uv run --no-sync python -m archsearch.merimee_data --verify-source-cache .archsearch/qa/global-v17
uv run --no-sync archsearch evaluate --queries src/archsearch/data/queries-merimee.json --output .archsearch/reports/evaluation-merimee.json
```

新增20对中英文查询供发现诊断。中文问题是查询改写，英文身份题包含原法文专名，不能当成严格控制变量的跨语言基准。未确认人工相关性标注前，Recall@5、nDCG@10及其他相关性指标保持`null`。六个预定身份在无筛选中文BM25／E5中均未进入Top10；含原法文名的英文对照均第1。地区目录和原名查询可直接使用，资料扩充尚未解决中文专名漏检。

### 巴西文化登记资料与市镇浏览

`minas-tombados-v1`采用 Iepha-MG 经[米纳斯吉拉斯州开放数据门户](https://dados.mg.gov.br/dataset/bens-tombados)提供的固定文化保护目录，按[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)保留机构、来源、取得日2026-11-05与加工说明。新增133项来源限定的文化登记范围，原3193条全部字段、顺序及共享检索文本保持不变；Brazil目录合计154项。

原153行、九字段对应147种“原保护程序编号＋原完整名称”范围：同一组合范围的成员行合并保留，不把153行当153处遗址；同一程序的不同完整范围不误合并。采用133项经独立代理对照来源核验的不可移动文化范围，2项可移动物排除；11项仅有自然分类的范围与1项Pampulha既有范围关系未定的条目保持待核，不计新增。独立保护建筑与较大历史街区可能有包含关系，不声称登记对象空间互斥。

标题保留葡萄牙语完整范围，原简称、类别、市镇、地区、法律文书及登记簿字段均可查阅和检索。部分简称只是复合范围中的组成物，故本批不将简称填入整体别名；没有生成中文别名或描述。原程序立案年、保护文书日期、资源更新日期均不转成建造或使用阶段。原`0`保留：字典通用缺失标记与登记簿字段说明存在冲突，不据此补造法律事实或地区。

详情按九个中文字段标签展示葡萄牙语原值，保留每个来源行序号；多行仍是一项来源范围。卡片显示原分类与市镇全文值，方便先读内容再展开详情。原值按文本显示，格式异常时回退完整原文，导出仍保留原始`Site.details`，不以界面排版改写源字段。

在“全库探索”选择Brazil后，可按原`municipio`（市镇）全文值浏览本批资料。多个市镇写在一条原值中的，保持一个组合选项，不自动拆分；一处复合登记对应多行时可关联多个原地区值。这是登记行与资料对象的关联，不认定整体或全部组成部分都属该地区。现有巴西资料未提供该套市镇证据的保留未采用状态，清除地区条件可恢复全部154项。来源地区条件可独立用于检索和目录，分享与导出分别保留各自成功应用的条件及版本。

本批源字段没有坐标，133项代表点、精度及历史阶段均保持未知；选择后保留地图视角和年份，不生成市镇中心。地图矩形条件会排除这些无点记录，清除矩形即可恢复目录。原有地图点序列及来源范围不变。页面与导出保留Iepha-MG署名及CC BY 4.0链接；这不是最新完整法定名录声明。

```powershell
# 升级后重建12980×384索引并重启；已下载固定模型可离线复用
uv run --no-sync archsearch prepare
uv run --no-sync archsearch serve
# 只从随代码分发的冻结复核事实重建，不需要原网页
uv run --no-sync python -m archsearch.minas_data --rebuild
uv run --no-sync python -m archsearch.subdivisions --rebuild
# 仅持有已固定的原始缓存时执行；普通安装不需要
uv run --no-sync python -m archsearch.minas_data --verify-source-cache .archsearch/qa/global-v16
uv run --no-sync archsearch evaluate --queries src/archsearch/data/queries-minas.json --output .archsearch/reports/evaluation-minas.json
```

源CSV及字典、许可与具体加工边界见[来源说明](../src/archsearch/data/MINAS-LICENSE.md)及[本批验收](archive/minas-validation.md)。本批20对中英查询用于发现诊断，中文问题不成为条目中文别名；未确认人工相关性标注时指标继续为`null`。

六个预定目标的纯中文BM25与E5均未进入Top10，含原葡语专名的英文对照均第1；增加国家条件也未解决这六题。保留全部真实失败，不把资料数量扩充说成中文召回已完善。可使用原葡语名称BM25或先按已知来源市镇浏览；地区条件来自用户明确选择，不是模型自动解析中文地名。

### 新加坡官方古迹资料

`singapore-monuments-v1`逐项核对 National Heritage Board 经 data.gov.sg 提供的固定 `Monuments (GEOJSON)` 发布，新增77项来源限定整体；原3116条字段、顺序与共享检索文本保持不变。Singapore目录现为78项，包含既有植物园整体。莱佛士学院限定六座建筑及两处庭院，河桥保留三桥一个整体，钟楼、塔楼及医院旧楼保留各自限定范围。原发布有77条点要素，这不是已证明完整的当前法定古迹名录。原英文简介属于数据集内许可内容，原样保留作检索文本；不自动复制外链 Roots 网页叙述或图片。

资料按 [Singapore Open Data Licence 1.0](https://data.gov.sg/open-data-licence) 使用，保留 NHB、data.gov.sg、[数据集](https://data.gov.sg/datasets/d_b29c230ec6b609e29ed42f71ca9a8767/view)、取得日期2026-11-05和许可链接；界面及导出分别署名。采用提供者原Point作为项目参考位置，原发布未说明生成方法或精度，不承诺发掘坐标、复合整体中心或法定范围。`LANDXADDRESSPOINT`／`LANDYADDRESSPOINT`不当作经纬度。来源无区级字段，不由地址、邮编或坐标补区。覆盖标签`Data from Mar 2021`、目录更新`16 Apr 2026`与每条原`FMEL_UPD_D`是三种独立时钟，FME时区未说明；它们及保护认定年均不生成历史阶段。

“新加坡古迹”示例可尝试历史宗教建筑问题；所有示例会同步地点类型，并保留当前国家／地区条件。需要查阅该国资料时，先在全库探索中选择Singapore；原英文专名也可用BM25查询。

较长的来源hash编号可在390px详情中完整换行，原编号、分享链接及导出值保持原样。

```powershell
# 更新语料后重建12980×384索引，再启动或重启；既有固定模型可离线复用
uv run --no-sync archsearch prepare
uv run --no-sync archsearch serve
# 从随仓库分发的已核字段离线重建，不需要原网页
uv run --no-sync python -m archsearch.singapore_data --rebuild
uv run --no-sync python -m archsearch.subdivisions --rebuild
# 仅已有固定原缓存时执行；普通安装不必执行
uv run --no-sync python -m archsearch.singapore_data --verify-source-cache .archsearch/qa/singapore/source-candidate
uv run --no-sync archsearch evaluate --queries src/archsearch/data/queries-singapore.json --output .archsearch/reports/evaluation-singapore.json
```

[来源与许可](../src/archsearch/data/SINGAPORE-LICENSE.md)及[本批验收](archive/singapore-validation.md)保留具体范围和坐标限制。新增20对中英诊断没有人工相关性标签，指标继续为`null`。

中文专名仍有实际漏检：固定六目标诊断中，“天福宫”的中文E5未进Top10，中文BM25五题目标未进Top10；六目标的两种英文模式均第1。这是发现诊断，不能推算准确率。失败排名完整保留，可使用原名BM25和Singapore目录直接查看。

### 香港整体古迹与来源多边形

`hong-kong-monuments-v1`逐项核对香港古迹办官方整体名录、原文名称和业务页面，新增140个整体；原2976条全部字段、顺序和检索文本保持不变。2026年1月30日的CSDI空间版本包含174个要素，经整体／部件来源核验对应138项整体；2026年10月2日官方清单新增的两项另据官方事实收录，不补造1月版本中缺少的几何。

原英文及繁体中文名称、地址和来源字段原样保留，原名可用BM25检索，例如`李鄭屋漢墓`。村落与窰址、多个水塘构筑物等按已核整体／部件关系保存，不将174个地图要素计成174处遗址。项目ID引用已核官方业务页面，不宣称是永久法定编号；外部、立面等限定范围保留，不自动扩大为整栋建筑。

选择Hong Kong可浏览140条，再按来源中的17种区名筛选138个有来源要素地区依据的整体；另2条地区条件保持未知。大潭整体关联Southern与Wan Chai，按来源要素地区筛选会保留其全部22个多边形，不表示整体或全部几何都属于所选区。这17个值是本空间版本的覆盖，不是香港行政区总数。

138个整体提供“来源古迹多边形”：保留174要素、180个原环及4050条原顶点记录，原香港1980坐标系到WGS84的输出由提供者实际返回。只有主动点击“查看来源多边形”才画无填色轮廓；不宣称法定保护界线、古代遗址边界或测量精度，不推断内外环、不合并、不求中心。139、140项成功空态表示该版本没有几何，区别于缓存损坏。香港多边形侧车故障不会禁用仍正常的澳大利亚登记范围。

全部140条未采用代表点，保留空值；这不表示地点实际未知。法定古迹宣布年份仅为现代元数据，不转换成建造、使用年代或历史阶段，选择后保留历史地图年份。多边形不进入代表点／来源点矩形匹配；限定地图范围时这些无点资料会被排除，清除范围可恢复。

```powershell
# 本次升级重建12980×384索引，可离线复用已有固定模型；然后重启服务
uv run --no-sync archsearch prepare
uv run --no-sync archsearch serve
# 从随代码分发的固定复核字段离线重建，不需要原网页
uv run --no-sync python -m archsearch.hong_kong_data --rebuild
uv run --no-sync python -m archsearch.subdivisions --rebuild
# 仅在已有原缓存时核验／重建来源多边形；普通安装无需执行
uv run --no-sync python -m archsearch.hong_kong_data --verify-source-cache .archsearch/qa/hong-kong
uv run --no-sync python -m archsearch.hong_kong_areas --rebuild --source-cache .archsearch/qa/hong-kong
uv run --no-sync archsearch evaluate --queries src/archsearch/data/queries-hong-kong.json --output .archsearch/reports/evaluation-hong-kong.json
```

CSDI采用自定义使用条款，署名香港特别行政区政府、CSDI平台及古迹办，并承认相关权利；不标作CC0或OGL。古迹办链接网页的权利另行保留，只采用必要事实及短证据，不复制历史介绍全文或照片。[来源与加工](../src/archsearch/data/HONG-KONG-LICENSE.md)及[本批验收与实测截图](archive/hong-kong-validation.md)说明来源日期、整体粒度和实际检索限制。新增20对中英诊断题不预填相关性，指标保持`null`。390px下来源范围按钮至少44px高，断网时保留目录、检索和本地多边形。

### 加拿大历史文化资料

`canada-dfhd-v1`逐条核对官方 Federal Heritage Designations 发布资源中全部1014个 `National Historic Site of Canada` 编号，新增977处文化对象；9条关联已有地点，6条关联已有整体的组成部分，22条保留待核或不采用。完整处置、理由及原始字段均在清单中。来源范围包括13个加拿大省／地区；法国的两条加拿大机构登记记录仍保留 France，因与既有整体范围关系未厘清而待核，不按机构所在地改成加拿大。

新增资料包括历史建筑、原住民文化景观、考古原址、工业设施和纪念区域。博物馆建筑可按其自身建筑价值收录，不能用馆藏或移动船只充当原址。Blackfoot Crossing与其子址、Fort Anne与Charles Fort等保留来源定义的包含或同址不同层关系，不把不同编号解释为互不重叠的空间。原1999条的全部字段、顺序与共享检索文本保持不变。

原始英文描述、别名、缺失值和省区字段保留，不生成中文历史简介或年代。源 `Highlight` 中70条行政复核提示涉及已有认定的纪念理由／牌文复核，与本项目身份审批和断代核验分别展示，不作为尚未认定或已撤销的判断。新增977条均为“断代尚未核验”，不会自动跳年；建造、认定和发布日期不转成历史阶段。

965条新资料采用公开来源参考点（12条提供者实际WGS84输出、953条Wikidata原始地球声明），12条未采用整体代表点并逐条说明原因。未采用不表示所有坐标不存在：例如长水道的两端点或多个不同部位不能任意当作整体中心。负的来源precision保留原声明但不采用其精度值；其他normal声明与限定符也完整保留，不将更多小数位说成更准确。94条经独立复核的直接有向范围关系公开标明方向，不作传递或空间推断。

无需查询或模型即可在完整目录选择 Canada 浏览；下一次主动检索也可应用该国家条件。省／地区的原始英文名称进入新资料共享检索文本，可用原名加省区检索同名地点。目录分页、地图范围、选中地点、分享和导出延续已有成功快照的规则。

```powershell
# 编译随代码分发的冻结复核资料，不下载网页或模型
uv run --no-sync python -m archsearch.canada_data --rebuild
# 仅在已有原档缓存时执行完整校验；普通安装不需要缓存
uv run --no-sync python -m archsearch.canada_data --verify-source-cache .archsearch/qa/canada/source-cache
uv run --no-sync archsearch prepare
uv run --no-sync archsearch evaluate --queries src/archsearch/data/queries-canada.json --output .archsearch/reports/evaluation-canada.json
```

升级须重建12980×384索引并重启服务，可离线复用固定模型；旧1999条索引会被明确拒绝，BM25仍可用。政府发布数据适用 Open Government Licence – Canada，Wikidata结构化声明适用CC0，其他网页及第三方内容保留各自权利。参考点保留原始坐标声明、版本及角色，不是精确发掘坐标，不从范围计算中心。[来源与加工](../src/archsearch/data/CANADA-LICENSE.md)和[本批验收](archive/canada-validation.md)保留具体边界与实际失败排名。新增20对中英检索诊断不预填相关性，未确认人工标注的指标继续为`null`。中文E5仍会漏检新资料，原名BM25和国家目录可直接使用。

### NPS太平洋资料分组

`nps-pacific`是本项目按NPS登记资料七种`State`名称建立的资料分组，不是UNESCO官方分区，也不表示主权归属。来源州／地区名称通过UN官方country-or-area表关联ISO双字母代码，国家／地区标签用于来源目录统计；既有资料保留原始分区，核验到同一对象的登记可追加来源地区与项目分组，原始记录及值仍可追溯。分组支持目录、检索条件与独立浏览链接分别保存。

NPS公开地图是历史登记参考资料，网页更新文字、每条编辑时间和较新下载包的发布时间分别保留。来源可能使用XY事件点或质心生成参考点，项目不重新计算假中心，也不把来源标称精度当发掘精度。逐条存在状态和地址披露限制需对照原始元数据；公开数据集的总体说明不能替代逐条受限检查。登记、编辑和出版时间不转换成遗址生命周期。

`nps-pacific-v1`逐条核对156个NRIS身份、161个来源要素：133条新增、5条关联既有身份、18条暂不采纳。5条既有资料仅追加来源目录地区、分组、说明和证据链接，原字段值及所有1807条检索文本保持不变。按来源目录可浏览American Samoa（14条）、Guam（74条）、Northern Mariana Islands（22条）、United States Minor Outlying Islands（1条），也可选择NPS太平洋资料分组浏览138条。FM、MH、PW分别有23、5、4条全库资料；跨标签计数不相加作为总数。

新增111条有公开来源参考点，22条无采用坐标。Tulauta地址受限；Truk、Wake等仅有登记范围，不把范围求中心后填进地图。Canada Water Wells同一登记的两口井保留两个原始点及顺序；范围浏览可由任一点选入一次，详情和导出保留完整序列。两处同名Japanese Hospital靠NRIS身份区分。资料披露为public不表示对访客开放，来源存在状态Unknown也不表示遗迹保存完好。新增133条阶段均“断代尚未核验”，选择后保留当前历史地图年份。

```powershell
uv run --no-sync python -m archsearch.nps_data --rebuild
uv run --no-sync python -m archsearch.nps_spatial_data --rebuild
uv run --no-sync archsearch prepare
# 可选：已有原档时，校验294份冻结来源文件；不联网重新抓取
uv run --no-sync python -m archsearch.nps_data --verify-source-cache .archsearch/downloads/nps-pacific-v1
uv run --no-sync archsearch evaluate --queries src/archsearch/data/queries-nps-pacific.json --output .archsearch/reports/evaluation-nps-pacific.json
```

普通安装不需要原始网页或范围缓存。派生资料随仓库分发；缺失或损坏NPS定位侧车时，全库点层明确退回代表点，基础检索仍可用，重建侧车后重启。升级须重建12980×384索引，可离线复用既有固定模型；旧1807条索引会明确失效。来源采用政府结构化登记事实，提名文件、图片、第三方文本保留各自权利，不统一套用CC0或DataHub许可。见[来源与加工](../src/archsearch/data/NPS-LICENSE.md)及[验收记录](archive/nps-pacific-validation.md)。新增20对中英主题诊断没有人工相关性标注，指标继续为`null`。

### 澳大利亚文化资料与现代登记范围

`australia-nhl-v1`对完整冻结的60个待核业务身份逐条复核，新增59条、Recherche Bay东北半岛（105665）因与既有整体范围关系尚未厘清而保留待核。本批46条Historic、13条Indigenous对象不是全部澳大利亚文化遗产的完整清单，也不是世界遗产新认定。原1940条所有字段、顺序和检索文本完整保留；新资料原名及原始字段保留，不生成历史简介、中文译名或阶段日期。

国家／地区选择Australia可浏览73条；Norfolk Island为1条同对象官方正文与UN M49支持的追加关联。HMS Sirius保留原Location中的Australia及STATE EXT，同时追加NF，不用EXT、船籍、坐标或机构所有权推国家；国家标签计数不可相加作总数。七种资料分组保持不变。

59条都有公开现代登记范围，但没有来源指定代表点；代表点保持空值，不把范围求中心。来源的60个要素、366条闭环、68490个顶点按原WGS84数值和顺序保存，包括Burke／Wills同一业务身份的两个州范围。GDA94到WGS84转换由提供者执行；来源可能概化边界，逐记录没有概化标志，不承诺精确发掘范围或访客可进入。

打开详情后主动点击“查看登记范围”，可在独立Canvas层查看无填色轮廓；来源和许可逐要素保留，明确标为“现代遗产登记范围”。它不表示古址轮廓或历史疆域，也不改变年份、排名、选择或代表点定位。隐藏、关闭或切换资料会清除该辅助层；分享链接保留原有选中与地图年份，重载后仍需主动查看范围。范围不进入目录的代表点／来源点矩形匹配，启用地图范围会排除这些无点资料，清除后恢复。

版本2导出新增`registered_areas`：仅在当前实际显示且遗址、语料、范围版本都匹配时，保存完整原环、提供者身份和逐要素原档SHA／许可；隐藏、失败或旧响应不冒充当前显示。`GET /api/sites/{id}/areas`提供相同原环，`/api/status.registered_areas`单独报告就绪状态与范围要素数，不混入5851个来源点或当前7266个逻辑绘点。范围侧车缺失或损坏时提示修复，基础检索与目录仍可用。

```powershell
# 文本与事实派生只读取随仓库分发的冻结审核资料
uv run --no-sync python -m archsearch.australia_data --rebuild
# 已有125份来源缓存时可离线核验和重建范围
uv run --no-sync python -m archsearch.australia_data --verify-source-cache .archsearch/downloads/australia-nhl-v1
uv run --no-sync python -m archsearch.registered_areas --rebuild
# 只在缺少原几何缓存且需要重建侧车时显式联网；SHA不符会拒绝
uv run --no-sync python -m archsearch.registered_areas --rebuild --download
uv run --no-sync archsearch prepare
uv run --no-sync archsearch evaluate --queries src/archsearch/data/queries-australia.json --output .archsearch/reports/evaluation-australia.json
```

正常启动不需要原页面或GIS缓存，规范化范围随仓库分发；完整原响应、网页缓存和模型不入Git。原档目录可用`--source-cache <目录>`指定，上游变更后不得静默换源。公开GIS／登记结构化事实按CC BY 3.0 Australia保留署名及加工说明；官方网页短引文及其他来源各自保留权利，不扩展许可到整页正文。见[来源与许可](../src/archsearch/data/AUSTRALIA-LICENSE.md)和[本批验证](archive/australia-validation.md)。新增20对主题诊断不预填相关性，未确认人工标注的指标继续为`null`。

### 太平洋与非洲内陆文化资料

`pacific-interior-supplement-v1`在原1800条上追加7处文化对象：Leluh遗址、Likiep历史街区、Badrulchau石柱、Bai Ra Irrai会议屋、Sigatoka沙丘文化遗址，以及Ngongo Mbata教堂与Kindoki考古遗址。依据正式历史名录、文化预备清单和原作者考古文章，经独立代理对照冻结来源复核；不等同于正式世界遗产认定、专家或人工断代确认。该批完成时国家／地区标签仍为197个，资料增长不作为新增国家数。

在地区目录选择Micronesia (Federated States of)、Marshall Islands、Palau、Fiji或Democratic Republic of the Congo即可浏览。Airai会议屋采用经身份桥接复核的一个公开代表点；另外六处保持空坐标，仍可通过原名、目录、来源详情、独立链接和导出使用。Leluh源登记明确Address Restricted；Likiep环礁范围不均值为街区点；Sigatoka冲突点不任选或修猜。启用地图范围会排除无可用点记录，清除范围后恢复。`auth:palau-register:B.NE-4.4`中的点号是身份的一部分，分享与导出保留原值。

七条历史阶段全部为“断代尚未核验”，选择资料保留当前地图年份和成功检索排名。来源没有可采用的历史描述，描述字段保持缺失，资格短摘录在来源中展示。Airai的Wikidata错误美国描述不进入公开描述及检索文本，原始矛盾值保留审计。原1800条字段、顺序、检索文档和两套5739条可绘来源定位保持不变；主图6189个逻辑绘点。

```powershell
uv run --no-sync python -m archsearch.pacific_data --rebuild
uv run --no-sync archsearch prepare
# 可选：验证本机保存的14份必要证据缓存，不联网重抓
uv run --no-sync python -m archsearch.pacific_data --verify-source-cache .archsearch/downloads/pacific-interior-supplement-v1
uv run --no-sync archsearch evaluate --queries src/archsearch/data/queries-pacific.json --output .archsearch/reports/evaluation-pacific.json
```

重建只编译冻结复核事实；升级后重新`prepare`生成12980×384索引并重启服务，可离线复用已下载模型，旧1800条索引会明确失效，BM25保持可用。导出增加本批版本和混合权利说明，不套用其他名录许可。[来源与加工](../src/archsearch/data/PACIFIC-LICENSE.md)及[验收记录](archive/pacific-validation.md)保留定位限制和真实交互证据。新增20对中英诊断不预填相关性，所有未确认标注的评测指标继续为`null`。 首七个专名诊断中，中文E5均未进Top10，英文E5均第1；失败问题完整保留。原文专名可明确使用BM25或地区目录访问，不会隐式切换检索方式。

### 非洲内陆文化资料补充

`africa-supplement-v1`在原1795条之上追加5处来源可追溯的文化对象：刚果（金）的Dimba/Ngovo洞穴群、安哥拉Tchitundu-Hulu岩画复合体、尼日尔Bura与Djado，以及喀麦隆Bafut酋长宫。来源为缔约国提交的UNESCO**预备清单**，不等于已列入世界遗产；该批完成时国家／地区标签仍为197个，未将新增记录数当作新增国家数。

在“国家／地区”选择Angola、Cameroon、Democratic Republic of the Congo或Niger即可浏览；目录选择保留检索排名和当前年份。Tchitundu-Hulu与Bafut使用经独立复核的公开Wikidata同实体代表点；其余3条保持空坐标，仍可通过目录、关键词或语义检索打开来源详情。启用地图范围后，无可用点的记录不入选，清除范围即可恢复；不使用城镇中心代替。原有两套5739条可绘来源定位不变，该非洲批次主图逻辑绘点增至6188，该批连同后续太平洋／内陆资料为6189。导出的多来源说明新增本批版本与混合权利署名，逐条来源保留各自许可，不将官方预备清单套用DataHub许可。

五条文化身份、范围、来源和点位均经独立代理对照冻结证据复核，不是专家或人工断代确认。没有新增建造或使用年份，阶段全部为“断代尚未核验”，选择后保留地图年份；该非洲批完成1800条时为149条已核验、451条证据不足、1200条尚未核验。原1795条字段、顺序、检索文档和来源定位序列保持不变。

```powershell
uv run --no-sync python -m archsearch.africa_data --rebuild
uv run --no-sync archsearch prepare
# 可选：验证本机已保存的16份证据缓存；不联网重抓
uv run --no-sync python -m archsearch.africa_data --verify-source-cache .archsearch/downloads/africa-supplement-v1
uv run --no-sync archsearch evaluate --queries src/archsearch/data/queries-africa.json --output .archsearch/reports/evaluation-africa.json
```

重建只编译随代码分发的冻结复核事实。升级后重新`prepare`生成12980×384向量并重启服务，已下载模型可以离线复用，旧1795条索引会被明确拒绝；BM25保持可用。[来源与许可](../src/archsearch/data/AFRICA-LICENSE.md)和[验收记录](archive/africa-validation.md)保留范围与点位限制。新增20对中英诊断是面向该批的专名及主题探测，不是盲测或相关性确认，所有指标继续为`null`。 本批五个中英专名对照中，中文E5四条未进Top10，失败排名完整保留；原文专名较稀少时可明确选择BM25，并结合国家／地区筛选或直接打开目录。

### 海牙名录中的文化原址与历史建筑

`protection-supplement-v1` 基于UNESCO DataHub `chp001` 的2026-10-31固定版本（CC BY-SA 4.0），完整审查175行：95处新文化地点纳入、35处对应已有实体、25处为已有组成地点、20处暂缓。`whc=false`不代表新遗址；例如Beaufort城堡仍能与既有世界遗产源组成点对照。所有旧1700条的字段、顺序和检索文档不变，不为增长数量重复收录或换用新源坐标。

新增分布为黎巴嫩60、乌克兰22、也门7、布基纳法索3、巴西2、墨西哥1，来源的地区标签数不增加。该名录地域集中，不是全球均匀抽样。包括考古原址、古代寺庙／桥梁、石墓、历史宗教建筑与有正式建筑价值依据的博物馆／纪念馆建筑；它们表示建筑或文化地点本身，不把馆藏物原址换成展示地址。8处纯储藏、避难或现代馆藏设施暂缓，11处与既有城市遗产的范围关系仍待核，660号浴场的组成点名称与正式范围冲突也暂缓。

来源没有逐处英文历史描述或中文原文，因此两种描述均保留缺失，仅使用源英法名称、来源国别事实及资格引用检索，不生成历史摘要或冒充官方中文。保护状态和列入年作为行政来源元数据展示，不能当作建造年；新增95处阶段均为`not_reviewed`，不自动切换地图年份。海牙批次完成时的170条、当前182条补充资料统一使用“文化遗址补充资料”类别，各自许可与具体来源仍可区分。

新批次保留108条原始定位审计、107条可绘文化位置。Menjez的一处石墓组保留12条源点，Mamluk学校组保留2条，不能将一个源条目标签中的两个建筑名称拆成两个坐标。Arqa的一条仓储记录完整留在冻结审计中，标为不可绘原址点；详情说明数量区别，地图和范围匹配排除此点。主代表点保持源`coordinates`的经度／纬度对象；组成串原为纬度、经度，严格转换且保留原序、ID及标签，不平均中心或承诺发掘精度。`geography.point_count`在补充批次仍表示代表点0／1，完整来源记录数量单独展示。

地图定位增加独立`protection-locations-v1`，与原`world-locations-v1`组合；世界遗产1033条／5632点的原始序列未改。全库共1128个有源序列的地点、5739条可绘源记录（含旧源重复），该批完成时主图7206个逻辑绘点，其后连同非洲及太平洋／内陆补充为6189个。`spatial_locations.source_groups`分别绑定数据集、版本、许可、原档SHA和地点身份；详情及导出按地点显示真正来源，不将海牙点标为世界遗产点。任一必需定位侧车损坏或缺失时统一明确退回原代表点，保留基本检索、目录和错误提示，不静默宣称完整多源覆盖。

```powershell
uv run --no-sync python -m archsearch.protection_data --rebuild
uv run --no-sync archsearch prepare
# 可选：已有原始证据缓存时验证固定源与被引用的范围依据，不联网重抓
uv run --no-sync python -m archsearch.protection_data --verify-source-cache .archsearch/downloads/protection-supplement-v1
```

普通运行只读随代码分发的冻结复核、资料、定位侧车和清单。完整源导出、官方登记PDF及机构页面缓存不进入Git；DataHub资料衍生遵循同方式共享，辅助来源不被自动重新许可。升级须重新`prepare`生成12980×384向量并重启服务，已有模型可离线复用。[许可与来源](../src/archsearch/data/PROTECTION-LICENSE.md)及[验收记录](archive/protection-validation.md)说明完整175行审查、地图与检索证据和仍待核的范围。

新增[20对海牙资料诊断查询](../src/archsearch/data/queries-protection.json)，连同既有四套问题分别比较BM25／E5 × 中文／英文，仍不预填相关性。来源只有名称而没有历史描述的条目，E5可能漏掉稀有专名；“寻找 Menjez 的巨石墓群”即未进Top10，失败问题仍在诊断中。界面的“Menjez 原名 · BM25”明确表示按完整来源名称使用关键词基线，点击才同步切换单选模式并发起一次检索，模型未准备时同样可用；它不是语义失败后的隐式降级。原检索模式、来源点范围、年份和历史阶段仍分别保存。

```powershell
uv run --no-sync archsearch evaluate --queries src/archsearch/data/queries-protection.json --output .archsearch/reports/evaluation-protection.json
```

### 南美文化遗址补充

`southamerica-supplement-v1` 增加11条有权威文化资格依据的资料，来自玻利维亚、巴西、智利、哥伦比亚、秘鲁及乌拉圭：Santa Elina、Lapa do Santo、Incallajta、Iskanwaya、Chamangá、El Abra、Monte Verde、Fell洞穴、Huaca Prieta、Pikimachay与La Leona洞穴。新增的是这些国家内的文化原址，197个来源国家／地区标签不变；该批完成时补充资料共75条，其后连同海牙批次共170条，统一显示为“文化遗址补充资料”。原1689条的全字段、顺序和检索文档保持不变，没有用现代城镇、自然山峰、博物馆或重复组成点凑数。

38份来源快照绑定SHA，文化身份、对象范围、地理关联、坐标及许可已由独立代理逐条复核；这不是考古专家或人工断代确认。Wikidata结构化字段保留CC0，官方文保页、论文和UNESCO预备名录的摘录保留各自权利，不将预备名录称作已入选世界遗产。所有新增历史阶段仍为“尚未核验”，未用发现、保护认定、提名或出版年份自动切图；该批结束时149条有来源支持阶段、451条证据不足、1100条尚未核验；当前连同其余补充、NPS、澳大利亚、加拿大、香港、新加坡、巴西及Mérimée批次为3297条尚未核验。

10条采用来源支持的公开代表点。Incallajta使用2006年官方提名表的概略中心，坐标来源与文化资格来源分开保存；Lapa do Santo使用原作者公开的整处岩棚DMS，不替换成某个墓葬的位置。Chamangá采用同实体Wikidata代表点，不声明已经验证位于官方保护边界内，也不将YACARE地图未经核验转换为WGS84。Santa Elina的作者坐标有无效秒数、其他公开点与资料范围冲突，保留`repr_point=null`，不擅自进位修正、平均或补中心；这表示尚未采纳可信公开数字点，不宣称真实位置不明。空坐标资料仍可检索、目录浏览、分享与导出，启用地图范围时不参与匹配。

11条原CC0英文短描述增加忠实简中译文，并经另一代理对照固定实体版本、字段及SHA复核。译文单独标为“中文译文（据 Wikidata 英文）”，保留`translation:wikidata:*`来源与审查，不增添历史年代、用途或故事；没有将它们当作Wikidata原中文。检索共享原文、中文短描述、原有别名与资格短摘录，这些已提交译文不依赖运行期翻译API；可选LLM查询增强另外配置，不会改写来源资料。

```powershell
uv run --no-sync python -m archsearch.southamerica_data --rebuild
uv run --no-sync archsearch prepare
# 可选：已有固定原始来源缓存时，离线校验38份证据，不重新下载
uv run --no-sync python -m archsearch.southamerica_data --verify-source-cache .archsearch/downloads/southamerica-supplement-v1
```

普通安装只需随代码分发的冻结复核、规范化资料与清单，无需完整来源缓存；重建是对已审查事实的确定性编译。该批最初扩展到1700条；当前重新`prepare`生成12980×384向量，已下载模型可离线复用，旧1689／1700条索引会明确失效；BM25保持可用。[来源与许可](../src/archsearch/data/SOUTHAMERICA-LICENSE.md)和[本批验收](archive/southamerica-validation.md)保留具体来源限制与检查结果。

新增[20对南美诊断查询](../src/archsearch/data/queries-southamerica.json)，含命名地点发现与地区主题。它用于BM25／E5 × 中文／英文的排名、耗时比较，不是代表性盲测；四套问题各自有独立标注合同，未确认相关性前指标均为`null`。

```powershell
uv run --no-sync archsearch evaluate --queries src/archsearch/data/queries-southamerica.json --output .archsearch/reports/evaluation-southamerica.json
```

### 北方、岛屿与内陆文化遗址

`regional-supplement-v1` 从实际地图稀疏区域增加26处资料：12处北纬60°以北遗址，12处太平洋岛屿与澳大利亚内陆文化对象，以及Shum Laka、Ishango两处非洲考古原址。国家标签数量不变，扩充的是原有国家／地区内的地点；不会把某个国家已出现一次当作充分覆盖。该批与国家补充共64条，其后连同南美、海牙批次共170条，在界面统一列为“文化遗址补充资料”。

北方资料包括Yana、Zhokhov、Ekven、Mangazeya、Pustozersk、加拿大北方历史遗址和格陵兰原聚落；岛屿与内陆包括关岛拉提石遗址、天宁岛House of Taga、美属萨摩亚炮台、甘比尔群岛历史教堂、查塔姆莫里奥里雕树保护地，以及澳内陆电报站、采金遗迹与历史传教区。完整源点和原代表点一起参与空间缺口诊断；已收录的遗产与组成点不重复新增，未用自然岛屿、行政中心或博物馆陈列位置填空。

23条采用可核的公开代表点。Ipiutak的官方名录为受限地址，保留文化身份与`null`，不把被拒数字点重发到公开清单；Talietumu的Wikidata点与对象范围冲突、Arahurahu尚无可信同对象数字点，均保持空坐标。Arahurahu当前布局重建及古代原址问题仍在详情保留，不声明重建位置或年份等于古代原址。Fort Conger保留81.75°N，Ekven保留西经；Shum Laka使用论文原址坐标而非不完整的预备页坐标；Ishango明确采用原发现地，未混用比利时博物馆位置。代表点及其小数位数不承诺发掘精度。

国家字段沿用既有来源关联代码；实际属地、原始代码和映射依据另外保存。格陵兰保留GL事实，并按官方Greenland遗产页的Denmark成员分组关联DK；不使用Realm上的废弃P297声明，也不声明GL等同DK。太平洋属地按UN M49实际地区映射到界面亚太分区，明确是本地加工，不冒充WHC报告分区或历史主权判断。

77份来源快照通过校验，26条均经另一代理逐条核对原文、身份范围、公开坐标、地区关联、许可和旧资料去重。历史阶段全部仍为“尚未核验”，不触发自动切年。该批结束时为149条阶段已核验、451条证据不足、1089条尚未核验；当前连同其余补充、NPS、澳大利亚、加拿大、香港、新加坡、巴西及Mérimée批次为3297条尚未核验。原1663条全字段、顺序与检索文档保持不变；新增审计范围说明公开保留在地理备注，来源分区、成员映射和位置限制不当作文化资格片段索引。

19条缺少原中文字段的Wikidata短描述，在保留CC0英文原文的同时增加忠实简中译文，逐条由另一代理对照固定实体版本复核。译文不补原文未说的“北极狩猎”、年代或用途；4条authority记录、2条英文缺失和1条已有原中文的记录不改。界面明确标为“中文译文（据 Wikidata 英文）”，来源与导出保留`translation:wikidata:*`引用及原字段／版本／SHA和翻译审查；不冒充Wikidata原中文、专家确认或生成式历史摘要。两种检索共享这些公开原文、译文及国家事实，这些已提交译文不依赖运行期翻译服务；可选LLM查询增强不会覆盖原译文或来源。

BM25 对 Unicode 词做 NFKC 与大小写归一。连续汉字保留完整串和相邻双字片段，查找“西伯利亚”“电报站”可匹配较长中文描述。标点、拉丁字母和数字会隔开汉字片段。中文关键词建议至少两个字，单字只匹配独立的单字词，部分双字片段重叠也可能命中。字词匹配字段包括中文描述、译文和参与检索的资格短摘录。地区成员及位置限制说明属于来源元数据。

当前词法版本 `unicode-han-bigram-v2` 会把可按 Unicode 规范分解还原到 a–z 的拉丁变音字母归到基本字母，例如 `Gorée` 与 `Goree`。`ø`、`ł` 等独立字母仍保留。这个规则同样用于命中字段说明，结果、详情和导出的原文仍使用来源拼写。BM25 评测报告在 `lexical_contract` 记录此版本及归一规则。E5 使用已有的原语料文本和向量。

```powershell
uv run --no-sync python -m archsearch.regional_data --rebuild
uv run --no-sync archsearch prepare
# 可选：已有原始审查快照时验证77份来源文件，不联网抓取
uv run --no-sync python -m archsearch.regional_data --verify-source-cache .archsearch/downloads/regional-supplement-v1
```

重建只编译随代码分发的冻结复核事实；普通安装不需要原始页面或PDF缓存。`regional_supplement_review.json`、`regional_sites.json`与`regional_manifest.json`分别保存复核、规范化记录与来源合同，固定排序前缀为`regional-supplement-v1:`。该批首次扩充到1689条；当前完整语料，重新`prepare`生成12980×384索引，已下载模型可以离线复用。个别来源点缺失不影响基本检索、目录、分享和导出。[许可与加工](../src/archsearch/data/REGIONAL-LICENSE.md)逐条保留权利边界。

[区域验收记录](archive/regional-coverage-validation.md)说明完整来源审查、中文匹配修复、真实离线浏览器和同口径空间诊断。632个固定粗网格样点中距现有资料点超过1000km的数量由129降至34；这不是全球面积或考古覆盖率，许多小岛不在该网格内。

新增[20对地区诊断查询](../src/archsearch/data/queries-regional.json)，用于比较BM25／E5 × 中文／英文在这些新增主题上的排名与耗时；这是针对本批的诊断集，不是代表性盲测。原两套查询保持不变，全部相关性标注仍待人工确认，评测指标为`null`：

```powershell
uv run --no-sync archsearch evaluate --queries src/archsearch/data/queries-regional.json --output .archsearch/reports/evaluation-regional.json
```

### 补充国家文化遗址

`country-supplement-v1` 补齐固定世界遗产来源中没有文化／混合名录记录的37个缔约国标签，并加入列支敦士登。197个标签是196个公约缔约国与列支敦士登的来源关联集合；它不等于全球所有主权国家、属地或每个地区都已有充分资料。新增38处包括马图皮洞穴、Abourma岩画、Banwari Trace、Arai Te Tonga、Nanumea旧机场和Gutenberg城堡等可核对的固定文化对象，独立列为“补充国家文化遗址”，不将其全部称为已列入世界遗产。

新增记录使用 `wd:Q…` 或 `auth:<来源>:<稳定标识>`，逐条保存文化身份依据、来源国家与分区、坐标语句或权威原始坐标、许可及独立代理复核记录。153份不同来源快照以SHA256绑定，只有事实、短摘录和校验清单进入Git，完整页面及PDF缓存不入Git。Wikidata只用于可核对的结构化身份、别名和位置，文化资格需要另一个权威来源。科威特宫殿错误描述、城镇坐标、自然山峰和相邻地点的坐标均不作替代证据；利比里亚坐标保留所选preferred语句，不平均多个来源点。

35条有可核代表点，基里巴斯Betio海岸观察员纪念物、瑙鲁Anibare旧日军碉堡与Father Kayser纪念标记、纽埃Nukai Peniamina墓3条暂未取得可信公开数字坐标，保留 `repr_point=null`。这表示当前资料缺少可核坐标，不宣称遗址真实位置不明；这些记录仍可检索、筛选、分享和导出，“定位选中”不可用，也不会补零坐标或岛屿中心点。瑙鲁来源为拟议遗产名录，不表述为已正式指定保护地。来源国家是记录关联，不根据代表点推断疆域归属。

独立代理该批复核的是文化对象、来源关联、坐标与许可，未完成新增断代阶段复核，因此新增38条全部为“断代尚未核验”，不触发自动切年。该批完成时为149条阶段已核验、451条证据不足、1063条尚未核验；当前连同其余扩充、NPS、澳大利亚、加拿大、香港、新加坡、巴西及Mérimée批次为3297条尚未核验。新增检索文本使用原始描述、国家关联事实和资格短摘录；审计中提及的被排除对象不进入检索文档。原1625条规范化记录及检索文档保持不变，该批扩至1663条；当前完整索引为12980×384。

随代码分发的冻结复核清单可完全离线重建：

```powershell
uv run --no-sync python -m archsearch.supplement_data --rebuild
uv run --no-sync archsearch prepare
# 可选：已有原始审查快照时验证153份源文件，不下载页面
uv run --no-sync python -m archsearch.supplement_data --verify-source-cache .archsearch/downloads/country-supplement-v1
```

`country_supplement_review.json` 固定审查事实、原1625条合同与独立复核；`supplement_sites.json` 按 `SHA256("country-supplement-v1:"+id)` 排序；`supplement_manifest.json` 冻结编译结果、国家标签、坐标依据和来源快照SHA。重建是对已审查事实的确定性编译，不是自动抓取并重新认定权威页面；源快照缺失不影响普通安装和运行。后续来源更新需要重新复核并发布新版清单。[来源与许可](../src/archsearch/data/SUPPLEMENT-LICENSE.md)保留逐条权利状态与加工范围；[验收记录](archive/country-supplement-validation.md)说明来源复核、检索与真实离线浏览器结果。

### 南极历史资料与极区定位

[ATS APA数据库](https://www.ats.aq/devph/en/apa-database)采用2026-11-04冻结快照：182条中纳入91条正式、未撤销的HSM，排除84条ASPA与7条ASMA；本批来源缺号12、13、25、31、58保持缺号。`ats:hsm:<编号>`与来源内部ID分别保存，查询响应及91份详情的SHA256随 `polar_manifest.json` 冻结。资料按[ATS版权声明](https://www.ats.aq/e/copyright.html)遵循CC BY 4.0，未收录照片、视频或其他媒体；具体署名与加工见 [ATS许可](../src/archsearch/data/ATS-LICENSE.md)。

新91条均保留原文与来源核对记录，历史阶段为“断代尚未核验”，不把保护认定年转成建造年。原1534条的文件、原文、坐标与阶段不覆盖改写；已有149处有来源支持阶段、451处证据不足。南极批次完成时有1025处阶段尚未核验，当前连同其余补充、NPS、澳大利亚、加拿大、香港、新加坡及巴西、Mérimée批次为3297处。国家筛选不将提议方、管理方或探险队国籍变为南极主权归属。

91条中90条有源坐标：34号仅在来源DMS明确时换算；95号San Telmo沉船真实位置未知，最后目击参照只保留在原文，不作为遗址坐标。未知点的 `repr_point` 为 `null`、`point_count` 为0，继续参与检索、目录、分享和导出，不绘制标记。各资料遵循其固定的来源定位合同；ATS及文化遗址补充资料允许有依据地保留空代表点和原因，公开范围不转成替代点。

1、24、80号保留超出Web Mercator范围的原始纬度，主图不夹取。页面可展开“南极定位示意”，以南极点为中心的球面近似方位等距投影显示90处源坐标，并单列未知位置资料。本地Natural Earth仅为现代自然地理参照，未重建古海岸或国界；极区示意不是测绘图或历史疆域图。点击或Enter／空格打开详情，方向键及Home／End可访问重合点；“查看极区位置”定位独立视图，保留主地图年份、视角和检索排名。本地轮廓失败时仍保留点位、网格及明确错误提示。完整目录暂未加载时，可凭已读取的ATS详情定位，明确标注“仅已读详情，完整目录未就绪”；目录恢复后替换为完整91条。

从固定原档重建南极派生资料：

```powershell
uv run --no-sync python -m archsearch.polar_data --rebuild --download
uv run --no-sync archsearch prepare
```

默认源缓存 `.archsearch/downloads/ats-hsm-v1/` 不入Git；已有缓存可省略 `--download`，或使用 `--source-cache <目录>`。下载拒绝与冻结SHA不符的更新；运行期不访问ATS。规范化资料已随代码分发，普通安装不必下载源缓存，只需重新 `prepare` 更新E5索引。实际来源、离线交互及验收见 [南极扩充记录](archive/antarctic-coverage.md)。

### 保留的600条资料与断代核验

原500条的ID、原文及名称／位置记录分期证据保持不变，原抽样矩形和 `roman` 条件只约束这批资料。新增资料使用 `wd:Q…` 命名空间ID，`historic-site`（历史遗址）类型用于全球古代至近现代资料。两批共享原文检索流程；原500条的其他类型标签也继续保留。

新增100条按东亚20、南亚15、西亚及中亚15、非洲15、欧洲10、北美10、南美10、大洋洲5分配；默认阶段的年代分组为公元500年前50条、501—1500年25条、1501—2024年25条。策展候选经过来源核对后，按 `SHA256("global-history-v1:"+id)` 固定排序；这是一份配额策展样本，并非对全球遗址的随机代表性调查。

`global_sites.json` 保存新增资料；`chronology.json` 分别保存600条核验记录和有来源支持的历史阶段；`global_manifest.json` 冻结ID、配额、来源版本与SHA256。加载时离线校验全部文件。原500条仍可用原固定归档独立重建，新增资料以冻结的策展清单和引用摘录复核，不依赖运行时抓取来源页面。

阶段区分建造、使用、改建、毁损及其他事件，记录原文摘录、来源、日期精度和默认阶段。明确单年、约略年份、区间及仅有时期描述分别保存；世纪边界只用于浏览，不意味着整个世纪持续活动。未找到独立断代证据的原记录显示“已核验，断代未确定”，不把 Pleiades 名称／位置的起止年份换成遗址生命周期。核验由代理对照来源进行，方法与范围随记录保存，不标成人工或专家确认。

原600条资料中149处有176个来源支持阶段（原500中49处、新增100处），451处保持断代未确定。新增100条的109个阶段由另一代理逐条核对出处、摘录、事件类型和精度；28个阶段为明确单年。后续增补莎士比亚墓的1616年埋葬事件及圭亚那6个历史阶段，当前共156处、183个有来源阶段；另有452处证据不足、3297处尚未核验。地理去重按实体身份与资料颗粒度处理，整体遗产范围仍可能覆盖原语料中的单体遗迹（如迦太基整体遗产与一处罗马别墅），不宣称空间互斥。

新增记录的身份、别名和可核对代表点来自固定版本 Wikidata，权威遗产页面或考古文献提供历史阶段。UNESCO描述遵循 CC BY-SA 3.0 IGO，Wikidata结构化资料为CC0；其他文献仅保留引用与短摘录，各自许可见记录。代表点始终不是实测发掘坐标。

<a id="development"></a>

## 开发、重建、评测与API

### 模型与本地数据准备

本地服务的宣传首页为 `http://127.0.0.1:8000/`，检索工作台位于 `/explore`，API 状态地址为 `/api/status`。首次准备下载固定版本 E5 模型（单份权重约 471 MB）并构建 `12980 × 384` 向量，需要联网。升级语料后须重新运行 `prepare`，旧索引会被明确识别为失效；已下载模型可离线复用。基础检索后续只使用本地资源；首次查询包含模型加载，后续复用编码器。基础 E5 采用 CPU 推理，运行不需要 Node.js 或外部模型 API 密钥；可选 LLM 增强通过页面设置中的 OpenAI 兼容 API（或 `.env` 配置的 OpenAI 兼容 API / 原生 Ollama）提供，见[模型设置](llm-search.md)。

`/api/status` 的语义就绪状态表示本地资源已校验，首次查询可以按需加载编码器。模型加载、编码和 RRF 多查询评分与状态读取使用独立的锁。一次语义检索始终核对同一份模型和向量，发现准备中的资源变化时返回可重试的 503。BM25 可独立运行。

同一索引目录的 `prepare` 跨进程排队。新版以 `manifest.json` 作为提交点，先写入由 SHA-256 命名的向量文件，再替换清单。清单替换失败时，上一份清单及其向量可以继续读取。新版服务兼容读取旧清单引用的 `embeddings.npy`，现有有效索引可直接复用。

默认模型、索引与报告在当前工作目录的`.archsearch/`。可用全局参数 `archsearch --home <目录> prepare`指定其他目录，serve和evaluate使用相同目录；该参数应放在子命令前。准备完成后再次prepare会校验并复用模型、重建索引。安装若受本机镜像配置影响，可用 `uv sync --locked --dev --default-index https://pypi.org/simple`明确选择官方源。

已提交的 `src/archsearch/data/` 包含原500条规范化地点、所选ID、清洗清单和新增全球资料及阶段核验文件，可直接离线读取。以下命令只重新生成原500条，不覆盖全球策展记录：

```powershell
uv run --no-sync python -m archsearch.corpus --rebuild --download
```

归档缓存位于 `.archsearch/downloads/`。清单记录原始归档与语料SHA256、源版本、筛除计数和加工规则：经纬度矩形 `[-6,29,37,46]`、有效代表点、六类人工遗存、名称或位置的 `roman` 分期证据，再按 `SHA256("mvp-v1:"+id)` 排序取500条。7,849条符合条件；全部原始分期、原文和贡献者继续保留。

依赖固定使用官方PyPI与PyTorch CPU源，模型下载缓存、虚拟环境和索引不进入Git。仓库维护者可运行 `./scripts/github_admin.ps1 -Operation Verify` 回读PR保护设置；该脚本从本机Git Credential Manager读取身份，凭据仅存于进程内存。

### 前端开发与持续集成

前端源码位于`src/archsearch/frontend/`，审批回归为`approval.test.ts`，均使用严格TypeScript。开发需要Node.js 24与pnpm，版本由根`packageManager`固定为11.25.0；依赖由根`pnpm-lock.yaml`管理：

```powershell
pnpm install --frozen-lockfile
pnpm typecheck
pnpm build
pnpm test:frontend
pnpm test:workflows
```

`pnpm build` 按 `tsconfig.frontend.json` 将 `src/archsearch/frontend/` 下的 8 个核心 TypeScript 模块（`app.ts`、`research.ts`、`map-view.ts`、`history.ts`、`registered-areas.ts`、`llm.ts`、`comparison.ts`、`workspace.ts`）编译到 `src/archsearch/static/` 并生成各自 `.js.map` source map，随源码同步提交；应用逻辑只编辑 TypeScript，不手工修改生成文件，Leaflet 1.9.4 保留本地原版第三方资源。测试执行实际助手源码，覆盖竞争请求、三态断代、成功快照、双图同步、工作台折叠、LLM 配置、天地图回退与登记范围显示。宣传首页 `landing.html` 保持零 `<script>` 纯静态 HTML + CSS。运行仍只需 Python 和已生成静态资源，Node.js 与 pnpm 仅用于开发构建。

CI在Windows与Ubuntu执行Python锁定安装、Ruff、mypy、pytest，以及pnpm冻结锁文件安装、TypeScript检查、构建、前端交互助手测试和真实Octokit回归；同时校验编译产物与源码一致，不下载模型或全量资料。`main`要求一个批准及`quality-gate`，管理员同样受约束，禁止强推和删除。默认分支的`workflow_run`核实可信仓库、作者、分支、最新CI及当前head后，由Actions机器人批准并自动squash合并；审批任务不检出或运行PR代码。

每批合并后，备份旧head并保存工作区；确认远端开发分支仍为已合并head，才使用明确旧SHA的`--force-with-lease`对齐main。租约失败停止同步，保留远端新增提交。

### 检索与 API

两种检索共享`build_document()`构造的原文，包含名称、别名、类型、描述及补充记录。地图年份不筛选检索候选；可选LLM仅改写查询并融合排名，不作历史政治归属推断。BM25使用正Robertson IDF、k1=1.5、b=0.75；无词项匹配就返回空结果。英文词语、地名和已有中文别名适合关键词基线，中文零命中不意味着资料不存在相关地点。

语义检索使用 [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small)，固定revision `fd1525a9fd15316a2d503bf26ab031a61d056e98`。文档添加`passage: `、查询添加`query: `，L2归一化后以NumPy精确点积排序。两种方法共享多语种来源文本，包括可用的官方中文描述。超过512 token的文档会被截断，BM25仍使用完整词项；完整原文保留。相似度是排序分数，不是相关概率，候选仍需人工核验。

索引绑定地点顺序、检索文本hash、模型revision、前缀、归一化和模型文件校验和。缺失或损坏时明确标为未就绪，语义请求返回503；BM25继续可用，不进行隐式替代。修复后可刷新状态；模型加载失败时重新prepare并重启服务。

| 接口 | 用途 |
| --- | --- |
| `GET /api/status` | 语料版本、数量、语义状态、历史版本与年份、LLM 公开配置，以及独立源点、省区索引和现代登记范围就绪状态 |
| `GET /api/maps/modern` | 现代底图配置（获授权的天地图浏览器端 Key、已核验审图号与来源链接，或本地自然轮廓降级状态） |
| `GET /api/history/boundaries?year=...` | 本地年度政权疆域 GeoJSON、原始区间、来源与帧元数据 |
| `GET /api/facets` | 类型 ID、中文标签和数量 |
| `GET /api/coverage` | 全库国家／分区、来源、断代三态、定位三态及两类官方名录覆盖分母 |
| `GET /api/subdivisions` | 按国家／地区返回来源省／地区索引选项与计数（如 `?country=CA`、`?country=HK`） |
| `GET /api/catalogue` | 全库定位目录，含原 `repr_point`、定位状态、完整 `source_points` 及同序来源标签，可选 `country`／`region`／`type` 交集 |
| `GET /api/sites` | 无查询分页目录，`offset` 及 `limit`（1—100），支持国家／分区／省区／类型、可选断代状态和 `bbox` 取交集，返回实际匹配方式与定位版本 |
| `POST /api/search` | 查询、模式（`semantic`/`bm25`）、筛选与可选 LLM 查询增强及 RRF 排名 |
| `GET /api/llm/config`、`POST /api/llm/config` | 读取／应用当前服务内存中的模型配置，不回传密钥 |
| `POST /api/llm/models` | 根据草稿地址和密钥获取模型列表，支持 OpenAI 兼容 API 与原生 Ollama |
| `GET /api/sites/{id}` | 原文、别名、代表点、分期证据、多来源、核验状态、历史阶段和默认阶段 |
| `GET /api/sites/{id}/subdivisions` | 指定遗址的来源省／地区关联与依据 |
| `GET /api/sites/{id}/areas` | 独立现代登记范围原环、来源 SHA、版本与许可；无范围与未就绪分开表示 |
| `GET /api/sites/{id}/locations` | 原代表点与已审可绘定位序列分别返回，按地点绑定真正来源、组合版本、标签和许可；无效侧车 503，不影响基础检索 |
| `GET /openapi.json` | 完整接口与字段定义 |

地图目录示例：`GET /api/sites?bbox=-60.05,-3.16,-60,-3.10&limit=50`。`bbox`只接受单个1—200字符的十进制CSV，四个数均须有限，经度为±180°、纬度为±90°，南界小于北界；全经度请用`-180,south,180,north`。响应回显`bbox`并提供`spatial_match_mode`与`spatial_version`；`GET /api/catalogue`拒绝`bbox`，仍用作全库来源点缓存，`POST /api/search`也不接受此字段。

断代目录示例为 `GET /api/sites?country=CA&chronology_status=reviewed`。可选参数 `chronology_status` 接受单个 `reviewed`、`insufficient` 或 `not_reviewed`，响应回显已应用的值。分享使用 `browse_chronology`，版本2导出的 `browse.chronology` 保存已成功显示的条件。省略参数的旧链接仍显示全部断代状态。

搜索请求示例：

```json
{"query":"罗马时期的剧场","mode":"semantic","type":"theatre","limit":10}
```

`mode`支持`semantic`或`bm25`；type、country、region可省略或为null，country为来源ISO双字母大写代码，region从coverage列表选；limit默认10、范围1—50。过滤采用交集，空候选不进行查询编码。空查询、超过500字符、未知／空筛选及额外字段返回422，未知地点404；目录GET也拒绝重复参数。响应包含Site、分数、词面匹配字段、耗时和语料版本；匹配字段不是模型的因果解释。增强请求额外带`enhance:true`及已应用配置的`llm_revision`，响应`enhancement`保存实际模型、查询和融合／回退状态，具体见[LLM接口说明](llm-search.md#分享导出与接口)。

### 可复现评测

`src/archsearch/data/queries.json`提供20对中文和忠实英文查询。相同语料分别运行BM25/E5 × 中文/英文四组；中文组体现跨语言检索，英文组提供同语言对照。中文BM25的劣势不能单独证明语义排序普遍更优。

```powershell
uv run --no-sync archsearch evaluate
uv run --no-sync archsearch evaluate --queries src/archsearch/data/queries-global.json --output .archsearch/reports/global-queries.json
```

默认生成`.archsearch/reports/evaluation.json`、`evaluation.pool.json`及带签名的空白标注模板。`--output`接受JSON文件路径。报告独立记录固定预热查询的冷启动时间，四组均值、中位数和p95仅统计预热后的编码与检索，不包括下载。

人工标注流程：

1. 将报告`artifacts.qrels_template`指向的模板复制为`.archsearch/reports/qrels.reviewed.json`。
2. 填assessor；为四组Top10并集的全部候选填写relevance（0不相关、1部分相关、2高度相关）与原文依据evidence。
3. 核实全部20个问题后，将confirmed设为true，保留原有语料与查询契约hash。
4. 运行：

```powershell
uv run --no-sync archsearch evaluate --qrels .archsearch/reports/qrels.reviewed.json
```

未提供、未确认、未完成标注或检索失败时，metrics保持null。过期语料/查询、未知或重复ID、缺失依据及未知字段会被拒绝。模板升级会生成新签名文件，不覆盖已有人工标注。

Recall@5以已标注相关地点为分母，nDCG@10采用分级收益；候选池未穷尽全库全部相关地点，因此不能称为全库真实召回率。无已标相关地点的问题不参与指标均值，报告保留计数与覆盖范围。

### 验证

改动接口时可先快速回归检索、疆域 HTTP 缓存、模型配置与语义并发。

```powershell
uv run --no-sync pytest tests/test_api.py tests/test_llm_api.py tests/test_semantic_concurrency.py
```

接口用例使用小型地理夹具，调用实际路由、中间件和检索引擎。默认应用装配由离线状态和目录用例覆盖，地区整合用例继续验证随仓语料、来源坐标、辖区和登记范围。

提交前运行全量检查。

```powershell
uv run --no-sync python -m archsearch.corpus
uv run --no-sync ruff check .
uv run --no-sync mypy src
uv run --no-sync pytest
```

真实模型离线查询与浏览器交互另行本地验证；CI使用小型确定性夹具验证状态、排序与错误处理。

### 交付流程

初始化 `main` 后，所有功能在 `feature/dev` 开发。每个完整功能批次同步本文档，经过本地检查、独立审查和 CI，再由 GitHub Actions 机器人批准并 squash 合并；`main` 要求 `quality-gate` 和一个批准。

输入中文研究问题，在结果列表与常开同步双图间双向定位，通过新版三页签遗址档案弹窗查看中英对照正文、纵向分期证据、代表点精度与原始来源。工作台支持本地多语言语义检索与可选 OpenAI 兼容 API 查询增强，后端接口同时保留 BM25 基线、多维筛选及原研究问题、全球问题和地区诊断双语评测查询。

<a id="remote"></a>

## Windows与Mac远程访问

### Windows运行，Mac展示

Windows终端保持`archsearch serve`运行；两端Tailscale应登录同一tailnet并允许相互访问。Windows执行：

```powershell
tailscale status
tailscale serve --bg 8000
tailscale serve status
```

按首次HTTPS配置提示完成设置，将输出的`https://<设备名>.<tailnet>.ts.net`地址复制到Mac浏览器。该地址通过 [Tailscale Serve](https://tailscale.com/docs/features/tailscale-serve)代理本机`127.0.0.1:8000`，只在获准的tailnet内访问。Serve需要后端服务持续运行。

演示前在 Mac 验证宣传首页、中文语义查询、常开双图同步与年代联动、地图点选、遗址档案弹窗及右上角“设置”。历史疆域和自然地理轮廓由 Windows 本地服务提供，天地图由 Mac 浏览器依应用授权直接请求。无法访问时先确认 Windows 服务、两端在线状态与 tailnet 访问策略，再检查 `tailscale serve status`。

<a id="appendix"></a>

## 界面实景与本地汇报

### 最新界面实景

首页和“寻找佛教石窟”的检索实景取自 `global-v29`，其余图片展示相应操作界面。资料数及服务状态以本机运行时显示为准。

1. **宣传首页首屏（`/`）**展示遗址图版与实时语料概览，保留五项顶部导航。

![考古图志宣传首页首屏](landing-hero.webp)

2. **工作台初始态（`/explore`）**：居中检索框、下方直接展开的中文示例与右上角状态灯“设置”按钮。

![工作台首屏聚焦检索与中文示例](workbench-idle.webp)

3. **研究工作台展开态**：检索“寻找佛教石窟”后的新版中文结果概要、10 条候选资料与莫高窟公元 366 年双图对照。

![研究工作台展开态：中文结果概要与莫高窟公元366年双图对照](../src/archsearch/static/landing/workbench.webp)

4. **双图对照特写**：莎士比亚墓在现代天地图（`GS(2026)4921号`）与公元 1616 年历史疆域上的常开同步对照，展示左侧自动收起缩放控件与半透明地图角标。

![莎士比亚墓现代天地图与公元1616年历史疆域双图对照](../src/archsearch/static/landing/compare.webp)

5. **新版遗址档案弹窗（`ARCHIVE DOSSIER`）**：四列暖石色对齐核心指标栏、三页签切换、中英对照描述与纵向年代时间轴。

![莎士比亚墓新版遗址档案弹窗](../src/archsearch/static/landing/evidence.webp)

6. **窄屏移动端布局（`390×844`）**：紧凑搜索栏与上下排列的现代天地图及历史政权疆域双图。

![390px 移动端双图对照](mobile-compare.webp)

历史版本各批次的离线验证、接口与数据核验记录见对应 `docs/archive/*-validation.md` 及 [历史地图验收](archive/history-validation.md)。人工相关性标注未完成，性能或界面检查通过不等于检索相关性已获证明。

### 本地阶段汇报

`ai_archaeology_proposal/` 保存原开题模板与本地演示材料，整个目录按要求由 Git 忽略，不随仓库推送。2026-10-28 的 MVP 汇报位于 `ai_archaeology_proposal/mvp_progress_2026-10-28/`，包含 LaTeX 源码、真实界面与语料图、逐页讲稿，以及可全屏播放的 PDF。

在该目录执行 `./build.ps1`，使用 XeLaTeX 编译两次，生成 `考古图志_MVP阶段汇报_2026-10-28.pdf`。需要 Beamer、ctex、xeCJK、fontspec、TikZ 等标准宏包，字体随材料附带。汇报区分已实现功能、历史验收与待完成人工标注，未将运行耗时或界面测试解释为检索相关性效果。
