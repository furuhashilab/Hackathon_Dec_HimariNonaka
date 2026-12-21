# 横瀬川周辺 医療機関マップ
**YOKOZE Atlas 2026 | Medical Facilities**

埼玉県秩父郡横瀬町と横瀬川流域にある医療機関（病院・一般診療所・歯科診療所）の分布を、国土数値情報の医療機関データから可視化した Web マップです。

- 公開サイト：https://furuhashilab.github.io/Hackathon_Dec_HimariNonaka/
- リポジトリ：https://github.com/furuhashilab/Hackathon_Dec_HimariNonaka
- 12月 YOKOZE Atlas ハッカソン by MORIGAWA（ソロハッカソン）成果物

---

## 制作背景
横瀬町は人口約7,500人の中山間地域の町です。地域で暮らす人や、町で活動する企業・大学・個人にとって「どこに、どんな医療機関があるか」は基本的で重要な情報ですが、一般的な地図サービス（Google マップ等）の情報は再配布や二次利用ができません。そこで、商用利用も可能なオープンデータだけで、横瀬川流域の医療機関を誰でもブラウザで確認できる地図をつくりました。

## 制作目的
- 横瀬町・横瀬川流域における医療機関の **分布** と **種類別の件数** を見える化する
- 施設名・所在地・診療科目などの基本情報を、地図上で確認できるようにする
- RAW データ → 加工スクリプト → Web マップ までを公開し、毎年のデータ更新に再利用できるようにする

## YOKOZE Atlas 2026 との関係
[YOKOZE Atlas 2026](https://github.com/furuhashilab/YOKOZEatlas2026) は、横瀬町のオープンな汎用デジタル地図帳プロジェクトです。本マップは次のルールに沿って作成しました。

| YOKOZE Atlas のルール | 本マップでの対応 |
|---|---|
| オープンデータのみを収集・再配布（[基本方針 #16](https://github.com/furuhashilab/YOKOZEatlas2026/issues/16)） | 国土数値情報（PDL1.0 / CC BY 4.0）、OpenStreetMap（ODbL）を使用。「非商用」の国土数値情報 河川データ（W05）は使用していません。**ただし横瀬川流域界（元：国土数値情報 W12）は商用利用・再配布の可否が未確認です**（下記「流域界（W12）の利用条件の確認結果」） |
| Web ブラウザのみで閲覧・利用 | GitHub Pages の静的サイト（サーバー・APIキー不要） |
| ベクタは原則 GeoJSON（50MB未満） | 出力は GeoJSON（全ファイル合計 約0.1MB） |
| 横瀬の流域に関する地図（MORIGAWA 流域 Maps [#3](https://github.com/furuhashilab/YOKOZEatlas2026/issues/3)） | YOKOZE Atlas 正式の横瀬川流域界（[#28](https://github.com/furuhashilab/YOKOZEatlas2026/issues/28)）を分析範囲に使用 |

---

## 対象地域とその設定理由
**分析対象範囲 ＝ 横瀬町の行政区域 ∪ YOKOZE Atlas 正式の横瀬川流域界**（面積 約 61.32 km²）

| 範囲 | 面積 | データ |
|---|---|---|
| 横瀬町の行政区域 | 49.29 km² | 国土数値情報 行政区域データ（N03）2020年 |
| 横瀬川流域界 | 59.94 km² | YOKOZE Atlas 2026 `YOKOZEriverWatershed.geojson`（元：国土数値情報 流域界・非集水域データ W12 1977年） |
| 両者の重なり | 47.91 km² | — |
| **分析対象範囲（和集合）** | **61.32 km²** | `data/YOKOZEatlas2026_morigawa_study-area_v0.1.0_HN.geojson` |

**設定理由**
- 先生の条件「横瀬町とその周辺部」「横瀬の流域に関する地図」を満たすため、町域と横瀬川の流域を合わせた範囲にしました。
- 独自のバッファ（例：川から2km）ではなく、YOKOZE Atlas が正式に整備した流域界を使うことで、他のメンバーの地図（例：[#30 人口マップ](https://github.com/furuhashilab/YOKOZEatlas2026/issues/30)）と同じ範囲で比較できます。
- 流域界は町の北西側で秩父市（山田・大野原の一部）にまたがるため、秩父市側の医療機関も一部含まれます。

> **注意**：流域界は 1977 年の国土数値情報に由来する概略の範囲です（元データのページにも「出典不明・年度不明のデータを含む」と注記されています）。分析対象範囲は医療圏・通院圏・徒歩圏を示すものではありません。また、OSM の横瀬川は荒川との合流点まで描かれているため、流域界より北側（下流側）にも線が伸びています。

---

## 使用データ

| データ | 年度 | 提供元・取得元 | 利用条件 | 本リポジトリ |
|---|---|---|---|---|
| 国土数値情報 医療機関データ（P04）埼玉県 | 2020年度 | 国土交通省 https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-P04-2020.html | オープンデータ（CC BY 4.0）※国土数値情報ダウンロードサイト利用規約 | `raw/medical/` |
| 国土数値情報 行政区域データ（N03）埼玉県 | 2020年（1月1日時点） | 国土交通省 https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2020.html | オープンデータ（同利用規約・PDL1.0） | `raw/boundary/` |
| 横瀬川流域界 | 元データ 1977年 | YOKOZE Atlas 2026 https://github.com/furuhashilab/YOKOZEatlas2026/blob/main/data/morigawa/watershed/YOKOZEriverWatershed.geojson （元：国土数値情報 W12 https://nlftp.mlit.go.jp/ksj/gmlold/datalist/gmlold_KsjTmplt-W12.html ） | **商用利用・再配布の可否は未確認**。YOKOZE Atlas リポジトリは CC0 1.0 と表示していますが、元データ W12 には使用許諾条件の記載がなく、「旧国土情報利用約款準拠版」の規約が適用されます（下記参照） | `raw/watershed/` |
| 横瀬川（河川中心線） | 2026-12-22（JST）取得 | © OpenStreetMap contributors（Overpass API） | ODbL 1.0 | `raw/river/` |
| 医療施設の opening_hours（診療時間） | 2026-12-22（JST）取得 | © OpenStreetMap contributors（Overpass API） | ODbL 1.0 | `raw/osm/` |
| 背景地図 | — | OpenFreeMap / © OpenMapTiles / © OpenStreetMap contributors | 無料・APIキー不要 | （外部読み込み） |

### 流域界（W12）の利用条件の確認結果（2026-12-22 確認）
| 確認したこと | 結果 |
|---|---|
| W12 のデータページ（[gmlold_KsjTmplt-W12](https://nlftp.mlit.go.jp/ksj/gmlold/datalist/gmlold_KsjTmplt-W12.html)） | 旧フォーマットのデータで、「このデータの使用許諾条件」欄の **記載がない**。「出典不明・年度不明のデータを含む」との注記あり |
| 現行の JPGIS2.1 版 | W12 は現行のデータ一覧になく、新しい版（ライセンス表示付き）は **存在しない** |
| [国土数値情報ダウンロードサイト利用規約](https://nlftp.mlit.go.jp/ksj/other/agreement.html) | 利用許諾条件の記載がないデータには「コンテンツ利用規約（旧国土情報利用約款準拠版）」を適用すると規定 |
| [旧国土情報利用約款準拠版](https://nlftp.mlit.go.jp/ksj/other/agreement_02.html) | ライセンスは「商用可」（再配布を含む商用利用可）と「非商用」（非商用のみ・複製物の再配布不可）の2種類だけを定義。**どちらの表示もないデータの扱いは書かれていない**。各データの原著作者の許諾範囲に従うこと、不明な点は事務局に問い合わせることが求められている |
| 代替データ：流域メッシュ（W07） | 使用許諾条件は「非商用」のため代替にならない |
| YOKOZE Atlas 側の表示 | リポジトリ全体が CC0 1.0。ただし CC0 は YOKOZE Atlas が持つ権利の放棄であり、国土交通省や原典資料の権利者の利用条件を変更するものではない |

**結論**：W12 由来の流域界は、規約上「商用利用・再配布が可能」とは **確認できません**（「非商用」と明示されているわけでもない、未確定の状態）。YOKOZE Atlas の基本方針（商用利用可能なオープンデータのみ）と確実に整合させるには、国土数値情報の問い合わせ窓口への確認、または別の流域界データへの置き換えが必要です。

**国土数値情報 河川データ（W05）を使わなかった理由**：W05 のデータページの使用許諾条件は「非商用」で、YOKOZE Atlas の「商用利用可能なオープンデータのみ」という方針と矛盾するため、横瀬川の線は OpenStreetMap（ODbL）から取得しました。なお OSM の横瀬川の形状は、OSM コミュニティが国土数値情報（河川データ 平成18年）から取り込んだもので（`source=KSJ2` タグ）、現在は OSM のデータとして ODbL で提供されています。

---

## データ加工方法
`scripts/convert.py`（Python / GeoPandas）で次の処理を行っています。

1. **RAW データの読み込み**：国土数値情報の ZIP は解凍せず、そのまま中の GeoJSON を読み込み（元ファイルは変更しない）
2. **属性・座標参照系の確認**：P04・N03 は JGD2011 経緯度（EPSG:6668）、流域界は WGS84（CRS84）。実行ログに列名・件数・CRS を出力
3. **横瀬町の抽出**：N03 の行政区域コード `11361`
4. **横瀬川本流の抽出**：OSM の `waterway=river` かつ `name=横瀬川` の 27 本の線をつないで 1 本に（全長 約22.8 km）
5. **投影座標系への変換**：面積・距離を m 単位で計算するため、JGD2011 平面直角座標系 第IX系（EPSG:6677）に変換
6. **分析対象範囲の作成**：横瀬町と横瀬川流域界を結合（和集合 = union）して 1 つのポリゴンに
7. **医療機関の空間抽出**：`intersects`（交差判定）で範囲内の点を抽出。**境界線上の点も含まれます**。結合済みの 1 つのポリゴンで判定するため、町と流域の重なり部分で **二重集計されません**。全属性・座標が完全に同じレコードだけを重複とし、同じ場所にある別の医療機関は削除しません（今回は該当なし）
8. **種類別の分類・集計**：P04 の医療機関分類コード（1 病院／2 一般診療所／3 歯科診療所）。所在市町村は N03 との空間結合で付与（P04 の所在地に市町村名が省略されているため）
9. **診療時間（OSM）の照合**：施設名（法人格を除いて正規化）の一致・包含、施設種別の一致、距離 200m 以内、1対1 の条件をすべて満たすものだけを採用し、ODbL のデータとして `data/YOKOZEatlas2026_ysdi_medical-opening-hours_v0.1.0_HN.json` に **別ファイルで** 出力
10. **GeoJSON 出力**：WGS84（EPSG:4326）、座標は小数6桁（約0.1m）

> **用語メモ**
> - **座標参照系（CRS）**：地球上の位置を数字で表すルール。経緯度（度）では距離・面積が正しく測れないため、計算時は m 単位の「平面直角座標系」に変換します。
> - **和集合（union）**：2つの範囲を足し合わせた範囲。
> - **空間抽出**：「ある範囲の中にある点」を位置で選び出す処理。

### 出力ファイル（`data/`）
| ファイル | 内容 | ライセンス |
|---|---|---|
| `YOKOZEatlas2026_ysdi_medical-facilities_v0.1.0_HN.geojson` | 分析対象範囲内の医療機関（10件） | CC BY 4.0（元：国土数値情報 P04） |
| `YOKOZEatlas2026_ysdi_yokoze-town-boundary_v0.1.0_HN.geojson` | 横瀬町の行政区域 | CC BY 4.0（元：国土数値情報 N03） |
| `YOKOZEatlas2026_morigawa_yokoze-river-watershed_v0.1.0_HN.geojson` | 横瀬川流域界 | 元データの条件に従う（上表） |
| `YOKOZEatlas2026_morigawa_study-area_v0.1.0_HN.geojson` | 分析対象範囲 | 元データ（N03・流域界）の条件に従う |
| `YOKOZEatlas2026_morigawa_yokoze-river_v0.1.0_HN.geojson` | 横瀬川（OSM） | **ODbL 1.0** |
| `YOKOZEatlas2026_ysdi_medical-opening-hours_v0.1.0_HN.json` | OSM から照合できた診療時間 | **ODbL 1.0** |
| `YOKOZEatlas2026_ysdi_medical-osm-match-report_v0.1.0_HN.json` | OSM 照合結果の記録 | ODbL 1.0 |
| `YOKOZEatlas2026_ysdi_medical-facilities-summary_v0.1.0_HN.json` | 件数の集計結果 | CC BY 4.0 |

---

## 分析結果（医療機関数）

| 種類 | 件数 | うち横瀬町内 | うち横瀬町外（流域内・秩父市） |
|---|---:|---:|---:|
| 病院 | **0** | 0 | 0 |
| 一般診療所 | **6** | 4 | 2 |
| 歯科診療所 | **4** | 2 | 2 |
| **合計** | **10** | **6** | **4** |

- 分析対象範囲内に **病院（病床20床以上）はありません**。病院はすべて範囲外の秩父市街地側にあります（最も近いものでも範囲から約700m以上）。
- 医療機関は横瀬川の下流側（町の北西部、秩父市との境界付近）に集中しており、上流の芦ヶ久保方面には医療機関がありません。
- **診療時間を取得できた施設：0 件**。2026年12月22日（JST）取得時点の OpenStreetMap では、範囲周辺の医療施設 10 件（主に秩父市内）に `opening_hours` が登録されておらず、範囲内の 10 施設と照合できた施設もありませんでした。地図上ではすべて「診療時間未登録」と表示されます。

---

## 使用技術
- **MapLibre GL JS** 5.24.2（Web 地図ライブラリ。CDN unpkg から読み込み）
- **OpenFreeMap**（背景地図 Positron スタイル。無料・APIキー不要）
- **Python / GeoPandas / Shapely / pyproj / pyogrio**（データ加工）
- **Overpass API**（OSM データ取得）／**GitHub Actions**（Overpass API からの RAW データ取得を実行）
- **GitHub Pages**（静的ホスティング）

## Web マップの機能
- 医療機関の種類別表示（病院：赤／一般診療所：青／歯科診療所：緑、白い縁取り付きマーカー）
- 表示切替（病院・一般診療所・歯科診療所・横瀬川・横瀬町の行政境界・横瀬川流域境界・分析対象範囲。初期状態はすべて表示）
- 医療機関数の表示（総数・種類別、表示切替に応じた「表示中」の件数）
- ポップアップ（医療機関名・種類・所在地・診療科目・診療時間。病床数・救急告示病院・災害拠点病院はデータがある場合のみ表示）
- 拡大・縮小・移動、初期表示に戻すボタン（⌂）、縮尺
- 凡例（表示切替と一体）、分析対象範囲の定義、注意事項、出典・ライセンス
- スマートフォン対応（下部パネル・開閉ボタン）
- データ読み込み失敗時のエラー表示

---

## ファイル構成
```text
Hackathon_Dec_HimariNonaka/
├── raw/                        … 元データ（変更しない）
│   ├── README.md
│   ├── medical/P04-20_11_GML.zip
│   ├── boundary/N03-20200101_11_GML.zip
│   ├── watershed/YOKOZEriverWatershed.geojson（+ README.md）
│   ├── river/osm_yokoze_river.json（+ FETCHED_AT.txt）
│   └── osm/osm_medical.json（+ FETCHED_AT.txt）
├── data/                       … 加工済みデータ（Web マップが読み込む。命名規則は下記）
│   ├── YOKOZEatlas2026_ysdi_medical-facilities_v0.1.0_HN.geojson
│   ├── YOKOZEatlas2026_ysdi_yokoze-town-boundary_v0.1.0_HN.geojson
│   ├── YOKOZEatlas2026_morigawa_yokoze-river_v0.1.0_HN.geojson
│   ├── YOKOZEatlas2026_morigawa_yokoze-river-watershed_v0.1.0_HN.geojson
│   ├── YOKOZEatlas2026_morigawa_study-area_v0.1.0_HN.geojson
│   ├── YOKOZEatlas2026_ysdi_medical-opening-hours_v0.1.0_HN.json
│   ├── YOKOZEatlas2026_ysdi_medical-osm-match-report_v0.1.0_HN.json
│   └── YOKOZEatlas2026_ysdi_medical-facilities-summary_v0.1.0_HN.json
├── scripts/
│   ├── convert.py              … RAW → GeoJSON 変換
│   └── fetch_osm.py            … OSM（Overpass API）RAW データ取得
├── .github/workflows/fetch-osm.yml … fetch_osm.py を GitHub Actions で実行
├── index.html / style.css / script.js
├── requirements.txt
├── README.md
└── LICENSE                     … CC BY 4.0
```

### ファイル命名規則
`data/` の加工済みデータは、YOKOZE Atlas の命名規則（[Issue #18](https://github.com/furuhashilab/YOKOZEatlas2026/issues/18)）に従っています。

`YOKOZEatlas2026_{分類}_{テーマ}_v{x.x.x}_{作成者イニシャル}.{拡張子}`

- **分類**：医療機関・行政界など汎用的な基盤データは `ysdi`（YOKOZE Spatial Data Infrastructure。#4 で行政界・駐車場などを収録）、横瀬川・流域界・流域に基づく分析範囲は `morigawa`（MORIGAWA 流域マップ）
- **バージョン**：初回公開のため `v0.1.0`。データを更新したらバージョンを上げる
- **作成者イニシャル**：`HN`（Himari Nonaka）
- `raw/` の元データは、出典との対応が分かるよう **ダウンロード時のファイル名のまま** 保存しています（命名規則は加工して整備したデータに適用）。

## データ加工の再実行方法
```bash
pip install -r requirements.txt
```
```bash
python scripts/convert.py
```
OSM のデータを取り直す場合（Overpass API にアクセスできる環境で）：
```bash
python scripts/fetch_osm.py
```
または GitHub の **Actions → Fetch OSM raw data → Run workflow** で実行すると、取得結果が `raw/river/`・`raw/osm/` にコミットされます。その後 `convert.py` を実行してください。

ローカルで地図を確認するには、リポジトリのルートで簡易サーバーを起動し、ブラウザで http://localhost:8000/ を開きます（`index.html` を直接開くとデータを読み込めません）。
```bash
python -m http.server 8000
```

---

## データの制約・注意事項
- 医療機関データは **2020年度時点** の情報です。現在の施設の存在・名称・診療状況を保証するものではありません。
- 診療時間は OSM に登録された情報のみを表示します（現時点では 0 件）。**受診前に必ず医療機関の公式情報を確認してください。**
- 診療科目は国土数値情報の表記（「内」「外」「整」「ﾘﾊ」などの略称）をそのまま表示しています。略称の展開は推測を避けるため行っていません。
- 病床数・救急告示病院・災害拠点病院は病院について整備される属性で、範囲内に病院がないため今回は表示される施設がありません。
- 流域界は 1977 年の資料に基づく概略の範囲です。分析対象範囲は医療圏・通院圏を示すものではありません。
- 国土数値情報 P04 の位置正確度は「実寸25m」程度です。

## 今後の課題
- 2020年度より新しい医療機関データ（厚生労働省「医療情報ネット」のオープンデータ等）への更新と、ライセンスの確認
- OSM への医療機関・診療時間の登録（現地調査と連携）
- 範囲外の最寄り病院（秩父市街地）までの距離・アクセスの分析
- 診療科目の略称の正式名称への対応表（出典のある対応表が得られた場合）
- 横瀬川流域界（W12）の商用利用・再配布の可否の確認（国土数値情報の問い合わせ窓口）、または利用条件が明確な流域界データへの置き換え

---

## 出典・ライセンス
- **本リポジトリの自作部分**（Web マップのコード、加工スクリプト、README、国土数値情報から作成した加工データ）は **[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja)** です（`LICENSE`）。
  - クレジット例：Himari Nonaka「横瀬川周辺 医療機関マップ」（YOKOZE Atlas 2026）CC BY 4.0
- **外部データにはそれぞれの利用条件が適用されます。**
  - 「国土数値情報（医療機関データ）」（国土交通省）https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-P04-2020.html をもとに作成・加工
  - 「国土数値情報（行政区域データ）」（国土交通省）https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2020.html をもとに作成・加工
  - 「国土数値情報（流域界・非集水域データ）」（国土交通省）https://nlftp.mlit.go.jp/ksj/gmlold/datalist/gmlold_KsjTmplt-W12.html をもとに YOKOZE Atlas 2026 が作成したデータを使用（元データの利用条件が優先。商用利用・再配布の可否は未確認）
  - © OpenStreetMap contributors — `raw/river/`、`raw/osm/`、`data/YOKOZEatlas2026_morigawa_yokoze-river_v0.1.0_HN.geojson`、`data/YOKOZEatlas2026_ysdi_medical-opening-hours_v0.1.0_HN.json`、`data/YOKOZEatlas2026_ysdi_medical-osm-match-report_v0.1.0_HN.json` は **Open Database License (ODbL) 1.0** https://www.openstreetmap.org/copyright
  - 背景地図：OpenFreeMap https://openfreemap.org / © OpenMapTiles / © OpenStreetMap contributors
- 加工したデータを国が作成したかのように公表・利用することはできません（国土数値情報ダウンロードサイト利用規約）。
