"""Synthetic V4 routing cases independent of the benchmark or a model."""

import pytest

from archsearch.routing import RouteReason, route_reason


@pytest.mark.parametrize("query", [
    "Find the early medieval Romanesque abbey near the north bank in Flanders",
    "Where was the sanctuary of Orlando?",
    "Find ancient records of O'Connor's landing",
    "Find ancient sites between 500 and 300 BC",
    "Show villages between 460 BCE and 290 BCE",
    "寻找公元前三世纪天山北麓的石构村落遗迹",
    "寻找与航海相关的遗迹",
    "与生活用水有关的遗址有哪些？",
    "查找和平纪念碑",
    "查找埃及北部的聚落",
    "寻找共和国时期的雕塑",
    "查找同时期的北岸遗迹",
    "查找「日与月」塔",
    "查找“水库、堤坝和渠道”纪念馆",
    'Find "North and South" in the park',
    "Find 'Stone or Bronze' in the park",
    "Find ＂Mountain ＡＮＤ River＂",
    "Where is the east gate?!",
])
def test_single_lookup_skips_planning(query: str) -> None:
    assert route_reason(query) == "single_intent"


@pytest.mark.parametrize(("query", "reason"), [
    ("日晷与水钟有什么区别？", "comparison"),
    ("COMPARE the two settlements and list their dates", "comparison"),
    ("The northern fort vs. the southern fort", "comparison"),
    ("查找又名云溪的旧城", "alias"),
    ("查找也被称为赤水关的城门", "alias"),
    ("Find North Hill, ALSO  KNOWN AS Hilltop", "alias"),
    ("Find the old port, a.k.a. the east harbour", "alias"),
    ("查询与采石场和矿井有关的设施", "multiple_parts"),
    ("查找古桥和驿站相关的遗址", "multiple_parts"),
    ("Find towers and walls between 500 and 300 BC", "multiple_parts"),
    ("查询钟楼及鼓楼", "multiple_parts"),
    ("桥梁、隧道以及道路的年代", "multiple_parts"),
    ("位于河畔且有防御工事的聚落", "multiple_parts"),
    ("在哪里建造？何时废弃？", "multiple_parts"),
    ("查找「白云」和「东海」", "multiple_parts"),
    ('Find "Hill and Dale" ＡＮＤ "North Meadow"', "multiple_parts"),
    ("Find wooden OR stone houses", "multiple_parts"),
    ("When was it built? Who rebuilt it?", "multiple_parts"),
    ("Find a hilltop settlement; identify its water source", "multiple_parts"),
])
def test_explicit_structure_requests_planning(query: str, reason: RouteReason) -> None:
    assert route_reason(query) == reason
