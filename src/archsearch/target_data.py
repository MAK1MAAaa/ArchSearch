"""Append a small, independently verified set of named cultural places offline."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from archsearch.domain import Site
from archsearch.supplement_data import (
    CoordinateEvidence,
    IdentityReview,
    SourceArtifact,
    base_contract,
)

DATA_DIR = Path(__file__).with_name("data")
VERSION = "named-places-v1"
CORPUS_VERSION = "global-v19"
SPEC_FILE = "target_review.json"
SITES_FILE = "target_sites.json"
MANIFEST_FILE = "target_manifest.json"
SPEC_SHA256 = "636dd971a74da8e0bfd92028fedf7a29a696c318a761913e6900709800fbe9b0"
SITES_SHA256 = "6764fe78b83500fe5a7b58a270c329d52d31ee51d42b096a8df024d0d4f129d3"
MAX_ARTIFACT_BYTES = 1024 * 1024


@dataclass(frozen=True)
class NamedPlaceCohort:
    version: str
    corpus_version: str
    file_prefix: str
    review_sha256: str
    sites_sha256: str
    country_labels: tuple[tuple[str, str], ...] = ()

    @property
    def filenames(self) -> tuple[str, str, str]:
        prefix = self.file_prefix
        return f"{prefix}_review.json", f"{prefix}_sites.json", f"{prefix}_manifest.json"


ORIGINAL = NamedPlaceCohort(VERSION, CORPUS_VERSION, "target", SPEC_SHA256, SITES_SHA256)
GUYANA = NamedPlaceCohort(
    "guyana-named-places-v1",
    "global-v20",
    "guyana",
    "b60e4d13bd63e7ea1a74085a4931925fba0c7910d76778497346819923618904",
    "42309086e8ed2a5f01f92e68d6bd09529dc28ea5b75d2946348fb578a5831a80",
)
IRELAND = NamedPlaceCohort(
    "ireland-public-monuments-v1",
    "global-v21",
    "ireland_nms",
    "a652dce6ae63d6a940667bfe83acf3094a86b18edd6d06d2a60b3c42d00b929a",
    "323e9e5300416db7337fb177df017b60f6d35edddbd7970168c86537b17c7902",
)
ANDALUCIA = NamedPlaceCohort(
    "andalucia-reca-v1",
    "global-v21",
    "andalucia_reca",
    "b518958cec6782751bb246d32979c06b9186c493171bcc783defc73e2c6bdc75",
    "35fff33b680ce7a40991976fee121bd0beeeba1800d09c82b8be04984c87f321",
)
TAIWAN_ICULTURE = NamedPlaceCohort(
    "taiwan-iculture-v1",
    "global-v21",
    "taiwan_iculture",
    "0ddff3d9dd12b60cc7f54d23fef8c10ab4d514723c9f0119422fdf80db193075",
    "860b2e16629089779e33699a8ba7f6bd06c3fdc020e934c88bc8ce824e4bb8ca",
    country_labels=(("TW", "Taiwan"),),
)
MEXICO_SIC = NamedPlaceCohort(
    "mexico-sic-public-archaeology-v1",
    "global-v21",
    "mexico_sic",
    "45793ce985a6ba2dd4035c9b58d7786943872ee5287a97d4f77c18162fbd08b4",
    "9f1b3d27dfcfe2ed2b631e9f3cd140c8c660425fa4d2e5d4b2e46d7a87753286",
)
FINLAND_VARK = NamedPlaceCohort(
    "finland-vark-public-v1",
    "global-v21",
    "finland_vark",
    "9d487a5e46f31f671254b4ae7184a0c245c178265cdf53b83a97b11eaeb290b8",
    "fb4e142b0f9517ae9e82328f8394c7d985692efb84a846b855cab476ce5270fa",
)
WALES_CADW = NamedPlaceCohort(
    "wales-cadw-public-v1",
    "global-v21",
    "wales_cadw",
    "800a7f09b32eb1d0a0e605895e42d60c5b6073a1ffe4a32470333669c3ecafd4",
    "f142e838e97dcd2545fc52c36827f0dbc448722c8ef6a58a96d0cf42ef435eb7",
)
THAILAND_FAD = NamedPlaceCohort(
    "thailand-fad-public-v1",
    "global-v21",
    "thailand_fad",
    "1cc7aecfdb0cb1b2925e15c4dc4c6587b8d6451b19a1a2e63929fc371f0fc44c",
    "9ee26d0b20abf35338d93430a812c06df435bffe827654d4081154d1670c08d4",
)
AFRICA_VISIT = NamedPlaceCohort(
    "africa-public-visit-v1",
    "global-v21",
    "africa_visit",
    "184d58133b5930819d4209057789071e0998c8a88b09434934403364a7fd3d76",
    "f16570a0fe066763579adadc8b440622378bce8cffa3bd23e4a7a10ab6788155",
)
SCOTLAND_HES = NamedPlaceCohort(
    "scotland-hes-public-v1",
    "global-v21",
    "scotland_hes",
    "1db3d61d10a10bc8d59c6fb725b21a99b7b564a46da46578c896b4551e902e86",
    "b8b553b4026ce9ac1f2def85457fd85c300f6651e636d96e1f5db8797dd04723",
)
CARIBBEAN_NRHP = NamedPlaceCohort(
    "caribbean-nrhp-public-v1",
    "global-v21",
    "caribbean_nrhp",
    "697c34f8caf877b70fda7f2f7b47d1803ce8bbad414d8c8a40d936480916c88c",
    "8899b0b29eec454e2e7f1f71241c02a01ee809319dafb49dc8992ae0c1f3e2d3",
    country_labels=(("PR", "Puerto Rico"), ("VI", "United States Virgin Islands")),
)
PERU_PUBLIC = NamedPlaceCohort(
    "peru-mincul-public-v1",
    "global-v21",
    "peru_public",
    "fd042f30ff3f8719364f132e085b2d019c08d10920833e18ed62ef0fd37eba77",
    "b77b25d193ba22505e0255a93863e794eb2ab8a70e822a5f8f83d7c1708f1dcf",
)
INDIA_ASI = NamedPlaceCohort(
    "india-asi-public-v1",
    "global-v21",
    "india_asi",
    "df0e2c551a3a2a96686f0b595221bdb935d3c4d930d80442474c4b93e8763d37",
    "3647c59d3957018304bd9226faa2faa9792648de152aa27eeeb2684fcfc49c4d",
)
INDIA_ASI_NEXT = NamedPlaceCohort(
    "india-asi-public-v2",
    "global-v21",
    "india_asi_next",
    "71a5d01e639267be7c014e654d14a0e290dc16a765a10a8012049e3d45d1dbd8",
    "5fc2ecb2d575c6b6ae51fbab98cc03f5b250bda39589751363ff71d31f66c7a6",
)
SRI_LANKA_PUBLIC = NamedPlaceCohort(
    "sri-lanka-public-v1",
    "global-v21",
    "sri_lanka_public",
    "c70da6586e71c743f37f43dbe8a3c5c8fd4e9ba3ffd771d6ac14a4ba5f3ae3d9",
    "0b369ab2c8cf1e7bfc3054a7cada630153a8855a90ec204a1148307c208f4489",
)
SOUTH_ASIA_PUBLIC = NamedPlaceCohort(
    "south-asia-bd-np-pk-public-v1",
    "global-v21",
    "south_asia_public",
    "70cd25abac05104b6f7be6661a50a8dd5105c5117377433436331d676d7a72b9",
    "298a855b6905f736f209ab6674587f77953df0106341997c7913143eb49e23f0",
)
CENTRAL_AMERICA_PUBLIC = NamedPlaceCohort(
    "public-central-america-colombia-v1",
    "global-v21",
    "central_america_public",
    "03aa02e5faf3c14747413a1a62e0d431a5a28509b3398690851973a60d7ee517",
    "1fd5f68277153eff34d2e7d48d52ddc956ee3c22ed9432759891e350c1b5388f",
)
SOUTHERN_PUBLIC = NamedPlaceCohort(
    "southern-cone-public-v1",
    "global-v21",
    "southern_public",
    "97706bbef72a4c30d511fdf5ba73bb5e782b3e535eb44759741e0864f1f503d8",
    "8606c50ab848729252bc30c9c711e5c4cecd6410a7cbc5eb26ba9d820aa4e17f",
)
NEW_ZEALAND_PUBLIC = NamedPlaceCohort(
    "new-zealand-public-v1",
    "global-v21",
    "new_zealand_public",
    "ca03ffffdb79bb4c43d3f22e5d0bbf1884bf8cac213cb9df77b6bee4f77b3dc3",
    "dba29f8e7562b2df0f30787353a143f3c8b78cb05938a00af8fac9c4ea3534dd",
)
EGYPT_PUBLIC = NamedPlaceCohort(
    "egypt-mota-public-v1",
    "global-v21",
    "egypt_public",
    "89a99e29afb86070b703281471219c5454ea127554ac9b9da83b0382cb6df3d6",
    "fbfb0317e370df2f3f0fd4601ca2f6a00a130d10324733cdbc106f1bbb815c3e",
)
SOUTHEAST_PUBLIC = NamedPlaceCohort(
    "vietnam-cambodia-public-v1",
    "global-v21",
    "southeast_public",
    "5cb9406321605edf6c7a3fb96affc7a9fba9519712605caf6484fdd14dff348b",
    "261a0aa22efe6beb61a518944538dcddeee6d416e4c866813dd543da7ccdc974",
)
CARIBBEAN_ISLANDS_PUBLIC = NamedPlaceCohort(
    "caribbean-islands-public-v1",
    "global-v21",
    "caribbean_islands_public",
    "ca91998d3226028b7f9272a684fce9048a2de5fe073a32023fa72ea730233136",
    "7bd2b413ce2ef6cb8139bc2002cd30b6c4ef87aed1eaa9e2f78314b20de61c14",
)
TUNISIA_PUBLIC = NamedPlaceCohort(
    "tunisia-amvppc-public-v1",
    "global-v21",
    "tunisia_public",
    "4f69a96aa81163c5c60d4eaafa032eec198dde0d74aaa84d329dedfedfeee243",
    "89ccb4b61061707fb118c139dfd0f1cc54cc1b2540b6b045cb145008c0583b9c",
)
MOROCCO_PUBLIC = NamedPlaceCohort(
    "morocco-public-v1",
    "global-v21",
    "morocco_public",
    "b344ca464c90c8df4fab286604bdbcfacfa6e800d8f909233dcf69e77d260f65",
    "4a7d7186e52702bb0eb7c01ff2a28237d9f1cf7363f250e8e6fe9a4bc00acc9a",
)
NORTH_CENTRAL_PUBLIC = NamedPlaceCohort(
    "north-central-america-public-v1",
    "global-v21",
    "north_central_public",
    "e23c43b1b7a06fc8716472613810bc05c841b0bd1c72c489e7bc87d0b08a4bae",
    "0c484da970e39f89bda49cecb495eee01f16df5c195f058e031290e00073c692",
)
PACIFIC_ISLANDS_PUBLIC = NamedPlaceCohort(
    "pacific-islands-public-v1",
    "global-v21",
    "pacific_islands_public",
    "b61c75a75a93a2eaf1d6bee29f28311aa4e62a4e8c938cbd483b407dd0125d48",
    "f48e2fad24bab384a826c9885413f4ce6e7298f03f0d82c6bbb524e3207fd87b",
)
EAST_AFRICA_PUBLIC = NamedPlaceCohort(
    "tanzania-uganda-public-v1",
    "global-v21",
    "east_africa_public",
    "c68fd862dd7caad2f6e351159c186c9072dacc9bd3e5fa21c928947776e3d904",
    "2522b3601149e8289d86fdf75bbac046d4afd362df00017bab3a8aaaf10907b9",
)
KENYA_PUBLIC = NamedPlaceCohort(
    "kenya-nmk-public-v1",
    "global-v21",
    "kenya_public",
    "c5334adb77f40a3f3127ce99654541e11fd0036961e5b44761062c66ce3027e0",
    "24a0ce444669cfb70e31856df0f3429ee6e14da741e40d570a7d1bd6857d6a9e",
)
RIVER_PLATE_PUBLIC = NamedPlaceCohort(
    "uruguay-paraguay-public-v1",
    "global-v21",
    "river_plate_public",
    "a692b95b91fdb084f96d54b87f98445598b43360d5ced82ad8155ce7ed3de149",
    "40671f78f50f735966c246bf0df18f82e626f828b569b141fb461ec41da120e1",
)
CENTRAL_ASIA_PUBLIC = NamedPlaceCohort(
    "kazakhstan-uzbekistan-public-v1",
    "global-v21",
    "central_asia_public",
    "ab9d4632b74b58889c197ce9a2a553409d6d6670afc83970f332f6da6084477b",
    "e87bf1088d402513a9cf8102cdd475d25ff046e710a6d197414b63f25dba2a99",
)
ENGLAND_NHLE = NamedPlaceCohort(
    "england-nhle-public-v1",
    "global-v21",
    "england_nhle",
    "a5af2649aa2269dc224ee46e2e83740e2174221e0c709ec85699aa5a9c330b01",
    "cdbc62fa05de8df2b6e581202aa181995f12517ecfbc591c7a40e944fcd027d8",
)
CENTRAL_SOUTH_PUBLIC = NamedPlaceCohort(
    "ecuador-bolivia-brazil-guyana-public-v1",
    "global-v21",
    "central_south_public",
    "3764b07ae67ebb1950dc276a530583886196f93f514ffe1f29eb4c1eca30736f",
    "d7a61776796da2bf57cfe166334712ac9f3753da656520dfe62a38af7faded94",
)
NORWAY_ASKELADDEN = NamedPlaceCohort(
    "norway-askeladden-public-v1",
    "global-v21",
    "norway_askeladden",
    "9d549f51941973329f4333ae8246115196aeca4b9d3ded44193a37d4ed64c3ec",
    "db04050dae9eaf754faeb13ce981fe97fd96d3d62b7ea19a1e4570d6e3174b27",
)
JAPAN_PUBLIC = NamedPlaceCohort(
    "japan-public-heritage-v1",
    "global-v21",
    "japan_public",
    "934caed564b481cf3cb613d04a6a01917c0f83f920c541d28b51fb4a8303fc9e",
    "b8be883727c868de1703a622867010343ba18374cc221bfd1df91ab2e916c8f6",
)
SOUTHERN_AFRICA_PUBLIC = NamedPlaceCohort(
    "namibia-botswana-zimbabwe-zambia-public-v1",
    "global-v21",
    "southern_africa_public",
    "33fcb3cb5cbf8714af1ca4688a9f80bd74b283eacd92695223d0d47a16d9cc51",
    "e928b56e4f9be402f3b0699fef6f8a3c445a6df414368d6c01a92a4c5aebea31",
)
INDONESIA_ISLANDS_PUBLIC = NamedPlaceCohort(
    "indonesia-islands-public-v1",
    "global-v21",
    "indonesia_islands_public",
    "4d29f252232e3c4b3df2844f6d2d16aa00c89f7670512e5d58a9b5aad91870e3",
    "d30298be8c6d42119c39b19ff6abcc285eabcee392c7486b728738bf47c1d325",
)
KYRGYZ_TAJIK_PUBLIC = NamedPlaceCohort(
    "kyrgyzstan-tajikistan-public-v1",
    "global-v21",
    "kyrgyz_tajik_public",
    "01fef86d0d9035655499f940f4854c8ca1f9ab0b7dd595c520e2e55d1e3f5c82",
    "7b9298950ea930c358a1b30c161b41303cdcf04941531e0d900f7a5cc4c9608c",
)
NORTHERN_IRELAND_DFC = NamedPlaceCohort(
    "northern-ireland-dfc-public-v1",
    "global-v21",
    "northern_ireland_dfc",
    "f4193e62fda2b351206dda20e1157f60262e03d987bba51a97977ef7394665ed",
    "c643d62ec4699b43a242a0a25d8ebc022b76f6d98dd10e55b3d1cfe4aa1df929",
)
FRANCOPHONE_WEST_PUBLIC = NamedPlaceCohort(
    "senegal-benin-togo-public-v1",
    "global-v21",
    "francophone_west_public",
    "33b563ba60fae8ad9b851f70de2482e2c8c01bb29841e176d795440d4b96a90d",
    "7e46fa2d6d63700a0caf1ebc56ab20bacf367e01050e7c7f2a0b87568e1e19a9",
)
GHANA_NIGERIA_PUBLIC = NamedPlaceCohort(
    "ghana-nigeria-public-v1",
    "global-v21",
    "ghana_nigeria_public",
    "5669e6e1c43ee5acd492f18d231a8e93f4123ffca73421da5b282041b7a8ec2e",
    "03baa8015832255190176f1b87e9032dc60f0488e48603840e0c2e1cb70f56b2",
)
PH_EAST_MY_PUBLIC = NamedPlaceCohort(
    "philippines-east-malaysia-public-v1",
    "global-v21",
    "ph_east_my_public",
    "dd068d8e93a0d60f76ab2c6cf85cc42037a370ab2087d9b6264250b656cbebb7",
    "fdae60e4c406177db144c42b6cb1303747c9199e33c655e8db8890740a874f55",
)
BALTIC_PUBLIC = NamedPlaceCohort(
    "estonia-latvia-public-v1",
    "global-v21",
    "baltic_public",
    "46f94420053f7996e609d1ccb4b830e3bc4d021c61eb05c4490b6ab428a94676",
    "8d67bbc07f2c9053809a2bb00810bd54072cbb0879f8b613ac44e306e7c36761",
)
BALKAN_PUBLIC = NamedPlaceCohort(
    "albania-north-macedonia-public-v1",
    "global-v21",
    "balkan_public",
    "d9ca3c0608284442dab7b4ef959c10a18909478d9e56a3bace9ff0f330048349",
    "a7cde0e92650c8eefae6590e07090d6d7e899fa2ea28f38d76c4120affd58bd6",
)
GULF_PUBLIC = NamedPlaceCohort(
    "oman-bahrain-qatar-public-v1",
    "global-v21",
    "gulf_public",
    "2ad6a4595462a3fe590ac2b0d9c439d054c6a432cf708c65e516ebb37e330133",
    "dc702c78fa34f1f9474c339b413622f74a121e617a7c7b880103bf9cf3a6b88d",
)
CAUCASUS_PUBLIC = NamedPlaceCohort(
    "georgia-armenia-public-v1",
    "global-v21",
    "caucasus_public",
    "26bb7af9b0c2fe4fca71b9439b892e116f96fb0144a7b95255af3ef1331b30f2",
    "69794e6d8fdc74545310257e5cda49a0851998073c99278439143755a8678236",
)
LITHUANIA_PUBLIC = NamedPlaceCohort(
    "lithuania-kvr-public-v1",
    "global-v21",
    "lithuania_public",
    "155e8c069beb5799d9a5c9031584a8c0aa9bec9a402a77ea3a81c7afd1885d91",
    "7deef1f035aae55549a6af934c6112c2095dd9928db2d5c2a71687010deba52b",
)
DENMARK_PUBLIC = NamedPlaceCohort(
    "denmark-public-v1",
    "global-v21",
    "denmark_public",
    "336d0724e43bef33e6ea3a589603f1da09f4a61e0df5162715aaa0bdbeab29f7",
    "5256b7831484ab2c6fb673151404e64847df2423835052570310cf13426ba3b9",
)
MONGOLIA_PUBLIC = NamedPlaceCohort(
    "mongolia-public-v1",
    "global-v21",
    "mongolia_public",
    "12f942adc28f479545a567c8e2934309b4e33ae4e61c0745ff2d3408aa20938c",
    "f8cfc5e1fe21c38d5b1dba8477009591242616fcf508548d405628caf8acc2ff",
)
PORTUGAL_PUBLIC = NamedPlaceCohort(
    "portugal-public-v1",
    "global-v21",
    "portugal_public",
    "c8bbc1ee04978230f2d6d928e29b3d39c9145f2035d9c31398867610816aa7bf",
    "7ea1297edd23f31cac514e984d32c3995c411bc552302dd31bdf5ed5f4c14803",
)
DANUBE_PUBLIC = NamedPlaceCohort(
    "moldova-romania-public-v1",
    "global-v21",
    "danube_public",
    "e90334e75042767c74f8d8b582684a41be2f8fa6d91b74e4b0f91792a8b0cccb",
    "e50b7dd7c0a729238355a38888bf1b1b03c5f9620673c66722d227a3ac517bce",
)
ISLANDS_SECOND_PUBLIC = NamedPlaceCohort(
    "public-pacific-and-atlantic-islands-v2",
    "global-v21",
    "islands_second_public",
    "337dbbc84fa8ffa898a8393204848d5e667898f2d9d198cbc341f4099d51103c",
    "2387d930517c66a1bac08047a70a8d752d718c514a5b146827e57ae416165ada",
    country_labels=(("BM", "Bermuda"), ("KY", "Cayman Islands")),
)
KOREA_GANGWON_PUBLIC = NamedPlaceCohort(
    "korea-gangwon-public-v1",
    "global-v21",
    "korea_gangwon_public",
    "b08490b90bab18cd11503a7cc5221ba127418f99752a8185a7b9bbc642f48fa3",
    "3a356ee1eff9228aab550f5134175f8a3059292158665331b51674be6a811843",
)
BULGARIA_SERBIA_PUBLIC = NamedPlaceCohort(
    "bulgaria-serbia-public-v1",
    "global-v21",
    "bulgaria_serbia_public",
    "e9d8afcb0b54af67c7ae2b3b0ba075e80eadad75184d4ef12d8025224063ee38",
    "98201c036b09e190d5ebe3b1d389437effbe93fae1b61a594d678b528581a0bb",
)
RWANDA_PUBLIC = NamedPlaceCohort(
    "rwanda-public-v1",
    "global-v21",
    "rwanda_public",
    "30ac9e7813737a75cb340a4207571be2fec5ecf8b861d8688e8fedfeb51c9dbb",
    "4d3f008417a47a089c3631fe25e56fc200a9b0d2b30b9ab1f49f8df5e516bb0f",
)
LAOS_BHUTAN_PUBLIC = NamedPlaceCohort(
    "laos-bhutan-public-v1",
    "global-v21",
    "laos_bhutan_public",
    "66eb4d582ff49aa15848b39d881808b175c9bb531c02014936a98dbe0f61b1aa",
    "0c2724de2e26e0406021958b6ada7403fc065706405a9cf5553695030d5711df",
)
ALGERIA_PUBLIC = NamedPlaceCohort(
    "algeria-public-v1",
    "global-v21",
    "algeria_public",
    "e849c4ad0ef8b5db73a666ab88bafbc1892b4b1456a48d7af33d43946e5d82fe",
    "09f369cd3f52df723d8654364332d926b583ac30c11b47b061f4da58d67f8c88",
)
SWEDEN_PUBLIC = NamedPlaceCohort(
    "sweden-public-v1",
    "global-v21",
    "sweden_public",
    "4574ce2df710601c7c8cb4a6722d8e49e80f153a590ce875d7ec7d3b8c0589bc",
    "bfd265bd401279e427f2b6333c45c5a52cf38532929489b2ac13c7ab362dfae3",
)
POLAND_PUBLIC = NamedPlaceCohort(
    "poland-public-v1",
    "global-v21",
    "poland_public",
    "5fd5335051fe7401e6f8d1470e15a24f8f9cb48442c10a43744e5ae17ed85eda",
    "e582adffbd9a74107d0e88a53706cb72d3d2d1f6bae51e9e54d0f626361702e0",
)
CABO_CAMEROON_PUBLIC = NamedPlaceCohort(
    "cabo-verde-cameroon-public-v1",
    "global-v21",
    "cabo_cameroon_public",
    "6b12266e71ef78534b92624df0dd0b6d7cebb73ba10622d8dec565ff1a48971f",
    "014e10b427dbef555cb7524579ab6033ef054bee1f77b26a7696bf3207ce6ed7",
)
COLOMBIA_VENEZUELA_PUBLIC = NamedPlaceCohort(
    "colombia-venezuela-public-v1",
    "global-v21",
    "colombia_venezuela_public",
    "0702aafa54e1d9ea420294d688e83bb51b78a2c4a1bd1cd4117d0b1b5349e6cc",
    "fb1a37ca45c82c5064666bc95ba30c23ba7291273eb29d4e86558f2d9854f7f7",
)
CHINA_ARCHPARKS_PUBLIC = NamedPlaceCohort(
    "china-archaeological-parks-public-v1",
    "global-v21",
    "china_archparks_public",
    "4412393fe2062a79ac1303f58a21adf097a490b7a31910beac658a000e76cf1a",
    "233f60efda3b4d48575ceffbc2828f517a48d4cf8adec7a5bfd19065b6082e05",
)
ANATOLIA_INLAND_PUBLIC = NamedPlaceCohort(
    "anatolia-inland-public-v1",
    "global-v21",
    "anatolia_inland_public",
    "198e32ac7a2c6c4b8992e0588f37cc8e2fd719b1e62625a93e1c14c1d1dcfdfb",
    "29aaedadaa2b5444cbbd8377a3d62d751f44d576ee9c369754d5acb8495906bd",
)
MOZAMBIQUE_ANGOLA_PUBLIC = NamedPlaceCohort(
    "mozambique-angola-public-v1",
    "global-v21",
    "mozambique_angola_public",
    "70555a0df4b3d72d71b94dad0416228e1c6c3a6617b76fef3082a1e7e1b694f5",
    "1e70cbcb19a9cdeb553f2fe5c27089adb49b038ec2d717b0a8fc68cb760fd760",
)
CZECH_PUBLIC = NamedPlaceCohort(
    "czech-public-v1",
    "global-v21",
    "czech_public",
    "1438f52e613c1b9e72ba85257652551700305f14ff22ef3480afeb281504aba3",
    "59d2a789bf812aeffffcb2f934d8819f5112fc4c06a93ded8a7edb378dd9d786",
)
WEST_AFRICAN_COASTAL_PUBLIC = NamedPlaceCohort(
    "west-african-coastal-public-v1",
    "global-v21",
    "west_african_coastal_public",
    "6d59ebc2cb04cf9a9da689a92d6c397966c253397af8f704011de756eeeda487",
    "5568c062da59a16c5df39f5c66fd0c97855d2ff7a66f285700b9f5973f4c9453",
)
CHINA_REGIONAL_PUBLIC = NamedPlaceCohort(
    "china-regional-public-v1",
    "global-v21",
    "china_regional_public",
    "e6c091394d16e78fa0d9eebe799255c5b7657944946100d5b4a061fb56d9f1f7",
    "98a90e11ac7051f6a3d728fab25190207c300db2ce0f9c815945cd0118cd2e16",
)
BOLIVIA_ARGENTINA_PUBLIC = NamedPlaceCohort(
    "bolivia-argentina-public-v1",
    "global-v21",
    "bolivia_argentina_public",
    "66c45e3218f99c3f42209f7a9b8a3054b8be6d5281320eebe3333df723f7008d",
    "903a6865a4234c9e73bc11006d097fb52440eed168955bd36fdaa3aff16f162a",
)
AUSTRALIA_NT_WA_PUBLIC = NamedPlaceCohort(
    "australia-nt-wa-public-v1",
    "global-v21",
    "australia_nt_wa_public",
    "b45ef5b480c407129dd280f5f81085ca3f5223abaa54e018d2c84cae11d2dc8c",
    "928ad6a553d1ec8ee19924a508b552bdac24585434c89116352e2fcabf513dd9",
)
SAHEL_PUBLIC = NamedPlaceCohort(
    "sahel-public-v1",
    "global-v21",
    "sahel_public",
    "d1b70eff079b89f7ecdbf12e5fa757bca94f76e0e4d51b9aa5b63a35d7044cc2",
    "6808461cc7cb4a092917f6d38564670e77a7795c2518d6bd5870cbe017f4c31a",
)
EAST_HIMALAYA_PUBLIC = NamedPlaceCohort(
    "east-himalaya-public-v1",
    "global-v21",
    "east_himalaya_public",
    "a7fd7d41935fd6e014f1379b98b117e436c5be8b8f54181b74378bb53ccadd3f",
    "693279bb47250d2c9e5b648bbf0fc6d3147595e9303b6f468480d804895ab09b",
)
INDIAN_OCEAN_PUBLIC = NamedPlaceCohort(
    "indian-ocean-public-v1",
    "global-v21",
    "indian_ocean_public",
    "5aed9d6df147cc4ef90fde0fc4e2df92f281ec576bb97787b171804161aac226",
    "252ca22fce76856bd79dc2524db864ff59a3e4059c20edd03e2344c5b8551d73",
)
US_SOUTHWEST_PUBLIC = NamedPlaceCohort(
    "us-southwest-public-v1",
    "global-v21",
    "us_southwest_public",
    "aff956987f6642fd986251958086bd011d4038f94e05e1faf183136d4ed45fd4",
    "07559dd3775d13bec038a8a2a88eec7377c293a584d050f227f62a7fe59ff54a",
)
AUSTRALIA_STATES_PUBLIC = NamedPlaceCohort(
    "australia-states-public-v1",
    "global-v21",
    "australia_states_public",
    "2e487c2d906f67ba67331531e6ae152b2ba3b95583747869a0391f4976dfbd5c",
    "f870368a6fdca60b34dd6ff97ad2b20d296c350cee23555455013ce46cf44df3",
)
AZERBAIJAN_PUBLIC = NamedPlaceCohort(
    "azerbaijan-public-v1",
    "global-v21",
    "azerbaijan_public",
    "dc849599a572b4153606fffe09596a623c051520030ed77fa770e1e776518f89",
    "9d950bf1eddbf201b566e5b3deb6cdfe984eb7462fdebf90c2abf1c54f75f9da",
)
ARUBA_CURACAO_PUBLIC = NamedPlaceCohort(
    "aruba-curacao-public-v1",
    "global-v21",
    "aruba_curacao_public",
    "6fe929a6ed6d8d837b747407872b9cd3a808e2b1eb6df86d066d2da178773279",
    "81e5601808e6659d904d13dc16cb4e76d4238fdbafc4651d6f2402fbb60ea40d",
    country_labels=(("AW", "Aruba"), ("CW", "Curaçao")),
)
SLOVAKIA_AUSTRIA_PUBLIC = NamedPlaceCohort(
    "slovakia-austria-public-v1",
    "global-v21",
    "slovakia_austria_public",
    "48e6cd4e13bc36919fff06ea895b94837f60c565ebc47ebb88a5badafc48c264",
    "55100c98fa83e034e8fd55142a6da8f08270d94bbfd8a91a3e64a876b2217f51",
)
NORTHERN_SOUTH_AMERICA_PUBLIC = NamedPlaceCohort(
    "northern-south-america-public-v1",
    "global-v21",
    "northern_south_america_public",
    "00d7ccd1947386fc1ef2555f38fb3ae710c35a184fd88b16e735df0432f935f3",
    "10e0ce6e840477aa2901f53e6cf4ffb7c83d0bfd83ea2172cee8d6aeacf4a03c",
)
NORTH_ATLANTIC_PUBLIC = NamedPlaceCohort(
    "north-atlantic-public-v1",
    "global-v21",
    "north_atlantic_public",
    "375ead02b502955389328fd29cebdb8faf2d5cb50c3eae78ec440e84b0677e57",
    "5e7a363d694c20db6656f7dc5c1ae51889300105812a41948d7b9e399980149a",
    country_labels=(("FO", "Faroe Islands"), ("GL", "Greenland")),
)
SRI_LANKA_INLAND_PUBLIC = NamedPlaceCohort(
    "sri-lanka-inland-public-v1",
    "global-v21",
    "sri_lanka_inland_public",
    "aafd926cce9be45daec151a961dcf73e488fc6a44eee877089b11aeccdca881d",
    "cdc0fe3a47494682657aca261459e30a142757a6dba68d8ea37169dcf9d576ed",
)
LOW_COVERAGE_ISLANDS_PUBLIC = NamedPlaceCohort(
    "low-coverage-islands-public-v1",
    "global-v22",
    "low_coverage_islands_public",
    "9f3c8bbf7a513cd0309191ff524c3a4748ff5f0d3f81e6be86437d1f3c8eb658",
    "7cd9def93bfc90293306e3439dd61e372fc16a790925a587bf54f4c03a831671",
    country_labels=(
        ("NC", "New Caledonia"),
        ("PF", "French Polynesia"),
        ("SH", "Saint Helena, Ascension and Tristan da Cunha"),
    ),
)
LOW_COVERAGE_INDOPACIFIC_PUBLIC = NamedPlaceCohort(
    "low-coverage-indopacific-public-v1",
    "global-v22",
    "low_coverage_indopacific_public",
    "1d7d7b224a979768a3f75a0397698a0834e5671c85659e941a0ced76fa9d6104",
    "4f5284832ec74286c49c869bc6d707666c6c6e5e358aefc99e03221a7a34a85e",
    country_labels=(
        ("CC", "Cocos (Keeling) Islands"),
        ("CX", "Christmas Island"),
        ("WF", "Wallis and Futuna"),
    ),
)
LOW_COVERAGE_CARIBBEAN_PUBLIC = NamedPlaceCohort(
    "low-coverage-caribbean-public-v1",
    "global-v22",
    "low_coverage_caribbean_public",
    "039e9e6cb243e09560e8a2fb9b110a0a811ea786ef2823d1c0557193e8c66375",
    "7b378b48f9b481767063fbcf60b6fda5afff0b54dc369090ab1343c3659083b2",
    country_labels=(
        ("BQ", "Bonaire, Sint Eustatius and Saba"),
        ("SX", "Sint Maarten (Dutch part)"),
        ("TC", "Turks and Caicos Islands"),
    ),
)
LOW_COVERAGE_AFRICA_PUBLIC = NamedPlaceCohort(
    "low-coverage-africa-public-v1",
    "global-v22",
    "low_coverage_africa_public",
    "694741b4da7a493558de0d804a8974589bdd0d273bf4f881f12376f133330fe9",
    "a4892960d1e5e1fb4667acf25bd64efb23c0f3e52e2621e494c2e644d01f4911",
    country_labels=(
        ("EH", "Western Sahara"),
    ),
)
LOW_COVERAGE_HONG_KONG_PUBLIC = NamedPlaceCohort(
    "low-coverage-hong-kong-public-v1",
    "global-v22",
    "low_coverage_hong_kong_public",
    "c20b363d960b8cfa0c9395c584ccffd7546bc04281847641cc9e2c873955468c",
    "4dade4f951421110378435257b320025de5cc16e12c1823b1dbb8357e58c41f9",
)
LOW_COVERAGE_PACIFIC_HERITAGE_PUBLIC = NamedPlaceCohort(
    "low-coverage-pacific-heritage-public-v1",
    "global-v22",
    "low_coverage_pacific_heritage_public",
    "8b70b7d121a68f3977c8ab26bcc206fd4a3b477a103c16ebacaaea2da6c526a9",
    "657bc89f648fb0620071bbebfda6e6dc930500ab0fa56c2d33254a6316105623",
    country_labels=(
        ("PN", "Pitcairn"),
        ("TK", "Tokelau"),
    ),
)
LOW_COVERAGE_CROWN_ISLANDS_PUBLIC = NamedPlaceCohort(
    "low-coverage-crown-islands-public-v1",
    "global-v22",
    "low_coverage_crown_islands_public",
    "d7bc1ccf16033e1132899fa01f1e949f73f51e4f80f75a2451dc3bf5c47cb59c",
    "d7814fee6bee58712c1ba3fca892064cbce10345516d9a3c9fef884f928dee34",
    country_labels=(
        ("GG", "Guernsey"),
        ("IM", "Isle of Man"),
        ("JE", "Jersey"),
    ),
)
LOW_COVERAGE_NORTHERN_SITES_PUBLIC = NamedPlaceCohort(
    "low-coverage-northern-sites-public-v1",
    "global-v22",
    "low_coverage_northern_sites_public",
    "e464b44babd7536fb09a78bb71a71c7826025678cf02dc5f936ec532d0a40c54",
    "6310f5d4b6b1b40fbfeb7a4aca79a65f206f747198b8a19df1007f4111ca8a53",
    country_labels=(
        ("AX", "Åland Islands"),
        ("GI", "Gibraltar"),
        ("SJ", "Svalbard and Jan Mayen"),
    ),
)
LOW_COVERAGE_AFRICA_FOLLOWUP_PUBLIC = NamedPlaceCohort(
    "low-coverage-africa-followup-public-v1",
    "global-v22",
    "low_coverage_africa_followup_public",
    "faa05458bbe47af02f59355f814846620ce15faabd775b56bf24a92d675d663e",
    "73fb4cae8b892b3a11647446301338fb89e186876ed6338aaf63c1de49129b33",
)
LOW_COVERAGE_PACIFIC_FOLLOWUP_PUBLIC = NamedPlaceCohort(
    "low-coverage-pacific-followup-public-v1",
    "global-v22",
    "low_coverage_pacific_followup_public",
    "44fbce14b827e289c1bca835247f0da288494b9c7a39dc739e2b7db0c13e1d23",
    "dea4e5d0b353e075cd8725b335887d074848a9080fcd9113dc5d4e04d037e336",
)
LOW_COVERAGE_ATLANTIC_ASIA_PUBLIC = NamedPlaceCohort(
    "low-coverage-atlantic-asia-public-v1",
    "global-v22",
    "low_coverage_atlantic_asia_public",
    "300ac278514196fabb65cc0101e4609d758f1b3e78d8026c0869ed601c07c04f",
    "b81e48fa70d2df7161526809e9a175d3d3437041835d5503e7c95386b03a2a45",
    country_labels=(
        ("FK", "Falkland Islands (Malvinas)"),
        ("GS", "South Georgia and the South Sandwich Islands"),
    ),
)
LOW_COVERAGE_EUROPE_MICROSTATES_PUBLIC = NamedPlaceCohort(
    "low-coverage-europe-microstates-public-v1",
    "global-v22",
    "low_coverage_europe_microstates_public",
    "e3601a85ff7b63361950e17dabff3d0527ff4f051a53332aea04e36d11561d65",
    "be2b64478dbb03f2dbe5afaa0b283f8c7fc284ffb5ec525c9f88f49af0110719",
)
LOW_COVERAGE_AFRICA_ORIGINAL_SITES_PUBLIC = NamedPlaceCohort(
    "low-coverage-africa-original-sites-public-v1",
    "global-v22",
    "low_coverage_africa_original_sites_public",
    "a4b7e2c0a13f89f76ec643bc90542b59ea71e39f344024f48c02aab73c92ff42",
    "332fb87d9440277a7b51d5a3aeacac1c1e1c50c0b1b3eec50f816cfa68a87f21",
)
LOW_COVERAGE_FAROE_GREENLAND_CURACAO_PUBLIC = NamedPlaceCohort(
    "low-coverage-faroe-greenland-curacao-public-v1",
    "global-v22",
    "low_coverage_faroe_greenland_curacao_public",
    "dba2a5ca58c19231eaad5f901b44feecffda2960d2225ca81d9db517d109784d",
    "6d942a88a3041734315f0d7ebb1ffb2c2ce75c7935c0b268592f4a95b54f1438",
)
LOW_COVERAGE_GULF_PUBLIC = NamedPlaceCohort(
    "low-coverage-gulf-public-v1",
    "global-v22",
    "low_coverage_gulf_public",
    "6c1fb7ef83fb478c35f70c74685565367e3320b1d116cea73a9171d6c2b7808c",
    "3c04f713ce099b8b88d3bd95f89fdd11f963027382ba6fc0e5ba9b5eb31ab54a",
)
LOW_COVERAGE_ISLAND_ARCHIVES_SAHEL_PUBLIC = NamedPlaceCohort(
    "low-coverage-island-archives-sahel-public-v1",
    "global-v22",
    "low_coverage_island_archives_sahel_public",
    "bfee13f95a17caeac6e9c4a7cfbc3a69631ed555e64c167d8d4f5e0541fefc03",
    "f2d9afd88b2564a348f015e899946ae20463a5f554785db1eaaf59b3900f5dd9",
)
LOW_COVERAGE_ATLANTIC_LUX_GULF_PUBLIC = NamedPlaceCohort(
    "low-coverage-atlantic-lux-gulf-public-v1",
    "global-v22",
    "low_coverage_atlantic_lux_gulf_public",
    "538901b914002e97bfddb9145a5f1b7720cc880d1899adf754fa85441e121ddf",
    "8234da1e218ced321c865f20b1dbd67e8b72dac865719f712aab5f74b7c8c3bd",
    country_labels=(
        ("AI", "Anguilla"),
    ),
)
LOW_COVERAGE_REMOTE_LANDMARKS_PUBLIC = NamedPlaceCohort(
    "low-coverage-remote-landmarks-public-v1",
    "global-v22",
    "low_coverage_remote_landmarks_public",
    "a39ea96cec6b911d1f8ec54cb2bd43eed0059753493ad5d99dafac181c763709",
    "686bbe695c54abe8775d25b4110bee6b9226c9a45ae284caae0e197fcac03c3b",
    country_labels=(
        ("MS", "Montserrat"),
        ("TF", "French Southern Territories"),
        ("VG", "British Virgin Islands"),
    ),
)
LOW_COVERAGE_AFRICAN_REGIONAL_PUBLIC = NamedPlaceCohort(
    "low-coverage-african-regional-public-v1",
    "global-v22",
    "low_coverage_african_regional_public",
    "8517973fdf0010cb625562aa2abc5f34c89178117d64668be59f1a3f7fb9a478",
    "238105e13037cb7ecb9c7e2a9580e06485cd2e010e81d12581bcfde62140b80c",
)
LOW_COVERAGE_MACAO_PUBLIC = NamedPlaceCohort(
    "low-coverage-macao-public-v1",
    "global-v22",
    "low_coverage_macao_public",
    "850f2b67b80025141b7a20028ab4fe639597d652672d1c210fac99e029b05d91",
    "ee128e806ac473c5658f27754d3c38afea4b79ce9792ac3bbb328d0b7be32c40",
    country_labels=(
        ("MO", "China, Macao Special Administrative Region"),
    ),
)
LOW_COVERAGE_RARE_HERITAGE_PUBLIC = NamedPlaceCohort(
    "low-coverage-rare-heritage-public-v1",
    "global-v22",
    "low_coverage_rare_heritage_public",
    "da45cd11f26817215a3bc996fde416f81448012d86073391a74ed53552ee2208",
    "5ec6237c8be5c7c1a9919dbbb62172f416f9ee0f67e0008bc2f349005ba904cf",
)
LOW_COVERAGE_ATLANTIC_ISLAND_FOLLOWUP_PUBLIC = NamedPlaceCohort(
    "low-coverage-atlantic-island-followup-public-v1",
    "global-v22",
    "low_coverage_atlantic_island_followup_public",
    "3da2f1a93dbbf2d7993a5260a9c37f35843a2877694e7ef37a97849e15f873df",
    "240731627c364ee0c198c23d08007054b0914f422a3d1a7dc0d61ad947a14ba2",
)
LOW_COVERAGE_PACIFIC_AFRICA_SITES_PUBLIC = NamedPlaceCohort(
    "low-coverage-pacific-africa-sites-public-v1",
    "global-v22",
    "low_coverage_pacific_africa_sites_public",
    "0c61cb643610912136b9d512d5782bd0ad16a9291373a7033b6151e478b52bb4",
    "4b1b7bedd1a147b29efe196209d9f9ba327bfed9d711b98b6b660052f3ddd2a9",
)
LOW_COVERAGE_AFRICA_SMALL_COUNTRIES_PUBLIC = NamedPlaceCohort(
    "low-coverage-africa-small-countries-public-v1",
    "global-v22",
    "low_coverage_africa_small_countries_public",
    "e942e4de03f985951e035fe63a6e8ded0048ca56b33829e0e56b72b9070b706b",
    "3e18bd3212ba9cedc6658cb996c6d2b2a08c435a3243f76563550b0d2043e062",
)
LOW_COVERAGE_CARIBBEAN_MALDIVES_PUBLIC = NamedPlaceCohort(
    "low-coverage-caribbean-maldives-public-v1",
    "global-v22",
    "low_coverage_caribbean_maldives_public",
    "ac1fc892d8ca4cf30de8c46f5dec58e18afb5291cffc416045720065c3b91ab3",
    "6bddd33e3f60a823e9a89ff69f65cc363ac9c4ed28e327949a290f6a8ee3a838",
)
LOW_COVERAGE_ICELAND_DJIBOUTI_ESWATINI_PUBLIC = NamedPlaceCohort(
    "low-coverage-iceland-djibouti-eswatini-public-v1",
    "global-v22",
    "low_coverage_iceland_djibouti_eswatini_public",
    "6ff296c5c19ac83e9b9be28d2d4bd4c5bf18cec911c682dbcbb8dbf9714f292d",
    "3c5dc0d747f8e8e42634780a570eedd573424fb6f82b60186f289c7e83852eee",
)
LOW_COVERAGE_AFRICA_MALDIVES_PUBLIC = NamedPlaceCohort(
    "low-coverage-africa-maldives-public-v1",
    "global-v22",
    "low_coverage_africa_maldives_public",
    "c963539205e80eec6193ca05ff92c09723f7947b1704de23ea3b595c13c38935",
    "806a6b7766c58c107a7e5872fd8b93d8fb32e40edd67d27b61c89375b7325134",
)
LOW_COVERAGE_SUBANTARCTIC_GUERNSEY_SALOMONS_PUBLIC = NamedPlaceCohort(
    "low-coverage-subantarctic-guernsey-salomons-public-v1",
    "global-v22",
    "low_coverage_subantarctic_guernsey_salomons_public",
    "c65df7db9b8f22a8f5b4d8ca55c8650fd1bab20fc303dcd2bae26ce9a78ce877",
    "fc4962b1f513408fa5cf9890be5f7a4bea426771ef002e354f91c8fbbb031851",
    country_labels=(
        ("HM", "Heard Island and McDonald Islands"),
    ),
)
LOW_COVERAGE_ISLANDS_SAN_MARINO_DOMINICA_PUBLIC = NamedPlaceCohort(
    "low-coverage-islands-san-marino-dominica-public-v1",
    "global-v22",
    "low_coverage_islands_san_marino_dominica_public",
    "838f7ac9a8d2105088b23fcb84ab48e1b68a1108cc3adf4d8524f7fbdc21a674",
    "b63b2f14d74577d8fbf49b68a2d522b38b729020d3e6e3d181ae96ea06512f29",
    country_labels=(
        ("IO", "British Indian Ocean Territory"),
    ),
)
LOW_COVERAGE_PITCAIRN_CHRISTMAS_LIBERIA_SUDAN_PUBLIC = NamedPlaceCohort(
    "low-coverage-pitcairn-christmas-liberia-sudan-public-v1",
    "global-v22",
    "low_coverage_pitcairn_christmas_liberia_sudan_public",
    "854fa0c3ab6872fb39f7baa45c21d1699f0453d5be5e391192ba3ed29dc6d5e5",
    "bdbb8ba062219b78b61d593344142cf1dc1d917e10d52b8749d26da3987e3c79",
)
LOW_COVERAGE_NORFOLK_BRUNEI_VANUATU_SAINT_MARTIN_PUBLIC = NamedPlaceCohort(
    "low-coverage-norfolk-brunei-vanuatu-saint-martin-public-v1",
    "global-v22",
    "low_coverage_norfolk_brunei_vanuatu_saint_martin_public",
    "5125d2271dfabfdc4cf0b23447cc84a36db661e5e59c17b69da720a6ad3158e6",
    "a219ff24878de990e56e6fa52564982c45e49f6894b11b89f7fa6e031f7b88bc",
)
LOW_COVERAGE_CENTRAL_AFRICA_CARIBBEAN_FOLLOWUP_PUBLIC = NamedPlaceCohort(
    "low-coverage-central-africa-caribbean-followup-public-v1",
    "global-v22",
    "low_coverage_central_africa_caribbean_followup_public",
    "631bf637aaa0609dc5deef14b659d10bb94f353d38a66c08408fe9f7441a2884",
    "6765e8a7e77ea8d23718223a5550c4a2978729e33980991355e4e5143091e3a5",
)
LOW_COVERAGE_BOUVET_ARCHIVE_PUBLIC = NamedPlaceCohort(
    "low-coverage-bouvet-archive-public-v1",
    "global-v22",
    "low_coverage_bouvet_archive_public",
    "92c7aa0949a0bd97f313a9ed4fd481bfff57fb55397725ddbdacf7d33792b2f3",
    "ba00aa056deec1f709250331e53c030628015fbabb78148ad796fe1b57a74e70",
    country_labels=(
        ("BV", "Bouvet Island"),
    ),
)
LOW_COVERAGE_GLOBAL_PRIORITY_PUBLIC = NamedPlaceCohort(
    "low-coverage-global-priority-public-v1",
    "global-v23",
    "low_coverage_global_priority_public",
    "df527a9a59ff2e6de2ee0984f9917e27a45acc729956b2e6b75379f1b59668a1",
    "dd0c97807bc3373b2179bf07e2b182dbb2d745406f94163b3f3a3e0b97b13c96",
)


LOW_COVERAGE_ISLANDS_AND_HERITAGE_PUBLIC = NamedPlaceCohort(
    "low-coverage-islands-and-heritage-public-v1",
    "global-v23",
    "low_coverage_islands_and_heritage_public",
    "6f3e584876dd86281eee3375487ffce4866bbbcffcaa89edcfab85a5cbed195a",
    "5efae8bb088752143c17fba6c0d029eecbfa76375c407fb437e0816501496a21",
)


LOW_COVERAGE_ATLANTIC_AFRICA_PACIFIC_PUBLIC = NamedPlaceCohort(
    "low-coverage-atlantic-africa-pacific-public-v1",
    "global-v23",
    "low_coverage_atlantic_africa_pacific_public",
    "524a1b8be08dc693f053032b7d565e81839a5aef08c2164c52873f49e594769b",
    "1879c2dec67d02207c7e983675ab0d40eab25d1d1aa13f116bd72a8832ca41f3",
)


LOW_COVERAGE_EUROPE_AND_KOREA_PUBLIC = NamedPlaceCohort(
    "low-coverage-europe-and-korea-public-v1",
    "global-v23",
    "low_coverage_europe_and_korea_public",
    "41e2321ac1cb3331e0a9e242cec8405b4a13fe6f93f7e3f0b5e08197ccd2cbb6",
    "86096515e2e78b44077c7a360299f1238648d3c93704ef8c514f4db4685d97d1",
)


LOW_COVERAGE_GLOBAL_FOLLOWUP_PUBLIC = NamedPlaceCohort(
    "low-coverage-global-followup-public-v1",
    "global-v23",
    "low_coverage_global_followup_public",
    "730a49a9625e0b23f2d39ad03d470c43970ff0be11d2112c26c65a46880dd31d",
    "7ed2d2deaaf1cf373cd0c238c5668f55404bdf4dc02934a820dd449f5e6055ec",
)


LOW_COVERAGE_ISLANDS_AND_LANDSCAPES_PUBLIC = NamedPlaceCohort(
    "low-coverage-islands-and-landscapes-public-v1",
    "global-v23",
    "low_coverage_islands_and_landscapes_public",
    "90262179b015942422a9b79b6ea3caf25422c3a31a39cb11468565e48e6b290b",
    "e42bfb9b7a00b84d0088e2628c972efc901596e9c3255ba0ff974fed4e6ac669",
)


LOW_COVERAGE_REGIONAL_HERITAGE_PUBLIC = NamedPlaceCohort(
    "low-coverage-regional-heritage-public-v1",
    "global-v23",
    "low_coverage_regional_heritage_public",
    "d868066704d11c207b7612a0e0b581948c9e59597bd0a1d4f5caaf4928b73e26",
    "287bd8f8c3c1642d82d5664a880e3a29ed4a1a315e9506179a49c468d63d39c0",
)


LOW_COVERAGE_LOCAL_CULTURE_PUBLIC = NamedPlaceCohort(
    "low-coverage-local-culture-public-v1",
    "global-v23",
    "low_coverage_local_culture_public",
    "aa4ecab4bae128d4d07a0ecc14fed9e71f423fd32aeb4d748b3a70068bee982a",
    "b5d6857fdf7e5e57e6666ba048f5bb87ca7c78cd87cf2070c0b224b9bcd92bc0",
)


LOW_COVERAGE_REGIONAL_SITES_PUBLIC = NamedPlaceCohort(
    "low-coverage-regional-sites-public-v1",
    "global-v23",
    "low_coverage_regional_sites_public",
    "009669991d11a81340c6ebba92f4a36e146df378e118dc71cadb37d9a010c0b5",
    "d84a98c943008bdb5589a4cce9f54262dfb53a6ca11a5680ff6b4e9b0db1102f",
)


LOW_COVERAGE_PUBLIC_PLACES = NamedPlaceCohort(
    "low-coverage-public-places-v1",
    "global-v23",
    "low_coverage_public_places",
    "dde177789c774001304674592bc5b75944007045fbecc51882b3a50c20076c31",
    "b0dac797ec03fcf19415d4150eb7d646b656ca88292f54d72753ec10d6f7b1ad",
)


LOW_COVERAGE_REMOTE_AND_CIVIC_PUBLIC = NamedPlaceCohort(
    "low-coverage-remote-and-civic-public-v1",
    "global-v23",
    "low_coverage_remote_and_civic_public",
    "f50f5bd9076ea0a20bb620d44f1c231e484ebda4a956b71a02bb26bf2f4c91d3",
    "c2514a7ce453bcd386bb7861c36e72c21f1cba4820a5ad8b22ca885a2db269d2",
)


LOW_COVERAGE_PUBLIC_LANDSCAPES = NamedPlaceCohort(
    "low-coverage-public-landscapes-v1",
    "global-v23",
    "low_coverage_public_landscapes",
    "fa405306c9ea761031762d9889bd1c7669c612d33009d839ca79ee7185207677",
    "1ca9dde3a2e7c3285d15ece5f2a6bb7dd5730bcd02084e8d62e001550aaad362",
)


LOW_COVERAGE_PLACES_AND_LANDSCAPES_PUBLIC = NamedPlaceCohort(
    "low-coverage-places-and-landscapes-public-v1",
    "global-v23",
    "low_coverage_places_and_landscapes_public",
    "fb903102b1e8565fc54e58208aabad27e7cc898620c3b1da9d9e5bb631f5e435",
    "ba4e24fb3b1175c999a0fd75ca7409bdfe4fd4f355e71bb53845332240b7c2a4",
)


LOW_COVERAGE_PUBLIC_HERITAGE_PRECINCTS = NamedPlaceCohort(
    "low-coverage-public-heritage-precincts-v1",
    "global-v23",
    "low_coverage_public_heritage_precincts",
    "5f8967ba73d32a3542e1d61576723674e605f02d94064b5e577cb689091cf9d7",
    "cb2887ae0845f7868dbdad28d42862faa88d0ac695fb2066aba0c81c1375b90a",
)


LOW_COVERAGE_PUBLIC_HERITAGE_SITES = NamedPlaceCohort(
    "low-coverage-public-heritage-sites-v1",
    "global-v23",
    "low_coverage_public_heritage_sites",
    "c816d70211fa511292087aea56ad81b525e7f3464d4978f991f71db5cecf0338",
    "6aa8c2c8e1258e1e2126b322c1730322e58736d51c765c3347af705ead06c945",
)


LOW_COVERAGE_HERITAGE_BUILDINGS_AND_PLACES = NamedPlaceCohort(
    "low-coverage-heritage-buildings-and-places-v1",
    "global-v23",
    "low_coverage_heritage_buildings_and_places",
    "80d92b9d50dbd231b953c283f2fc0a5da70f0d9533041e90b0cbbb0f6826942f",
    "c64bb692493838bf9960d32001ec3003add9d3d5ce42ee7230c56aba33641987",
)


LOW_COVERAGE_CIVIC_AND_CULTURAL_HERITAGE = NamedPlaceCohort(
    "low-coverage-civic-and-cultural-heritage-v1",
    "global-v23",
    "low_coverage_civic_and_cultural_heritage",
    "afd6c69292a33d1f505d6302ef8eba5dd54dfb06a03b3d427de697b91c9e21df",
    "1a67a9448c140a521842e0e2c9df1cc0c754d9f9033fcd1524d56d3d9c314c92",
)


LOW_COVERAGE_HISTORIC_COMMUNITIES_AND_STRUCTURES = NamedPlaceCohort(
    "low-coverage-historic-communities-and-structures-v1",
    "global-v23",
    "low_coverage_historic_communities_and_structures",
    "275ff64739ccd9a75dc89ce26d27c868c91df7e302568ad8593cc39c680c3928",
    "4914f2a311bade41be665f2e1959aef76c2e7180814f62be74dc5c198ff1fe7d",
)


LOW_COVERAGE_ISLAND_GARDENS_AND_PUBLIC_SITES = NamedPlaceCohort(
    "low-coverage-island-gardens-and-public-sites-v1",
    "global-v23",
    "low_coverage_island_gardens_and_public_sites",
    "16d0b20da9a86eda003d4a47c329ba21f28e503e692ab09aba404dbe7012017f",
    "cfe25589d8b69b13fe53243bdbb0845256ef547a344d60868b4f43907255d449",
)


LOW_COVERAGE_AFRICAN_SETTLEMENTS_AND_BUILDINGS = NamedPlaceCohort(
    "low-coverage-african-settlements-and-buildings-v1",
    "global-v23",
    "low_coverage_african_settlements_and_buildings",
    "2c36b0d131dd18f28c70e4e66b31b46c39cfbf0704acabd07cf72de1b8f8a190",
    "ca4ca4c0c8dee269b386aa5e85b9a80b97038da3fde5031818ddf2d0ef5c37cc",
)


LOW_COVERAGE_CATALOGUED_PUBLIC_HERITAGE = NamedPlaceCohort(
    "low-coverage-catalogued-public-heritage-v1",
    "global-v23",
    "low_coverage_catalogued_public_heritage",
    "c074c0f7c802d0c84670f2d1f15cfb4b547eb3805228e7618e5c3eebb3438d04",
    "bc337f9ff620b33ba587cf0a3cea955cfb23cba59e3798e84c9ad9ed27e6a0ac",
)


LOW_COVERAGE_HISTORIC_CHURCH_SITES = NamedPlaceCohort(
    "low-coverage-historic-church-sites-v1",
    "global-v23",
    "low_coverage_historic_church_sites",
    "93fbe123f4c503b54b19a6a530e86bf56b1a3708b34694e372e567d7988669ec",
    "071a6be7627445ab9ae11a835752beac22f872b43848851536368a955e0ece80",
)


SPARSE_SOUTHERN_ISLAND_HERITAGE = NamedPlaceCohort(
    "sparse-southern-island-heritage-v1",
    "global-v24",
    "sparse_southern_island_heritage",
    "7986a3f16fd4544c4e424419c74261b0ee071279c4ab7867a0d4c3177ab37687",
    "3bf69cc4beb5cdce60a09c7ef769cb96bd6193821980b454812bfe261534a437",
)


SPARSE_PACIFIC_INDIAN_HERITAGE = NamedPlaceCohort(
    "sparse-pacific-indian-heritage-v1",
    "global-v24",
    "sparse_pacific_indian_heritage",
    "f702da341df385587d41dd8c572a2c8abdc0379bca9ef511d6e0527255dc60f5",
    "295aa0a2b0edc5602e6a9b96276704a195a7475c1d7e80aada86e5b74c052a80",
)


SPARSE_ATLANTIC_AFRICAN_ARABIAN_HERITAGE = NamedPlaceCohort(
    "sparse-atlantic-african-arabian-heritage-v1",
    "global-v24",
    "sparse_atlantic_african_arabian_heritage",
    "ce1d82baa5d1d1e05d3840fdd01822f5c0e9c5920863a6d88935dcdca51f0875",
    "9ea118e6420f6867aaf7a4a69388bf6d30419f43575ae96c5c501ca3396d72e5",
)


SPARSE_SOUTHERN_INDIAN_LANDSCAPES = NamedPlaceCohort(
    "sparse-southern-indian-landscapes-v1",
    "global-v24",
    "sparse_southern_indian_landscapes",
    "c6102758bc03cb22a219408affb1bd0ac748caa78f4ab65e0d34f58be46381c1",
    "8fd41f2a681b32bf50c1ae25ca0d4e90e404a534d08f4cc652c6916ee71c6f55",
)


SPARSE_BOUVET_EXPEDITION_SITES = NamedPlaceCohort(
    "sparse-bouvet-expedition-sites-v1",
    "global-v24",
    "sparse_bouvet_expedition_sites",
    "aeb129dfd650a61f49ae60f87e5e06a5844c892b4db8cc72bbdc80ab92933460",
    "93c19b6568f7df42ac249869b57b6e82f54f867a8e4ec590a744dd3d572dcc50",
)


SPARSE_PACIFIC_HISTORIC_PLACES = NamedPlaceCohort(
    "sparse-pacific-historic-places-v1",
    "global-v24",
    "sparse_pacific_historic_places",
    "b4b2a7f0bf12393edab9edcad32f22953d60abf308c61c590a80c0eae09661d1",
    "42f62191ad61a18d4a167e64359a91ca56478673128e72bb40fab288ac495a40",
)


SPARSE_PUBLIC_ARCHAEOLOGICAL_LANDSCAPES = NamedPlaceCohort(
    "sparse-public-archaeological-landscapes-v1",
    "global-v24",
    "sparse_public_archaeological_landscapes",
    "e46d6d94d7eab42b5eb46ba02e38894aebfe59e99ac1ad062c71596cca79073d",
    "42371e07ae00358a628f7317d2ec442cbfe970b5329aa1120cec375010e6195e",
)


SPARSE_PUBLIC_ISLAND_HERITAGE = NamedPlaceCohort(
    "sparse-public-island-heritage-v1",
    "global-v24",
    "sparse_public_island_heritage",
    "97cd55dc10aa397c8bcd3ef21ccf0962cc6cc7a9b93aa15b0c7fc999027eae26",
    "134f54f7bc33c6e1a905618cdc1d80cc8881db08f7655aa4e9b22c771429b531",
)


SPARSE_SAHARAN_SOUTH_ATLANTIC_HERITAGE = NamedPlaceCohort(
    "sparse-saharan-south-atlantic-heritage-v1",
    "global-v24",
    "sparse_saharan_south_atlantic_heritage",
    "4d132bb090452fa75805a4fac78bfaf8bc7b813133c858e7143606e26ba8cc33",
    "9cfa8c9888f6bc5f240db6d025ba3316127323861a1eea792e0519d7a446c9a3",
)


SPARSE_PACIFIC_PUBLIC_LANDSCAPES = NamedPlaceCohort(
    "sparse-pacific-public-landscapes-v1",
    "global-v24",
    "sparse_pacific_public_landscapes",
    "9bb9e31920574106c0f93ccba2abc4936aaad3e683f43356f65e7e5ee0da7967",
    "3aafa080b30545c893b2b6b89a72e94ed9a19b9cf111b310df47a14535bbaecf",
)


SPARSE_ARABIAN_ZAMBIAN_HERITAGE = NamedPlaceCohort(
    "sparse-arabian-zambian-heritage-v1",
    "global-v24",
    "sparse_arabian_zambian_heritage",
    "5637e6d40704c23c15a27e2ba972cc138882fb26e2e65da46b359ca8233b9503",
    "ed077662133ec99d2ac561b39dbb41717247f12444ca8403ad3a9719e8d4aec3",
)


SPARSE_INDIAN_PACIFIC_ISLAND_REGISTERS = NamedPlaceCohort(
    "sparse-indian-pacific-island-registers-v1",
    "global-v24",
    "sparse_indian_pacific_island_registers",
    "3e87417f9a2a34ae79d85e7e988d60b228094f892aa0b1de062b2a52fc0bfc7c",
    "42279209fa74b5074155b0e55ad6f31010bf3570e9d0f5bae11065c7a9fa2c13",
)


SPARSE_CARIBBEAN_ISLAND_PUBLIC_HERITAGE = NamedPlaceCohort(
    "sparse-caribbean-island-public-heritage-v1",
    "global-v24",
    "sparse_caribbean_island_public_heritage",
    "f8147a640eedd86b26735e2c7d4f36f7b96773d2b42572ae186216423743be4f",
    "e4431bf477f08dea24c5f389515201a92942759afb9402b3e6bad87e89bee94d",
)


SPARSE_AFRICAN_HEARD_HERITAGE = NamedPlaceCohort(
    "sparse-african-heard-heritage-v1",
    "global-v24",
    "sparse_african_heard_heritage",
    "22c8f75e5250d5f9ac8e6877bae1bd7f66d0dbc10cd9a718ac853516210df8ee",
    "34a70dda20c5642b985bc60f81b7349b9172d027c72c169282d2307c23346514",
)


SPARSE_PUBLIC_INSTITUTIONAL_SITE_REGISTERS = NamedPlaceCohort(
    "sparse-public-institutional-site-registers-v1",
    "global-v24",
    "sparse_public_institutional_site_registers",
    "9e64cf7ebb50a41a500229d8707aea3235783655432dce3009ab19a807b13f9c",
    "541729955672e48d4fef87016bd5f62269bd25196552023fb07ce0459e390efe",
)


SPARSE_ATLANTIC_EUROPE_PUBLIC_REGISTERS = NamedPlaceCohort(
    "sparse-atlantic-europe-public-registers-v1",
    "global-v24",
    "sparse_atlantic_europe_public_registers",
    "b57678fe3cf497be530324113e237bc415aefcb9d0e6638d4eda147c9a7f0493",
    "d52b86bacdbb1e3b9b83519efcd9bab98fd78dfaacad6cc5fec875d70576353c",
)


SPARSE_ISLAND_HISTORIC_REGISTERS = NamedPlaceCohort(
    "sparse-island-historic-registers-v1",
    "global-v24",
    "sparse_island_historic_registers",
    "06f7ca658312a8e94e33a3652cff38f92d81629881544e6af1957bf1b5e0c728",
    "0b13317bc34211aea7df73d6071eff5d8701b1d4e5554e1f7fdfd195cc741a4b",
)


SPARSE_AFRICAN_CENTRAL_EURASIAN_REGISTERS = NamedPlaceCohort(
    "sparse-african-central-eurasian-registers-v1",
    "global-v24",
    "sparse_african_central_eurasian_registers",
    "2b948717098f3bd2e71666c83a7e71f5b1ab3da0b5cfd32f3a7b09c9c4ddbcf6",
    "8afc177175a30b423082c43d26a11beeadf26635c91536716e8f33b52da95308",
)


SPARSE_ISLAND_MEDITERRANEAN_HERITAGE = NamedPlaceCohort(
    "sparse-island-mediterranean-heritage-v1",
    "global-v24",
    "sparse_island_mediterranean_heritage",
    "7854ff1506dc723b4a53f5cf711ac76d63e66b148aee41b7997c4f50c2015660",
    "f256fa016a9d085b05c1279c1b58c11fec6a6387d5447b0bc9543e8a06ab2f7b",
)


SPARSE_AFRICAN_PUBLIC_INVENTORIES = NamedPlaceCohort(
    "sparse-african-public-inventories-v1",
    "global-v24",
    "sparse_african_public_inventories",
    "a8bc89c9c557ffc3bfc59a78254b79c5cb6e548e4ace194b07be4142f56fb8cc",
    "6f8b3f8b5476d70b4ae76b6a3c1b1812231331d13071bb1b641fafc4c76a987c",
)


SPARSE_GLOBAL_PUBLIC_LANDMARKS = NamedPlaceCohort(
    "sparse-global-public-landmarks-v1",
    "global-v24",
    "sparse_global_public_landmarks",
    "833636af2d4eeac35f05854c29b9880d04990444c336501a2bc5165d5f46a4af",
    "8c12e93120624739d1d03fa9f3ce0c9d17063c34c41a34429a6449972e82f7a7",
)


SPARSE_COASTAL_CIVIC_HERITAGE = NamedPlaceCohort(
    "sparse-coastal-civic-heritage-v1",
    "global-v24",
    "sparse_coastal_civic_heritage",
    "7fd7f09ddf0b5574bc43b4bea991b1b8fc2e600bdacc121407563165358cdbdc",
    "0e696d51c4ff145d687716d9d11c94f761d11e22848543fbbb09a8578f2e8928",
)


SPARSE_HISTORIC_CULTURAL_FACILITIES = NamedPlaceCohort(
    "sparse-historic-cultural-facilities-v1",
    "global-v24",
    "sparse_historic_cultural_facilities",
    "a8eca05820c37619ef92f0e8da0b84a9184551c909ec88ab1a01c81725d10b22",
    "6da841359c2e7519eb3c4da6021b9b2a551a2e184669e385232b5594c92152b2",
)


SPARSE_PUBLIC_MUSEUMS_AND_ARCHAEOLOGY = NamedPlaceCohort(
    "sparse-public-museums-and-archaeology-v1",
    "global-v24",
    "sparse_public_museums_and_archaeology",
    "2138c6c969b77a26dd867ad198393dc17d0de26423760ea0462c397ef13460d7",
    "29f567517495a086cdddb1c2aa00075b885bf2ea860190983bf0b11b4baa041b",
)


SPARSE_CIVIC_MONUMENTS_AND_PUBLIC_HERITAGE = NamedPlaceCohort(
    "sparse-civic-monuments-and-public-heritage-v1",
    "global-v24",
    "sparse_civic_monuments_and_public_heritage",
    "43c4e833a25e4e133a616736269cf04fbd46e3118fd84dbf00b0ef2728175ee6",
    "b3ffc226cfa42cb04f30002c18cd8460d1f082636e4cd1091bee06a8fcd62d89",
)


SPARSE_PACIFIC_PUBLIC_CULTURAL_SITES = NamedPlaceCohort(
    "sparse-pacific-public-cultural-sites-v1",
    "global-v24",
    "sparse_pacific_public_cultural_sites",
    "c9732d9f05e8ff0e0d8eff7609717de98f2f066f2b7074776a0f7fdeed06d11b",
    "4fbbe7efbaec06b7254bd72fb23aa5ce7f361cf162dd515cad55e188e6f3112e",
)


SPARSE_GLOBAL_HISTORIC_PRECINCTS = NamedPlaceCohort(
    "sparse-global-historic-precincts-v1",
    "global-v24",
    "sparse_global_historic_precincts",
    "fd6e233238c78c1a0cd5520ffc745000d19968d3fcd2b943939f5c8a7a933190",
    "eae4328be25a11e86e9e99855e0d05d34fd8273034c5e4f41042377d438eef1e",
)


SPARSE_HISTORIC_PUBLIC_BUILDINGS_AND_SITES = NamedPlaceCohort(
    "sparse-historic-public-buildings-and-sites-v1",
    "global-v24",
    "sparse_historic_public_buildings_and_sites",
    "2adf60cdfd708548cbfb18fedbe352aa0f739981d8b4562b4ef9c62846455dc5",
    "23cd2a601627256c2d69f9c624b0c97f6d3b206bce6350081ab6b75a8149e78a",
)


SPARSE_PUBLIC_REMAINS_AND_MUSEUMS = NamedPlaceCohort(
    "sparse-public-remains-and-museums-v1",
    "global-v24",
    "sparse_public_remains_and_museums",
    "190f246c581e62cdebcf40db430538caa2e241d0a618b323f36dfe689888b8ef",
    "f53cf25330714c6b57116e9c0498720068a05149e0a07c0102fce3feb3c6c67c",
)


SPARSE_ISLAND_PUBLIC_HERITAGE = NamedPlaceCohort(
    "sparse-island-public-heritage-v1",
    "global-v24",
    "sparse_island_public_heritage",
    "5b007dd7f1cc251e9d13e389fe66e4a0818b8ea7ab07a96cd1a7aa7ec8a95d45",
    "5a7166f342d2874640ed752f9cab942dfc916b2ed10f5cea437b22180907a56d",
)


SPARSE_LANDMARKS_AND_CIVIC_HERITAGE = NamedPlaceCohort(
    "sparse-landmarks-and-civic-heritage-v1",
    "global-v24",
    "sparse_landmarks_and_civic_heritage",
    "f429d5cbc027f86045c7419fe2145916036b97e753f7e39fd0cd0716b4b98d69",
    "d883459bb5e2557eed592dac03d94a0a2b36874e0f72dafa7679e4a741d78345",
)


SPARSE_ARCHITECTURE_AND_LANDSCAPES = NamedPlaceCohort(
    "sparse-architecture-and-landscapes-v1",
    "global-v24",
    "sparse_architecture_and_landscapes",
    "70a9e4fea7a438349e50b755c0c7b8e2868ee024cac3e9764f1b3dc0685741a9",
    "8a687050b9a4a49db400a696fea4bd897f6ac2d36052ad05678bee41e70b15f9",
)


SPARSE_PARK_AND_RIVER_HERITAGE = NamedPlaceCohort(
    "sparse-park-and-river-heritage-v1",
    "global-v24",
    "sparse_park_and_river_heritage",
    "8ca76ac861def26eff253e3c91970fde77795af61cd49b4550e612bcd769847b",
    "4a4725df7dd58b94cb8f7ee2640f8927b1c77c50eef9e2ead39f7f5db2813576",
)


SPARSE_MARKET_TOWNS_AND_MUSEUMS = NamedPlaceCohort(
    "sparse-market-towns-and-museums-v1",
    "global-v24",
    "sparse_market_towns_and_museums",
    "658f674316bc36ae06c08409d661d5ea636fdd565a2fc1594b79e34d30c73a2e",
    "e298c88c0fecb7763058c4de5a0273a544aa2053f9ce776087326b24ca3469d9",
)


SPARSE_ISLAND_CHAPEL_AND_HISTORIC_SHORE = NamedPlaceCohort(
    "sparse-island-chapel-and-historic-shore-v1",
    "global-v24",
    "sparse_island_chapel_and_historic_shore",
    "c706219fe343165ff120d946f1d545fca629e076f37aa036395c9838a576e1a3",
    "5281f6699b8f9db66d28ec9e5c55f77b905a1346eaf491cc369de456f395893e",
)


SPARSE_MIDWAY_PUBLIC_HISTORY = NamedPlaceCohort(
    "sparse-midway-public-history-v1",
    "global-v24",
    "sparse_midway_public_history",
    "eaa12ea15eb1d21b53f68385113bf60c9dbb625d166f1486253120b9a167c64d",
    "1a6a30ab4c64fdf5b128ec3c1efaeac0b27a068d3a84583e36b6f41b7183df60",
)


LOW_COVERAGE_ARCHAEOLOGY_AND_CIVIC_SITES = NamedPlaceCohort(
    "low-coverage-archaeology-and-civic-sites-v1",
    "global-v25",
    "low_coverage_archaeology_and_civic_sites",
    "caaac75c4020a72a2bea4a18dbaa81ee691e1c854dceea3f8e233b0590c3f921",
    "0ead5ac160ce49f04e0a78fe3372bb93940eededeeb0ab15e3240d8207a4dccb",
)

TAIWAN_ICULTURE_LOCAL_MONUMENTS = NamedPlaceCohort(
    "taiwan-iculture-local-monuments-v1",
    "global-v25",
    "taiwan_iculture_local_monuments",
    "c2ac5b7ec9810606bde5555211de44258b3d1c739ee576ace8b3db6c8af0a9cf",
    "9b3e1b2dd6021ab7ebde230ce09358e0317e90a2922f578265c82753cfd25f90",
)


CHINA_ARCHAEOLOGICAL_AND_HISTORIC_PLACES = NamedPlaceCohort(
    "china-archaeological-and-historic-places-v1",
    "global-v25",
    "china_archaeological_and_historic_places",
    "767fd8bf2b27a4ee6f8034db80900e424dc52b39e5ff2fa94f3398db53961dfb",
    "a10504f11bf5b961796e9c5a9e672924326f132bcf70af0c3450db8da53e25e5",
)

MACAO_IMMOVABLE_HERITAGE_PUBLIC = NamedPlaceCohort(
    "macao-immovable-heritage-public-v1",
    "global-v25",
    "macao_immovable_heritage_public",
    "167d5564483728ce6f0e51fb6bd89f15629e189299f7b4af79015b8e2c60aa59",
    "3ee9a97a6e0e2404c549ae391ba3b3713372bf8222ae746b814a5c9cd9364e09",
)

LOW_COVERAGE_HISTORIC_INVENTORIES = NamedPlaceCohort(
    "low-coverage-historic-inventories-v1",
    "global-v25",
    "low_coverage_historic_inventories",
    "f47ecb1157e4873eea36f15f7f8e77486a2b2e3562ee19f0ae080dd95e1764d1",
    "971b0de53517487f9b062f1a6403260c7c398a974619ffd76955684d0b703f04",
)


CHINA_INLAND_PUBLIC_HERITAGE = NamedPlaceCohort(
    "china-inland-public-heritage-v1",
    "global-v25",
    "china_inland_public_heritage",
    "5913d741a8b7403f3e2a5f291ae59106f97c559f85813bfd6869489da64dcdcf",
    "c07195710e5668e8c7ec0ddfdb1886afe8a69391e2a46ede6fcab5057edef188",
)

LOW_COVERAGE_HERITAGE_ARCHAEOLOGY = NamedPlaceCohort(
    "low-coverage-heritage-archaeology-v1",
    "global-v25",
    "low_coverage_heritage_archaeology",
    "2509e92056298800143455a85b35acb628a2b2f244078d2221d31e14b3902ba0",
    "c43e664900cb55f4803f3fd864cd4f929f33f8263665341db0a2061e072a6432",
)


CHINA_REGIONAL_ARCHAEOLOGICAL_AND_HISTORIC_SITES = NamedPlaceCohort(
    "china-regional-archaeological-and-historic-sites-v1",
    "global-v25",
    "china_regional_archaeological_and_historic_sites",
    "95afeb972c5b88ba845f07905b4c3f03e4da0ae7a3d62890088379b7f039295e",
    "227c7e3732dcfeddfcc7d88028df7e8b04a27b9dd3ce707a686e079d6a7f0c3c",
)

LOW_COVERAGE_NAMED_CULTURAL_SITES = NamedPlaceCohort(
    "low-coverage-named-cultural-sites-v1",
    "global-v25",
    "low_coverage_named_cultural_sites",
    "18f41c0f3b2876221539f9501323a176b3eb5ab0e191ab2026957fb7177f70b8",
    "9a809e2807438d5b637574fa4e89a7078471ad0352480641cc9a6676acad242a",
)


CHINA_ARCHAEOLOGY_PARKS_AND_HERITAGE = NamedPlaceCohort(
    "china-archaeology-parks-and-heritage-v1",
    "global-v25",
    "china_archaeology_parks_and_heritage",
    "13491ec8adaab1cd8c6b356d7d72bab0c89e9ed8e334350ea22f0bed8f5336f0",
    "106a03c2a11cf2a7b0c60bdf15ea6047eddb4400c7ad0ee978637503d8c7c34d",
)

LOW_COVERAGE_EXCAVATED_AND_HISTORIC_PLACES = NamedPlaceCohort(
    "low-coverage-excavated-and-historic-places-v1",
    "global-v25",
    "low_coverage_excavated_and_historic_places",
    "a6b667ce74b2814f0c6c933b31692a84b755492dba1af1fbcfab0338744c5841",
    "f838d71cdcb4f04129cb0032c79fa27aaf7fa38686abaf0eba638dc18df1eb40",
)


CHINA_NORTHERN_AND_REGIONAL_HERITAGE = NamedPlaceCohort(
    "china-northern-and-regional-heritage-v1",
    "global-v25",
    "china_northern_and_regional_heritage",
    "de7cef449121c0136fe9891328139614f591b66c5412f09bbda7cbad8fc765bc",
    "e5edf7b4587796633e6d5ea14d717425cbe0dd533a0b391fd073fecd276a8583",
)

HONG_KONG_GRADED_HERITAGE_EXTENSION = NamedPlaceCohort(
    "hong-kong-graded-heritage-extension-v1",
    "global-v25",
    "hong_kong_graded_heritage_extension",
    "6ba310c8c3cc86f997550d0f7a2db66e2b63d803057127a8a2ca7a2710731fd6",
    "7da6598aeedb3ff9edc1c5f890adc15f253ead5a6fe08af1f28f81bd737a2df9",
)

LOW_COVERAGE_PACIFIC_AND_ATLANTIC_HERITAGE = NamedPlaceCohort(
    "low-coverage-pacific-and-atlantic-heritage-v1",
    "global-v25",
    "low_coverage_pacific_and_atlantic_heritage",
    "d6548c7d73e895e4e4643ffd65cffb4cb1c8fcf2a92eefbabb419c1efa924a50",
    "bee4ab4b0ef3ff4b03aabe51e75ca34a7c28c0309bd7b9028c37383fa0eccad3",
)


CHINA_PUBLIC_ARCHAEOLOGY_NORTHWEST_AND_OTHER_REGIONS = NamedPlaceCohort(
    "china-public-archaeology-northwest-and-other-regions-v1",
    "global-v25",
    "china_public_archaeology_northwest_and_other_regions",
    "d17021eb93a1c1a5c056d1eac05a6fd0bcf7fdb470a3f6ea5ad53e2fcd7f901e",
    "4228b78738d1b8ca45963d21b727729baf06267033d4b07b8cfb2be6c341dfc6",
)

TAIWAN_LOCAL_MONUMENTS_SECOND_INTAKE = NamedPlaceCohort(
    "taiwan-local-monuments-second-intake-v1",
    "global-v25",
    "taiwan_local_monuments_second_intake",
    "e957b455fa6abfa830bc349acce04241d3dd62bff83b17a72d8ef02e457a391f",
    "9c6940b56c5e63687da794e48dcff60870e0715c27f75d72a7810cf3cc96272a",
)

SPARSE_CULTURAL_SITES_ARCTIC_AND_REGIONAL = NamedPlaceCohort(
    "sparse-cultural-sites-arctic-and-regional-v1",
    "global-v25",
    "sparse_cultural_sites_arctic_and_regional",
    "000c5c2863ee279574122eb93ae2ce138217b02b7bb44f19f78936c7ef24bb1e",
    "bee3ae2696aa1472216068f36a1a704012acec84e04f8a48f74e4001d632ec3c",
)


MACAO_IMMOVABLE_HERITAGE_SECOND_INTAKE = NamedPlaceCohort(
    "macao-immovable-heritage-second-intake-v1",
    "global-v25",
    "macao_immovable_heritage_second_intake",
    "f384366f57f052792e504158cb7986f0fb8ac1ea87c035f1b81388504c04e9a8",
    "72c7fb565037604c004a89ee5fdc439b0c54dc92e3d5251e3446c8f0c4e41a4c",
)

PRIORITY_ISLAND_HISTORIC_SITES = NamedPlaceCohort(
    "priority-island-historic-sites-v1",
    "global-v25",
    "priority_island_historic_sites",
    "53749507ed6c6a193a415e4bea9e322fcd0225ca5a3d5a2b7c57d601de858a6e",
    "ee861770855dace9e3471c37ceb87676830743207a848fa1a18443f402f9bf48",
)

SPARSE_HISTORIC_MONUMENTS_AND_CULTURAL_SITES = NamedPlaceCohort(
    "sparse-historic-monuments-and-cultural-sites-v1",
    "global-v25",
    "sparse_historic_monuments_and_cultural_sites",
    "291faaa76198b68b54ee807465787440a4bc32f8ec18ccd470674d592d104386",
    "9d1acd3b91525ec11591afb8ea1b7477992c6289d9eedbff5e11fd9f644c4cad",
)


CHINA_REGIONAL_PROTECTED_ARCHAEOLOGY = NamedPlaceCohort(
    "china-regional-protected-archaeology-v1",
    "global-v25",
    "china_regional_protected_archaeology",
    "80b0465f45152254b10a1e82a110d3c2102c11bba0a11d8e56c919ff1c3195fb",
    "324a39cca6c7290d904ca00679c0d0e6982545e4a58e3fd35c8b1805ed8bad8d",
)

LOW_COVERAGE_TRANSBORDER_AND_PUBLIC_HERITAGE = NamedPlaceCohort(
    "low-coverage-transborder-and-public-heritage-v1",
    "global-v25",
    "low_coverage_transborder_and_public_heritage",
    "ae36d70fa7cc0857619c8e2afd7793049fd66adafa8f77a370273d1bcc9d89ce",
    "9fac26ed819035a1635481eaea008bfc205e4553f17f4c6eb0102e0401b69962",
)


CHINA_SOUTHWEST_ANHUI_AND_HENAN_HERITAGE = NamedPlaceCohort(
    "china-southwest-anhui-and-henan-heritage-v1",
    "global-v25",
    "china_southwest_anhui_and_henan_heritage",
    "0ec2a9e9664ee7776a20aa70d18f5168ee5f676ce717c435b9b4ad29f864f050",
    "d9ab34b5aa4c13cbdc3005fdbadf6f2fa42de6fe65550c26a259be306dcf18aa",
)

HONG_KONG_HISTORIC_TEMPLES_AND_CIVIC_BUILDINGS = NamedPlaceCohort(
    "hong-kong-historic-temples-and-civic-buildings-v1",
    "global-v25",
    "hong_kong_historic_temples_and_civic_buildings",
    "e010e10abfd399597324c44b57bc9942a45b9a8f828f80fcc067cdf7b84fdf19",
    "dae18a3c3e496b19c0e58f8b1b3a5796c4f6b0c792569355502205545458703d",
)

LOW_COVERAGE_SOUTH_ASIAN_AND_ISLAND_ARCHAEOLOGY = NamedPlaceCohort(
    "low-coverage-south-asian-and-island-archaeology-v1",
    "global-v25",
    "low_coverage_south_asian_and_island_archaeology",
    "2cdc3ef2f1cbbe87bc75a08f653a635d0a910d7a7ec8881e63c40d6def5871ac",
    "26d621c49c7ce4533993ba86578cc716eedb1697578a91888d2f30f4bb159273",
)


CHINA_PUBLIC_ARCHAEOLOGY_AND_HISTORIC_PROPERTIES = NamedPlaceCohort(
    "china-public-archaeology-and-historic-properties-v1",
    "global-v25",
    "china_public_archaeology_and_historic_properties",
    "c300c95916ee5c0d3f31a193580d676acc5f4e42ea6735d7bb6470de32322b58",
    "a65586126db71d70d880d28734ba048383e2a2ae72e751b4acfcccf49eac0ee2",
)

TAIWAN_LOCAL_MONUMENTS_THIRD_INTAKE = NamedPlaceCohort(
    "taiwan-local-monuments-third-intake-v1",
    "global-v25",
    "taiwan_local_monuments_third_intake",
    "cec12e09c38ece351508db62cbaed0b81f5c57eeebd9374a198893cf4f55739d",
    "56db9a0a7e18f45a5203c60d4c7b5af6966285349585cc295240ccc0f5c6e55d",
)

LOW_COVERAGE_SITE_ARCHAEOLOGY_AND_LANDMARKS = NamedPlaceCohort(
    "low-coverage-site-archaeology-and-landmarks-v1",
    "global-v25",
    "low_coverage_site_archaeology_and_landmarks",
    "9acdd08311e61f8780b323a579bda42230bbf8314d4537857ef48063c11afb97",
    "e22207ee40e28b69261f0db213af956b08c3a9b8cc5701d8808598b1617f95fa",
)


TAIWAN_PUBLIC_ARCHAEOLOGICAL_PRECINCTS = NamedPlaceCohort(
    "taiwan-public-archaeological-precincts-v1",
    "global-v25",
    "taiwan_public_archaeological_precincts",
    "badc96e034e042ce0753aab9c6837eb5952652736eee14e7e9d374137aa2a72b",
    "86bfe83764bc63ae332db09ad7c801aa0ef70544b3d5b4cdb15274bc9ead484b",
)

LOW_COVERAGE_COASTAL_AND_BUILT_HERITAGE = NamedPlaceCohort(
    "low-coverage-coastal-and-built-heritage-v1",
    "global-v25",
    "low_coverage_coastal_and_built_heritage",
    "f8735797a55260822e9567d178375f74a190be9c939157080da72ca6ffad864c",
    "888e23790807f0d7b933becc6898081bb7467fb4a4f61fa8b3a2dc5aec42d27b",
)


CHINA_LOWER_YANGTZE_BOHAI_AND_CHONGQING_HERITAGE = NamedPlaceCohort(
    "china-lower-yangtze-bohai-and-chongqing-heritage-v1",
    "global-v25",
    "china_lower_yangtze_bohai_and_chongqing_heritage",
    "5d28fb764b2d1b1501180f4b4e84afccc643792ea307fb06a5d3dfb339177a8e",
    "68f0f0944d4ece705c35e0021c40630e54a5b92e3cbb7f6545301b5ca5faa802",
)

TAITUNG_REGISTERED_HISTORIC_BUILDINGS = NamedPlaceCohort(
    "taitung-registered-historic-buildings-v1",
    "global-v25",
    "taitung_registered_historic_buildings",
    "05b0eaac7d7ee1e93fbffedc84c065ab591f995af64766c7f4f18e3645275e0c",
    "dcec751e3a8b958729ef007943668fe91d6b11580c24d2493bd4041a8e9d7a01",
)

LOW_COVERAGE_LANDSCAPES_AND_LISTED_PREMISES = NamedPlaceCohort(
    "low-coverage-landscapes-and-listed-premises-v1",
    "global-v25",
    "low_coverage_landscapes_and_listed_premises",
    "27d7edf6302382b5976f975ab1a7afb77552a3493d85487eb91832f867d201ca",
    "a412a3f0b185d8b2bfaa108a4c846acff88dc277a49c5202791a71abc747b4d1",
)


CHINA_EASTERN_AND_MIDDLE_YANGTZE_PUBLIC_HERITAGE = NamedPlaceCohort(
    "china-eastern-and-middle-yangtze-public-heritage-v1",
    "global-v25",
    "china_eastern_and_middle_yangtze_public_heritage",
    "b5346effb63a914e8722714c45385c8d78be0cea1e98d50e7c7aa9c866c07eac",
    "7c0689257d5147c8becf614fb43d7060d94240117af17ab1cdfccc27be915b9a",
)

LOW_COVERAGE_ISLAND_PUBLIC_HISTORY_AND_ARCHAEOLOGY = NamedPlaceCohort(
    "low-coverage-island-public-history-and-archaeology-v1",
    "global-v25",
    "low_coverage_island_public_history_and_archaeology",
    "8ef935a32aa62427470a256dcb3f350709d6a9a1c3e5e6c19c5942826cc94e5b",
    "021d37341fcffc760124d7b833cc04bac5317238f162e9587b1fccc86c1027fa",
)

LOW_COVERAGE_AFRICAN_LEVANTINE_AND_URBAN_HERITAGE = NamedPlaceCohort(
    "low-coverage-african-levantine-and-urban-heritage-v1",
    "global-v25",
    "low_coverage_african_levantine_and_urban_heritage",
    "4b585e7e567433d7b88bfe42ac83e0f8e3fb788bf40f04bf58d0d21c4af101d8",
    "6c0781494f6fb24222a7e93f25762955f703f2ad075e9ba514acb8321508c83a",
)

LOW_COVERAGE_AMERICAS_ARCHAEOLOGICAL_AND_PUBLIC_HERITAGE = NamedPlaceCohort(
    "low-coverage-americas-archaeological-and-public-heritage-v1",
    "global-v25",
    "low_coverage_americas_archaeological_and_public_heritage",
    "b667708a18f9790bf5f31ef4b89429cf128d78904edf528b3496b57034837371",
    "85c70f57d0baf8a9bccfa45af30b84c74e04ccf0b4fefaab8409820511c17676",
)


CHINA_REGISTERED_MAUSOLEUMS_AND_REGIONAL_SITES = NamedPlaceCohort(
    "china-registered-mausoleums-and-regional-sites-v1",
    "global-v25",
    "china_registered_mausoleums_and_regional_sites",
    "7d444bb44be28d5980759c46c3087752f6c403517b42dde2dbeccfea41e0c8f3",
    "deadbeebd9be6ba7989ed221f3a604da87d15bc83dfb4db5d7f5bc5929f63213",
)

LOW_COVERAGE_ISLAND_AND_TOWN_HERITAGE = NamedPlaceCohort(
    "low-coverage-island-and-town-heritage-v1",
    "global-v25",
    "low_coverage_island_and_town_heritage",
    "1ccc25fe6b3e5bac58b51be49abd697ee6428c0b32048c6830ddc34a3759e10b",
    "81309fc94f737ce034192f197de941f9c61e47f9a8c15785f4e4d4b29306bd7b",
)

LOW_COVERAGE_AFRICAN_SETTLEMENTS_AND_MONUMENTS = NamedPlaceCohort(
    "low-coverage-african-settlements-and-monuments-v1",
    "global-v25",
    "low_coverage_african_settlements_and_monuments",
    "217d319b7f0a909247e7fd17b8946b8e2e38dcc99ce5f34559a5b7528702e32f",
    "6346c6129efaef4ba053df681c79323486c2eada03b0f03ed5cb591267c905bc",
)

LOW_COVERAGE_AFRICAN_AND_CARIBBEAN_LANDSCAPES = NamedPlaceCohort(
    "low-coverage-african-and-caribbean-landscapes-v1",
    "global-v25",
    "low_coverage_african_and_caribbean_landscapes",
    "5715f3c7956f896b1ff0082c05d34fd5dd125abbd4981a67174363a9faa1b1f7",
    "82ef8b314edb2699911e9508a85e63548b9dec209f5d7a7f45b4a9c65cc57a7e",
)


CHINA_NORTHWEST_AND_HAINAN_ARCHAEOLOGICAL_HERITAGE = NamedPlaceCohort(
    "china-northwest-and-hainan-archaeological-heritage-v1",
    "global-v25",
    "china_northwest_and_hainan_archaeological_heritage",
    "9fdc06c50637685b3ed94f3ca7bcf7c825138c8f524df558dada7b2b10abbdc3",
    "795ecc4ceb9fb484102d35db93eb40d8ccb611afde0a18f8e3c1d38bbdb3cdd9",
)

TAIWAN_ISLAND_AND_YILAN_REGISTERED_HERITAGE = NamedPlaceCohort(
    "taiwan-island-and-yilan-registered-heritage-v1",
    "global-v25",
    "taiwan_island_and_yilan_registered_heritage",
    "ed3a1f7aa1858d1fd5c4ef1b6149e60e5cf4315e7c1998cf305204757df586d7",
    "ac89baaf3206ba7055e6902f3a69ae0991f10048e32d429956982da1f5f1f5d7",
)

LOW_COVERAGE_AFRICAN_ASIAN_AND_AMERICAN_HERITAGE = NamedPlaceCohort(
    "low-coverage-african-asian-and-american-heritage-v1",
    "global-v25",
    "low_coverage_african_asian_and_american_heritage",
    "7fac2ca82828495ec2471481613bb21b7929cc30dd0876f6b1da2152a18f5eb4",
    "84f459b2f59e36770ed0e1a7efe016c02b2a4555f072d7dca05f2ae85ba2a46f",
)


CHINA_GUANGXI_AND_FUJIAN_REGISTERED_SITES = NamedPlaceCohort(
    "china-guangxi-and-fujian-registered-sites-v1",
    "global-v25",
    "china_guangxi_and_fujian_registered_sites",
    "82d3730fa8a28f3ed3dd9c1896aeaf52185c3342cb47342fad3fcdbb9c687833",
    "7d4a6e745f173cf46a4156a161fb3584bb588cbe14b22c2080c22be2cf08015a",
)

LOW_COVERAGE_WEST_AND_CENTRAL_AFRICAN_HERITAGE = NamedPlaceCohort(
    "low-coverage-west-and-central-african-heritage-v1",
    "global-v25",
    "low_coverage_west_and_central_african_heritage",
    "583836843d982eb70f82d97ed8970c7c27656d5c2a3b4f2592610d5cae630e77",
    "09dbb0280f2e5cf071bc2cf9a868f7b37aaa8e59c3f647269f4bf89a583ff9ab",
)

LOW_COVERAGE_SAHEL_NILE_AND_PACIFIC_HERITAGE = NamedPlaceCohort(
    "low-coverage-sahel-nile-and-pacific-heritage-v1",
    "global-v25",
    "low_coverage_sahel_nile_and_pacific_heritage",
    "156d1481a3c38a1887d119cf6ab7f0b4682d6f0e58cf8e1180913028c582728b",
    "4de5e84e7dd5ecefb0c12bc95aa6968f0304db8abd7ec31a93dd802eb4fa4fb4",
)


CHINA_NINGXIA_HAINAN_FUJIAN_JIANGXI_HERITAGE = NamedPlaceCohort(
    "china-ningxia-hainan-fujian-jiangxi-heritage-v1",
    "global-v25",
    "china_ningxia_hainan_fujian_jiangxi_heritage",
    "86a88d9c1cd85ad3bf6fa2eb393b473875c7d35518fbf520841c597d175fe788",
    "2511c96398c89fd6ba13f1a5494264f7ea52b9a50570fed62c4cae92e3ada93c",
)

LOW_COVERAGE_AFRICAN_AND_ISLAND_HERITAGE = NamedPlaceCohort(
    "low-coverage-african-and-island-heritage-v1",
    "global-v25",
    "low_coverage_african_and_island_heritage",
    "7be5f76838a02f0f7a6979a648faa080b41f65722b2d4490591bf19fe7b54ccc",
    "77340744a4bfea186cf44a5214ecf583fa22e3d3591e9c459bcdea893dbd4845",
)


CHINA_YUNNAN_REGIONAL_REGISTERED_HERITAGE = NamedPlaceCohort(
    "china-yunnan-regional-registered-heritage-v1",
    "global-v25",
    "china_yunnan_regional_registered_heritage",
    "b9680f2ac52320aa95e74365e8f51e23df2e3fc74c78af6a68aa2dcc4c2be5f6",
    "4400d87f4f26d946ece8d42e8ac3e2a5770feade45d34684cd09caaa7ba30aec",
)

LOW_COVERAGE_PARISHES_AND_HERITAGE_SITES = NamedPlaceCohort(
    "low-coverage-parishes-and-heritage-sites-v1",
    "global-v25",
    "low_coverage_parishes_and_heritage_sites",
    "c945cfaf5b9112834cc14bf8afcc75df983cd1c2b5698d7e9368c31927c69773",
    "4c6ea87b81599983b2270c7a170c1f8cd9ad988fda654669ade543d39f4e888b",
)

LOW_COVERAGE_ISLAND_HISTORICAL_LOCALITIES = NamedPlaceCohort(
    "low-coverage-island-historical-localities-v1",
    "global-v25",
    "low_coverage_island_historical_localities",
    "692f1357fb06f9d6f17fc7bf1163689438188028cd04a584b9921bace5efee94",
    "b337552e61027ebc175babc8533b017fbac98bfab3e58ffa7804404a9443a1c0",
)


CHINA_JILIN_QINGHAI_SHAANXI_REGISTERED_HERITAGE = NamedPlaceCohort(
    "china-jilin-qinghai-shaanxi-registered-heritage-v1",
    "global-v25",
    "china_jilin_qinghai_shaanxi_registered_heritage",
    "50a41779b1e6e834cffd53aa8674824c7a7edc236e9788c9503100e440dad73d",
    "2c6109137c7a50fc475f912ca1f28eb2ac83a511c4e6cc8c9c1de6dceaad57b2",
)

TAIWAN_CENTRAL_AND_SOUTHERN_REGISTERED_HERITAGE = NamedPlaceCohort(
    "taiwan-central-and-southern-registered-heritage-v1",
    "global-v25",
    "taiwan_central_and_southern_registered_heritage",
    "39398ac2c5abf9420d59b29a8574786e827076ec035ad36f792c316818a2e21b",
    "ff6c178eab569eecf67d02a4b9def47417bbb002089a13841723e6d002003d68",
)

COMOROS_ANGOLA_AND_BHUTAN_HISTORICAL_SITES = NamedPlaceCohort(
    "comoros-angola-and-bhutan-historical-sites-v1",
    "global-v25",
    "comoros_angola_and_bhutan_historical_sites",
    "ea9322deb3a9bd63f392fcb8edf039dbe5885d1e50489acf7c4466503ad3adde",
    "73583ecb5e9e8c20117b4a01f88268a51bb802e9c8b3f21d080a31d72cc84f34",
)


CHINA_NORTHWEST_TIBETAN_REGISTERED_HERITAGE = NamedPlaceCohort(
    "china-northwest-tibetan-registered-heritage-v1",
    "global-v25",
    "china_northwest_tibetan_registered_heritage",
    "9fbeebecf006fc07e608d0d7aa1dd5cd195cebdcf23087705b4d2e9d74a02ea8",
    "8faf496f2851c8af1950755994f94a9b49cafcf80679695362fe35730c4669a4",
)

AFRICA_ATLANTIC_LOW_COVERAGE_HISTORICAL_SITES = NamedPlaceCohort(
    "africa-atlantic-low-coverage-historical-sites-v1",
    "global-v25",
    "africa_atlantic_low_coverage_historical_sites",
    "3f7e0d52b4e78a26e6e6a6f0654521c653fbf48e132df365b816c7d8783fb2a6",
    "3ad9958e8e493b420454884cc8736be0e23cc281f4d8362db510d6efb6067a1e",
)

CARIBBEAN_AND_PACIFIC_LOW_COVERAGE_HISTORICAL_PLACES = NamedPlaceCohort(
    "caribbean-and-pacific-low-coverage-historical-places-v1",
    "global-v25",
    "caribbean_and_pacific_low_coverage_historical_places",
    "1b0ad02f8a71700e0b795b62bbd722883c75951490c689f25ad01ff092c009a9",
    "a3c93bcee4fd36055decb003eca7b361af17c6f5e27e34aa0d5c3dbd565f220e",
)


CHINA_SOUTHWEST_ARCHAEOLOGICAL_RESEARCH_SITES = NamedPlaceCohort(
    "china-southwest-archaeological-research-sites-v1",
    "global-v25",
    "china_southwest_archaeological_research_sites",
    "93665b50a74b95d6d4211b7ae2cf535e55400dc07e7bbe961eaaec8e583dd762",
    "121b2fd2c23993fcfdaa3f44d0675d083593dc05dc8ddd059e50be0824de620b",
)

CHINA_XINJIANG_INNER_MONGOLIA_GUIZHOU_REGISTERED_HERITAGE = NamedPlaceCohort(
    "china-xinjiang-inner-mongolia-guizhou-registered-heritage-v1",
    "global-v25",
    "china_xinjiang_inner_mongolia_guizhou_registered_heritage",
    "4508aad3a81244dd583560b3f10e5f55e9f59e043b780a10886da34eb25f652e",
    "6a30c054a2482fdd75912c61c8130288567f360d73d0cf1095b18b54305dc299",
)

HAINAN_PUBLIC_REGISTERED_HERITAGE = NamedPlaceCohort(
    "hainan-public-registered-heritage-v1",
    "global-v25",
    "hainan_public_registered_heritage",
    "8c4da03d69609786f84a69068a4ef3a993357e8ccb7959543c14badf5d9b4eaf",
    "ad2074a2e7f2b37b0e44d53716a9b65f28d4e741fef898b69764f325f44097f2",
)

HUBEI_PRE_AND_EARLY_HISTORIC_ARCHAEOLOGICAL_PLACES = NamedPlaceCohort(
    "hubei-pre-and-early-historic-archaeological-places-v1",
    "global-v25",
    "hubei_pre_and_early_historic_archaeological_places",
    "2daa071d943fbdf11ffa9c7c1caa801d6b657e7403ff29f347201ad348e5b5a2",
    "7a00a394d3a77ba5b6872134ae638c6a48647efd126a577af12aa848ea34cf63",
)

BURUNDI_AZERBAIJAN_AND_ERITREA_HISTORICAL_HERITAGE = NamedPlaceCohort(
    "burundi-azerbaijan-and-eritrea-historical-heritage-v1",
    "global-v25",
    "burundi_azerbaijan_and_eritrea_historical_heritage",
    "fe5511b91b249b0d3d5b48a2cbf8425e18ff6d21d3d6c6564cd2bfc40dc8a419",
    "b69de556c8177e0901ef34e1c7d7a6dd74a20f2612c4281ce35b258b3b5b5788",
)

ATLANTIC_AND_CARIBBEAN_ISLAND_REGISTERED_PLACES = NamedPlaceCohort(
    "atlantic-and-caribbean-island-registered-places-v1",
    "global-v25",
    "atlantic_and_caribbean_island_registered_places",
    "61bacdad1d0861036ef881c0599bff57fdfe004d9ec990a884ff49b392603bc2",
    "2007556b5b6a2b1f917803bc4309b8250b0392cb575e2f3877a1174b060d228c",
)


LUXEMBOURG_AND_MOLDOVA_REGISTERED_HERITAGE = NamedPlaceCohort(
    "luxembourg-and-moldova-registered-heritage-v1",
    "global-v25",
    "luxembourg_and_moldova_registered_heritage",
    "6497f14403e0bc740107005a2e5e93e206c4ff75f24cd8149eca5d205da556e1",
    "430c97f01fccffae4e4b452cb24251a1dec2e116af7b5506c807e76aa5009257",
)

CENTRAL_ASIA_AND_OTHER_LOW_COVERAGE_HERITAGE = NamedPlaceCohort(
    "central-asia-and-other-low-coverage-heritage-v1",
    "global-v25",
    "central_asia_and_other_low_coverage_heritage",
    "4660b4462de432c52f639e064ce4860536d0d4600f10abb00946264865772c3a",
    "2e70bdad89d034e85d70a7b4a4cbf631b8a2490a603e841b8f0313d0a289ee80",
)

PACIFIC_AND_ATLANTIC_LOW_COVERAGE_HISTORICAL_SITES = NamedPlaceCohort(
    "pacific-and-atlantic-low-coverage-historical-sites-v1",
    "global-v25",
    "pacific_and_atlantic_low_coverage_historical_sites",
    "3dbe7070e68a2d350189649118d282f086a8a5ee026cd3a1237744db00873703",
    "81325af4a7b35d22c3522909f2fd1b610b6afccf8b59bc9c127ac97c1bde4f0f",
)


GIBRALTAR_PUBLIC_REGISTERED_BUILDINGS = NamedPlaceCohort(
    "gibraltar-public-registered-buildings-v1",
    "global-v25",
    "gibraltar_public_registered_buildings",
    "00d75ca7641f2b857e4275cdd93551958f96c975fd3b84a25e6674185f8001f6",
    "9514111c8623ee12f90d64908f1e33d1f43649ca90259faea13a78cabc6a0846",
)

LOW_COVERAGE_AFRICAN_AND_SYRIAN_HISTORICAL_PLACES = NamedPlaceCohort(
    "low-coverage-african-and-syrian-historical-places-v1",
    "global-v25",
    "low_coverage_african_and_syrian_historical_places",
    "de57b38861559c95459178d2618fe5f2d70bad48e775e55b15c94a1276d86ae3",
    "059de54c3c41605e19c34cce675f5752f8026d51f571d6891d29ac16da8bd140",
)

ATLANTIC_REGIONAL_HERITAGE_LOW_COVERAGE = NamedPlaceCohort(
    "atlantic-regional-heritage-low-coverage-v1",
    "global-v25",
    "atlantic_regional_heritage_low_coverage",
    "8686ec7db0693737689376375bb568d07fb4aea87c8218b9bb8602322da3f52c",
    "2dfdf55ec0ea1b210f08546c8497d501b059c6ce7cf6700d465331a0311146c3",
)


CHINA_NORTH_AND_NORTHEAST_REGISTERED_HERITAGE = NamedPlaceCohort(
    "china-north-and-northeast-registered-heritage-v1",
    "global-v26",
    "china_north_and_northeast_registered_heritage",
    "c795372be540aa0726ec2b4cb54209cfe8e1e7ac2fe62dbd43af16a0c48e93a4",
    "ba535e33c91b9c72edf135262065e5dd13565c8c1f20d43d020362f5b17eba6b",
)

HONG_KONG_GRADED_HISTORICAL_PLACES = NamedPlaceCohort(
    "hong-kong-graded-historical-places-v1",
    "global-v26",
    "hong_kong_graded_historical_places",
    "d7de07fa46ca963cc10208af7738b6c1b39234e9221f0e8129da786fc0f2c4e0",
    "bfde0ebb064f1a79da83020ea9b5b85894c5cef53f322deb04ddcaeb555f0399",
)

GULF_HISTORICAL_SITES = NamedPlaceCohort(
    "gulf-historical-sites-v1",
    "global-v26",
    "gulf_historical_sites",
    "10bf5ea4c2c90d0e742e5c7685402d215a65de20ba8e94475c44eff1f2407d54",
    "507728751f21a29bf3ed61e5a67ecefd25856935fd5264f8603b1ba74aa1e91d",
)

CABO_VERDE_AND_RWANDA_HERITAGE = NamedPlaceCohort(
    "cabo-verde-and-rwanda-heritage-v1",
    "global-v26",
    "cabo_verde_and_rwanda_heritage",
    "a22f20053fe96a4fd2d0cd6505af4c31630eb6ab49164bab8cb0290e3c3aaa78",
    "9ad0283ec295d0bdd7cb4c1681240b3f49dac9107e3488fe34c71cbb3822a3c0",
)

PACIFIC_ATLANTIC_AND_EUROPE_HERITAGE = NamedPlaceCohort(
    "pacific-atlantic-and-europe-heritage-v1",
    "global-v26",
    "pacific_atlantic_and_europe_heritage",
    "b08cad748436b376fd6b87297f1c3799ed61b6383eed228c3bc918f85b5a104f",
    "89d92346eeee20ef7eb26b39708fb44a2b6ab74068201ea8dfdbb828846be170",
)

CHINA_MIDDLE_YANGTZE_REGISTERED_HERITAGE = NamedPlaceCohort(
    "china-middle-yangtze-registered-heritage-v1",
    "global-v26",
    "china_middle_yangtze_registered_heritage",
    "33b24da936fd3692c8e05025819de378f313e2379c2c731b8daf265957418a65",
    "b8034320a9e1bb7fde21bf49aaa7153e511260d5f844147acbad3be0d809bfe6",
)

MACAO_HISTORIC_CENTRE_ROUTE_SITES = NamedPlaceCohort(
    "macao-historic-centre-route-sites-v1",
    "global-v26",
    "macao_historic_centre_route_sites",
    "0af9d8e6cc8d9ff0ce86329ca581b81a4ed2069281345ce189d6f0a1598e105d",
    "de768e28baeda286335e51806bef38bf6473f8b5b5c9756307e8f4d8cdf58d02",
)

AMERICAS_AND_EUROPE_LOW_COVERAGE_HERITAGE = NamedPlaceCohort(
    "americas-and-europe-low-coverage-heritage-v1",
    "global-v26",
    "americas_and_europe_low_coverage_heritage",
    "8fad94dd59e5b6029765c11719a0d6c940bd4ea08d7b0bac2a97b93f1eb43e5d",
    "9ad791fd716ad467dd5ba5dca79746567bcebfb05ef1a20426c9d6dcc8a44d7d",
)

MOZAMBIQUE_SIERRA_LEONE_GHANA_HISTORICAL_SITES = NamedPlaceCohort(
    "mozambique-sierra-leone-ghana-historical-sites-v1",
    "global-v26",
    "mozambique_sierra_leone_ghana_historical_sites",
    "b4618efdd21b0827cea8e63370b38a59f74e5b5cd80cbca89194b608c86b21bd",
    "9e05f9b77b69489fd99a502487abd6b67908c7670b42aedce8e326fd093ef320",
)

EMIRATES_KUWAIT_TAJIKISTAN_HISTORICAL_SITES = NamedPlaceCohort(
    "emirates-kuwait-tajikistan-historical-sites-v1",
    "global-v26",
    "emirates_kuwait_tajikistan_historical_sites",
    "0b2d13c190939ba26779a69d4b90c1c99aa2a394ddb68f2f43390576c5257613",
    "6276ab3284e8a187c87b03d34df016c9a3a885dd1e04da2da0fa38e1f0b5166a",
)

CHINA_SICHUAN_ZHEJIANG_JIANGXI_REGISTERED_HERITAGE = NamedPlaceCohort(
    "china-sichuan-zhejiang-jiangxi-registered-heritage-v1",
    "global-v26",
    "china_sichuan_zhejiang_jiangxi_registered_heritage",
    "efd8ff893278078b2fa404d2c5ec37cc9f1410c2bf31c70cf33be5b69427bffa",
    "c24afda6eefbbb0c550457f705541dbb426de7c68c7de0bb8d265c75c71b1e8b",
)

ISLANDS_BALKANS_AND_OTHER_LOW_COVERAGE_HERITAGE = NamedPlaceCohort(
    "islands-balkans-and-other-low-coverage-heritage-v1",
    "global-v26",
    "islands_balkans_and_other_low_coverage_heritage",
    "c91453a261a889301651bb843144be3fbdfffcc6f2a88fbfb94def4bbbe1d789",
    "4896b5a034d567091697e8ea8e56d00063a781194f94fdc9797203d0e7914572",
)

TOGO_UGANDA_LESOTHO_TAJIKISTAN_HISTORICAL_SITES = NamedPlaceCohort(
    "togo-uganda-lesotho-tajikistan-historical-sites-v1",
    "global-v26",
    "togo_uganda_lesotho_tajikistan_historical_sites",
    "92d9942905348ebb54ba8caf83a5fa9d9d362fdb7d34f3692ae40e2d47866a6e",
    "032cf0ec2807bbdd16f6632a93b1ac795dbaf2e69649fa2cfcccd4d2a819f39a",
)

WEST_AFRICA_AND_MADAGASCAR_HISTORICAL_SITES = NamedPlaceCohort(
    "west-africa-and-madagascar-historical-sites-v1",
    "global-v26",
    "west_africa_and_madagascar_historical_sites",
    "23303728bf2cf29b47e2211e9df0586a6870e733319842186077633f2325b4b5",
    "3714c8efb325fa155c115748bdf0d2da0724f948c2a727641f247ab411d7179b",
)

TAIWAN_REGISTERED_PUBLIC_HERITAGE_EXTENSION = NamedPlaceCohort(
    "taiwan-registered-public-heritage-extension-v1",
    "global-v26",
    "taiwan_registered_public_heritage_extension",
    "2320c90cfc092c09f26b9c7254139149154917c892ad828a127220dace7b9a94",
    "9e5910f296d0c0cb454bbb55b7f9cff57ece7e7c1caced35c93afae4a23456f5",
)

CHINA_NORTHWEST_AND_NORTHERN_REGISTERED_HERITAGE = NamedPlaceCohort(
    "china-northwest-and-northern-registered-heritage-v1",
    "global-v26",
    "china_northwest_and_northern_registered_heritage",
    "3935c194a974e51b75a8a631eda0aef7d25fb66b36468f95145d59a30e665e67",
    "d41786c529b41e6a8f1e64b459ab39e20acf293fa00591112c612e7ba850847f",
)

BOTSWANA_FRANCISTOWN_PUBLIC_HISTORICAL_SITES = NamedPlaceCohort(
    "botswana-francistown-public-historical-sites-v1",
    "global-v26",
    "botswana_francistown_public_historical_sites",
    "0f440f04fbdf1e2a15c16909c857f7e65a048aaf65263179e662c3ff12012cb6",
    "fefebffe0841c76cb9c7e78dafb015c20fcb5c45faf521255c358981a6a2e223",
)

LOW_COVERAGE_AMERICAN_AND_PACIFIC_LANDMARKS = NamedPlaceCohort(
    "low-coverage-american-and-pacific-landmarks-v1",
    "global-v26",
    "low_coverage_american_and_pacific_landmarks",
    "0eebd632c9c120a595b8742e0b251db741eaaa28c272d1b1c5fd0c1a53ee2235",
    "d6d54ac0772774302ef5edca669b5ac71a7252093a30a5246a4c493b9de49a40",
)

SEYCHELLES_CENTRAL_AND_EASTERN_AFRICAN_HISTORICAL_SITES = NamedPlaceCohort(
    "seychelles-central-and-eastern-african-historical-sites-v1",
    "global-v26",
    "seychelles_central_and_eastern_african_historical_sites",
    "3fdb8b885067b66fd978221588be0ba58955c6c4632e67a3c3dfebe509ddf99a",
    "e747f47ee8eb45dcfd433b19b757f98734664ff45042fe79df005b37ce72cec2",
)

CHINA_SOUTHWEST_AND_GANSU_REGISTERED_HERITAGE = NamedPlaceCohort(
    "china-southwest-and-gansu-registered-heritage-v1",
    "global-v26",
    "china_southwest_and_gansu_registered_heritage",
    "56b230542de6db1368ebae1aadccb98dfe28d6c6e8717f470860c2208b3a5f9a",
    "a71371c8ca465ea303751d16522283423c3997d861750178e87d4aaa45635ca2",
)

PACIFIC_AND_INDIAN_OCEAN_PUBLIC_HISTORIC_LOCALITIES = NamedPlaceCohort(
    "pacific-and-indian-ocean-public-historic-localities-v1",
    "global-v26",
    "pacific_and_indian_ocean_public_historic_localities",
    "53018c800a0ccab7bdc0bd84a13939f0577ea648990cc3ca308614d5e97abf8f",
    "3fd5067911af3f0d4dd36be7a2d9710cb8f3f78a2116b77e2a927468493994eb",
)

EASTERN_MEDITERRANEAN_AND_ASIAN_HERITAGE = NamedPlaceCohort(
    "eastern-mediterranean-and-asian-heritage-v1",
    "global-v26",
    "eastern_mediterranean_and_asian_heritage",
    "7d574b92935e786f19b8c604036415a123665b3c19de26e048d1aa4cfd836d45",
    "bd52b8e82e9ed0e4c11b3835282be45a57579935fedaa3708af93c495bfc4994",
)

WEST_AND_CENTRAL_AFRICA_LOW_COVERAGE_HISTORICAL_PLACES = NamedPlaceCohort(
    "west-and-central-africa-low-coverage-historical-places-v1",
    "global-v26",
    "west_and_central_africa_low_coverage_historical_places",
    "ca00fe7667063871e604b0d75c370303f948073630708852010aa795605b072b",
    "164e0ee115aa8f836b6b0b76a6446b6700755d0ab9727d018dda1227f964f719",
)

SOUTH_SUDAN_PUBLIC_HISTORICAL_PLACES = NamedPlaceCohort(
    "south-sudan-public-historical-places-v1",
    "global-v26",
    "south_sudan_public_historical_places",
    "b0be8cb16a2fe4bea39b240f263d529ab68442eb065bb376f805af9cf81fd42a",
    "074b4d13021ef3c4f3290954af8e8c0a1592b077f9832bad5be7ab7f20bc1aeb",
)

TAIWAN_REGISTERED_PUBLIC_HERITAGE_SECOND_EXTENSION = NamedPlaceCohort(
    "taiwan-registered-public-heritage-second-extension-v1",
    "global-v26",
    "taiwan_registered_public_heritage_second_extension",
    "27ac4ceaa946e770394ac490dd0fd9ea121b2c27e31282675130edd0d0f2cc7a",
    "abf7537c15ccf1fb59c6da709c4ff5d119f4e433f91232e948d33caac100ec43",
)

CHINA_XINJIANG_GUANGXI_HAINAN_REGISTERED_HERITAGE = NamedPlaceCohort(
    "china-xinjiang-guangxi-hainan-registered-heritage-v1",
    "global-v26",
    "china_xinjiang_guangxi_hainan_registered_heritage",
    "6b9e62f62e9e0118774dd4ca24846576fee270dc286687f20d175fa88981969d",
    "71d49b1a68c3f662f3b7104f468de8b3a552d704aa558a7cc74fe899044cd4ae",
)

MACAO_MARITIME_SILK_ROAD_ROUTE_SITES = NamedPlaceCohort(
    "macao-maritime-silk-road-route-sites-v1",
    "global-v26",
    "macao_maritime_silk_road_route_sites",
    "de93852d4d3c059aacc8b9b4d41c59ece545484bb1bf9a5067bbc5d972af2ece",
    "5f33d0f49b46167d26f91e244c79847cf1971e40cc0b963cb863d245c9b1f9a5",
)

CARIBBEAN_AND_TIMOR_LESTE_HISTORICAL_PLACES = NamedPlaceCohort(
    "caribbean-and-timor-leste-historical-places-v1",
    "global-v26",
    "caribbean_and_timor_leste_historical_places",
    "2614a4d6b35215c900e69f5a4003250c8e2a88511ca580ca1cae57632fecef4f",
    "741b6b0fd9235279a0aabe7b9b4bd37298fdce1e1392563bec0f400a37692622",
)

ANDORRA_CHANNEL_ISLANDS_AND_ANGUILLA_HISTORICAL_PLACES = NamedPlaceCohort(
    "andorra-channel-islands-and-anguilla-historical-places-v1",
    "global-v26",
    "andorra_channel_islands_and_anguilla_historical_places",
    "b15c95838a9fe8714faa467aa7523d10121be84fdfdbdea1278526eb38a6a337",
    "b323b5e9ffafcf16c538bbffd742fdaef4f5d75999618a4cfd2b2459ca231ba7",
)

SOUTHERN_AND_WEST_AFRICA_PUBLIC_HERITAGE_PLACES = NamedPlaceCohort(
    "southern-and-west-africa-public-heritage-places-v1",
    "global-v26",
    "southern_and_west_africa_public_heritage_places",
    "2c34d9b60f8d6af34bb25076de9b8f2ba7dd5035849090e1fcc8ef960fe13624",
    "0f6765898db1db51bb55eb93398b9371680856925a48f052e1d04ce70326e46a",
)

DJIBOUTI_CHAD_AND_COMOROS_HISTORICAL_PLACES = NamedPlaceCohort(
    "djibouti-chad-and-comoros-historical-places-v1",
    "global-v26",
    "djibouti_chad_and_comoros_historical_places",
    "faf05ba09200085006111617e6f0bbcdfa8483994cdadd478ba9be5fa54d2d5c",
    "6d4ff01d361e680b348e10ec80350e3885fefa6e3ee7ac63dab1a3e0e99b1a01",
)

BANGLADESH_LAOS_BHUTAN_PUBLIC_HERITAGE_SITES = NamedPlaceCohort(
    "bangladesh-laos-bhutan-public-heritage-sites-v1",
    "global-v26",
    "bangladesh_laos_bhutan_public_heritage_sites",
    "7438e47119268af751475b7ad76d8a1b3d82e9794a8891682a96ffc0366f7cd0",
    "b5223fbd30168d79492c14ee35624ba7ad8dfcbde083455630d7fe90674d57d4",
)

CHINA_FUJIAN_GUANGDONG_PUBLIC_HERITAGE = NamedPlaceCohort(
    "china-fujian-guangdong-public-heritage-v1",
    "global-v26",
    "china_fujian_guangdong_public_heritage",
    "6236ac9fc5d3ef1ac0bf413fefad31d28ec98b3524aba6ddd9249d6363329280",
    "737215ed7ff501a5be45b4fd0e1671bc756b3d8f3f80b1b719dd953e1ede8f86",
)

CHINA_TIANJIN_JIANGSU_ZHEJIANG_SHANGHAI_PUBLIC_HERITAGE = NamedPlaceCohort(
    "china-tianjin-jiangsu-zhejiang-shanghai-public-heritage-v1",
    "global-v26",
    "china_tianjin_jiangsu_zhejiang_shanghai_public_heritage",
    "c09f65994405e4b43059c42b429c2264ebaa334bf8049518fce6d9689ecf8076",
    "9285c09ebdd933abbda9513fa0ccd99c7b72681522137ee56e3588622752a2a0",
)

GULF_CAUCASUS_CENTRAL_ASIA_PUBLIC_HERITAGE = NamedPlaceCohort(
    "gulf-caucasus-central-asia-public-heritage-v1",
    "global-v26",
    "gulf_caucasus_central_asia_public_heritage",
    "6123f7949b746c986474ee73d0b25a8afe2a9e88690a00056ec4de225e739368",
    "f240baa3f71db969241b934f9c7532d0133822e70344cd71c64b7d7ee889ed1e",
)

BHUTAN_SRILANKA_PUBLIC_FORTIFICATIONS = NamedPlaceCohort(
    "bhutan-srilanka-public-fortifications-v1",
    "global-v26",
    "bhutan_srilanka_public_fortifications",
    "92a221e1ff017a3da5658392a8b0bfa1665f38023330bc7e24c0ea83cb870fb3",
    "9ff0f0f8a5aaf3e1af7e803fc30d3d49556913c5339176cc796e429712c77abd",
)

LAOS_HEUAN_HIN_PUBLIC_HERITAGE = NamedPlaceCohort(
    "laos-heuan-hin-public-heritage-v1",
    "global-v26",
    "laos_heuan_hin_public_heritage",
    "f8dca3a1fe028306c9d19a6f9502d35972ab965e296e0476db3c97dc2a84fec4",
    "bad1e77d0648f608ee8f24fce0bd03744a2f2bdf41e30310acaca352c6158ef4",
)

EASTERN_CARIBBEAN_ARCHAEOLOGICAL_AND_HISTORIC_PLACES = NamedPlaceCohort(
    "eastern-caribbean-archaeological-and-historic-places-v1",
    "global-v26",
    "eastern_caribbean_archaeological_and_historic_places",
    "0494ff4cb8c3057bc3bed027d6c7e724a5ab1bedca65f372f1fad65c87c9557a",
    "ad01b4472ae529c47940ca4f9fa0238356b88c4e10efc32097839210e955be92",
)

AFRICA_ADDITIONAL_LOW_COVERAGE_HISTORICAL_SITES = NamedPlaceCohort(
    "africa-additional-low-coverage-historical-sites-v1",
    "global-v26",
    "africa_additional_low_coverage_historical_sites",
    "87c6b97cf0dca268d12c64eba90602dc0ae3e323153d1b88a5835af120cf3ac4",
    "bc0a96d8ed462b89373c058c78bc4a78460b4a7c16f3db029803a01f18a3456b",
)

MACAO_HISTORIC_EDUCATION_ROUTE_SITES = NamedPlaceCohort(
    "macao-historic-education-route-sites-v1",
    "global-v26",
    "macao_historic_education_route_sites",
    "c387410323d877f48f2f0896cee9a7c86c3de3b9c2cf80bdc37b497c4ec950ab",
    "c3ca4567bcf47bbcd8ca8065c19e898d3fde0632f899dff5dcdd1ebfcfcd0f7e",
)

HONG_KONG_GRADED_HERITAGE_PUBLIC_SITES_SECOND = NamedPlaceCohort(
    "hong-kong-graded-heritage-public-sites-second-v1",
    "global-v26",
    "hong_kong_graded_heritage_public_sites_second",
    "9e25ee5070782d6b71297487e76770512477f081a3e5d0b797a800abd8ef1eb3",
    "c1345ae9068db024ecc313342a6476dbe677d973ce4a3ada49d19afdb82ced57",
)

CHINA_HENAN_SHANDONG_HEBEI_PUBLIC_ARCHAEOLOGICAL_SITES = NamedPlaceCohort(
    "china-henan-shandong-hebei-public-archaeological-sites-v1",
    "global-v26",
    "china_henan_shandong_hebei_public_archaeological_sites",
    "b96ff1a396c584629f5691bd343638696cf147534a807438ba1022e81ee801ee",
    "e2e8570c166ea3219f5e79a68ebcdceb5f0515604911cc33cc5d1f853d275a24",
)

GREENLAND_FAROE_SOUTH_ATLANTIC_PACIFIC_HERITAGE = NamedPlaceCohort(
    "greenland-faroe-south-atlantic-pacific-heritage-v1",
    "global-v26",
    "greenland_faroe_south_atlantic_pacific_heritage",
    "5c9b6f2445e34b47f4791cc5e2878e1bab7a2ed77793f5addbbe4b0c158e9162",
    "0995d222e08520f4b47d0b262ad8d7d44fdd45f762faf4d9679e1c343937ec48",
)

CENTRAL_EUROPE_ADDITIONAL_ARCHAEOLOGICAL_AND_HISTORIC_PLACES = NamedPlaceCohort(
    "central-europe-additional-archaeological-and-historic-places-v1",
    "global-v26",
    "central_europe_additional_archaeological_and_historic_places",
    "4abbe75b051e86ee6ef45230575580dc4a620adcae704cca8f06ef86eb213255",
    "efd53c82d80d56394a428477b4dd4e3aa4dd5709e301baf4989bbc2fcf48cf0c",
)

CHINA_LIAONING_JILIN_HEILONGJIANG_ARCHAEOLOGICAL_SITES = NamedPlaceCohort(
    "china-liaoning-jilin-heilongjiang-archaeological-sites-v1",
    "global-v26",
    "china_liaoning_jilin_heilongjiang_archaeological_sites",
    "c0ee7c92a3f9a448d443f507b5f8bdf76ad0344214aee3114f909c4e0397ecf0",
    "82c98832185ff2239d3ccd1958269221a4a377a4c51d51e948ac61359fc4b805",
)

TAIWAN_PUBLIC_REGISTERED_HERITAGE_THIRD = NamedPlaceCohort(
    "taiwan-public-registered-heritage-third-v1",
    "global-v26",
    "taiwan_public_registered_heritage_third",
    "7e6b52e3a09eb1c985213c47eea077e0145add203e98bea7636e26d463de07da",
    "b03ca626c4a0398bdc4d68c3665a2c3eed6fc1dd2e8b5645350a3d9f22f4d408",
)

AFRICA_KENYA_BURKINA_ALGERIA_LIBYA_TANZANIA_HERITAGE = NamedPlaceCohort(
    "africa-kenya-burkina-algeria-libya-tanzania-heritage-v1",
    "global-v26",
    "africa_kenya_burkina_algeria_libya_tanzania_heritage",
    "e57a1156435e622ab631ffab9d49e5ef9b8d072a592416ae2ffef5e652166146",
    "8449713591fca531af231376ddd7d2cc39d69cfff5fa2c2ff74068577e3899ce",
)

LOW_COVERAGE_AFRICAN_BUILT_AND_CULTURAL_HERITAGE = NamedPlaceCohort(
    "low-coverage-african-built-and-cultural-heritage-v1",
    "global-v26",
    "low_coverage_african_built_and_cultural_heritage",
    "11949a88d225c55134092936372ce4fb2453e896c62f88bff6d28f223306b707",
    "c2a46b31f4a08e4f32145c0ee1d862da164019c924b94feb7c47e6e38b1766dd",
)

SLOVENIA_ARCHAEOLOGICAL_PARKS_AND_FIJI_CULTURAL_PLACES = NamedPlaceCohort(
    "slovenia-archaeological-parks-and-fiji-cultural-places-v1",
    "global-v26",
    "slovenia_archaeological_parks_and_fiji_cultural_places",
    "4303aa4c200ce5f2a08528847f4ec9aa0686fdfb9ab64df877eb9efdc87b215f",
    "b098dfdb921373a769c1f9c9569daa291a4850d8b56a45a18813d6c00b2cbd54",
)

NEPAL_JANAKI_AND_MALE_EID_PUBLIC_HERITAGE = NamedPlaceCohort(
    "nepal-janaki-and-male-eid-public-heritage-v1",
    "global-v26",
    "nepal_janaki_and_male_eid_public_heritage",
    "3d2610862d0e3cd018a123267f013d7170fbd63c56c1271e769fd1830c04a61b",
    "0baaf3e422796c995b2d531990d4b3a2055367a95d87315e85df50352ee4c940",
)

SOUTH_ATLANTIC_AND_PACIFIC_HISTORICAL_LANDMARKS = NamedPlaceCohort(
    "south-atlantic-and-pacific-historical-landmarks-v1",
    "global-v26",
    "south_atlantic_and_pacific_historical_landmarks",
    "4c7c6af2d0054f964928aca6e4627cad09372e94b604b2de3e13555ca7ac76be",
    "f8bf36f6389996c70d882652d40e4e69fcf28123f025c37ef3b4d657eabc9411",
)

CHINA_GANSU_NINGXIA_QINGHAI_TIBET_PUBLIC_ARCHAEOLOGICAL_HERITAGE = NamedPlaceCohort(
    "china-gansu-ningxia-qinghai-tibet-public-archaeological-heritage-v1",
    "global-v26",
    "china_gansu_ningxia_qinghai_tibet_public_archaeological_heritage",
    "5696a8947bb126fcf9bb59fb851e5a0eb9e6d15da4e47f126795d51574750336",
    "434fb7eba8a46102f3859580b2612aa7a5094cffa00c92fd8c25ea1716d55747",
)

AFRICA_GABON_CENTRAL_AFRICAN_REPUBLIC_LESOTHO_PUBLIC_HERITAGE = NamedPlaceCohort(
    "africa-gabon-central-african-republic-lesotho-public-heritage-v1",
    "global-v26",
    "africa_gabon_central_african_republic_lesotho_public_heritage",
    "62590c58000b9f3a0b02e4f4f3ed5976ece777c7f6bbe375e54384cf040cfb36",
    "e403bb74109f51fa9781ac402da6cc0c38de7ac95cfd2a14f7b56232b3c6a9f1",
)

MYANMAR_INWA_BAGO_PUBLIC_HERITAGE = NamedPlaceCohort(
    "myanmar-inwa-bago-public-heritage-v1",
    "global-v26",
    "myanmar_inwa_bago_public_heritage",
    "5438427027c625090bcd946c4c26bf8bfc356c69b43b3b387b29e01e71173e2f",
    "ad0a581428536f0ede79aea68bfa36bdf719bee4d62299621cd91ec007418c4e",
)

CARIBBEAN_BARBADOS_NEVIS_GRENADA_SAINT_VINCENT_PUBLIC_HERITAGE = NamedPlaceCohort(
    "caribbean-barbados-nevis-grenada-saint-vincent-public-heritage-v1",
    "global-v26",
    "caribbean_barbados_nevis_grenada_saint_vincent_public_heritage",
    "7312753249bec1c5ec73c2a904879bb094454eb1d9cdb0c008831aae1fdf5df0",
    "2bb7ba52585a98e3414ef612d8490a8add5418f46086057dbda262d21c8f186d",
)

NETHERLANDS_RCE_MUIDERSLOT_AND_LOEVESTEIN = NamedPlaceCohort(
    "netherlands-rce-muiderslot-and-loevestein-v1",
    "global-v26",
    "netherlands_rce_muiderslot_and_loevestein",
    "6f6031f4bf69520b274183e8c14802114abc7748455e5709d49a7ce35e1dc569",
    "1c9578227fade31adbaae84893046143959ab36ebea957a639de866259cbdc64",
)

IRAQ_AFGHANISTAN_PUBLIC_HERITAGE = NamedPlaceCohort(
    "iraq-afghanistan-public-heritage-v1",
    "global-v26",
    "iraq_afghanistan_public_heritage",
    "408b0d15f5c3bed35fc8faf9294e3112872d3817242da5be6ef369c61a2b4727",
    "edac504f9f17954a3477554d1c9313a760ab10d747a4c2699182da91f6db69e8",
)

CHINA_HUBEI_CHONGQING_SICHUAN_PUBLIC_ARCHAEOLOGICAL_HERITAGE = NamedPlaceCohort(
    "china-hubei-chongqing-sichuan-public-archaeological-heritage-v1",
    "global-v26",
    "china_hubei_chongqing_sichuan_public_archaeological_heritage",
    "6ca85139f1cadec18483a93e564979d95498280e0cba81f8607c1b60044272b5",
    "66b902167f3490016eca6d16f29f91025151695bda3a6019d3ee34798a072210",
)

CHINA_SHANXI_REGISTERED_ARCHAEOLOGICAL_HERITAGE = NamedPlaceCohort(
    "china-shanxi-registered-archaeological-heritage-v1",
    "global-v26",
    "china_shanxi_registered_archaeological_heritage",
    "023c77ae21dfcaabdb0e6376ee002c01023d582406acd4c2ce11d33b0b27e965",
    "59040fa9589dfd8a2abe95118ac67366ecbbd01aef3024efec74ddb5dd35338b",
)

PACIFIC_NEW_CALEDONIA_POLYNESIA_VANUATU_WALLIS_FUTUNA = NamedPlaceCohort(
    "pacific-new-caledonia-polynesia-vanuatu-wallis-futuna-v1",
    "global-v26",
    "pacific_new_caledonia_polynesia_vanuatu_wallis_futuna",
    "42af8db956675edaca0a346e0e6d636e540b31a897df03dc410936c1dc989f6a",
    "77e049c5a207b0b700497e97e77d65501c4b90c6f4dddee0dc4cc2e5c135c0a8",
)

BOSNIA_CYPRUS_PUBLIC_ARCHITECTURE_AND_ARCHAEOLOGY = NamedPlaceCohort(
    "bosnia-cyprus-public-architecture-and-archaeology-v1",
    "global-v26",
    "bosnia_cyprus_public_architecture_and_archaeology",
    "cde577965a55446185a7cbda1b04601e03c07ff9c5794d646421b39907378f0f",
    "4d448e01e89a963c2773de2bd69b40bc8c01d2a2a831b9f4377b221b36a7d22e",
)

CONTINENTAL_EUROPE_PUBLIC_CASTLE_PROPERTIES = NamedPlaceCohort(
    "continental-europe-public-castle-properties-v1",
    "global-v26",
    "continental_europe_public_castle_properties",
    "b5340f27049249f75d7ec6353780c43221c55193ff26bd940d1f19f412edea5a",
    "8dcd5e1b0e920cfa38e7497037849ca44d541be106c40c4aa61cda16b9121fb7",
)

CARIBBEAN_HAITI_TRINIDAD_VIRGIN_ISLANDS_CURACAO_PUBLIC_HERITAGE = NamedPlaceCohort(
    "caribbean-haiti-trinidad-virgin-islands-curacao-public-heritage-v1",
    "global-v26",
    "caribbean_haiti_trinidad_virgin_islands_curacao_public_heritage",
    "e0442811dc5653b26ee63531eaab5026ea50acbfc2c1d5f5f8fb7e4dcdd06e76",
    "8e96799db445a745359cc2935987c325ff2000252561a9616d1486b2ede435dc",
)

TAIWAN_MIAOLI_HUALIEN_NANTOU_PENGHU_PUBLIC_MONUMENTS = NamedPlaceCohort(
    "taiwan-miaoli-hualien-nantou-penghu-public-monuments-v1",
    "global-v26",
    "taiwan_miaoli_hualien_nantou_penghu_public_monuments",
    "b4330cc1062ce3400c0777779aa7d829597cfaf99f20accc507b916a203da8b2",
    "2dcfeec5da9bbe2ca1a7081234139046933fbfe1296df4597a5a81b27bd97a63",
)

HONG_KONG_LANTAU_SAI_KUNG_GRADED_HERITAGE = NamedPlaceCohort(
    "hong-kong-lantau-sai-kung-graded-heritage-v1",
    "global-v26",
    "hong_kong_lantau_sai_kung_graded_heritage",
    "7095b4308ec83257bfa5975778880c8c23d8f4476070d1874e8a2043ec12ba1b",
    "2b490f358648e2f65b625202cbebd2b96317949e05fba1987073a7a136fcdd48",
)

COCOS_WEST_ISLAND_FORMER_QANTAS_HUTS = NamedPlaceCohort(
    "cocos-west-island-former-qantas-huts-v1",
    "global-v26",
    "cocos_west_island_former_qantas_huts",
    "1d989d653a949a19a5169f088e5ae13691e198a06505cb878b3b252e5b1fee9a",
    "b3d2a62c27bd8037e7818d876f5b8abbcdc2f4d87d40e83fbccf65541c3599d1",
)

TAAF_KERGUELEN_CHAPEL_AND_CEMETERY_LANDSCAPE = NamedPlaceCohort(
    "taaf-kerguelen-chapel-and-cemetery-landscape-v1",
    "global-v26",
    "taaf_kerguelen_chapel_and_cemetery_landscape",
    "79561d8a59cdb26a0ac4ccdb56e12e82688f43d07127e25d80bd3eb0625af6a6",
    "5d3855f0818308fed5fadf5cb428adfb8e029d8afed0426a1be8f0c635f439a9",
)

CARIBBEAN_CUBA_DOMINICAN_REPUBLIC_BRITISH_VIRGIN_HERITAGE = NamedPlaceCohort(
    "caribbean-cuba-dominican-republic-british-virgin-heritage-v1",
    "global-v26",
    "caribbean_cuba_dominican_republic_british_virgin_heritage",
    "a8e473af23a6ccbc9bbf6cd05a4e499a0db6750a9838993c280376edb7856720",
    "664aff77c8aceb1043a62a6458d5deac5eaf867715a32f73be47a983330c11e7",
)

ARMENIA_GEORGIA_KAZAKHSTAN_PUBLIC_ARCHAEOLOGICAL_HERITAGE = NamedPlaceCohort(
    "armenia-georgia-kazakhstan-public-archaeological-heritage-v1",
    "global-v26",
    "armenia_georgia_kazakhstan_public_archaeological_heritage",
    "3c875c40ecbf997174aa2be7c7b50335af1b41f1d4e6b497f14a05a9737c0d79",
    "d53d693a852970b75704b96ff102162e9481ab09e71c70fb7301eef0ba717c5d",
)

CHINA_SICHUAN_LANGZHONG_AND_QUXIAN_PUBLIC_HERITAGE = NamedPlaceCohort(
    "china-sichuan-langzhong-and-quxian-public-heritage-v1",
    "global-v26",
    "china_sichuan_langzhong_and_quxian_public_heritage",
    "13baa03e76d4b774880ec8ad877d79ffc6a3fa4fffdc460a5ca6560e2354cb2d",
    "0f0dee9869db6bd11578cfad37476baf368dbef25138040d3c13d4fad4458e75",
)

AMERICAS_HONDURAS_GUYANA_VENEZUELA_MONTSERRAT_PUBLIC_HERITAGE = NamedPlaceCohort(
    "americas-honduras-guyana-venezuela-montserrat-public-heritage-v1",
    "global-v26",
    "americas_honduras_guyana_venezuela_montserrat_public_heritage",
    "0891d64a9991bb6e3f1d7c360b76b22a8b56d08b61542f69124e0b6b1551c51f",
    "6e30dcd375b00c66d2ab91a5aa4cc54623ab4bdf36d6ed9afc980f61d51ed7e2",
)

NAURU_PALAU_PUBLIC_HISTORIC_LANDMARKS = NamedPlaceCohort(
    "nauru-palau-public-historic-landmarks-v1",
    "global-v26",
    "nauru_palau_public_historic_landmarks",
    "55dbe3b5299d548682932cc74e1b27df874c852e618ba156d4563608c72b9e86",
    "d4a8b66e67b3a58c5626f7598a81e6b4e5b782bc9d69a1a430e83e74f1eea292",
)

SOUTH_GEORGIA_HISTORIC_WHALING_SHORE_STATIONS = NamedPlaceCohort(
    "south-georgia-historic-whaling-shore-stations-v1",
    "global-v26",
    "south_georgia_historic_whaling_shore_stations",
    "fe79a6823f2ec09163d7842a1abc4d11fe5ca2bf34c33e932dcf9ed348b1175d",
    "4e1260a998770b0f8fe18ba39d4b6bb697be740e93d809850221b49606b479ed",
)

BRUNEI_NAMED_HISTORIC_MAUSOLEUM_PLACES = NamedPlaceCohort(
    "brunei-named-historic-mausoleum-places-v1",
    "global-v26",
    "brunei_named_historic_mausoleum_places",
    "e5149363895bd0605175e66d2816801853a288790f382783010dd450ad0180b2",
    "f3d85bfd84b239f8e6e3701e4a7543acce50ec17369f387f2f72f8320727e1bd",
)

KUWAIT_NIGER_PUBLIC_HISTORIC_LANDMARKS = NamedPlaceCohort(
    "kuwait-niger-public-historic-landmarks-v1",
    "global-v26",
    "kuwait_niger_public_historic_landmarks",
    "1ff2fac7c68ead0c7c1fdc678174226b1a740711bd0663f06ad0c82b780f47d4",
    "ffa037c3a3ad66c314aceded304aa8ee056b89c7d4404f14e0f30d4a0d0eb648",
)

CHINA_JIANGXI_JIUJIANG_GANZHOU_PUBLIC_HERITAGE = NamedPlaceCohort(
    "china-jiangxi-jiujiang-ganzhou-public-heritage-v1",
    "global-v26",
    "china_jiangxi_jiujiang_ganzhou_public_heritage",
    "170af31a7bf5335ba05a87fcf7730c2466a9503b4376826ff711f700fcff4b6c",
    "0df90ddfc66e2c603d619cb636adf164f060078fcf3278dfc075941f0f09c57f",
)

CARIBBEAN_NORFOLK_COCOS_PUBLIC_HISTORIC_PLACES = NamedPlaceCohort(
    "caribbean-norfolk-cocos-public-historic-places-v1",
    "global-v26",
    "caribbean_norfolk_cocos_public_historic_places",
    "f034f51e6acb1cd3e293aa72beaa55269f43cbc0be6d5d383bc6d05760a2b31f",
    "9640337e01905b8d0a68375d801cc28064f2d86f29a494bb4be516286c9cf475",
)

SRI_LANKA_PUBLIC_ARCHAEOLOGICAL_PLACES = NamedPlaceCohort(
    "sri-lanka-public-archaeological-places-v1",
    "global-v26",
    "sri_lanka_public_archaeological_places",
    "e8f9601b2385aca0955d861e6e2c0cc32e82e83d092484a2d7e0d89f61b51b89",
    "8d1129f8f02045f0b6d5f05edcbda687c0b5527cbf13876d31dc63f4e2822aef",
)

CHINA_BEIJING_PUBLIC_ARCHAEOLOGY_AND_HISTORIC_PLACES = NamedPlaceCohort(
    "china-beijing-public-archaeology-and-historic-places-v1",
    "global-v26",
    "china_beijing_public_archaeology_and_historic_places",
    "a3ff815567fe9fa725a5a5b4f99e2ffc67d3edda2a65960ec10d5b1bedc7244f",
    "cb507c38953cccb54f6ea02cee99f1cca21acf8034302bc6515cb8ba735c9fe1",
)

TUVALU_KIRIBATI_LOW_COVERAGE_HISTORIC_LOCALITIES = NamedPlaceCohort(
    "tuvalu-kiribati-low-coverage-historic-localities-v1",
    "global-v26",
    "tuvalu_kiribati_low_coverage_historic_localities",
    "f234cfb9864f6d7ed21860f6a0993413e3965a493bcf57134cce81e54a730996",
    "e04f0e181ffa195abb37a84342ca01221d24d8d88f838fee476aef2622c6058b",
)

CHINA_HAINAN_PUBLIC_HISTORIC_PLACES = NamedPlaceCohort(
    "china-hainan-public-historic-places-v1",
    "global-v26",
    "china_hainan_public_historic_places",
    "b56b27e300051bd0826a75cf0ee1ad86b532293af6c496bc2eed7bc7ed5d4e3d",
    "c419eefc3cf5661febf1284305f4299c7def27f98103ea5029cff5ed76af24db",
)

LIECHTENSTEIN_MONACO_SAN_MARINO_HISTORIC_PLACES = NamedPlaceCohort(
    "liechtenstein-monaco-san-marino-historic-places-v1",
    "global-v26",
    "liechtenstein_monaco_san_marino_historic_places",
    "9d60dfacb4b6afed07954a8425b2f1c83a8c2a359681f3c7e0be897466b660e6",
    "12e25169f2b7fdb33c7e3e2edba8f80aa17e3b301285df985d43770cb563a024",
)

MAURITIUS_SENEGAL_CONGO_PUBLIC_HISTORIC_PLACES = NamedPlaceCohort(
    "mauritius-senegal-congo-public-historic-places-v1",
    "global-v26",
    "mauritius_senegal_congo_public_historic_places",
    "bda597e05a59af3db12d7f5cd5562c6781ea05132497f81885a9e3874b0c156f",
    "58dfeacb610f412839e93518a0ce7af1fddca8c2cdbd4f5a667049951afcff0b",
)

JERSEY_PUBLIC_FORTS_AND_WATERMILL = NamedPlaceCohort(
    "jersey-public-forts-and-watermill-v1",
    "global-v26",
    "jersey_public_forts_and_watermill",
    "67634c85710781cfc3bce949b4c76e5abbb757ff961906e19f2f9e5d72f68dbe",
    "4285afe395c9b9d4fbca325cd74eb70fcb8282280691c7dd0386c5bc13dbf2a5",
)

ESTONIA_PUBLIC_HISTORIC_REGISTER = NamedPlaceCohort(
    "estonia-public-historic-register-v1",
    "global-v26",
    "estonia_public_historic_register",
    "a6c5a29ade33c0a4b72a43060f244df31b36ef337255019a95c2012dd57280ee",
    "2440318e89211a6ee6b9312f309a711253fa94ab0313d912dbb4130faffe2f9f",
)

BAHAMAS_BERMUDA_PUBLIC_HISTORIC_PLACES = NamedPlaceCohort(
    "bahamas-bermuda-public-historic-places-v1",
    "global-v26",
    "bahamas_bermuda_public_historic_places",
    "f6b49a3e1ed7d6474fed3b1ffa589f112a20ae8fdc928860b5dbc077805fc255",
    "b3d3f525887529da23de790a3917be200bb2bc760ec9f7d434d5f263cb598440",
)

BURUNDI_ERITREA_JORDAN_PUBLIC_HISTORIC_PLACES = NamedPlaceCohort(
    "burundi-eritrea-jordan-public-historic-places-v1",
    "global-v26",
    "burundi_eritrea_jordan_public_historic_places",
    "7b0a161571018df5d5590f0f3a9f88b6ad98207c06ae8530d689a954e7f33dd0",
    "29d78b4d311eed7f4c11a60c05a31b9ef7e22a5bede2017093ffac3c8bc7aa54",
)

CHINA_ANHUI_XUANCHENG_ANQING_BOZHOU_HERITAGE = NamedPlaceCohort(
    "china-anhui-xuancheng-anqing-bozhou-heritage-v1",
    "global-v26",
    "china_anhui_xuancheng_anqing_bozhou_heritage",
    "957941bda96d900c661d0024a2798a7a6c30b237a168fe5fde17e88223833d54",
    "17fe3c85fe71d8c41666de18226dc9f0c69ebf75f1d5ac97587edb8b5dfb3cae",
)

JAMAICA_GUATEMALA_PUBLIC_HISTORIC_AND_MAYA_SITES = NamedPlaceCohort(
    "jamaica-guatemala-public-historic-and-maya-sites-v1",
    "global-v26",
    "jamaica_guatemala_public_historic_and_maya_sites",
    "90a43ed924e9f4b6184f4678ff0dd7d15fc53edb06883eea8b419b093bfbac2b",
    "f6076cc2da49e779d29b44ef187ea7c1dc4bb99990f593f89e17aa2cb6ef40ad",
)

SVALBARD_JAN_MAYEN_PUBLIC_HERITAGE = NamedPlaceCohort(
    "svalbard-jan-mayen-public-heritage-v1",
    "global-v26",
    "svalbard_jan_mayen_public_heritage",
    "7fbc5e60d68ba00ac360438fc55b43339b71abf7761e1a837173874d6c953876",
    "d1e0dc353eaa991021b6d26e3c2b63f9ad5ce4b1707c740f11434933075e921d",
)

MONGOLIA_PAKISTAN_PHILIPPINES_PUBLIC_HERITAGE = NamedPlaceCohort(
    "mongolia-pakistan-philippines-public-heritage-v1",
    "global-v26",
    "mongolia_pakistan_philippines_public_heritage",
    "ef56f154b2663bfa25f4affa12fbd7fdeef7becf35be6df6d9e1d690a4abb6ea",
    "6095e94156a8705c3e87705c797d9745c83aef9f90c5e67e8459e591b027feb5",
)

PARAGUAY_PUBLIC_RAILWAY_AND_TOWN_HERITAGE = NamedPlaceCohort(
    "paraguay-public-railway-and-town-heritage-v1",
    "global-v26",
    "paraguay_public_railway_and_town_heritage",
    "d913a3e5eea3fbecca9d93a6428d93e49cbec5ff1ef0f7121109b9e8a77835a6",
    "d41f19663e65a1ef0998386d8c3dac3ef50f75fd814be656b80a3b6a9876d29c",
)

CHINA_HUNAN_YONGZHOU_HUAIHUA_SHAOYANG_HERITAGE = NamedPlaceCohort(
    "china-hunan-yongzhou-huaihua-shaoyang-heritage-v1",
    "global-v26",
    "china_hunan_yongzhou_huaihua_shaoyang_heritage",
    "5b3549033fa8e2b42d95aa79e28ca7e1375d706fefe55f43310cfc7e7050bd7b",
    "491c9df7865d06300859ecb64939caf9f2784d6834f4763e392f9d8357486663",
)

HEARD_ISLAND_GUINEA_BISSAU_LOW_COVERAGE = NamedPlaceCohort(
    "heard-island-guinea-bissau-low-coverage-v1",
    "global-v26",
    "heard_island_guinea_bissau_low_coverage",
    "06f227b51527184815977029a0ef2a788e28d84bc914da53cc3f80c36323e705",
    "90204b5ab76485e8812484c6acedb8c1a9134c36f7a1da128ef410801eecd5c5",
)

CAYMAN_GRENADA_SAINT_VINCENT_ISLANDS_HERITAGE = NamedPlaceCohort(
    "cayman-grenada-saint-vincent-islands-heritage-v1",
    "global-v26",
    "cayman_grenada_saint_vincent_islands_heritage",
    "5fa01dfc1f431ff5b76bf91394423f38b73fc37ca1edc82eead73d750c5ad03a",
    "a8854cf310cb3b7f779f729f00832fd7bd71b031a3ec1db5da612d9df0060993",
)

UZBEKISTAN_SYRIA_PUBLIC_ARCHAEOLOGY = NamedPlaceCohort(
    "uzbekistan-syria-public-archaeology-v1",
    "global-v26",
    "uzbekistan_syria_public_archaeology",
    "9512ac46d2b573f3c3c760e0243a98929b8b80ee79d9ca430bbcdaff790d7e3b",
    "e51fca37f01d5191bb984aceab8977da5caeac6cd92b704d02f506227bcb4bd8",
)

EQUATORIAL_GUINEA_BISSAU_ESWATINI_SAO_TOME_CAMBODIA_HERITAGE = NamedPlaceCohort(
    "equatorial-guinea-bissau-eswatini-sao-tome-cambodia-heritage-v1",
    "global-v26",
    "equatorial_guinea_bissau_eswatini_sao_tome_cambodia_heritage",
    "defdf733f476df4fe335131da04f2055d3b6f0b4cfd4e3249a0efba14e668761",
    "cfa291d8be6fb9db14e1a47095f14add26acc34239a929a9b098b0917ab76211",
)

WESTERN_SAHARA_PUBLIC_ARCHITECTURAL_HERITAGE = NamedPlaceCohort(
    "western-sahara-public-architectural-heritage-v1",
    "global-v26",
    "western_sahara_public_architectural_heritage",
    "2fed38a45fa6155dff82e0542f82d3724b1bb435da9e8a3518ea3452c35f1cb1",
    "f66e49d335b27491c8f08777aa4c24fb9a5228c122a01fa8fbfa3b865529b34d",
)

CHINA_CHONGQING_QIANJIANG_SHIZHU_FENGDU_HERITAGE = NamedPlaceCohort(
    "china-chongqing-qianjiang-shizhu-fengdu-heritage-v1",
    "global-v26",
    "china_chongqing_qianjiang_shizhu_fengdu_heritage",
    "a647c22bea3d6c7f76f392ea895270cae6dbca9cacde9017b01f0f97df017cc0",
    "439fd5ae9a17a94846f75e18afc614178140ccd33309ef0b4e8d230a5679624d",
)

SURINAME_EL_SALVADOR_HISTORIC_PUBLIC_BUILDINGS = NamedPlaceCohort(
    "suriname-el-salvador-historic-public-buildings-v1",
    "global-v26",
    "suriname_el_salvador_historic_public_buildings",
    "fb93e67fa259bf1264cf84edd9753e6680e636f76bada29ef6a2cce3a9abd5c3",
    "879c5a5a6744951c63f284f28059865441d0400b59943fede8207b40e22072b2",
)

VATICAN_PUBLIC_ARCHAEOLOGY_AND_SQUARE = NamedPlaceCohort(
    "vatican-public-archaeology-and-square-v1",
    "global-v26",
    "vatican_public_archaeology_and_square",
    "eef3e33b272e6ef89c1f44fa2352f5e3c8dd43e9f614fbd1e435446d6784a74d",
    "af69231d8ee8c82bcf552703e98e4c4c07d1347efed259158340be83c9769f66",
)

UZBEKISTAN_SYRIA_DOCUMENTED_HISTORICAL_LANDMARKS = NamedPlaceCohort(
    "uzbekistan-syria-documented-historical-landmarks-v1",
    "global-v26",
    "uzbekistan_syria_documented_historical_landmarks",
    "6b1419fd69a8e86502798410d0d86800a44c2036e0dbe25ae978320f4ac836d6",
    "510669baa8779ad8758d35b0c15fa62ff36b84ddff07eb473c505dc361cf4fae",
)

PITCAIRN_MARSHALL_PUBLIC_HISTORIC_PLACES = NamedPlaceCohort(
    "pitcairn-marshall-public-historic-places-v1",
    "global-v26",
    "pitcairn_marshall_public_historic_places",
    "e4349454efb7c7a58b50d4f1797528e5641d2825fb23f53371582aca9d02b3e7",
    "3fd1408c02e6e64c20a1813cc9f59f5df01d9a2d7cd7fe5e2fab9755884dcd2a",
)

CHINA_HEILONGJIANG_QIQIHAR_YILAN_SUIFENHE_HERITAGE = NamedPlaceCohort(
    "china-heilongjiang-qiqihar-yilan-suifenhe-heritage-v1",
    "global-v26",
    "china_heilongjiang_qiqihar_yilan_suifenhe_heritage",
    "97a67cacf3ef59b5ac46dbe1c58288487bbf49bbbe3353a07986645eb9a9e889",
    "119b4c86f93a831ea4f20edf6eaa920f2b5f71952cf56700d749981821659ed9",
)

CHRISTMAS_ISLAND_PHYONGSONG_PUBLIC_HISTORY = NamedPlaceCohort(
    "christmas-island-phyongsong-public-history-v1",
    "global-v26",
    "christmas_island_phyongsong_public_history",
    "5213bb79321ea61d5823ffd3582ad3eb35999831826a5aca03fa2e17d2b13240",
    "eec45871d8e69889551e238d5638309a493b6a4f731edad61e60f0b99659aa58",
)

ARUBA_PUBLIC_HISTORICAL_CIVIC_SITES = NamedPlaceCohort(
    "aruba-public-historical-civic-sites-v1",
    "global-v26",
    "aruba_public_historical_civic_sites",
    "a52f679be34558092b489cf6a7e38c8602f7857295b7c83703aba5679c4a22d8",
    "673664b5cdafff20f79b03eea40f190f171fb87a4159f83b8631470e54b91933",
)

COTE_DIVOIRE_GAMBIA_KUWAIT_PUBLIC_HISTORICAL_SITES = NamedPlaceCohort(
    "cote-divoire-gambia-kuwait-public-historical-sites-v1",
    "global-v26",
    "cote_divoire_gambia_kuwait_public_historical_sites",
    "62608a6c7c66d7e0d9968da679973e9b74650658fdf6d2144503fb509759b65c",
    "0e11ffed5037fef0cfa28b45f4dea355b2f72eca6ac0129f5cf95b94fe476aa1",
)

CHRISTMAS_ISLAND_MALTA_PUBLIC_HISTORICAL_SITES = NamedPlaceCohort(
    "christmas-island-malta-public-historical-sites-v1",
    "global-v26",
    "christmas_island_malta_public_historical_sites",
    "159f2b0367cf3cf12766306016a964a7c7f7df70d7843d17be4e6ac3ed160585",
    "2159ab2ed0f47a68047dfde28d59756ab662fca1ad81963b445dbfba8b67d1d9",
)

CHINA_JILIN_CHANGCHUN_LONGJING_HISTORICAL_SITES = NamedPlaceCohort(
    "china-jilin-changchun-longjing-historical-sites-v1",
    "global-v26",
    "china_jilin_changchun_longjing_historical_sites",
    "03ad4bbd8e70559ab2c891e73c17c4be6da20ada10021507aaff700868575f52",
    "5c98dbbaa41e4f4ddb53ba746e1578064cd73853ad209958b2bfd7895f42a83e",
)

MACAO_PROTECTED_GARDENS_AND_TEMPLES = NamedPlaceCohort(
    "macao-protected-gardens-and-temples-v1",
    "global-v26",
    "macao_protected_gardens_and_temples",
    "dc11be550049b982cfc52242351b03a4faef2f6fd8f351842e4d2a309ad1e582",
    "6b908e138c29edb061aeb7408210b5447233e91332113e789fe4bee4c6c6fadd",
)

FALKLAND_PUBLIC_STANLEY_AND_MARITIME_HERITAGE = NamedPlaceCohort(
    "falkland-public-stanley-and-maritime-heritage-v1",
    "global-v26",
    "falkland_public_stanley_and_maritime_heritage",
    "ef7e70f69b48d9b4159ce32e280b3b8dfd16d334441fef6637009e084e0f6b0f",
    "401f43ef45c029633252e38afa42df13e4471cc206a424dac1a76ea8e1331663",
)

MALI_BAMAKO_REGISTERED_PUBLIC_MEMORIALS = NamedPlaceCohort(
    "mali-bamako-registered-public-memorials-v1",
    "global-v26",
    "mali_bamako_registered_public_memorials",
    "ebc8adedec3cd855cf7274c70f748be5b699bef48c3a5dc4a935efdbc8de4401",
    "9dfd92192273ff8d0e0890350f88ba41c4a7c6714fed9e6cb5707dcf2a38fb54",
)

BRITISH_VIRGIN_ISLANDS_VANUATU_HISTORIC_LANDSCAPES = NamedPlaceCohort(
    "british-virgin-islands-vanuatu-historic-landscapes-v1",
    "global-v26",
    "british_virgin_islands_vanuatu_historic_landscapes",
    "6766020ae0f6078c73aa34fcaf6014d8c48ea6343e61f1cc0c3a7ce0ffd84593",
    "b1f2f3c1398a56f3689ed26bc560d04f79a8b9a24ffd6fab4fede2e6f94645be",
)

BELGIUM_FLEMISH_HISTORIC_PROPERTIES = NamedPlaceCohort(
    "belgium-flemish-historic-properties-v1",
    "global-v26",
    "belgium_flemish_historic_properties",
    "2ad82f52db71d8a5e9fb54bb6fadc8c01422f88e64578cd4cf4557a0e891101f",
    "698844352ed55c1657cf1de36f52055dfb3f3eb32a07356a74ba9708de4abb61",
)

CHINA_NINGXIA_QINGHAI_PUBLIC_HISTORICAL_PLACES = NamedPlaceCohort(
    "china-ningxia-qinghai-public-historical-places-v1",
    "global-v26",
    "china_ningxia_qinghai_public_historical_places",
    "716c13ba9f8798bd3d2ab6cc5e11b734b14c5310ba352ca318347bc85e410a37",
    "75e187245325ccd175c9109a535bd50377a88522bc08d57461558c9de5fa1eba",
)

SAN_MARINO_MONACO_MONTENEGRO_PUBLIC_HISTORICAL_SITES = NamedPlaceCohort(
    "san-marino-monaco-montenegro-public-historical-sites-v1",
    "global-v26",
    "san_marino_monaco_montenegro_public_historical_sites",
    "68a6de96dc80ae20448fb0a1db3b5e9e65cfbb387231fc298552a721bbb826a2",
    "b2d0eef78c62d1c053a4828f60c6ea2cfc425afddb99e0c3d908e765cf6fcb61",
)

NORTH_MACEDONIA_SIERRA_LEONE_PUBLIC_HISTORICAL_SITES = NamedPlaceCohort(
    "north-macedonia-sierra-leone-public-historical-sites-v1",
    "global-v26",
    "north_macedonia_sierra_leone_public_historical_sites",
    "650d38d0f004845c7d883435efde72c1c64a7954cf6133654da9cdc87e314d51",
    "1fba4d7c66cf859ba12071970d4ec248ef34c0a23a94879f198705950a83194c",
)

COOK_ISLANDS_HISTORIC_TOWN_AND_AVIATION_SITES = NamedPlaceCohort(
    "cook-islands-historic-town-and-aviation-sites-v1",
    "global-v26",
    "cook_islands_historic_town_and_aviation_sites",
    "18932de8bd2d017828d2c3120dcb6c2cf9c8be3bc33deafb0ad7862b7828f7b5",
    "96ede89a2d8354614d7c6acc2bcd1e414ad3c97a3442e5f11e670ab376f373d0",
)

CHINA_TIBET_REGISTERED_PUBLIC_HISTORICAL_SITES = NamedPlaceCohort(
    "china-tibet-registered-public-historical-sites-v1",
    "global-v26",
    "china_tibet_registered_public_historical_sites",
    "ee3e54a74e95876416953c2fc56c59d8b8eb9a92652969ec92f6cbfda838dfbf",
    "e39c974d837fb2de222d69cebbf8b5ccdc7d9138d4c5327200b9e3364ea1bd87",
)

MOLDOVA_PUBLIC_HISTORICAL_PLACES = NamedPlaceCohort(
    "moldova-public-historical-places-v1",
    "global-v26",
    "moldova_public_historical_places",
    "755662462aab80e35cdcf9d287e765abcde2684a2b9113f65bbfc5ed7eb77117",
    "1dee583cbf587d46ecf6cee067901579ea1175b5f1702fa49b4cd6be955aecd2",
)

URUGUAY_REGISTERED_HISTORIC_PROPERTIES = NamedPlaceCohort(
    "uruguay-registered-historic-properties-v1",
    "global-v26",
    "uruguay_registered_historic_properties",
    "4026296835cc8b9cef3fa3632bdd6f989aa9f1da9edf7f01fc9543466c75dfa0",
    "38b7fee464b23613a5fc3e939a372512760565df32907ac5d8153b69d2a7bf08",
)

BOLIVIA_ARCHAEOLOGICAL_LANDSCAPES_AND_HISTORIC_BUILDINGS = NamedPlaceCohort(
    "bolivia-archaeological-landscapes-and-historic-buildings-v1",
    "global-v26",
    "bolivia_archaeological_landscapes_and_historic_buildings",
    "ac2af65dc67f96be76e24dfd5f00d3a8361ff61d0cf86dc77797bb2049719810",
    "b61372a7c10f12162f079dd95c203e39276a7e542301e0d44b8a0a0d63900317",
)

CHINA_INNER_MONGOLIA_DUOLUN_REGISTERED_SITES = NamedPlaceCohort(
    "china-inner-mongolia-duolun-registered-sites-v1",
    "global-v26",
    "china_inner_mongolia_duolun_registered_sites",
    "db875b3a68a4e04cd9bf4b973bc77a42ba5d881b57e20b7ec92016c4693aa385",
    "dbd7914b919338e75015f1803aac2d43719c8088cb5a1e051b467f3a634b0b35",
)

TOGO_UGANDA_PUBLIC_HISTORICAL_SITES = NamedPlaceCohort(
    "togo-uganda-public-historical-sites-v1",
    "global-v26",
    "togo_uganda_public_historical_sites",
    "53de20cb10e30574552be01922f4c3277eac05ed8d1220045cf48f6e221cb152",
    "1bc123464c5461ea7d17f0747bb01defe58828b1354e4563ca389419f9bda7d8",
)

CHINA_INNER_MONGOLIA_DENGKOU_WUHAI_PUBLIC_HERITAGE = NamedPlaceCohort(
    "china-inner-mongolia-dengkou-wuhai-public-heritage-v1",
    "global-v26",
    "china_inner_mongolia_dengkou_wuhai_public_heritage",
    "0c4457de8ce8aa65ac097c53d8b945527861255b6ab3c735f09778c421209f76",
    "266bd613b6ca41cafeb3f7669b910cf198442e4031388030229d4c34e9493b03",
)

MALAYSIA_PUBLIC_FORTS_ARCHAEOLOGICAL_PARKS = NamedPlaceCohort(
    "malaysia-public-forts-archaeological-parks-v1",
    "global-v26",
    "malaysia_public_forts_archaeological_parks",
    "4d02cc54196433ab7931a4aebba5d050e75d4ed6a8fe076382107d5de6c4ec35",
    "efd98b31d5ec292614f8d9cb8e221a893c67c51cc969a35f548f701244b2194f",
)

ALBANIA_FINIQ_HADRIANOPOLIS_ARCHAEOLOGICAL_SITES = NamedPlaceCohort(
    "albania-finiq-hadrianopolis-archaeological-sites-v1",
    "global-v26",
    "albania_finiq_hadrianopolis_archaeological_sites",
    "8bb24115fcf5ad69a3f41d1beeed1f56c687b53b4646026750e23f387bb1638a",
    "c7f4c6a8be37e90d8cbea647f8d7c17316fac26281dc0174cadee08de44d28e3",
)

ARGENTINA_BUENOS_AIRES_PROTECTED_HISTORICAL_SITES = NamedPlaceCohort(
    "argentina-buenos-aires-protected-historical-sites-v1",
    "global-v26",
    "argentina_buenos_aires_protected_historical_sites",
    "1ade9bde35c5cb2a80f28d1de8683574113f63a2f69b3a0767172e5e4e2f485b",
    "4be35922278fbe9f67df3c3b78cdaa1eedbfbdc2144cfaa6bdc32b1e53e827ff",
)

SHAANXI_XIAN_HISTORIC_PLACES = NamedPlaceCohort(
    "shaanxi-xian-historic-places-v1",
    "global-v27",
    "shaanxi_xian_historic_places",
    "634dbd6bd92b4cd64b98d3b3ec5ff56889192e70209ee0a1d21669b2d3d1741e",
    "e0c022ed0f40dd3bfb5f809858c7450140b80627c0c12b3e7c1a0e5888e2fedd",
)

SHAANXI_REGIONAL_HISTORIC_PLACES = NamedPlaceCohort(
    "shaanxi-regional-historic-places-v1",
    "global-v27",
    "shaanxi_regional_historic_places",
    "7f9e89994278bab8952030f9cae43619b168d3c29edeb54e89d5bb116e53cfbb",
    "ab4dc5ab1c970542056a6eac187f1bd4d69f43a319102d9185faec98af1fd213",
)

WESTERN_CHINA_HISTORIC_BUILDINGS = NamedPlaceCohort(
    "western-china-historic-buildings-v1",
    "global-v27",
    "western_china_historic_buildings",
    "947431cf7f4bccd8848467b610ce0092463180f4c5abb50854b2c21502b6d752",
    "69882271521af4db35ea3267b9e8b17baf5c0881fbf3946fb772a65461119ef4",
)

ICELAND_TURF_BUILDINGS = NamedPlaceCohort(
    "iceland-turf-buildings-v1",
    "global-v27",
    "iceland_turf_buildings",
    "bf481026070ac550c5950d9d6b9e53dd5e2a42ee32fbf1f9ebaee3324b7246f9",
    "a953d9bce0500a490d7a126f3d4307fa0d38247390eb3a62ce2048cd3340867a",
)

CROATIA_PULA_OLD_TOWN = NamedPlaceCohort(
    "croatia-pula-old-town-v1",
    "global-v27",
    "croatia_pula_old_town",
    "1d7146fc2655eb16095782e23b616d92f8bb660ed3a3d2906cf782fcf27f8bb6",
    "2d781af963d3390b8374be85b7ca8acadf0ff3fd2ad355d2f4d80cdcbe315327",
)

NEPAL_MALDIVES_HISTORIC_PLACES = NamedPlaceCohort(
    "nepal-maldives-historic-places-v1",
    "global-v27",
    "nepal_maldives_historic_places",
    "9824d7c1eb8f6b1932628aab86c560dfdd5e5121525e738a880b6261f090f9d6",
    "b2c15351d22acb044391d0c51a1337104fd0c7fbc38d7d97c0684b7e0cd1eb80",
)

INDIAN_OCEAN_WORKING_LANDSCAPES = NamedPlaceCohort(
    "indian-ocean-working-landscapes-v1",
    "global-v27",
    "indian_ocean_working_landscapes",
    "64d63891ac5aaf3ca81cef73fd506a62fc0dc3042f9d349a46c5730f6db4c732",
    "e76307d37fe46ebeef7647b26c807ff25267eb0e8c4b92eda3d2233f8ec81818",
)

AFRICA_ASIA_MONUMENTS_AND_SITES = NamedPlaceCohort(
    "africa-asia-monuments-and-sites-v1",
    "global-v27",
    "africa_asia_monuments_and_sites",
    "054fd2462e756c2f500422b46e4a8172e22ba07b1c086db65dfb84a9038a1e68",
    "7b46d054ee045645aa2341d0f376399757dcbbe62d435526c8cd90aa37e57704",
)

PACIFIC_CARIBBEAN_AMERICAN_LANDMARKS = NamedPlaceCohort(
    "pacific-caribbean-american-landmarks-v1",
    "global-v27",
    "pacific_caribbean_american_landmarks",
    "4b42272f3a87f61e13105e367e16bbb0e6d298a41368710afb92f309796c8750",
    "70afa0bec12c1ca469581f813eadf87db086799a12ec157780a9f7eb58b069ea",
)

POLAR_SURVEY_AND_URBAN_MEMORIALS = NamedPlaceCohort(
    "polar-survey-and-urban-memorials-v1",
    "global-v27",
    "polar_survey_and_urban_memorials",
    "53f38266c19ba3ef62fa0d2d08e23bf9b8972d48287eb37fa0a0b3d234fd2ad9",
    "e935583d535eb442659778363a303811b96a601f58bcd6363fde5def7dde3c11",
)

TOKELAU_COMMUNITY_HISTORY = NamedPlaceCohort(
    "tokelau-community-history-v1",
    "global-v27",
    "tokelau_community_history",
    "9cfe58a67808a72d1996fbe195a5a304f573a1d3621925affa1adabfef820eb1",
    "925889454c5821f827884b3168f042e929365b31c16dd8494a65cbac3a724bb2",
)

SHENYANG_JINAN_HERITAGE = NamedPlaceCohort(
    "shenyang-jinan-heritage-v1",
    "global-v28",
    "shenyang_jinan_heritage",
    "02803dd5beac698c9c94fe17a9fc3c9091c008f141a603f1f5c9f25de078c276",
    "6bed00ba98c7dd09bf8ca42b93fe0c4f440cc47d5efedf8d29470105e98599f7",
)

AFRICAN_AND_PYONGYANG_LANDMARKS = NamedPlaceCohort(
    "african-and-pyongyang-landmarks-v1",
    "global-v28",
    "african_and_pyongyang_landmarks",
    "1cd34b43728f52a6ecc64f856feb803a3b5fe21056bc5a7d758df654ab8042c2",
    "e594dbfeba8da30c2f915d25420abc3f043fd31f42493ccb6a62ad956d3b3cd5",
)

ISLAND_AND_CENTRAL_AMERICAN_HERITAGE = NamedPlaceCohort(
    "island-and-central-american-heritage-v1",
    "global-v28",
    "island_and_central_american_heritage",
    "77bdf740fb14483d2df574902052ed644e893cce50fb0467401b1442f9671cdb",
    "205c38079be82b5265b316d58c41785d1775731a138c3c10a1616a57290237ab",
)

SWISS_INVENTORY_HISTORIC_PLACES = NamedPlaceCohort(
    "swiss-inventory-historic-places-v1",
    "global-v28",
    "swiss_inventory_historic_places",
    "af6579d4d9203217412d57a9f1ba89a518b2b921d59fcdd4437204623ab1532c",
    "a61026224c9e7707aa15e37c3afef46513476e4d70c0da9f9befc58d554fc024",
)

TENTATIVE_LIST_SITES_AND_COMPONENTS = NamedPlaceCohort(
    "tentative-list-sites-and-components-v1",
    "global-v28",
    "tentative_list_sites_and_components",
    "ab5085e4a0290cf4fea7809c790c1e125cd34b8504ef6f576b2a403e89e6b8fc",
    "d13917ade278bd6c17c99d49398f30660e69f617d6d88374aedbccf8badae6ea",
)

NINGBO_HERITAGE_PLACES = NamedPlaceCohort(
    "ningbo-heritage-places-v1",
    "global-v29",
    "ningbo_heritage_places",
    "6dccae1ebe372facfe36fb8213e6bed57c233fc37a20063ee86bfd56523ebbbc",
    "79f485b57df0498c6903a2c053d3716dce67ca9f805a75207fb15b760fe6544d",
)

SHANXI_HERITAGE_PLACES = NamedPlaceCohort(
    "shanxi-heritage-places-v1",
    "global-v29",
    "shanxi_heritage_places",
    "a8e4deaf256c717fc8177d67bf6a9dde4801fae17a2a0834aa98c3a232f5226a",
    "a344d2155fd0f923a61f024719bd3f56add6e7887743271b57704ccd29fbadac",
)

SHAOXING_HERITAGE_PLACES = NamedPlaceCohort(
    "shaoxing-heritage-places-v1",
    "global-v29",
    "shaoxing_heritage_places",
    "262f760ef142f950ec2acda5ad892c81c0bf6831d4e892ebfba9a07d11aa5cee",
    "83e851116f94eb4e0ff627484539d74c65ba2a064aadcac168a6c8fdbebbe80f",
)

FOUR_CITIES_HERITAGE_PLACES = NamedPlaceCohort(
    "four-cities-heritage-places-v1",
    "global-v29",
    "four_cities_heritage_places",
    "e1fb63208652f9d6b593e040bd53a8fb5c3a90fa568833f0003f28936230a177",
    "f0daf3eda0f2e7bb3a7cc8a7b92f837745dffb33c0d993f17bf491fc56870a25",
)

AFRICAN_URBAN_LANDMARKS_AND_MONUMENTS = NamedPlaceCohort(
    "african-urban-landmarks-and-monuments-v1",
    "global-v29",
    "african_urban_landmarks_and_monuments",
    "613999f24bbec9230b610a93481d22195807bf6de5d31e05a76ea870b4260d75",
    "7d65c1088dce5f1e6a1653cf204ff0d0621c26fe778c5b5c09d70db7c6bceb87",
)

AFRICAN_ARCHITECTURE_AND_MUSEUMS = NamedPlaceCohort(
    "african-architecture-and-museums-v1",
    "global-v29",
    "african_architecture_and_museums",
    "8a9ae5f40661a909f9a86c0a9da3ac3ad418f6ab1331ae8d660bd326547b3988",
    "5f759cec2b8e8d561b2d034e36672cd9f199c63c293fc71925c821dc00bfee07",
)

CARIBBEAN_REGISTER_LANDMARKS = NamedPlaceCohort(
    "caribbean-register-landmarks-v1",
    "global-v29",
    "caribbean_register_landmarks",
    "a3929a30d38c756913d8a3918c850dafa8f3f55ceeb231e026c4fefbfbeea0d5",
    "ce0bec70516302c738f82adb314e35304eab16f86ee2d429b62aa0284ff88b6c",
)

CURACAO_PLANTATION_HOUSES = NamedPlaceCohort(
    "curacao-plantation-houses-v1",
    "global-v29",
    "curacao_plantation_houses",
    "550ef84ea8f8c5b74920d7e5406ac9a51c755678215b46ee7afaa8eb3e3b3910",
    "4d6be2dbcfaab9414db06184873b7283ae1b3a285208a582f40ec4a02d870d7c",
)

ISLAND_AND_COASTAL_LANDMARKS = NamedPlaceCohort(
    "island-and-coastal-landmarks-v1",
    "global-v29",
    "island_and_coastal_landmarks",
    "d1148f405a958599c08f82ed7d23bd27dd19cbfa30c46d1d9abb3ac3143c6f92",
    "e6d260ddf4ecc31e8c44408876e8f89315a2ae02bac3fbaffa890f1144287181",
)

FAROESE_CHURCHES = NamedPlaceCohort(
    "faroese-churches-v1",
    "global-v29",
    "faroese_churches",
    "6efa7f79d3be2cba0900d86ca03a5b2142a2b6483b433256fdf71d781aba0858",
    "bee7ed65dabc8ec655a0167cd1cd18b4d70abf76c6212c78610e6d40243d5ba7",
)

HISTORIC_PLACES_AND_PUBLIC_MONUMENTS = NamedPlaceCohort(
    "historic-places-and-public-monuments-v1",
    "global-v29",
    "historic_places_and_public_monuments",
    "cc12cebfae6bcb893e4800aeb2cc90a8ca8e679299a6d8e9113ab0cad57568cd",
    "21874359386f0cf8e0a8618dd574eb894aa2e5c2334c39730ed506d07bb704a2",
)

HISTORIC_EXPEDITION_AND_PLANTATION_AREAS = NamedPlaceCohort(
    "historic-expedition-and-plantation-areas-v1",
    "global-v29",
    "historic_expedition_and_plantation_areas",
    "67bff4c0887b4ee3960b12526b4c7eecb072b490fe5c823c8ac50d6f50d4799c",
    "cfd9a52af50892ae9b5feac541cb254b300c273d823cd53aa29cd2718156cc87",
)

ANDORRAN_DUTCH_MANX_HERITAGE = NamedPlaceCohort(
    "andorran-dutch-manx-heritage-v1",
    "global-v29",
    "andorran_dutch_manx_heritage",
    "d6ca0fafde5e9beaa207ec6807926635a3ef7992b1476e7bca3b51fc2d17a689",
    "c816cd97743467646a368df4b7753802b838c25248757d2cb32e6ed1e8308310",
)

ASIAN_TENTATIVE_HERITAGE_PLACES = NamedPlaceCohort(
    "asian-tentative-heritage-places-v1",
    "global-v29",
    "asian_tentative_heritage_places",
    "b8f6dc7f63bf468a81e76378d67a1ca1eee873a961697a3daa81e7ee94bad932",
    "a8fad246fa1202b804f31c5d34462d520e54f10d8153befff2cc6046cef3cef9",
)

AFRICAN_HISTORIC_BUILDINGS_AND_SITES = NamedPlaceCohort(
    "african-historic-buildings-and-sites-v1",
    "global-v29",
    "african_historic_buildings_and_sites",
    "9b2ae29536d7992c9d482b04820dc8f96a23812edc96fa329fe42570a4798a4f",
    "a4720ef94b311b292a58bb3d6031a64b3d831c1b59acebfdf7e6ef4e14459d0b",
)

CARIBBEAN_AND_PACIFIC_HISTORIC_PLACES = NamedPlaceCohort(
    "caribbean-and-pacific-historic-places-v1",
    "global-v29",
    "caribbean_and_pacific_historic_places",
    "027e534b601f0fd0787624002affc825d60af3ad0d67e83d646b57a9c3719a3a",
    "e90ed55eee574a2b5840f455c5c3f8cfa703a3875da390a04dc5aed9c45c8d66",
)

HEBEI_REGISTERED_HISTORIC_PLACES = NamedPlaceCohort(
    "hebei-registered-historic-places-v1",
    "global-v30",
    "hebei_registered_historic_places",
    "591b1b770a2e9608d01da06d3866f83f6b016575ea5f65d827fd4b9563839993",
    "e0fb97df392427fb912f45dcde43602e67b00395fe2ad269b114724cd3228522",
)

LUAN_HISTORIC_ARCHITECTURE_AND_MONUMENTS = NamedPlaceCohort(
    "luan-historic-architecture-and-monuments-v1",
    "global-v30",
    "luan_historic_architecture_and_monuments",
    "08c0db970e7d51866b085f80559f31c295ca72a42619c074977f05a49ba880fb",
    "fd3323a5467c46a8ce228a11f8330c4bacd741d886b7284fec68add2afba13f9",
)

SHANGHAI_REGISTERED_HISTORIC_BUILDINGS = NamedPlaceCohort(
    "shanghai-registered-historic-buildings-v1",
    "global-v30",
    "shanghai_registered_historic_buildings",
    "5fbe7cede0e6ef9eb5bb4b3e2e91644d948424b66a93fb2f4cbc3947505100fd",
    "bcdb4a60d2fc6e6b6344318d6ab68e14d413223c929b4ca76047a2ec20731c15",
)

ARCHAEOLOGICAL_RECORDS_GANSU_QINGHAI = NamedPlaceCohort(
    "archaeological-records-gansu-qinghai-v1",
    "global-v30",
    "archaeological_records_gansu_qinghai",
    "bc6318456a330e8712073c2cc81a481ddd969186a7d8118bc4e80cb9d3b7c44c",
    "e10e53c00bd6309405fb1409339b154c01647cbb278db96bf2632b972c2618af",
)

ARCHAEOLOGICAL_RECORDS_HENAN_SHANXI = NamedPlaceCohort(
    "archaeological-records-henan-shanxi-v1",
    "global-v30",
    "archaeological_records_henan_shanxi",
    "55ae922d1b95e5917d3fdefad0ef2327b04eb5a4a206ec03350a81c6b025ce08",
    "e3411f0702fd1ca872146d2eb1e46a83e53880e6a4475ded18ac23178c7fd0e1",
)

ARCHAEOLOGICAL_RECORDS_NORTH_NORTHEAST = NamedPlaceCohort(
    "archaeological-records-north-northeast-v1",
    "global-v30",
    "archaeological_records_north_northeast",
    "35e2ee375c9adb0fea8e0d18a8608eac86d39a7a856d6abf801881e5892ba768",
    "bdfea6b97aafa79d8850d2836805e961fb10a28b7956f643527fca3715d4eef3",
)

ARCHAEOLOGICAL_RECORDS_SHAANXI_XINJIANG_NINGXIA = NamedPlaceCohort(
    "archaeological-records-shaanxi-xinjiang-ningxia-v1",
    "global-v30",
    "archaeological_records_shaanxi_xinjiang_ningxia",
    "4a872e77fd4e69c5cd7c9c4c3ef9e87ee7d6ba604c09151dbf0735f7ec2469cf",
    "5f48dbb48fef4117cdc6911cf6e57e16247e78dfa7d9b63edd50a2c8cdd5389f",
)

ARCHAEOLOGICAL_RECORDS_SOUTH_YANGTZE = NamedPlaceCohort(
    "archaeological-records-south-yangtze-v1",
    "global-v30",
    "archaeological_records_south_yangtze",
    "454dd81b25c9d6d0e8ba7a4de3675786ce88eb7829a5e692bf429dce66cdef47",
    "1162b0f59b978d15a9144d7c93827c8e5fdeb0a0b388a63b73f3949f7ee3bf02",
)

NORWEGIAN_STAVE_CHURCHES = NamedPlaceCohort(
    "norwegian-stave-churches-v1",
    "global-v30",
    "norwegian_stave_churches",
    "c0a6bf5ea233e9b22dda305dc7e4c7a2471cbbff282d3a600ac4307f9a60abb6",
    "143a0ab198d835eb1428c1a038ff849fc14f45e9b3eb954fa4335e4420824613",
)

CENTRAL_EUROPEAN_RONDELS = NamedPlaceCohort(
    "central-european-rondels-v1",
    "global-v30",
    "central_european_rondels",
    "8b8ae3a3745bd49316267406b334fb905a6f2e9979882e679c88e9a15de7c2f3",
    "3aabd81a27c528366b38ac369ed12e2ea6016e6b9175c7f837f86550c8327881",
)

SLOVAK_CASTLES_AND_MANORS = NamedPlaceCohort(
    "slovak-castles-and-manors-v1",
    "global-v30",
    "slovak_castles_and_manors",
    "4eeab00e56c87f9232cce9ee3838fdaf6b83aa3230a2a1db0c68ec079e617b11",
    "b414c8aa0ec586d7cb6287e3cb94f99e3a32d45598003dd7ca52507c4ea385e3",
)

YEMENI_INCENSE_ROUTES_AND_HISTORIC_TOWNS = NamedPlaceCohort(
    "yemeni-incense-routes-and-historic-towns-v1",
    "global-v30",
    "yemeni_incense_routes_and_historic_towns",
    "372b685fa7e79c46d35e459f0e9660098656e0a4e45f4944f18ff58f767c909a",
    "c43188083aba7632eb34c517b89dc0e4fbbc8410c4efdbb4435555bbaa9d9d8a",
)

BANGLADESH_DELTA_AND_MUGHAL_SITES = NamedPlaceCohort(
    "bangladesh-delta-and-mughal-sites-v1",
    "global-v30",
    "bangladesh_delta_and_mughal_sites",
    "c1dc929eeca2783daa9329fefc57300b8e8d1767fd505d23c5b3e92386ca041d",
    "67bb8baf355d4f1371485a8ab944c38642d20b3c96c478247431d03355044257",
)

CENTRAL_AFRICAN_EXCAVATION_RECORDS = NamedPlaceCohort(
    "central-african-excavation-records-v1",
    "global-v30",
    "central_african_excavation_records",
    "d735738e440f6c5376ff43b687bb3e97933beed0d9b6171146a625278d651adf",
    "4c70ca1dd82370463851cc48518dfac904d858d0380a69a72e259d4c23fdbe4b",
)

NORTH_AFRICA_ANCIENT_PLACES = NamedPlaceCohort(
    "north-africa-ancient-places-v1",
    "global-v30",
    "north_africa_ancient_places",
    "a5939f073e8974a4c4aa033810d804473304ca4e13be060136f96b3f2a2f3f1f",
    "a8e1808db951f809d5e98795459093b72bd8605b4bb769e08be5553fc9651c5c",
)

SOUTHERN_AFRICAN_SETTLEMENTS_AND_SHELTERS = NamedPlaceCohort(
    "southern-african-settlements-and-shelters-v1",
    "global-v30",
    "southern_african_settlements_and_shelters",
    "1cd7af78ec09a2784e7f1c47e4f597d3fb3fe9cca8581ddc71d39b7a65cfc27a",
    "c3e67bdb5d8d0bcb51081304da14af7a5a7279583f12e1a437599616399e8e1e",
)

WEST_AFRICAN_ARCHAEOLOGICAL_RECORDS = NamedPlaceCohort(
    "west-african-archaeological-records-v1",
    "global-v30",
    "west_african_archaeological_records",
    "22fa70628650bf77bc0454e94dfeb41d1f2d4befc34170d97032476b517a2405",
    "a0465740c70a412f7c790566ca022d90e28bc93d338e035789d11ef163db189b",
)

NICARAGUAN_LEON_HERITAGE = NamedPlaceCohort(
    "nicaraguan-leon-heritage-v1",
    "global-v30",
    "nicaraguan_leon_heritage",
    "ffd8c0e0288b609c2ae19cc4ebc149d5a9548054a53ad8eab1d1d2e447aacfba",
    "bd140a7ffa6c8fd2d30ac3baa20bf9e36826057124572b462e436ae344300172",
)

GREENLAND_REGISTERED_HISTORIC_BUILDINGS = NamedPlaceCohort(
    "greenland-registered-historic-buildings-v1",
    "global-v30",
    "greenland_registered_historic_buildings",
    "b32b114f40c0dcadc1f4aa0168a1c812a9bb0436838b879288bdd5812bfabe1d",
    "c68b3b573127dbb2a4fead421ef5cd2e8a569df89d8e6fd9686c6a9f8ce4b2e1",
)

POLYNESIAN_CEREMONIAL_SITES = NamedPlaceCohort(
    "polynesian-ceremonial-sites-v1",
    "global-v30",
    "polynesian_ceremonial_sites",
    "b29af0663d183846a6fc88ddce4704204429ba9d920f827d1036151af5f0a287",
    "b9340a1583278958d5c4f46ad265a9ea44636e9dd91e661dee6fa61c3cc1b1db",
)

BEIJING_MUNICIPAL_CULTURAL_HERITAGE_REGISTERS = NamedPlaceCohort(
    "beijing-municipal-cultural-heritage-registers-v1",
    "global-v30",
    "beijing_municipal_cultural_heritage_registers",
    "a726ec3aeb2ffe4e6ea6e7aacd11028031c8115b13cb06f8dfc455d603b562e1",
    "2399963effcc94c28700459efe8752cdbeeecacc8cd0ad459bb0168b0a5ffdfa",
)

JIANGCHUAN_XIANGCHENG_HERITAGE_COORDINATES = NamedPlaceCohort(
    "jiangchuan-xiangcheng-heritage-coordinates-v1",
    "global-v30",
    "jiangchuan_xiangcheng_heritage_coordinates",
    "6b807a11d543d51cc59fc3ce2e1ee0b2748506c91f57a9a1c9760052da1d12d4",
    "837dc3da4574c3b97ed5d53c918a8c4cdee276644b20a48a9f1cb7c20feb3574",
)

CHONGQING_NATIONAL_AND_MUNICIPAL_REGISTERS = NamedPlaceCohort(
    "chongqing-national-and-municipal-registers-v1",
    "global-v30",
    "chongqing_national_and_municipal_registers",
    "52d81a599a63a187069f6630a83eedb884b2fad62489e49c32cd1a0a9ccc5b15",
    "3734bb62f7477d37df0c8fd0898f93d1d9fb28df8412aa8900e872583a99b3e1",
)

HUBEI_CULTURAL_HERITAGE_REGISTERS = NamedPlaceCohort(
    "hubei-cultural-heritage-registers-v1",
    "global-v30",
    "hubei_cultural_heritage_registers",
    "bd0929ec304b330f6c812ffdf53b42a2029dfba021b383f24190f27b6998ffd1",
    "91862187627843cedea0254ed688c06dcc42793cb085bb1adc9a0eb5ced98c9e",
)

NATIONAL_REGISTERS_SOUTH_EAST_AND_NORTH = NamedPlaceCohort(
    "national-registers-south-east-and-north-v1",
    "global-v30",
    "national_registers_south_east_and_north",
    "160574969df652d7a35c9be7fac11e868d29718f0390adaeec892d608da1a21f",
    "08d3eff8c45f576ef9901f77d9519aa967801110bffcbbb74c423400ed534e64",
)

NANJING_HERITAGE_PLACES_AND_ARCHITECTURE = NamedPlaceCohort(
    "nanjing-heritage-places-and-architecture-v1",
    "global-v30",
    "nanjing_heritage_places_and_architecture",
    "91a8f5240ba246d4ae5f36cd007f4220d70773d09f309be88c5a3f5fd618ec0c",
    "4d7316d72b16385a1e711fc93a9dbf4cf36f272c22a8647f9512cb91636884b7",
)

TIANJIN_PROTECTED_BUILDINGS_AND_CULTURAL_SITES = NamedPlaceCohort(
    "tianjin-protected-buildings-and-cultural-sites-v1",
    "global-v30",
    "tianjin_protected_buildings_and_cultural_sites",
    "d4a744d25dfd977a5c4d0fd00725ef88265c5a63b127fcb8fea32fe8963d069a",
    "ff02283761ba186010b5b75e4a3543396e1e447c0738b2aecd3bd2fceb81a409",
)

XINJIANG_HERITAGE_PROTECTION_SCHEDULE = NamedPlaceCohort(
    "xinjiang-heritage-protection-schedule-v1",
    "global-v30",
    "xinjiang_heritage_protection_schedule",
    "326bbdb1f6d99278c4fb19b24f094fc6db4597c09f53e4858c438472bbc0a830",
    "574d2f684467a282a0a6de9a22f986ccebd67e0fc94bfe5f38477b620c140f5b",
)

ASIA_PACIFIC_CULTURAL_LANDMARKS = NamedPlaceCohort(
    "asia-pacific-cultural-landmarks-v1",
    "global-v30",
    "asia_pacific_cultural_landmarks",
    "1f1cb113c9f6b3124c4ab117139c853c0afddc649a61d7f7456eb52ff1e30c77",
    "9c416f5b03417b13e93d21e83f8ae41dbd516bcc22c088374bd299c6da567446",
)

BELARUSIAN_CHURCHES_AND_KOREAN_TEMPLES = NamedPlaceCohort(
    "belarusian-churches-and-korean-temples-v1",
    "global-v30",
    "belarusian_churches_and_korean_temples",
    "a43100f43c15ba0d94424616986974eedae89775b7f9634151360b7399875dad",
    "42ff649513aebf4c4612cac3a97a62323255604ad286a208a0bbc955458aa1b8",
)

PANAMA_CITY_AND_CARACAS_HISTORIC_ARCHITECTURE = NamedPlaceCohort(
    "panama-city-and-caracas-historic-architecture-v1",
    "global-v30",
    "panama_city_and_caracas_historic_architecture",
    "e3a2ae23ea7adec5805223c844cae934b655df9f7ab572cf1a188742b8ed416c",
    "5c28a3910647f553a773e45fd30d5656e047b7820989cbb505d0addf65f13132",
)

DANUBE_LEVANT_AND_ASIAN_GAZETTEER = NamedPlaceCohort(
    "danube-levant-and-asian-gazetteer-v1",
    "global-v30",
    "danube_levant_and_asian_gazetteer",
    "de1280669ec569fd0886027eae7dd77919085aa4c4f49006acd95d1924fd7fe2",
    "b4e17a1c3879876e34aec01fff41426200ef2269600bed18d5619ef91dfb730b",
)

NIUE_EARTHWORKS_FIELD_SURVEY = NamedPlaceCohort(
    "niue-earthworks-field-survey-v1",
    "global-v30",
    "niue_earthworks_field_survey",
    "4fd2aefe01eb89a3776b7ebb385dddbb4afd908786cecff19d5937ca51d8e661",
    "baf86141e6858c6080582e8b5ed48db9a482fff3480cca5f8ab30f7ecf6a7af5",
)

OUTLYING_ISLAND_MINING_LANDSCAPES = NamedPlaceCohort(
    "outlying-island-mining-landscapes-v1",
    "global-v30",
    "outlying_island_mining_landscapes",
    "6d9856ed175f9b4ab07c53ba789369639349263cc784332e625b08d1ded1377a",
    "0b8b315b76453a1942db4a62529025bc607625a0630d282fcc5c3d03ac9b7555",
)

AFRICAN_CIVIC_HERITAGE_AND_MARKETS = NamedPlaceCohort(
    "african-civic-heritage-and-markets-v1",
    "global-v30",
    "african_civic_heritage_and_markets",
    "4260f30e640a9e3f86e8fa424c76c795871697a365743e70e23123895965d8e0",
    "e56ff56b50fdd05e873523fb32db0006f5bf87dfe161d3721e32292a9ab42efa",
)

AFRICAN_CULTURAL_LANDSCAPES_AND_MONUMENTS = NamedPlaceCohort(
    "african-cultural-landscapes-and-monuments-v1",
    "global-v30",
    "african_cultural_landscapes_and_monuments",
    "f5b0c4e8e25898e6405121a067966d0816e5fe8476da3a301f67ac1e04b4faf8",
    "c42135deafd93a0af260f1d6aff69133451902db791e3ae82397cdad206a396c",
)

AFRICAN_FIELDWORK_LOCALITIES = NamedPlaceCohort(
    "african-fieldwork-localities-v1",
    "global-v30",
    "african_fieldwork_localities",
    "a3f2ef9b9ab30c762228473d38d5b419a49758462461516a75f05abb02ec55a2",
    "9b83ce3175b23f07979d64c0513cf89eae717cc6d2daaa60d7bb0080657c8c67",
)

ATLANTIC_SAHARA_AND_SAHEL_FIELD_SITES = NamedPlaceCohort(
    "atlantic-sahara-and-sahel-field-sites-v1",
    "global-v30",
    "atlantic_sahara_and_sahel_field_sites",
    "1f3362f3183e56331aef5fb41f2e5360f4fc4ab1f8510d08181096b532b61bf1",
    "1fd2f23c4389a144c596ccc091c115559471aecc2c17a576e35b635e86e04939",
)

NUBIAN_AND_AFRICAN_ANCIENT_SITES = NamedPlaceCohort(
    "nubian-and-african-ancient-sites-v1",
    "global-v30",
    "nubian_and_african_ancient_sites",
    "ac8e12e7cc389bd2c9fdb08b409154d9077e6396e1b41786dbcf20570d09f07b",
    "8513cfd3e7ee9685d5bb6805892b6b84839b1a2b9f9e923bdd46faf9af5b5202",
)

ZAMBIAN_NATIONAL_MONUMENTS = NamedPlaceCohort(
    "zambian-national-monuments-v1",
    "global-v30",
    "zambian_national_monuments",
    "26cb7f9c5d9973558d2ba07ed6a89aa9e75589937217568fdb4c4ebcc1af1fe7",
    "65c39455a55c7d56d0f0c2f33f389a44d156b9e3e5fe5b558d4454ba6f88268e",
)

SOUTH_ATLANTIC_HERITAGE_REGISTER = NamedPlaceCohort(
    "south-atlantic-heritage-register-v1",
    "global-v30",
    "south_atlantic_heritage_register",
    "91683d0d3a48bc7a4a966644288e7ae60e348a7a226cf36453dc28705d45897d",
    "bbfe095dafdc323cae0692641f4772c233e2fe7c81288bc13985fb5e5b30da03",
)

PACIFIC_SETTLEMENTS_AND_MARITIME_ARCHAEOLOGY = NamedPlaceCohort(
    "pacific-settlements-and-maritime-archaeology-v1",
    "global-v30",
    "pacific_settlements_and_maritime_archaeology",
    "ba4dfc5f7e6438a17494675fbe9ffa5042ce89077caea1967d26c300fda9776d",
    "c5714531aad661b974924a27b68676b3a0d175e20883ccabc6a067a6313a37ba",
)

BOUVET_METEOR_RESEARCH_LANDSCAPE = NamedPlaceCohort(
    "bouvet-meteor-research-landscape-v1",
    "global-v30",
    "bouvet_meteor_research_landscape",
    "938050476312e8bce51d31d333f82c4dd9af242ec6a3d10b4d87bea24522ac17",
    "9cdf5ce2deae12df3121a17eca196d0a1afa8794766df288bb3010a67de68b20",
)

COCOS_REGISTERED_HOUSES_AND_GRAVES = NamedPlaceCohort(
    "cocos-registered-houses-and-graves-v1",
    "global-v30",
    "cocos_registered_houses_and_graves",
    "6a8e15496beb4308bfdf20ee83d3eaf14d3e9cb6282a1eac55d39c279bc6b656",
    "20717e799bf9abc44edfe279c6bad97552707390619098d66e3479a61bd9c015",
)

PACIFIC_AND_INDIAN_OCEAN_HISTORICAL_PLACES = NamedPlaceCohort(
    "pacific-and-indian-ocean-historical-places-v1",
    "global-v30",
    "pacific_and_indian_ocean_historical_places",
    "0c32b52e0074ef5c7bf27a99654df5af2443879e877d635e7c87d0fa1fd853a3",
    "b5622084f6ebf957c025807f96387a187b84ae05029850107891024c86d4d8e6",
)

CARIBBEAN_ISLAND_BUILDINGS_AND_MEMOIRS = NamedPlaceCohort(
    "caribbean-island-buildings-and-memoirs-v1",
    "global-v30",
    "caribbean_island_buildings_and_memoirs",
    "49b285ff695e270c8709081794c52ada61410bd465549e5c90bd40c91f0ff371",
    "32f16349381b8e8139af660fd47cb670f39a38e3f814fca695197c59fb3e0ce7",
)

NATIONAL_REGISTERS_JILIN_LIAONING_FUJIAN = NamedPlaceCohort(
    "national-registers-jilin-liaoning-fujian-v1",
    "global-v30",
    "national_registers_jilin_liaoning_fujian",
    "1daea1a1a7b32ef50edb8764d5afb7c838ed41835d155ed75b61ca9c06ceb8ce",
    "a93bca623fc1f3fb231bf5889d898d853a8cddcf9d6b1da3b332716f1495fc5b",
)

NATIONAL_REGISTERS_WESTERN_REGIONS = NamedPlaceCohort(
    "national-registers-western-regions-v1",
    "global-v30",
    "national_registers_western_regions",
    "4f7204cfbc5c36a86431133c3fcb8ad3fef2a88276d1686fba3f65b3aecc8433",
    "6e5e7310374fda7cc055fb982c22456faecaad9ca4f0a302b5af2be1fae8c56a",
)

HEILONGJIANG_HERITAGE_PLAN = NamedPlaceCohort(
    "heilongjiang-heritage-plan-v1",
    "global-v30",
    "heilongjiang_heritage_plan",
    "17e471650b173f5e1be21a8aec5f14bfd617cba281b7cb3bbe1665050a964fb3",
    "7e449bc1110bfb2aed0222ab1d842f56f1418a4ce0e636e035828d028ec778c8",
)

REGIONAL_HERITAGE_NINGXIA_HAINAN_GUIZHOU = NamedPlaceCohort(
    "regional-heritage-ningxia-hainan-guizhou-v1",
    "global-v30",
    "regional_heritage_ningxia_hainan_guizhou",
    "eaa636898e877644ef0710842018ec69c7bb46a1639b9a778c484678e943df8b",
    "e6a017e8b1daf923baa1177e408179708e05cee4da085a6a8f0c2367f9b3fd07",
)

TRADITIONAL_VILLAGE_REGISTER_SOUTHWEST_AND_OTHER_PROVINCES = NamedPlaceCohort(
    "traditional-village-register-southwest-and-other-provinces-v1",
    "global-v30",
    "traditional_village_register_southwest_and_other_provinces",
    "00ee1f88c0d2cf3aed4a0bc69c47200344f6fc6d682a3736e67e3307b8371ad5",
    "19fed54192d37f557c7b48c0ee8fcae3f1377da373893ccb063bc780ddce04ee",
)

TRADITIONAL_VILLAGE_REGISTER_GUANGXI_JIANGXI = NamedPlaceCohort(
    "traditional-village-register-guangxi-jiangxi-v1",
    "global-v30",
    "traditional_village_register_guangxi_jiangxi",
    "99bc2912abb948b7795a9da16b2dcc17186c71ad29240a80eff4ea35f3d64d71",
    "d30b8450e73c71155f447f6a6f7b7eb5ccb6cb66fd3810e637ed5bae852322f0",
)

TRADITIONAL_VILLAGE_REGISTER_JILIN_LIAONING_FUJIAN = NamedPlaceCohort(
    "traditional-village-register-jilin-liaoning-fujian-v1",
    "global-v30",
    "traditional_village_register_jilin_liaoning_fujian",
    "4219bb09b025a5c4e38db1a8b8301e9f14d79c4a1e49df7249594f6d1be35dd9",
    "3797b04e31c5ff9afa830e33e87f24149391a48218897bab3884634b251ed87c",
)

TRADITIONAL_VILLAGE_REGISTER_WESTERN_REGIONS = NamedPlaceCohort(
    "traditional-village-register-western-regions-v1",
    "global-v30",
    "traditional_village_register_western_regions",
    "327919f37703fa434ba81896103ba1646fbd8a49ed204d3c6182f707b1f08bf7",
    "960690eee8f62b73d64afbe239953172f74c2944ec8b026f0c6aee4d9e3891f2",
)

BULGARIA_AND_CAUCASUS_ANCIENT_PLACES = NamedPlaceCohort(
    "bulgaria-and-caucasus-ancient-places-v1",
    "global-v30",
    "bulgaria_and_caucasus_ancient_places",
    "3ec04a256bceafcf1046529dbbb319abd55f65f74f1805de360e636a5e14d2d0",
    "30aadfcc19b6af7cac4fea92d0dacd327317247a21bd6f06613a5a47dfeb1054",
)

GUERNSEY_MONACO_BUILDINGS_AND_MONUMENTS = NamedPlaceCohort(
    "guernsey-monaco-buildings-and-monuments-v1",
    "global-v30",
    "guernsey_monaco_buildings_and_monuments",
    "ef4be710f0ba7631394759ae065dafa8334ddd47c13b5a4fcced9e2445560362",
    "b4c1e3e6763234108f3ed2bfab5568f78565abaf4d8abbfbfeb8cc77cb07f361",
)

QATAR_HISTORIC_MOSQUES_AND_PALACE = NamedPlaceCohort(
    "qatar-historic-mosques-and-palace-v1",
    "global-v30",
    "qatar_historic_mosques_and_palace",
    "9d76b6726939b11369b897494d93733b25131ab1a7f3ff740f9a82229f9641df",
    "48bbfdeb8a280f72aacb7225f23218bbf24a1dbf913166f3b28183b662d56112",
)

GREAT_LAKES_CERAMIC_AND_SURVEY_SITES = NamedPlaceCohort(
    "great-lakes-ceramic-and-survey-sites-v1",
    "global-v30",
    "great_lakes_ceramic_and_survey_sites",
    "31b3ee6e8a8c9b17b26fe17e7abced3bc3d7fe0ff243191ab87e8fff490ea698",
    "3cf48eca3abd2d0a5362011779c90fc04d835e5874d30e90bc4012e7511a45d6",
)

LUSOPHONE_AFRICAN_URBAN_HERITAGE = NamedPlaceCohort(
    "lusophone-african-urban-heritage-v1",
    "global-v30",
    "lusophone_african_urban_heritage",
    "fd11a7bcf82ac47c9797228010557888015fe6c98d90ec7abdb6e0f0eca7f1ab",
    "6935042390a8d90955769e6667b48c7bdc6e6fbbf21486b9073a6e4e67d57d5f",
)

SOUTH_SUDAN_HISTORIC_MISSIONS = NamedPlaceCohort(
    "south-sudan-historic-missions-v1",
    "global-v30",
    "south_sudan_historic_missions",
    "7cc6ded2b6b57ebbf3667da3ffd56d247a79cb006dda15b72be29c3ca8c8803e",
    "e9dd024a49adb1770db446667abb4052778d33fa82208a9327ee9920c9b1d93c",
)

WEST_AFRICAN_RIVER_AND_PLATEAU_SITES = NamedPlaceCohort(
    "west-african-river-and-plateau-sites-v1",
    "global-v30",
    "west_african_river_and_plateau_sites",
    "f74f904cb39c746090c59cff0aaacf3f3473583839c3a55a0874381e95ebea87",
    "07f379510af7679b9df67145885b5c8639b1906e7a708210056d1c1890145fcd",
)

CARIBBEAN_CIVIC_AND_RELIGIOUS_SITES = NamedPlaceCohort(
    "caribbean-civic-and-religious-sites-v1",
    "global-v30",
    "caribbean_civic_and_religious_sites",
    "588e8fe75b1b2e4fbebe2cd947ccba1595e40b53537e12d4d01494fc5747ec9e",
    "82d7c3d620de539a2b1c2583376a9ed0aa41d71091ff8a52814f597a312e5f6e",
)

NORFOLK_ISLAND_KINGSTON_HISTORIC_BUILDINGS = NamedPlaceCohort(
    "norfolk-island-kingston-historic-buildings-v1",
    "global-v30",
    "norfolk_island_kingston_historic_buildings",
    "940500bd38cee2bf85b863a56fae94e24e79d524c2767074e53877e6a3de37b6",
    "c9e88aab714d95d034c3598c01545f43d14114e5f6472247933c5e5e58f8e6a6",
)

SOUTHERN_ISLANDS_SCIENCE_AND_COMMUNITY_LANDMARKS = NamedPlaceCohort(
    "southern-islands-science-and-community-landmarks-v1",
    "global-v30",
    "southern_islands_science_and_community_landmarks",
    "10f33e338307591b65fbc33f4848064dfa9ce0a045c2560c159e2c5979ae6b83",
    "cf9f96472d12f9841e474cf1a4c554f05761704738332aa779476c07ca160c6b",
)

NATIONAL_REGISTERS_HUNAN_SICHUAN = NamedPlaceCohort(
    "national-registers-hunan-sichuan-v1",
    "global-v30",
    "national_registers_hunan_sichuan",
    "35e2554e108b149fc68ece84ae697edcd51c0a7755c28be547208b3b096f293b",
    "f8d33bc7b92794deeb2f9914c03c7b27236858e9bb1477974ffd814bea402b59",
)

NATIONAL_REGISTERS_SHANDONG_GUANGDONG_QINGHAI = NamedPlaceCohort(
    "national-registers-shandong-guangdong-qinghai-v1",
    "global-v30",
    "national_registers_shandong_guangdong_qinghai",
    "c3cb257c365f89ce06dc9b068db80073b1fa31a543363e2e1d7db697ae87bc17",
    "696015004ac3b4284d6d735a0fb067e04d6a2e42231c84d1f88d36d71052aea0",
)

HAINAN_AND_NINGXIA_HISTORIC_PLACES = NamedPlaceCohort(
    "hainan-and-ningxia-historic-places-v1",
    "global-v30",
    "hainan_and_ningxia_historic_places",
    "fe1add9bc5c570532ec1a87d60da9f9d7ff5c7b0240c0f3c8978ba3992f4c6ad",
    "ae41f98529c7c9b268ee497d87a1798d5c08551608f4c2fe7f9b7191238482d4",
)

JILIN_PUBLIC_REGISTER_POINTS_EAST = NamedPlaceCohort(
    "jilin-public-register-points-east-v1",
    "global-v30",
    "jilin_public_register_points_east",
    "eef1856140a04dc18b98b1f1b4d592e167bd244c2c11dc2a6e47cf308427a3d4",
    "05d304de444b74273858c3f8957226de7971a02600cf9d5288d93a7812585ef6",
)

JILIN_PUBLIC_REGISTER_POINTS_WEST = NamedPlaceCohort(
    "jilin-public-register-points-west-v1",
    "global-v30",
    "jilin_public_register_points_west",
    "a216b0693b3df74e843dba5df4b69aa729a6866b40d3306ca3feb3e0924cbe7d",
    "781ca506b7a3a1730f571efa0b7d3c437a1fe424e821bbccec84b280d5fd074d",
)

LIAONING_PANSHAN_CHAOYANG_HUANREN = NamedPlaceCohort(
    "liaoning-panshan-chaoyang-huanren-v1",
    "global-v30",
    "liaoning_panshan_chaoyang_huanren",
    "298bdde97cd48b761770610127094e7657a4b71e9e238636313264ac3bacd7bf",
    "0588137f003b85692e695f071ec5ff71beaf0b8c54321091e801960be06d7fdd",
)

LOCAL_HERITAGE_COORDINATES_LIAONING_SHANDONG = NamedPlaceCohort(
    "local-heritage-coordinates-liaoning-shandong-v1",
    "global-v30",
    "local_heritage_coordinates_liaoning_shandong",
    "58e71f564b24f971c8f9086ae68f3039d32356cbb208deff88931a24d2fe57f7",
    "054d39b9ce51edb992b9bbcf09dcf0ceca517af8e635a44498dac67658cccd4b",
)

TRADITIONAL_VILLAGE_REGISTER_HUNAN_SICHUAN = NamedPlaceCohort(
    "traditional-village-register-hunan-sichuan-v1",
    "global-v30",
    "traditional_village_register_hunan_sichuan",
    "16d13fdd8ff5c713e0b23a2908601f5ebcb7bdd387c36023b8a9a1cbd33d4c51",
    "56220f4b36aebc415ab59a3a639a1b9149b080149c8100d76f06c48d4a9ed957",
)

TRADITIONAL_VILLAGE_REGISTER_QINGHAI_SHANDONG_GUANGDONG_YUNNAN = NamedPlaceCohort(
    "traditional-village-register-qinghai-shandong-guangdong-yunnan-v1",
    "global-v30",
    "traditional_village_register_qinghai_shandong_guangdong_yunnan",
    "6d6c45cf7c501a3fe45b487b75880f34a0d7fc4c3932e28481df26b0ba924fe6",
    "93ee20ea3303b2d36eea132f32c05f5c6a4cb70adbc583ff9416604e04a52a0c",
)

COSTA_RICAN_HISTORIC_WALKING_ROUTES = NamedPlaceCohort(
    "costa-rican-historic-walking-routes-v1",
    "global-v30",
    "costa_rican_historic_walking_routes",
    "edec4e60bf2142037c504eafaa631ac25cb421275fa4fee869ae57c5128ea249",
    "81de928a8e38069291643f93186653349ea03b7f50e878ac2d144e3c947d91bb",
)

CUBAN_HISTORIC_BUILDINGS_AND_SQUARES = NamedPlaceCohort(
    "cuban-historic-buildings-and-squares-v1",
    "global-v30",
    "cuban_historic_buildings_and_squares",
    "efa0e5c47becf62b3927181ccc0aac031e15bf0f16e8cb4028e114f7fd3df51c",
    "495877278b3c9bc1f27f04003b3c11f3e8725a82b4b65dd39e83c65cf2ac573a",
)

BHUTAN_NEPAL_TEMPLES_AND_HISTORIC_PRECINCTS = NamedPlaceCohort(
    "bhutan-nepal-temples-and-historic-precincts-v1",
    "global-v30",
    "bhutan_nepal_temples_and_historic_precincts",
    "e903ca31b730707d43a03326ad35efcfd04b7567a899927d43bc9f82f4eef2d3",
    "dbd7e09ae9292eebd24b9f05cd4dcf68bf00e9ef615b7a845f4ca62cd514c82f",
)

TAJIK_PALAEOLITHIC_AND_PAMIR_ROCK_ART_SITES = NamedPlaceCohort(
    "tajik-palaeolithic-and-pamir-rock-art-sites-v1",
    "global-v30",
    "tajik_palaeolithic_and_pamir_rock_art_sites",
    "faa86eda3a537cf7c09e8d0b92fe4783c2b5dd0b74559c07ed5e041fb9a0c6b0",
    "13550d34cca6378cf98e783694a7e9cc760fc7d67956dc7bf3d7a93bef4b5c23",
)

INDIAN_OCEAN_ARCHAEOLOGY_AND_URBAN_HERITAGE = NamedPlaceCohort(
    "indian-ocean-archaeology-and-urban-heritage-v1",
    "global-v30",
    "indian_ocean_archaeology_and_urban_heritage",
    "31aa0e6f175d9484d6e2c5a0d7ace8701155588c669ffde01bbedb88245b9d27",
    "2de12d41db02762b74beb7c291a54f835637fbee1ef09632253e2864f510ee87",
)

MAURITIUS_AND_SEYCHELLES_HISTORIC_PLACES = NamedPlaceCohort(
    "mauritius-and-seychelles-historic-places-v1",
    "global-v30",
    "mauritius_and_seychelles_historic_places",
    "32e1bd88b0e90d696420aec7d9c5dd73025d9498fc3c41befaa85af25e1b13fe",
    "d980e018d7b1fda8cc4459036f2940e4b5cd143fe327a32f59f5836fbba7e799",
)

SOUTH_AFRICAN_AND_MOZAMBICAN_FIELD_SITES = NamedPlaceCohort(
    "south-african-and-mozambican-field-sites-v1",
    "global-v30",
    "south_african_and_mozambican_field_sites",
    "3ac0d750b83248631b0982d991577f315aa9b3922d67483082d8c081fb7a5d83",
    "239e2293ba491851894936ca9b3ffad696a2cf3d76199fbcc18766da401ac589",
)

MONTSERRAT_AND_AMERICAN_ISLAND_LANDMARKS = NamedPlaceCohort(
    "montserrat-and-american-island-landmarks-v1",
    "global-v30",
    "montserrat_and_american_island_landmarks",
    "c38ac89a8516d56b0e6e6c98ba07a7912a81d54d683f0fe83d067e6b668edc3f",
    "7f97a7465be64746d1e82c4b31e8b03acaeba734dfc8d1fc96f9b3b29e6d4e14",
)

BAHAMIAN_LANDMARKS_AND_BELIZE_MAYA_CENTRES = NamedPlaceCohort(
    "bahamian-landmarks-and-belize-maya-centres-v1",
    "global-v30",
    "bahamian_landmarks_and_belize_maya_centres",
    "8b53f1a5e334d13bf08b1a0d45f932a4433a405c9153cfc63476306a0385c894",
    "cb48cc6d7f95fe4aa7aa4fe4d477dabe8abba0295a96b4e91aafb4c04717f52b",
)

BAHAMIAN_LIGHTS_VILLAGES_AND_BELIZE_HERITAGE = NamedPlaceCohort(
    "bahamian-lights-villages-and-belize-heritage-v1",
    "global-v30",
    "bahamian_lights_villages_and_belize_heritage",
    "8cb21c25b1307374f99b06f2eeb63552ffa3c8fc48e1a489dec4363c2aea0654",
    "691bbeba0aadb758047cbe5694303ac223bca8e9b170996b5a5037fbcb651ada",
)

NATIONAL_REGISTERS_YUNNAN = NamedPlaceCohort(
    "national-registers-yunnan-v1",
    "global-v30",
    "national_registers_yunnan",
    "3b8cced052a5d5398cbc0c16f817807e5d5ea57f50b7943265c78dea2082a5cd",
    "c15acfc898e2d5912baa744270d17b722317c0b543b1880334cc4609cab0712a",
)

HISTORIC_DISTRICTS_AND_CITY_SITES = NamedPlaceCohort(
    "historic-districts-and-city-sites-v1",
    "global-v30",
    "historic_districts_and_city_sites",
    "ec466bcade5d6a1d56d32218c38804e2efb8847508c18a6ea66837da3f0a7188",
    "d9e730efe52d31996c2628aae358a8ff0a0ae8d0ca7bcc120c2f29feb2a697fa",
)

HISTORIC_TOWN_REGISTERS = NamedPlaceCohort(
    "historic-town-registers-v1",
    "global-v30",
    "historic_town_registers",
    "f06614be60d630c9d29e54e2d18a2d3e18618c0643d6d7a3766a4666cbb603d7",
    "316bdb5960b19a71ee798db9d09e84423f29b08423e9d57551dcdeb31a18b9e6",
)

NINGXIA_WALLED_SITES_AND_HAINAN_BUILT_HERITAGE = NamedPlaceCohort(
    "ningxia-walled-sites-and-hainan-built-heritage-v1",
    "global-v30",
    "ningxia_walled_sites_and_hainan_built_heritage",
    "0bf548434a596a636f288a5bd80f99df28da3cfafd92b6fa6f748d1427107ea3",
    "e7ddd0e15c0de8d755a18a90c75a4b8744fe6a44449c7f977d13dccd66b3a370",
)

CHONGQING_QIANJIANG_TOWN_HERITAGE_RECORDS = NamedPlaceCohort(
    "chongqing-qianjiang-town-heritage-records-v1",
    "global-v30",
    "chongqing_qianjiang_town_heritage_records",
    "56e48bb87f80fc81564022348e3872bffa825a338a7f8ccc36092418623f4057",
    "693513e837ad4a84f7297eda61ee8b0ae5f2b996d24bdeb8f56f34df28878065",
)

CHILE_CMN_ARCHAEOLOGY_AND_FORTS = NamedPlaceCohort(
    "chile-cmn-archaeology-and-forts-v1",
    "global-v30",
    "chile_cmn_archaeology_and_forts",
    "a0c2acbb03c8464f126e064ef27c657cf1ba39afd8d564176a99f2f2462b407c",
    "1330f6daa71626f85ece404fa115f72320cd6db5b6e9bc07475deced3b6cb786",
)

CHILE_CMN_CHURCHES_AND_MISSIONS = NamedPlaceCohort(
    "chile-cmn-churches-and-missions-v1",
    "global-v30",
    "chile_cmn_churches_and_missions",
    "ad81f01e99376c968ec5464c5e4519ac00421a910cc06f2ce5dcc0a2d1264fbb",
    "bbe7f59c9bed8176155734b1342d80dd09202d29f234fabb00820ca8057b390b",
)

CHILE_CMN_INDUSTRIAL_AND_CIVIC_LANDMARKS = NamedPlaceCohort(
    "chile-cmn-industrial-and-civic-landmarks-v1",
    "global-v30",
    "chile_cmn_industrial_and_civic_landmarks",
    "dd732a7eaa3bdff4d6d3d26183becd3bbad12a4aade17578cebb1c335a1f164c",
    "1a76594c0b863cba5459df632a6f2479e4ec6a1f7c59cbb32936b2f19044905d",
)

FINNISH_VARK_HILLFORTS_AND_CASTLES = NamedPlaceCohort(
    "finnish-vark-hillforts-and-castles-v1",
    "global-v30",
    "finnish_vark_hillforts_and_castles",
    "2aad7fb854573725dcb40b348a1549eda2049c81a68f92871ae2caba46cd0136",
    "537eca412574a79c0f09d7461d072dae527385ccceff8f5d36f1b1b5e1933732",
)

FINNISH_VARK_IRONWORKS_AND_CHURCH_SITES = NamedPlaceCohort(
    "finnish-vark-ironworks-and-church-sites-v1",
    "global-v30",
    "finnish_vark_ironworks_and_church_sites",
    "01dde1898b06ee258ec735c915df8fc955226444d8ea580be5fd4a2607593f15",
    "3beb379e36cefec74964ede03a3b2fd1918d7146166850bf2e38883ab0f0635e",
)

FINNISH_VARK_ROCK_PAINTINGS = NamedPlaceCohort(
    "finnish-vark-rock-paintings-v1",
    "global-v30",
    "finnish_vark_rock_paintings",
    "8d776db90edf1b3dde8cc94968501968e799b8cd459d64bf1cbd3c20bd9849ec",
    "ab9674f0c419d563fc36b786397e6adc8dacd4face1a666706e804e8a2511af4",
)

IRAQ_SAUDI_DARB_ZUBAYDAH_ROUTE = NamedPlaceCohort(
    "iraq-saudi-darb-zubaydah-route-v1",
    "global-v30",
    "iraq_saudi_darb_zubaydah_route",
    "5f406ae4a118ff3d5eb00476ceaea70dc634913573f575687e9dc11533364a07",
    "670110a9dabc3b5faddab87ccb180187548608c6989d74172822e1e95d314e7a",
)

LITHUANIA_KVR_HILLFORTS = NamedPlaceCohort(
    "lithuania-kvr-hillforts-v1",
    "global-v30",
    "lithuania_kvr_hillforts",
    "9efd57af7d27e7fda7c64a2bc7e383a60504007a5c4e3397732c4a150afb1f3f",
    "9ec3969944e34eb7dcfa3dc190da41727c6e34d55d4869d3a3db06e4a24afd12",
)

QUITO_HISTORIC_CHURCHES_PALACE_AND_MILL = NamedPlaceCohort(
    "quito-historic-churches-palace-and-mill-v1",
    "global-v30",
    "quito_historic_churches_palace_and_mill",
    "978093f5fa0a8e571b103a6729921cc18896d996ba1f2ea57a2987587b9dfcb8",
    "80fca5197a322fb060b0652b86b8826e06bcf03d4702bfb514b0c6006ea2f9bb",
)

SAUDI_STONE_STRUCTURES_AND_ANCIENT_DAMS = NamedPlaceCohort(
    "saudi-stone-structures-and-ancient-dams-v1",
    "global-v30",
    "saudi_stone_structures_and_ancient_dams",
    "e6a1b49531ee4f353a0905026a4e467ee9db996a9d91506e445594dd63d1ae49",
    "24675406d1eba550d17b33fe9b7d113baf39c1d59448d572ad2af1ae1b203f12",
)

BENIN_HISTORIC_ROUTE_AND_ASMARA_LANDMARKS = NamedPlaceCohort(
    "benin-historic-route-and-asmara-landmarks-v1",
    "global-v30",
    "benin_historic_route_and_asmara_landmarks",
    "48419e7f4a3d1613692186e625d288350ce7f7b0fc7d20e285caf2ee42bae5a0",
    "a4d9dc3c9fe3635fdc9fd9224a1281e0a0540f66659226c0da450c4e9a832dd9",
)

GUINEA_GAMBIA_COMOROS_HISTORIC_PLACES = NamedPlaceCohort(
    "guinea-gambia-comoros-historic-places-v1",
    "global-v30",
    "guinea_gambia_comoros_historic_places",
    "8d02e252749dc6a70ec66cad7cdf86b7099c3d8daec04edd0297db061057a20d",
    "76a3274af24f4b55b78255dbcffe7115ededa43589f0bde18e21ae8df1d53b58",
)

PORT_VILA_CHURCH_ARCHIVE = NamedPlaceCohort(
    "port-vila-church-archive-v1",
    "global-v30",
    "port_vila_church_archive",
    "5fb6524b4637d77b40c0b7092be8930999f4a29bfbe931f59b5f4b8b1b7a9533",
    "007321b5332e99554b741222c560220a7b6b3a11cfa459292d9bb0d21c3ccdfc",
)

BOUVET_OLAVTOPPEN_EXPEDITIONS = NamedPlaceCohort(
    "bouvet-olavtoppen-expeditions-v1",
    "global-v30",
    "bouvet_olavtoppen_expeditions",
    "407b8d716dc2ea168a8be1cc20e960e7785a1998556e34e20201235d836c3bf0",
    "6eef855873ce0844c4c9a52d9a169bf8e4046bbaa55382f4e716eaba29b7f759",
)

BELIZE_MAYA_PLAZAS_AND_CULTURAL_LANDMARKS = NamedPlaceCohort(
    "belize-maya-plazas-and-cultural-landmarks-v1",
    "global-v30",
    "belize_maya_plazas_and_cultural_landmarks",
    "46b1cc0ca23f4de37845ab1c462a83cc6a8aa55ed9d319288bf9f14754d8420d",
    "21fb88cae416b9ceb07b0cf23e3234d7a123fca3fb205d7fe900c9472f457d81",
)

PACIFIC_MEMORIALS_AND_EDUCATIONAL_HISTORY = NamedPlaceCohort(
    "pacific-memorials-and-educational-history-v1",
    "global-v30",
    "pacific_memorials_and_educational_history",
    "7abb76df141ca2143c345d022f637ea43dc6ce65567dc09b26f23b44c3b20a0a",
    "52b4745249c374b296c14b489cc2a3e3736e87bd32a7c69ca9bef579fa3bc0a0",
)

NATIONAL_REGISTERS_ZHEJIANG = NamedPlaceCohort(
    "national-registers-zhejiang-v1",
    "global-v30",
    "national_registers_zhejiang",
    "b98dbbd8b9c500aea0687b3008f355a1fe284bed42de6702a698f4fd892db071",
    "56af52524ca61a168622276f3cb578dacdee3850d0c3bb5ec325820db434ef2e",
)

TRADITIONAL_VILLAGES_HAINAN_NINGXIA_HEILONGJIANG_TIANJIN_CHONGQING_ZHEJIANG = NamedPlaceCohort(
    "traditional-village-register-hainan-ningxia-heilongjiang-tianjin-chongqing-zhejiang-v1",
    "global-v30",
    "traditional_village_register_hainan_ningxia_heilongjiang_tianjin_chongqing_zhejiang",
    "4c5fe7d16cff546e75ee08393e0744ea105f82ca49f2fd0a410b700a044e9260",
    "5b0375f18afc1f8e8fc17cdc28183c7d6a2c0e17a62562ec6080e4cabfa3c217",
)

HUNAN_XINJIANG_LOCAL_ARCHIVES = NamedPlaceCohort(
    "hunan-xinjiang-local-archives-v1",
    "global-v30",
    "hunan_xinjiang_local_archives",
    "1a1d6ed48df93971d21ffd22672b2d0bccee22bbca5bf51da3c7ea7096999065",
    "ddf4b4d36cf6306d89121e84a1741ee761809b0d2634c8d55728bef121a8b3bd",
)

HUNAN_YUCHANYAN_CAVE_RECORD = NamedPlaceCohort(
    "hunan-yuchanyan-cave-record-v1",
    "global-v30",
    "hunan_yuchanyan_cave_record",
    "7bf46c805d3a26ac325bfebab716bdaeea3948952da01713f70240eedf98ba3b",
    "c8d617a786cf6272bb45b444bd4200013719f97d26d8f51b50723eaf7a11e83c",
)

BALKAN_AND_CENTRAL_ASIAN_ARCHAEOLOGICAL_PLACES = NamedPlaceCohort(
    "balkan-and-central-asian-archaeological-places-v1",
    "global-v30",
    "balkan_and_central_asian_archaeological_places",
    "b087c227164cfead1e55c12c94bb94537c1ae5b8eeaf5ff33e4b827fe17a45b2",
    "1890ec07050c7037d091aeb2cbcea2635520fa75fc7d23bdfd4aff1012cf5088",
)

ISLAND_AND_SMALL_STATE_HERITAGE = NamedPlaceCohort(
    "island-and-small-state-heritage-v1",
    "global-v30",
    "island_and_small_state_heritage",
    "6ec8e40123fe99c1cd32cc4b49eaf6e89376e9dae008e6b0c9ccea0cf8c1f006",
    "71422ef99eb0b548182a6ac729e64c23d8d533f7a77a3905e78d185418b0c260",
)

BIOKO_CULTURAL_BUILDINGS = NamedPlaceCohort(
    "bioko-cultural-buildings-v1",
    "global-v30",
    "bioko_cultural_buildings",
    "0816f5aac9a47672d4492bfd2c574ba066a2514765905e42c3c76f18d0868733",
    "4277eaebad31b1dae897556aea09790ea71acf9acb364d3d0c630399c2a07fc8",
)

LIBERIA_SAO_TOME_DJIBOUTI_PLACES = NamedPlaceCohort(
    "liberia-sao-tome-djibouti-places-v1",
    "global-v30",
    "liberia_sao_tome_djibouti_places",
    "6293b5d4cf11efd162a9d06bab48fde2bfb120f680ff0299e3c4e23dda5a799d",
    "80ec9c0148d0b9324bf8222585d4d1b5a7aef92e0d644334b97a7e1b383b498b",
)

MAGHREB_ANCIENT_SETTLEMENTS_AND_MONUMENTS = NamedPlaceCohort(
    "maghreb-ancient-settlements-and-monuments-v1",
    "global-v30",
    "maghreb_ancient_settlements_and_monuments",
    "a299d22ca21787f0f41f844d73c99bf4a2e057388ee1ef11f532e61fbc7b032e",
    "7630f88f29f432568ec0325459522367f91fd627affa6d9e6fbcf2a557ad1627",
)

LATVIAN_REGISTERED_HILLFORTS = NamedPlaceCohort(
    "latvian-registered-hillforts-v1",
    "global-v30",
    "latvian_registered_hillforts",
    "8e486dc7fe4dadaa54e065b4bb9ae0254c2e0e22fd374819e7b9ae6443a9689a",
    "5ae9bfc655494dc8b7cd01645900f1ddcce320f1d23ece2b808c85b8a461cf6d",
)

LATVIAN_REGIONAL_HISTORIC_CHURCHES = NamedPlaceCohort(
    "latvian-regional-historic-churches-v1",
    "global-v30",
    "latvian_regional_historic_churches",
    "ae0660f00db7ee5ca049856f7629033b24563b6f756ef7177edba929a0b870b7",
    "d34514c98320b22741410123071ae6d1cad6858bd63a87927fb39c1c862f97eb",
)

LATVIAN_CASTLE_SITES_AND_HISTORIC_ARCHITECTURE = NamedPlaceCohort(
    "latvian-castle-sites-and-historic-architecture-v1",
    "global-v30",
    "latvian_castle_sites_and_historic_architecture",
    "abbc5eba2d4dd000d8dddc9277a975849b10671e5a4e176be5a3d869ce94725e",
    "922d6ca1c2f32fd858914d01a240c7be45764dde51e8010f9932e90da5427d89",
)

FIJIAN_HISTORY_PUBLIC_PLACES = NamedPlaceCohort(
    "fijian-history-public-places-v1",
    "global-v30",
    "fijian_history_public_places",
    "e36a670f610f88cdf8742efd09704ddaba97f0a4cfcf5f80d3a58c7636cca6d5",
    "3729652f96d72775b0b265f02cb21c486fd1945db2a44755f3cd92ac1750c5e8",
)

FIJI_COASTAL_HERITAGE_LANDMARKS = NamedPlaceCohort(
    "fiji-coastal-heritage-landmarks-v1",
    "global-v30",
    "fiji_coastal_heritage_landmarks",
    "2c3641b06cb45363c689a1c2c5109feb264801e6e7799165eda55b131e238ca6",
    "0827dd26bc68a355e5c8ee4210ddbb08c16e23b0fe3247cabc1810412ef56f8e",
)

HEARD_ISLAND_MARITIME_FINDS_AND_EXPEDITION = NamedPlaceCohort(
    "heard-island-maritime-finds-and-expedition-v1",
    "global-v30",
    "heard_island_maritime_finds_and_expedition",
    "964ecbaaa0674958d7f583001b532638e4c319ab24bb2099737385dc31799b29",
    "00a198af47a47b079d8c72e1017805d8e506a7e1c68229e3c2c831e7703854de",
)

NAURU_BOE_COMMEMORATIONS_AND_AIWO_CAMPUS = NamedPlaceCohort(
    "nauru-boe-commemorations-and-aiwo-campus-v1",
    "global-v30",
    "nauru_boe_commemorations_and_aiwo_campus",
    "2f2f8c6dae637f64a051d583f4c878659755bc45f45a706ccaecec8e6c30c2bb",
    "40740dd314839e9c7d9f54f72b4f2b80a62c1f6ccab1108531f31e14d5894d46",
)

POINT_COHORTS = (
    IRELAND, ANDALUCIA, TAIWAN_ICULTURE, MEXICO_SIC, FINLAND_VARK, WALES_CADW, THAILAND_FAD,
    AFRICA_VISIT, SCOTLAND_HES, CARIBBEAN_NRHP, PERU_PUBLIC, INDIA_ASI, INDIA_ASI_NEXT,
    SRI_LANKA_PUBLIC, SOUTH_ASIA_PUBLIC, CENTRAL_AMERICA_PUBLIC, SOUTHERN_PUBLIC,
    NEW_ZEALAND_PUBLIC, EGYPT_PUBLIC, SOUTHEAST_PUBLIC, CARIBBEAN_ISLANDS_PUBLIC,
    TUNISIA_PUBLIC, MOROCCO_PUBLIC, NORTH_CENTRAL_PUBLIC, PACIFIC_ISLANDS_PUBLIC,
    EAST_AFRICA_PUBLIC, KENYA_PUBLIC, RIVER_PLATE_PUBLIC, CENTRAL_ASIA_PUBLIC, ENGLAND_NHLE,
    CENTRAL_SOUTH_PUBLIC, NORWAY_ASKELADDEN, JAPAN_PUBLIC, SOUTHERN_AFRICA_PUBLIC,
    INDONESIA_ISLANDS_PUBLIC, KYRGYZ_TAJIK_PUBLIC, NORTHERN_IRELAND_DFC,
    FRANCOPHONE_WEST_PUBLIC, GHANA_NIGERIA_PUBLIC, PH_EAST_MY_PUBLIC,
    BALTIC_PUBLIC,
    BALKAN_PUBLIC,
    GULF_PUBLIC,
    CAUCASUS_PUBLIC,
    LITHUANIA_PUBLIC,
    DENMARK_PUBLIC,
    MONGOLIA_PUBLIC,
    PORTUGAL_PUBLIC,
    DANUBE_PUBLIC,
    ISLANDS_SECOND_PUBLIC,
    KOREA_GANGWON_PUBLIC,
    BULGARIA_SERBIA_PUBLIC,
    RWANDA_PUBLIC,
    LAOS_BHUTAN_PUBLIC,
    ALGERIA_PUBLIC,
    SWEDEN_PUBLIC,
    POLAND_PUBLIC,
    CABO_CAMEROON_PUBLIC,
    COLOMBIA_VENEZUELA_PUBLIC,
    CHINA_ARCHPARKS_PUBLIC,
    ANATOLIA_INLAND_PUBLIC,
    MOZAMBIQUE_ANGOLA_PUBLIC,
    CZECH_PUBLIC,
    WEST_AFRICAN_COASTAL_PUBLIC,
    CHINA_REGIONAL_PUBLIC,
    BOLIVIA_ARGENTINA_PUBLIC,
    AUSTRALIA_NT_WA_PUBLIC,
    SAHEL_PUBLIC,
    EAST_HIMALAYA_PUBLIC,
    INDIAN_OCEAN_PUBLIC,
    US_SOUTHWEST_PUBLIC,
    AUSTRALIA_STATES_PUBLIC,
    AZERBAIJAN_PUBLIC,
    ARUBA_CURACAO_PUBLIC,
    SLOVAKIA_AUSTRIA_PUBLIC,
    NORTHERN_SOUTH_AMERICA_PUBLIC,
    NORTH_ATLANTIC_PUBLIC,
    SRI_LANKA_INLAND_PUBLIC,
    LOW_COVERAGE_ISLANDS_PUBLIC,
    LOW_COVERAGE_INDOPACIFIC_PUBLIC,
    LOW_COVERAGE_CARIBBEAN_PUBLIC,
    LOW_COVERAGE_AFRICA_PUBLIC,
    LOW_COVERAGE_HONG_KONG_PUBLIC,
    LOW_COVERAGE_PACIFIC_HERITAGE_PUBLIC,
    LOW_COVERAGE_CROWN_ISLANDS_PUBLIC,
    LOW_COVERAGE_NORTHERN_SITES_PUBLIC,
    LOW_COVERAGE_AFRICA_FOLLOWUP_PUBLIC,
    LOW_COVERAGE_PACIFIC_FOLLOWUP_PUBLIC,
    LOW_COVERAGE_ATLANTIC_ASIA_PUBLIC,
    LOW_COVERAGE_EUROPE_MICROSTATES_PUBLIC,
    LOW_COVERAGE_AFRICA_ORIGINAL_SITES_PUBLIC,
    LOW_COVERAGE_FAROE_GREENLAND_CURACAO_PUBLIC,
    LOW_COVERAGE_GULF_PUBLIC,
    LOW_COVERAGE_ISLAND_ARCHIVES_SAHEL_PUBLIC,
    LOW_COVERAGE_ATLANTIC_LUX_GULF_PUBLIC,
    LOW_COVERAGE_REMOTE_LANDMARKS_PUBLIC,
    LOW_COVERAGE_AFRICAN_REGIONAL_PUBLIC,
    LOW_COVERAGE_MACAO_PUBLIC,
    LOW_COVERAGE_RARE_HERITAGE_PUBLIC,
    LOW_COVERAGE_ATLANTIC_ISLAND_FOLLOWUP_PUBLIC,
    LOW_COVERAGE_PACIFIC_AFRICA_SITES_PUBLIC,
    LOW_COVERAGE_AFRICA_SMALL_COUNTRIES_PUBLIC,
    LOW_COVERAGE_CARIBBEAN_MALDIVES_PUBLIC,
    LOW_COVERAGE_ICELAND_DJIBOUTI_ESWATINI_PUBLIC,
    LOW_COVERAGE_AFRICA_MALDIVES_PUBLIC,
    LOW_COVERAGE_SUBANTARCTIC_GUERNSEY_SALOMONS_PUBLIC,
    LOW_COVERAGE_ISLANDS_SAN_MARINO_DOMINICA_PUBLIC,
    LOW_COVERAGE_PITCAIRN_CHRISTMAS_LIBERIA_SUDAN_PUBLIC,
    LOW_COVERAGE_NORFOLK_BRUNEI_VANUATU_SAINT_MARTIN_PUBLIC,
    LOW_COVERAGE_CENTRAL_AFRICA_CARIBBEAN_FOLLOWUP_PUBLIC,
    LOW_COVERAGE_BOUVET_ARCHIVE_PUBLIC,
    LOW_COVERAGE_GLOBAL_PRIORITY_PUBLIC,
    LOW_COVERAGE_ISLANDS_AND_HERITAGE_PUBLIC,
    LOW_COVERAGE_ATLANTIC_AFRICA_PACIFIC_PUBLIC,
    LOW_COVERAGE_EUROPE_AND_KOREA_PUBLIC,
    LOW_COVERAGE_GLOBAL_FOLLOWUP_PUBLIC,
    LOW_COVERAGE_ISLANDS_AND_LANDSCAPES_PUBLIC,
    LOW_COVERAGE_REGIONAL_HERITAGE_PUBLIC,
    LOW_COVERAGE_LOCAL_CULTURE_PUBLIC,
    LOW_COVERAGE_REGIONAL_SITES_PUBLIC,
    LOW_COVERAGE_PUBLIC_PLACES,
    LOW_COVERAGE_REMOTE_AND_CIVIC_PUBLIC,
    LOW_COVERAGE_PUBLIC_LANDSCAPES,
    LOW_COVERAGE_PLACES_AND_LANDSCAPES_PUBLIC,
    LOW_COVERAGE_PUBLIC_HERITAGE_PRECINCTS,
    LOW_COVERAGE_PUBLIC_HERITAGE_SITES,
    LOW_COVERAGE_HERITAGE_BUILDINGS_AND_PLACES,
    LOW_COVERAGE_CIVIC_AND_CULTURAL_HERITAGE,
    LOW_COVERAGE_HISTORIC_COMMUNITIES_AND_STRUCTURES,
    LOW_COVERAGE_ISLAND_GARDENS_AND_PUBLIC_SITES,
    LOW_COVERAGE_AFRICAN_SETTLEMENTS_AND_BUILDINGS,
    LOW_COVERAGE_CATALOGUED_PUBLIC_HERITAGE,
    LOW_COVERAGE_HISTORIC_CHURCH_SITES,
    SPARSE_SOUTHERN_ISLAND_HERITAGE,
    SPARSE_PACIFIC_INDIAN_HERITAGE,
    SPARSE_ATLANTIC_AFRICAN_ARABIAN_HERITAGE,
    SPARSE_SOUTHERN_INDIAN_LANDSCAPES,
    SPARSE_BOUVET_EXPEDITION_SITES,
    SPARSE_PACIFIC_HISTORIC_PLACES,
    SPARSE_PUBLIC_ARCHAEOLOGICAL_LANDSCAPES,
    SPARSE_PUBLIC_ISLAND_HERITAGE,
    SPARSE_SAHARAN_SOUTH_ATLANTIC_HERITAGE,
    SPARSE_PACIFIC_PUBLIC_LANDSCAPES,
    SPARSE_ARABIAN_ZAMBIAN_HERITAGE,
    SPARSE_INDIAN_PACIFIC_ISLAND_REGISTERS,
    SPARSE_CARIBBEAN_ISLAND_PUBLIC_HERITAGE,
    SPARSE_AFRICAN_HEARD_HERITAGE,
    SPARSE_PUBLIC_INSTITUTIONAL_SITE_REGISTERS,
    SPARSE_ATLANTIC_EUROPE_PUBLIC_REGISTERS,
    SPARSE_ISLAND_HISTORIC_REGISTERS,
    SPARSE_AFRICAN_CENTRAL_EURASIAN_REGISTERS,
    SPARSE_ISLAND_MEDITERRANEAN_HERITAGE,
    SPARSE_AFRICAN_PUBLIC_INVENTORIES,
    SPARSE_GLOBAL_PUBLIC_LANDMARKS,
    SPARSE_COASTAL_CIVIC_HERITAGE,
    SPARSE_HISTORIC_CULTURAL_FACILITIES,
    SPARSE_PUBLIC_MUSEUMS_AND_ARCHAEOLOGY,
    SPARSE_CIVIC_MONUMENTS_AND_PUBLIC_HERITAGE,
    SPARSE_PACIFIC_PUBLIC_CULTURAL_SITES,
    SPARSE_GLOBAL_HISTORIC_PRECINCTS,
    SPARSE_HISTORIC_PUBLIC_BUILDINGS_AND_SITES,
    SPARSE_PUBLIC_REMAINS_AND_MUSEUMS,
    SPARSE_ISLAND_PUBLIC_HERITAGE,
    SPARSE_LANDMARKS_AND_CIVIC_HERITAGE,
    SPARSE_ARCHITECTURE_AND_LANDSCAPES,
    SPARSE_PARK_AND_RIVER_HERITAGE,
    SPARSE_MARKET_TOWNS_AND_MUSEUMS,
    SPARSE_ISLAND_CHAPEL_AND_HISTORIC_SHORE,
    SPARSE_MIDWAY_PUBLIC_HISTORY,
    LOW_COVERAGE_ARCHAEOLOGY_AND_CIVIC_SITES,
    TAIWAN_ICULTURE_LOCAL_MONUMENTS,
    CHINA_ARCHAEOLOGICAL_AND_HISTORIC_PLACES,
    MACAO_IMMOVABLE_HERITAGE_PUBLIC,
    LOW_COVERAGE_HISTORIC_INVENTORIES,
    CHINA_INLAND_PUBLIC_HERITAGE,
    LOW_COVERAGE_HERITAGE_ARCHAEOLOGY,
    CHINA_REGIONAL_ARCHAEOLOGICAL_AND_HISTORIC_SITES,
    LOW_COVERAGE_NAMED_CULTURAL_SITES,
    CHINA_ARCHAEOLOGY_PARKS_AND_HERITAGE,
    LOW_COVERAGE_EXCAVATED_AND_HISTORIC_PLACES,
    CHINA_NORTHERN_AND_REGIONAL_HERITAGE,
    HONG_KONG_GRADED_HERITAGE_EXTENSION,
    LOW_COVERAGE_PACIFIC_AND_ATLANTIC_HERITAGE,
    CHINA_PUBLIC_ARCHAEOLOGY_NORTHWEST_AND_OTHER_REGIONS,
    TAIWAN_LOCAL_MONUMENTS_SECOND_INTAKE,
    SPARSE_CULTURAL_SITES_ARCTIC_AND_REGIONAL,
    MACAO_IMMOVABLE_HERITAGE_SECOND_INTAKE,
    PRIORITY_ISLAND_HISTORIC_SITES,
    SPARSE_HISTORIC_MONUMENTS_AND_CULTURAL_SITES,
    CHINA_REGIONAL_PROTECTED_ARCHAEOLOGY,
    LOW_COVERAGE_TRANSBORDER_AND_PUBLIC_HERITAGE,
    CHINA_SOUTHWEST_ANHUI_AND_HENAN_HERITAGE,
    HONG_KONG_HISTORIC_TEMPLES_AND_CIVIC_BUILDINGS,
    LOW_COVERAGE_SOUTH_ASIAN_AND_ISLAND_ARCHAEOLOGY,
    CHINA_PUBLIC_ARCHAEOLOGY_AND_HISTORIC_PROPERTIES,
    TAIWAN_LOCAL_MONUMENTS_THIRD_INTAKE,
    LOW_COVERAGE_SITE_ARCHAEOLOGY_AND_LANDMARKS,
    TAIWAN_PUBLIC_ARCHAEOLOGICAL_PRECINCTS,
    LOW_COVERAGE_COASTAL_AND_BUILT_HERITAGE,
    CHINA_LOWER_YANGTZE_BOHAI_AND_CHONGQING_HERITAGE,
    TAITUNG_REGISTERED_HISTORIC_BUILDINGS,
    LOW_COVERAGE_LANDSCAPES_AND_LISTED_PREMISES,
    CHINA_EASTERN_AND_MIDDLE_YANGTZE_PUBLIC_HERITAGE,
    LOW_COVERAGE_ISLAND_PUBLIC_HISTORY_AND_ARCHAEOLOGY,
    LOW_COVERAGE_AFRICAN_LEVANTINE_AND_URBAN_HERITAGE,
    LOW_COVERAGE_AMERICAS_ARCHAEOLOGICAL_AND_PUBLIC_HERITAGE,
    CHINA_REGISTERED_MAUSOLEUMS_AND_REGIONAL_SITES,
    LOW_COVERAGE_ISLAND_AND_TOWN_HERITAGE,
    LOW_COVERAGE_AFRICAN_SETTLEMENTS_AND_MONUMENTS,
    LOW_COVERAGE_AFRICAN_AND_CARIBBEAN_LANDSCAPES,
    CHINA_NORTHWEST_AND_HAINAN_ARCHAEOLOGICAL_HERITAGE,
    TAIWAN_ISLAND_AND_YILAN_REGISTERED_HERITAGE,
    LOW_COVERAGE_AFRICAN_ASIAN_AND_AMERICAN_HERITAGE,
    CHINA_GUANGXI_AND_FUJIAN_REGISTERED_SITES,
    LOW_COVERAGE_WEST_AND_CENTRAL_AFRICAN_HERITAGE,
    LOW_COVERAGE_SAHEL_NILE_AND_PACIFIC_HERITAGE,
    CHINA_NINGXIA_HAINAN_FUJIAN_JIANGXI_HERITAGE,
    LOW_COVERAGE_AFRICAN_AND_ISLAND_HERITAGE,
    CHINA_YUNNAN_REGIONAL_REGISTERED_HERITAGE,
    LOW_COVERAGE_PARISHES_AND_HERITAGE_SITES,
    LOW_COVERAGE_ISLAND_HISTORICAL_LOCALITIES,
    CHINA_JILIN_QINGHAI_SHAANXI_REGISTERED_HERITAGE,
    TAIWAN_CENTRAL_AND_SOUTHERN_REGISTERED_HERITAGE,
    COMOROS_ANGOLA_AND_BHUTAN_HISTORICAL_SITES,
    CHINA_NORTHWEST_TIBETAN_REGISTERED_HERITAGE,
    AFRICA_ATLANTIC_LOW_COVERAGE_HISTORICAL_SITES,
    CARIBBEAN_AND_PACIFIC_LOW_COVERAGE_HISTORICAL_PLACES,
    CHINA_SOUTHWEST_ARCHAEOLOGICAL_RESEARCH_SITES,
    CHINA_XINJIANG_INNER_MONGOLIA_GUIZHOU_REGISTERED_HERITAGE,
    HAINAN_PUBLIC_REGISTERED_HERITAGE,
    HUBEI_PRE_AND_EARLY_HISTORIC_ARCHAEOLOGICAL_PLACES,
    BURUNDI_AZERBAIJAN_AND_ERITREA_HISTORICAL_HERITAGE,
    ATLANTIC_AND_CARIBBEAN_ISLAND_REGISTERED_PLACES,
    LUXEMBOURG_AND_MOLDOVA_REGISTERED_HERITAGE,
    CENTRAL_ASIA_AND_OTHER_LOW_COVERAGE_HERITAGE,
    PACIFIC_AND_ATLANTIC_LOW_COVERAGE_HISTORICAL_SITES,
    GIBRALTAR_PUBLIC_REGISTERED_BUILDINGS,
    LOW_COVERAGE_AFRICAN_AND_SYRIAN_HISTORICAL_PLACES,
    ATLANTIC_REGIONAL_HERITAGE_LOW_COVERAGE,
    CHINA_NORTH_AND_NORTHEAST_REGISTERED_HERITAGE,
    HONG_KONG_GRADED_HISTORICAL_PLACES,
    GULF_HISTORICAL_SITES,
    CABO_VERDE_AND_RWANDA_HERITAGE,
    PACIFIC_ATLANTIC_AND_EUROPE_HERITAGE,
    CHINA_MIDDLE_YANGTZE_REGISTERED_HERITAGE,
    MACAO_HISTORIC_CENTRE_ROUTE_SITES,
    AMERICAS_AND_EUROPE_LOW_COVERAGE_HERITAGE,
    MOZAMBIQUE_SIERRA_LEONE_GHANA_HISTORICAL_SITES,
    EMIRATES_KUWAIT_TAJIKISTAN_HISTORICAL_SITES,
    CHINA_SICHUAN_ZHEJIANG_JIANGXI_REGISTERED_HERITAGE,
    ISLANDS_BALKANS_AND_OTHER_LOW_COVERAGE_HERITAGE,
    TOGO_UGANDA_LESOTHO_TAJIKISTAN_HISTORICAL_SITES,
    WEST_AFRICA_AND_MADAGASCAR_HISTORICAL_SITES,
    TAIWAN_REGISTERED_PUBLIC_HERITAGE_EXTENSION,
    CHINA_NORTHWEST_AND_NORTHERN_REGISTERED_HERITAGE,
    BOTSWANA_FRANCISTOWN_PUBLIC_HISTORICAL_SITES,
    LOW_COVERAGE_AMERICAN_AND_PACIFIC_LANDMARKS,
    SEYCHELLES_CENTRAL_AND_EASTERN_AFRICAN_HISTORICAL_SITES,
    CHINA_SOUTHWEST_AND_GANSU_REGISTERED_HERITAGE,
    PACIFIC_AND_INDIAN_OCEAN_PUBLIC_HISTORIC_LOCALITIES,
    EASTERN_MEDITERRANEAN_AND_ASIAN_HERITAGE,
    WEST_AND_CENTRAL_AFRICA_LOW_COVERAGE_HISTORICAL_PLACES,
    SOUTH_SUDAN_PUBLIC_HISTORICAL_PLACES,
    TAIWAN_REGISTERED_PUBLIC_HERITAGE_SECOND_EXTENSION,
    CHINA_XINJIANG_GUANGXI_HAINAN_REGISTERED_HERITAGE,
    MACAO_MARITIME_SILK_ROAD_ROUTE_SITES,
    CARIBBEAN_AND_TIMOR_LESTE_HISTORICAL_PLACES,
    ANDORRA_CHANNEL_ISLANDS_AND_ANGUILLA_HISTORICAL_PLACES,
    SOUTHERN_AND_WEST_AFRICA_PUBLIC_HERITAGE_PLACES,
    DJIBOUTI_CHAD_AND_COMOROS_HISTORICAL_PLACES,
    BANGLADESH_LAOS_BHUTAN_PUBLIC_HERITAGE_SITES,
    CHINA_FUJIAN_GUANGDONG_PUBLIC_HERITAGE,
    CHINA_TIANJIN_JIANGSU_ZHEJIANG_SHANGHAI_PUBLIC_HERITAGE,
    GULF_CAUCASUS_CENTRAL_ASIA_PUBLIC_HERITAGE,
    BHUTAN_SRILANKA_PUBLIC_FORTIFICATIONS,
    LAOS_HEUAN_HIN_PUBLIC_HERITAGE,
    EASTERN_CARIBBEAN_ARCHAEOLOGICAL_AND_HISTORIC_PLACES,
    AFRICA_ADDITIONAL_LOW_COVERAGE_HISTORICAL_SITES,
    MACAO_HISTORIC_EDUCATION_ROUTE_SITES,
    HONG_KONG_GRADED_HERITAGE_PUBLIC_SITES_SECOND,
    CHINA_HENAN_SHANDONG_HEBEI_PUBLIC_ARCHAEOLOGICAL_SITES,
    GREENLAND_FAROE_SOUTH_ATLANTIC_PACIFIC_HERITAGE,
    CENTRAL_EUROPE_ADDITIONAL_ARCHAEOLOGICAL_AND_HISTORIC_PLACES,
    CHINA_LIAONING_JILIN_HEILONGJIANG_ARCHAEOLOGICAL_SITES,
    TAIWAN_PUBLIC_REGISTERED_HERITAGE_THIRD,
    AFRICA_KENYA_BURKINA_ALGERIA_LIBYA_TANZANIA_HERITAGE,
    LOW_COVERAGE_AFRICAN_BUILT_AND_CULTURAL_HERITAGE,
    SLOVENIA_ARCHAEOLOGICAL_PARKS_AND_FIJI_CULTURAL_PLACES,
    NEPAL_JANAKI_AND_MALE_EID_PUBLIC_HERITAGE,
    SOUTH_ATLANTIC_AND_PACIFIC_HISTORICAL_LANDMARKS,
    CHINA_GANSU_NINGXIA_QINGHAI_TIBET_PUBLIC_ARCHAEOLOGICAL_HERITAGE,
    AFRICA_GABON_CENTRAL_AFRICAN_REPUBLIC_LESOTHO_PUBLIC_HERITAGE,
    MYANMAR_INWA_BAGO_PUBLIC_HERITAGE,
    CARIBBEAN_BARBADOS_NEVIS_GRENADA_SAINT_VINCENT_PUBLIC_HERITAGE,
    NETHERLANDS_RCE_MUIDERSLOT_AND_LOEVESTEIN,
    IRAQ_AFGHANISTAN_PUBLIC_HERITAGE,
    CHINA_HUBEI_CHONGQING_SICHUAN_PUBLIC_ARCHAEOLOGICAL_HERITAGE,
    CHINA_SHANXI_REGISTERED_ARCHAEOLOGICAL_HERITAGE,
    PACIFIC_NEW_CALEDONIA_POLYNESIA_VANUATU_WALLIS_FUTUNA,
    BOSNIA_CYPRUS_PUBLIC_ARCHITECTURE_AND_ARCHAEOLOGY,
    CONTINENTAL_EUROPE_PUBLIC_CASTLE_PROPERTIES,
    CARIBBEAN_HAITI_TRINIDAD_VIRGIN_ISLANDS_CURACAO_PUBLIC_HERITAGE,
    TAIWAN_MIAOLI_HUALIEN_NANTOU_PENGHU_PUBLIC_MONUMENTS,
    HONG_KONG_LANTAU_SAI_KUNG_GRADED_HERITAGE,
    COCOS_WEST_ISLAND_FORMER_QANTAS_HUTS,
    TAAF_KERGUELEN_CHAPEL_AND_CEMETERY_LANDSCAPE,
    CARIBBEAN_CUBA_DOMINICAN_REPUBLIC_BRITISH_VIRGIN_HERITAGE,
    ARMENIA_GEORGIA_KAZAKHSTAN_PUBLIC_ARCHAEOLOGICAL_HERITAGE,
    CHINA_SICHUAN_LANGZHONG_AND_QUXIAN_PUBLIC_HERITAGE,
    AMERICAS_HONDURAS_GUYANA_VENEZUELA_MONTSERRAT_PUBLIC_HERITAGE,
    NAURU_PALAU_PUBLIC_HISTORIC_LANDMARKS,
    SOUTH_GEORGIA_HISTORIC_WHALING_SHORE_STATIONS,
    BRUNEI_NAMED_HISTORIC_MAUSOLEUM_PLACES,
    KUWAIT_NIGER_PUBLIC_HISTORIC_LANDMARKS,
    CHINA_JIANGXI_JIUJIANG_GANZHOU_PUBLIC_HERITAGE,
    CARIBBEAN_NORFOLK_COCOS_PUBLIC_HISTORIC_PLACES,
    SRI_LANKA_PUBLIC_ARCHAEOLOGICAL_PLACES,
    CHINA_BEIJING_PUBLIC_ARCHAEOLOGY_AND_HISTORIC_PLACES,
    TUVALU_KIRIBATI_LOW_COVERAGE_HISTORIC_LOCALITIES,
    CHINA_HAINAN_PUBLIC_HISTORIC_PLACES,
    LIECHTENSTEIN_MONACO_SAN_MARINO_HISTORIC_PLACES,
    MAURITIUS_SENEGAL_CONGO_PUBLIC_HISTORIC_PLACES,
    JERSEY_PUBLIC_FORTS_AND_WATERMILL,
    ESTONIA_PUBLIC_HISTORIC_REGISTER,
    BAHAMAS_BERMUDA_PUBLIC_HISTORIC_PLACES,
    BURUNDI_ERITREA_JORDAN_PUBLIC_HISTORIC_PLACES,
    CHINA_ANHUI_XUANCHENG_ANQING_BOZHOU_HERITAGE,
    JAMAICA_GUATEMALA_PUBLIC_HISTORIC_AND_MAYA_SITES,
    SVALBARD_JAN_MAYEN_PUBLIC_HERITAGE,
    MONGOLIA_PAKISTAN_PHILIPPINES_PUBLIC_HERITAGE,
    PARAGUAY_PUBLIC_RAILWAY_AND_TOWN_HERITAGE,
    CHINA_HUNAN_YONGZHOU_HUAIHUA_SHAOYANG_HERITAGE,
    HEARD_ISLAND_GUINEA_BISSAU_LOW_COVERAGE,
    CAYMAN_GRENADA_SAINT_VINCENT_ISLANDS_HERITAGE,
    UZBEKISTAN_SYRIA_PUBLIC_ARCHAEOLOGY,
    EQUATORIAL_GUINEA_BISSAU_ESWATINI_SAO_TOME_CAMBODIA_HERITAGE,
    WESTERN_SAHARA_PUBLIC_ARCHITECTURAL_HERITAGE,
    CHINA_CHONGQING_QIANJIANG_SHIZHU_FENGDU_HERITAGE,
    SURINAME_EL_SALVADOR_HISTORIC_PUBLIC_BUILDINGS,
    VATICAN_PUBLIC_ARCHAEOLOGY_AND_SQUARE,
    UZBEKISTAN_SYRIA_DOCUMENTED_HISTORICAL_LANDMARKS,
    PITCAIRN_MARSHALL_PUBLIC_HISTORIC_PLACES,
    CHINA_HEILONGJIANG_QIQIHAR_YILAN_SUIFENHE_HERITAGE,
    CHRISTMAS_ISLAND_PHYONGSONG_PUBLIC_HISTORY,
    ARUBA_PUBLIC_HISTORICAL_CIVIC_SITES,
    COTE_DIVOIRE_GAMBIA_KUWAIT_PUBLIC_HISTORICAL_SITES,
    CHRISTMAS_ISLAND_MALTA_PUBLIC_HISTORICAL_SITES,
    CHINA_JILIN_CHANGCHUN_LONGJING_HISTORICAL_SITES,
    MACAO_PROTECTED_GARDENS_AND_TEMPLES,
    FALKLAND_PUBLIC_STANLEY_AND_MARITIME_HERITAGE,
    MALI_BAMAKO_REGISTERED_PUBLIC_MEMORIALS,
    BRITISH_VIRGIN_ISLANDS_VANUATU_HISTORIC_LANDSCAPES,
    BELGIUM_FLEMISH_HISTORIC_PROPERTIES,
    CHINA_NINGXIA_QINGHAI_PUBLIC_HISTORICAL_PLACES,
    SAN_MARINO_MONACO_MONTENEGRO_PUBLIC_HISTORICAL_SITES,
    NORTH_MACEDONIA_SIERRA_LEONE_PUBLIC_HISTORICAL_SITES,
    COOK_ISLANDS_HISTORIC_TOWN_AND_AVIATION_SITES,
    CHINA_TIBET_REGISTERED_PUBLIC_HISTORICAL_SITES,
    MOLDOVA_PUBLIC_HISTORICAL_PLACES,
    URUGUAY_REGISTERED_HISTORIC_PROPERTIES,
    BOLIVIA_ARCHAEOLOGICAL_LANDSCAPES_AND_HISTORIC_BUILDINGS,
    CHINA_INNER_MONGOLIA_DUOLUN_REGISTERED_SITES,
    TOGO_UGANDA_PUBLIC_HISTORICAL_SITES,
    CHINA_INNER_MONGOLIA_DENGKOU_WUHAI_PUBLIC_HERITAGE,
    MALAYSIA_PUBLIC_FORTS_ARCHAEOLOGICAL_PARKS,
    ALBANIA_FINIQ_HADRIANOPOLIS_ARCHAEOLOGICAL_SITES,
    ARGENTINA_BUENOS_AIRES_PROTECTED_HISTORICAL_SITES,
    SHAANXI_XIAN_HISTORIC_PLACES,
    SHAANXI_REGIONAL_HISTORIC_PLACES,
    WESTERN_CHINA_HISTORIC_BUILDINGS,
    ICELAND_TURF_BUILDINGS,
    CROATIA_PULA_OLD_TOWN,
    NEPAL_MALDIVES_HISTORIC_PLACES,
    INDIAN_OCEAN_WORKING_LANDSCAPES,
    AFRICA_ASIA_MONUMENTS_AND_SITES,
    PACIFIC_CARIBBEAN_AMERICAN_LANDMARKS,
    POLAR_SURVEY_AND_URBAN_MEMORIALS,
    TOKELAU_COMMUNITY_HISTORY,
    SHENYANG_JINAN_HERITAGE,
    AFRICAN_AND_PYONGYANG_LANDMARKS,
    ISLAND_AND_CENTRAL_AMERICAN_HERITAGE,
    SWISS_INVENTORY_HISTORIC_PLACES,
    TENTATIVE_LIST_SITES_AND_COMPONENTS,
    NINGBO_HERITAGE_PLACES,
    SHANXI_HERITAGE_PLACES,
    SHAOXING_HERITAGE_PLACES,
    FOUR_CITIES_HERITAGE_PLACES,
    AFRICAN_URBAN_LANDMARKS_AND_MONUMENTS,
    AFRICAN_ARCHITECTURE_AND_MUSEUMS,
    CARIBBEAN_REGISTER_LANDMARKS,
    CURACAO_PLANTATION_HOUSES,
    ISLAND_AND_COASTAL_LANDMARKS,
    FAROESE_CHURCHES,
    HISTORIC_PLACES_AND_PUBLIC_MONUMENTS,
    HISTORIC_EXPEDITION_AND_PLANTATION_AREAS,
    ANDORRAN_DUTCH_MANX_HERITAGE,
    ASIAN_TENTATIVE_HERITAGE_PLACES,
    AFRICAN_HISTORIC_BUILDINGS_AND_SITES,
    CARIBBEAN_AND_PACIFIC_HISTORIC_PLACES,
    HEBEI_REGISTERED_HISTORIC_PLACES,
    LUAN_HISTORIC_ARCHITECTURE_AND_MONUMENTS,
    SHANGHAI_REGISTERED_HISTORIC_BUILDINGS,
    ARCHAEOLOGICAL_RECORDS_GANSU_QINGHAI,
    ARCHAEOLOGICAL_RECORDS_HENAN_SHANXI,
    ARCHAEOLOGICAL_RECORDS_NORTH_NORTHEAST,
    ARCHAEOLOGICAL_RECORDS_SHAANXI_XINJIANG_NINGXIA,
    ARCHAEOLOGICAL_RECORDS_SOUTH_YANGTZE,
    NORWEGIAN_STAVE_CHURCHES,
    CENTRAL_EUROPEAN_RONDELS,
    SLOVAK_CASTLES_AND_MANORS,
    YEMENI_INCENSE_ROUTES_AND_HISTORIC_TOWNS,
    BANGLADESH_DELTA_AND_MUGHAL_SITES,
    CENTRAL_AFRICAN_EXCAVATION_RECORDS,
    NORTH_AFRICA_ANCIENT_PLACES,
    SOUTHERN_AFRICAN_SETTLEMENTS_AND_SHELTERS,
    WEST_AFRICAN_ARCHAEOLOGICAL_RECORDS,
    NICARAGUAN_LEON_HERITAGE,
    GREENLAND_REGISTERED_HISTORIC_BUILDINGS,
    POLYNESIAN_CEREMONIAL_SITES,
    BEIJING_MUNICIPAL_CULTURAL_HERITAGE_REGISTERS,
    JIANGCHUAN_XIANGCHENG_HERITAGE_COORDINATES,
    CHONGQING_NATIONAL_AND_MUNICIPAL_REGISTERS,
    HUBEI_CULTURAL_HERITAGE_REGISTERS,
    NATIONAL_REGISTERS_SOUTH_EAST_AND_NORTH,
    NANJING_HERITAGE_PLACES_AND_ARCHITECTURE,
    TIANJIN_PROTECTED_BUILDINGS_AND_CULTURAL_SITES,
    XINJIANG_HERITAGE_PROTECTION_SCHEDULE,
    ASIA_PACIFIC_CULTURAL_LANDMARKS,
    BELARUSIAN_CHURCHES_AND_KOREAN_TEMPLES,
    PANAMA_CITY_AND_CARACAS_HISTORIC_ARCHITECTURE,
    DANUBE_LEVANT_AND_ASIAN_GAZETTEER,
    NIUE_EARTHWORKS_FIELD_SURVEY,
    OUTLYING_ISLAND_MINING_LANDSCAPES,
    AFRICAN_CIVIC_HERITAGE_AND_MARKETS,
    AFRICAN_CULTURAL_LANDSCAPES_AND_MONUMENTS,
    AFRICAN_FIELDWORK_LOCALITIES,
    ATLANTIC_SAHARA_AND_SAHEL_FIELD_SITES,
    NUBIAN_AND_AFRICAN_ANCIENT_SITES,
    ZAMBIAN_NATIONAL_MONUMENTS,
    SOUTH_ATLANTIC_HERITAGE_REGISTER,
    PACIFIC_SETTLEMENTS_AND_MARITIME_ARCHAEOLOGY,
    BOUVET_METEOR_RESEARCH_LANDSCAPE,
    COCOS_REGISTERED_HOUSES_AND_GRAVES,
    PACIFIC_AND_INDIAN_OCEAN_HISTORICAL_PLACES,
    CARIBBEAN_ISLAND_BUILDINGS_AND_MEMOIRS,
    NATIONAL_REGISTERS_JILIN_LIAONING_FUJIAN,
    NATIONAL_REGISTERS_WESTERN_REGIONS,
    HEILONGJIANG_HERITAGE_PLAN,
    REGIONAL_HERITAGE_NINGXIA_HAINAN_GUIZHOU,
    TRADITIONAL_VILLAGE_REGISTER_SOUTHWEST_AND_OTHER_PROVINCES,
    TRADITIONAL_VILLAGE_REGISTER_GUANGXI_JIANGXI,
    TRADITIONAL_VILLAGE_REGISTER_JILIN_LIAONING_FUJIAN,
    TRADITIONAL_VILLAGE_REGISTER_WESTERN_REGIONS,
    BULGARIA_AND_CAUCASUS_ANCIENT_PLACES,
    GUERNSEY_MONACO_BUILDINGS_AND_MONUMENTS,
    QATAR_HISTORIC_MOSQUES_AND_PALACE,
    GREAT_LAKES_CERAMIC_AND_SURVEY_SITES,
    LUSOPHONE_AFRICAN_URBAN_HERITAGE,
    SOUTH_SUDAN_HISTORIC_MISSIONS,
    WEST_AFRICAN_RIVER_AND_PLATEAU_SITES,
    CARIBBEAN_CIVIC_AND_RELIGIOUS_SITES,
    NORFOLK_ISLAND_KINGSTON_HISTORIC_BUILDINGS,
    SOUTHERN_ISLANDS_SCIENCE_AND_COMMUNITY_LANDMARKS,
    NATIONAL_REGISTERS_HUNAN_SICHUAN,
    NATIONAL_REGISTERS_SHANDONG_GUANGDONG_QINGHAI,
    HAINAN_AND_NINGXIA_HISTORIC_PLACES,
    JILIN_PUBLIC_REGISTER_POINTS_EAST,
    JILIN_PUBLIC_REGISTER_POINTS_WEST,
    LIAONING_PANSHAN_CHAOYANG_HUANREN,
    LOCAL_HERITAGE_COORDINATES_LIAONING_SHANDONG,
    TRADITIONAL_VILLAGE_REGISTER_HUNAN_SICHUAN,
    TRADITIONAL_VILLAGE_REGISTER_QINGHAI_SHANDONG_GUANGDONG_YUNNAN,
    COSTA_RICAN_HISTORIC_WALKING_ROUTES,
    CUBAN_HISTORIC_BUILDINGS_AND_SQUARES,
    BHUTAN_NEPAL_TEMPLES_AND_HISTORIC_PRECINCTS,
    TAJIK_PALAEOLITHIC_AND_PAMIR_ROCK_ART_SITES,
    INDIAN_OCEAN_ARCHAEOLOGY_AND_URBAN_HERITAGE,
    MAURITIUS_AND_SEYCHELLES_HISTORIC_PLACES,
    SOUTH_AFRICAN_AND_MOZAMBICAN_FIELD_SITES,
    MONTSERRAT_AND_AMERICAN_ISLAND_LANDMARKS,
    BAHAMIAN_LANDMARKS_AND_BELIZE_MAYA_CENTRES,
    BAHAMIAN_LIGHTS_VILLAGES_AND_BELIZE_HERITAGE,
    NATIONAL_REGISTERS_YUNNAN,
    HISTORIC_DISTRICTS_AND_CITY_SITES,
    HISTORIC_TOWN_REGISTERS,
    NINGXIA_WALLED_SITES_AND_HAINAN_BUILT_HERITAGE,
    CHONGQING_QIANJIANG_TOWN_HERITAGE_RECORDS,
    CHILE_CMN_ARCHAEOLOGY_AND_FORTS,
    CHILE_CMN_CHURCHES_AND_MISSIONS,
    CHILE_CMN_INDUSTRIAL_AND_CIVIC_LANDMARKS,
    FINNISH_VARK_HILLFORTS_AND_CASTLES,
    FINNISH_VARK_IRONWORKS_AND_CHURCH_SITES,
    FINNISH_VARK_ROCK_PAINTINGS,
    IRAQ_SAUDI_DARB_ZUBAYDAH_ROUTE,
    LITHUANIA_KVR_HILLFORTS,
    QUITO_HISTORIC_CHURCHES_PALACE_AND_MILL,
    SAUDI_STONE_STRUCTURES_AND_ANCIENT_DAMS,
    BENIN_HISTORIC_ROUTE_AND_ASMARA_LANDMARKS,
    GUINEA_GAMBIA_COMOROS_HISTORIC_PLACES,
    PORT_VILA_CHURCH_ARCHIVE,
    BOUVET_OLAVTOPPEN_EXPEDITIONS,
    BELIZE_MAYA_PLAZAS_AND_CULTURAL_LANDMARKS,
    PACIFIC_MEMORIALS_AND_EDUCATIONAL_HISTORY,
    NATIONAL_REGISTERS_ZHEJIANG,
    TRADITIONAL_VILLAGES_HAINAN_NINGXIA_HEILONGJIANG_TIANJIN_CHONGQING_ZHEJIANG,
    HUNAN_XINJIANG_LOCAL_ARCHIVES,
    HUNAN_YUCHANYAN_CAVE_RECORD,
    BALKAN_AND_CENTRAL_ASIAN_ARCHAEOLOGICAL_PLACES,
    ISLAND_AND_SMALL_STATE_HERITAGE,
    BIOKO_CULTURAL_BUILDINGS,
    LIBERIA_SAO_TOME_DJIBOUTI_PLACES,
    MAGHREB_ANCIENT_SETTLEMENTS_AND_MONUMENTS,
    LATVIAN_REGISTERED_HILLFORTS,
    LATVIAN_REGIONAL_HISTORIC_CHURCHES,
    LATVIAN_CASTLE_SITES_AND_HISTORIC_ARCHITECTURE,
    FIJIAN_HISTORY_PUBLIC_PLACES,
    FIJI_COASTAL_HERITAGE_LANDMARKS,
    HEARD_ISLAND_MARITIME_FINDS_AND_EXPEDITION,
    NAURU_BOE_COMMEMORATIONS_AND_AIWO_CAMPUS,
)


class TargetDataError(RuntimeError):
    """Named-place evidence or its frozen base corpus differs from its reviewed snapshot."""


class TargetRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    site: Site
    coordinate: CoordinateEvidence
    independent_review: IdentityReview
    source_files: list[SourceArtifact] = Field(min_length=1)
    scope_note: str = Field(min_length=1)

    @model_validator(mode="after")
    def validate_evidence(self) -> TargetRecord:
        site = self.site
        if (
            site.source_kind != "supplement"
            or site.types not in (["historic-site"], ["archaeological-site"])
            or site.periods or site.period_evidence or site.geography is None
            or site.chronology.status == "not_reviewed" or site.location_precision is not None
            or site.repr_point != self.coordinate.point
        ):
            raise ValueError("named places need their own reviewed scope, point and event evidence")
        if self.coordinate.source_uri is not None and not any(
            ref.uri == self.coordinate.source_uri for ref in site.source_refs
        ):
            raise ValueError("the representative point must retain its public source")
        artifacts = {artifact.uri for artifact in self.source_files}
        references = [*site.source_refs, *(source for phase in site.chronology.phases
                                         for source in phase.sources), site.geography.source]
        if any(ref.uri not in artifacts for ref in references):
            raise ValueError("all public source references need a checksummed retrieved artifact")
        excerpts: dict[str, set[str]] = {}
        for ref in references:
            if ref.license not in {"CC0", "CC0-1.0", "CC BY 4.0", "CC BY-SA 4.0"}:
                excerpts.setdefault(ref.uri, set()).add(ref.excerpt)
        if any(sum(len(text.split()) for text in texts) > 25 for texts in excerpts.values()):
            raise ValueError("short authority excerpts must stay within25 words per source")
        return self


class TargetSpec(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: Literal[1]
    cohort_version: str
    corpus_version: str
    base_count: int = Field(gt=0)
    base_ids_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    base_sites_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    selection: str = Field(min_length=1)
    records: list[TargetRecord] = Field(min_length=1)


def _bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def _hash(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _read(path: Path) -> bytes:
    with path.open("rb") as stream:
        raw = stream.read(MAX_ARTIFACT_BYTES + 1)
    if len(raw) > MAX_ARTIFACT_BYTES:
        raise TargetDataError("named-place artifact exceeds its compact snapshot limit")
    return raw


class _CohortPrefix:
    """Fingerprint only the append-only portion of a single verified corpus load."""

    def __init__(self, base: list[Site]) -> None:
        self.ids: set[str] = set()
        self._ids = hashlib.sha256(b"[\n")
        self._sites = hashlib.sha256(b"[\n")
        for start in range(0, len(base), 256):
            batch = base[start:start + 256]
            self.append(batch, _bytes([site.model_dump(mode="json") for site in batch]))

    def append(self, sites: list[Site], payload: bytes) -> None:
        # Nonempty _bytes arrays share the indentation of the complete corpus.
        if self.ids:
            self._ids.update(b",\n")
            self._sites.update(b",\n")
        ids = [site.id for site in sites]
        self._ids.update(_bytes(ids)[2:-3])
        self._sites.update(payload[2:-3])
        self.ids.update(ids)

    def contract(self) -> dict[str, str | int]:
        ids, sites = self._ids.copy(), self._sites.copy()
        ids.update(b"\n]\n")
        sites.update(b"\n]\n")
        return {
            "base_count": len(self.ids),
            "base_ids_sha256": ids.hexdigest(),
            "base_sites_sha256": sites.hexdigest(),
        }


def _compile(
    base: list[Site], directory: Path, cohort: NamedPlaceCohort,
    prefix: _CohortPrefix | None = None,
) -> tuple[list[Site], bytes, dict[str, Any]]:
    spec_file, sites_file, _ = cohort.filenames
    raw = _read(directory / spec_file)
    if _hash(raw) != cohort.review_sha256:
        raise TargetDataError("named-place review differs from its independent checksum")
    spec = TargetSpec.model_validate_json(raw)
    if (spec.cohort_version, spec.corpus_version) != (cohort.version, cohort.corpus_version):
        raise TargetDataError("named-place review belongs to another cohort or corpus version")
    base_facts = prefix.contract() if prefix is not None else base_contract(base)
    if any(getattr(spec, key) != value for key, value in base_facts.items()):
        raise TargetDataError("named-place base identities or fields changed")
    additions = sorted((record.site for record in spec.records), key=lambda site: site.id)
    known = prefix.ids if prefix is not None else {site.id for site in base}
    added = {site.id for site in additions}
    if len(known) != len(base) or len(added) != len(additions) or not known.isdisjoint(added):
        raise TargetDataError("named places duplicate an existing corpus identity")
    payload = _bytes([site.model_dump(mode="json") for site in additions])
    if _hash(payload) != cohort.sites_sha256:
        raise TargetDataError("named-place derivative differs from the reviewed checksum")
    manifest = {
        "schema_version": 1, "cohort_version": cohort.version,
        "corpus_version": cohort.corpus_version,
        **base_facts,
        "files": {spec_file: {"sha256": cohort.review_sha256},
                  sites_file: {"sha256": cohort.sites_sha256}},
        "counts": {"added": len(additions), "total": len(base) + len(additions)},
        "selection": spec.selection,
        "processing": "Source-based bilingual summaries; no generated dates or coordinates. "
                      "Representative points retain their source scope; no inferred boundaries.",
    }
    return additions, payload, manifest


def _load_batch(
    base: list[Site], data_dir: Path, cohort: NamedPlaceCohort, prefix: _CohortPrefix | None,
) -> list[Site]:
    try:
        _, sites_file, manifest_file = cohort.filenames
        additions, payload, manifest = _compile(base, data_dir, cohort, prefix)
        if (_read(data_dir / sites_file) != payload
                or json.loads(_read(data_dir / manifest_file)) != manifest):
            raise TargetDataError("named-place shipped files do not match their reviewed facts")
        if prefix is not None:
            prefix.append(additions, payload)
        return additions
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as error:
        raise TargetDataError("named-place evidence is absent or invalid") from error


def load_targets(
    base: list[Site], data_dir: Path = DATA_DIR, *, cohort: NamedPlaceCohort = ORIGINAL,
) -> list[Site]:
    """Validate one cohort against the caller's current, potentially edited records."""
    return [*base, *_load_batch(base, data_dir, cohort, None)]


def load_target_cohorts(
    base: list[Site], data_dir: Path, cohorts: Sequence[NamedPlaceCohort],
) -> list[Site]:
    """Check every frozen prefix without re-encoding earlier records at each step."""
    sites = list(base)
    if cohorts:
        prefix = _CohortPrefix(sites)
        for cohort in cohorts:
            sites.extend(_load_batch(sites, data_dir, cohort, prefix))
    return sites


def rebuild_targets(
    base: list[Site], data_dir: Path = DATA_DIR, *, cohort: NamedPlaceCohort = ORIGINAL,
) -> dict[str, Any]:
    """Rebuild deterministic public artifacts from the compact, reviewed evidence."""
    _, sites_file, manifest_file = cohort.filenames
    _, payload, manifest = _compile(base, data_dir, cohort)
    (data_dir / sites_file).write_bytes(payload)
    (data_dir / manifest_file).write_bytes(_bytes(manifest))
    return manifest


def main() -> None:
    from archsearch.corpus import (
        load_guyana_corpus,
        load_named_places_v1_corpus,
        load_pre_targets_corpus,
    )

    parser = argparse.ArgumentParser(description="重建已复核的专名地点资料")
    parser.add_argument("--output", type=Path, default=DATA_DIR)
    batches = parser.add_mutually_exclusive_group()
    batches.add_argument("--guyana", action="store_true", help="重建圭亚那批次")
    batches.add_argument(
        "--cohort", choices=[cohort.file_prefix for cohort in POINT_COHORTS],
        help="重建指定的公共点位批次",
    )
    args = parser.parse_args()
    if args.cohort:
        cohort = next(item for item in POINT_COHORTS if item.file_prefix == args.cohort)
        previous = POINT_COHORTS[:POINT_COHORTS.index(cohort)]
        base = load_target_cohorts(load_guyana_corpus(), DATA_DIR, previous)
    elif args.guyana:
        base, cohort = load_named_places_v1_corpus(), GUYANA
    else:
        base, cohort = load_pre_targets_corpus(), ORIGINAL
    print(json.dumps(rebuild_targets(base, args.output, cohort=cohort),
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
