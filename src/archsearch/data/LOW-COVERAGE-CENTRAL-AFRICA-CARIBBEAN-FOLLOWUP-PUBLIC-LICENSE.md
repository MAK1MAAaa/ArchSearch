# 中非、安圭拉和法属圣马丁的历史原址资料

班吉博冈达国家博物馆使用 Overture Maps Places 2026-11-18.0 原始具名要素的一个公开位置值，按街区尺度代表馆址，室内目前开放待核实。原发布者归属与要素版本保留在资料卡和冻结文件。数据适用 CDLA-Permissive-2.0，许可原文紧随本说明，随数据分发。[CDLA 官方许可](https://cdla.dev/permissive-2-0/)

安圭拉收录克罗克斯山旧法院的历史原址。原点来自独立核验的 ODbL 1.0 开放建筑范围。预算草案提出在2027年12月开放博物馆，报告记载楼下监狱有导览；展厅当前开放待核实。[安圭拉议会预算草案](https://houseofassembly.ai/documents/2027-budget-estimates-draft/download)

法属圣马丁收录奥尔良区老宅原址和马里戈圣马丁教堂。老宅采用 IGN 正射影像上对应主屋的单点坐标，适用 Licence Ouverte 2.0，代表按原址重建的主屋及场地。户外展示条件以馆方资料为准。教堂采用法国公开地籍 2026-09-01 版，数据目录标为 fr-lo，原文为 Etalab Licence Ouverte 1.0。原名录、照片、地籍和影像保留各自权利。[法国地籍数据](https://www.data.gouv.fr/datasets/cadastre) [IGN 正射影像](https://www.data.gouv.fr/datasets/bd-ortho-r)

```powershell
uv run --no-sync python -X utf8 -m archsearch.target_data --cohort low_coverage_central_africa_caribbean_followup_public
```


# Community Data License Agreement - Permissive - Version 2.0

This is the Community Data License Agreement - Permissive, Version 2.0 (the "agreement"). Data Provider(s) and Data Recipient(s) agree as follows:

## 1. Provision of the Data

1.1. A Data Recipient may use, modify, and share the Data made available by Data Provider(s) under this agreement if that Data Recipient follows the terms of this agreement.

1.2. This agreement does not impose any restriction on a Data Recipient's use, modification, or sharing of any portions of the Data that are in the public domain or that may be used, modified, or shared under any other legal exception or limitation.

## 2. Conditions for Sharing Data

2.1. A Data Recipient may share Data, with or without modifications, so long as the Data Recipient makes available the text of this agreement with the shared Data.

## 3. No Restrictions on Results

3.1. This agreement does not impose any restriction or obligations with respect to the use, modification, or sharing of Results.

## 4. No Warranty; Limitation of Liability

4.1. All Data Recipients receive the Data subject to the following terms:

THE DATA IS PROVIDED ON AN "AS IS" BASIS, WITHOUT REPRESENTATIONS, WARRANTIES OR CONDITIONS OF ANY KIND, EITHER EXPRESS OR IMPLIED INCLUDING, WITHOUT LIMITATION, ANY WARRANTIES OR CONDITIONS OF TITLE, NON-INFRINGEMENT, MERCHANTABILITY OR FITNESS FOR A PARTICULAR PURPOSE.

NO DATA PROVIDER SHALL HAVE ANY LIABILITY FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING WITHOUT LIMITATION LOST PROFITS), HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE DATA OR RESULTS, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGES.

## 5. Definitions

5.1. "Data" means the material received by a Data Recipient under this agreement.

5.2. "Data Provider" means any person who is the source of Data provided under this agreement and in reliance on a Data Recipient's agreement to its terms.

5.3. "Data Recipient" means any person who receives Data directly or indirectly from a Data Provider and agrees to the terms of this agreement.

5.4. "Results" means any outcome obtained by computational analysis of Data, including for example machine learning models and models' insights.
