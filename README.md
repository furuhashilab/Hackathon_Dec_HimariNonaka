# 横瀬川周辺 医療機関マップ
**YOKOZE Atlas 2026 | Medical Facilities**

埼玉県秩父郡横瀬町と横瀬川周辺（川から2km以内）にある医療機関（病院・一般診療所・歯科診療所）の分布を、国土数値情報の医療機関データから可視化した Web マップです。

- 公開サイト：https://furuhashilab.github.io/Hackathon_Dec_HimariNonaka/
- リポジトリ：https://github.com/furuhashilab/Hackathon_Dec_HimariNonaka
- 12月 YOKOZE Atlas ハッカソン by MORIGAWA（ソロハッカソン）成果物

---

## 制作背景
横瀬町は人口約7,500人の中山間地域の町です。地域で暮らす人や、町で活動する企業・大学・個人にとって「どこに、どんな医療機関があるか」は基本的で重要な情報ですが、一般的な地図サービス（Google マップ等）の情報は再配布や二次利用ができません。そこで、商用利用も可能なオープンデータだけで、横瀬川周辺の医療機関を誰でもブラウザで確認できる地図をつくりました。

## 制作目的
- 横瀬町と横瀬川周辺における医療機関の **分布** と **種類別の件数** を見える化する
- 施設名・所在地・診療科目などの基本情報を、地図上で確認できるようにする
- RAW データ → 加工スクリプト → Web マップ までを公開し、毎年のデータ更新に再利用できるようにする

## YOKOZE Atlas 2026 との関係
[YOKOZE Atlas 2026](https://github.com/furuhashilab/YOKOZEatlas2026) は、横瀬町のオープンな汎用デジタル地図帳プロジェクトです。本マップは次のルールに沿って作成しました。

| YOKOZE Atlas のルール | 本マップでの対応 |
|---|---|
| 商用利用可能なオープンデータのみを収集・再配布（[基本方針 #16](https://github.com/furuhashilab/YOKOZEatlas2026/issues/16)） | 国土数値情報 P04・N03（オープンデータ）と OpenStreetMap（ODbL）のみを使用。「非商用」の河川データ（W05）と、利用条件を確認できない流域界データ（W12 由来）は使用していません |
| Web ブラウザのみで閲覧・利用 | GitHub Pages の静的サイト（サーバー・APIキー不要） |
| ベクタは原則 GeoJSON（50MB未満） | 出力は GeoJSON（全ファイル合計 約0.2MB） |
| 横瀬の流域に関する地図（MORIGAWA 流域 Maps [#3](https://github.com/furuhashilab/YOKOZEatlas2026/issues/3)） | 横瀬川本流と、その周辺 2km を分析対象に設定 |
| ファイル命名規則（[#18](https://github.com/furuhashilab/YOKOZEatlas2026/issues/18)） | `data/` の加工データに適用（下記「ファイル命名規則」） |

---

## 対象地域とその設定理由
**分析対象範囲 ＝ 横瀬町の行政区域全域 ∪ 横瀬川本流から直線距離 2km 以内**（面積 約 94.03 km²）

| 範囲 | 面積 | データ |
|---|---|---|
| 横瀬町の行政区域 | 49.29 km² | 国土数値情報 行政区域データ（N03）2020年 |
| 横瀬川本流の 2km バッファ | 83.25 km² | OpenStreetMap の横瀬川（全長 約22.8 km）から生成 |
| 両者の重なり | 38.51 km² | — |
| **分析対象範囲（和集合）** | **94.03 km²** | `data/YOKOZEatlas2026_morigawa_study-area_v0.2.0_HN.geojson` |

**設定理由**
- 先生の条件「横瀬町とその周辺部」「横瀬の流域に関する地図」に合わせ、町全域に加えて、町を流れる横瀬川の周辺を対象にしました。
- 範囲の作成には、商用利用・再配布が可能なデータ（N03 と OSM）だけを使っています。
- OSM の横瀬川は秩父市街地側の下流端まで描かれているため、2km バッファは秩父市の中心部の一部も含みます。

> **重要**：2km バッファは、今回 **独自に設定した河川周辺の分析対象範囲** です。厳密な水文学上の流域（雨水が川に集まる範囲）ではなく、医療圏・通院圏・徒歩圏を示すものでもありません。

---

## 使用データ

| データ | 年度・取得日 | 提供元・取得元 | 利用条件 | 本リポジトリ |
|---|---|---|---|---|
| 国土数値情報 医療機関データ（P04）埼玉県 | 2020年度 | 国土交通省 https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-P04-2020.html | オープンデータ（CC BY 4.0）※国土数値情報ダウンロードサイト利用規約 | `raw/medical/` |
| 国土数値情報 行政区域データ（N03）埼玉県 | 2020年（1月1日時点） | 国土交通省 https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2020.html | オープンデータ（同利用規約・PDL1.0） | `raw/boundary/` |
| 横瀬川（河川中心線） | 2026-12-22（JST）取得 | © OpenStreetMap contributors（Overpass API） | ODbL 1.0 | `raw/river/` |
| 医療施設の opening_hours（診療時間） | 2026-12-22（JST）取得 | © OpenStreetMap contributors（Overpass API） | ODbL 1.0 | `raw/osm/` |
| 古橋研究室ANNEX の位置 | 2026-12-22（JST）取得 | 住所（埼玉県秩父郡横瀬町横瀬1180-4）は研究室提供。座標は国土地理院 アドレス検索API（https://msearch.gsi.go.jp/address-search/AddressSearch）で取得 | 住所は事実情報。検索結果は「横瀬1180番地」の代表点 | `raw/annex/` |
| 背景地図 | — | OpenFreeMap / © OpenMapTiles / © OpenStreetMap contributors | 無料・APIキー不要 | （外部読み込み） |
| 地形の陰影（標高タイル） | — | [Mapterhorn](https://mapterhorn.com/attribution)（横瀬周辺の元データ：国土地理院「基盤地図情報（数値標高モデル）」。ほかに Copernicus GLO-30 など） | 元データは国土地理院コンテンツ利用規約などで、商用利用可。Mapterhorn は商用・非商用での利用を認めています（[FAQ](https://mapterhorn.com/faq/)）。無料・APIキー不要 | （外部読み込み） |

### 使用しなかったデータ
- **国土数値情報 河川データ（W05）**：データページの使用許諾条件が「非商用」のため、YOKOZE Atlas の方針に合いません。横瀬川の線は OpenStreetMap（ODbL）から取得しました。なお OSM の横瀬川の形状は、OSM コミュニティが国土数値情報（河川データ 平成18年）から取り込んだもので（`source=KSJ2` タグ）、現在は OSM のデータとして ODbL で提供されています。
- **横瀬川流域界（YOKOZE Atlas 2026 `YOKOZEriverWatershed.geojson`、元：国土数値情報 流域界・非集水域データ W12 1977年）**：W12 のデータページには使用許諾条件の記載がありません。適用される「旧国土情報利用約款準拠版」の規約が定めているのは「商用可」と「非商用」だけで、どちらの表示もない W12 について商用利用・再配布が可能とは確認できませんでした（2026-12-22 確認）。YOKOZE Atlas 側の CC0 表示は元データの利用条件を変えるものではないため、v0.2.0 から使用をやめ、RAW データ・加工データともにリポジトリの現行ファイルから削除しました。流域メッシュ（W07）も「非商用」のため代替にしていません。

---

## データ加工方法
`scripts/convert.py`（Python / GeoPandas）で次の処理を行っています。

1. **RAW データの読み込み**：国土数値情報の ZIP は解凍せず、そのまま中の GeoJSON を読み込み（元ファイルは変更しない）
2. **属性・座標参照系の確認**：P04・N03 は JGD2011 経緯度（EPSG:6668）、OSM は WGS84 経緯度。実行ログに列名・件数・CRS を出力
3. **横瀬町の抽出**：N03 の行政区域コード `11361`
4. **横瀬川本流の抽出**：OSM の `waterway=river` かつ `name=横瀬川` の 27 本の線をつないで 1 本に（全長 約22.8 km）。支流は名前が異なるため含まれません
5. **投影座標系への変換**：距離・面積を m 単位で正しく計算するため、JGD2011 平面直角座標系 第IX系（EPSG:6677）に変換
6. **2km バッファの生成**：横瀬川本流から直線距離 2,000 m 以内の範囲を作成
7. **分析対象範囲の作成**：横瀬町の行政区域と 2km バッファを結合（和集合 = union）して 1 つのポリゴンに
8. **医療機関の空間抽出**：`intersects`（交差判定）で範囲内の点を抽出。**境界線上の点も含まれます**。結合済みの 1 つのポリゴンで判定するため、町とバッファの重なり部分で **二重集計されません**。全属性・座標が完全に同じレコードだけを重複とし、同じ場所にある別の医療機関は削除しません（今回は該当なし）
9. **種類別の分類・集計**：P04 の医療機関分類コード（1 病院／2 一般診療所／3 歯科診療所）。所在市町村は N03 との空間結合で付与（P04 の所在地に市町村名が省略されているものがあるため）
10. **診療時間（OSM）の照合**：施設名（法人格を除いて正規化）の一致・包含、施設種別の一致、距離 200m 以内、1対1 の条件をすべて満たすものだけを採用し、`data/YOKOZEatlas2026_ysdi_medical-opening-hours_v0.2.0_HN.json` に **別ファイルで** 出力
11. **GeoJSON 出力**：WGS84（EPSG:4326）、座標は小数6桁（約0.1m）。各 GeoJSON の先頭に `license`・`attribution` を記載

> **用語メモ**
> - **座標参照系（CRS）**：地球上の位置を数字で表すルール。経緯度（度）では距離・面積が正しく測れないため、計算時は m 単位の「平面直角座標系」に変換します。
> - **バッファ**：線や点から一定の距離以内の範囲を表すポリゴン。
> - **和集合（union）**：2つの範囲を足し合わせた範囲。
> - **空間抽出**：「ある範囲の中にある点」を位置で選び出す処理。

### 出力ファイル（`data/`）とライセンス
| ファイル | 内容 | ライセンス |
|---|---|---|
| `YOKOZEatlas2026_ysdi_medical-facilities_v0.2.0_HN.geojson` | 分析対象範囲内の医療機関（74件） | **ODbL 1.0**（属性・位置は国土数値情報 P04。OSM 由来の範囲で抽出したため） |
| `YOKOZEatlas2026_ysdi_medical-facilities-summary_v0.2.0_HN.json` | 件数・面積の集計結果 | **ODbL 1.0** |
| `YOKOZEatlas2026_morigawa_study-area_v0.2.0_HN.geojson` | 分析対象範囲（町域 ∪ 2km バッファ） | **ODbL 1.0** |
| `YOKOZEatlas2026_morigawa_yokoze-river_v0.2.0_HN.geojson` | 横瀬川（OSM） | **ODbL 1.0** |
| `YOKOZEatlas2026_ysdi_medical-opening-hours_v0.2.0_HN.json` | OSM から照合できた診療時間（今回 0 件） | **ODbL 1.0** |
| `YOKOZEatlas2026_ysdi_medical-osm-match-report_v0.2.0_HN.json` | OSM 照合結果の記録（2 件照合、診療時間の登録なし） | **ODbL 1.0** |
| `YOKOZEatlas2026_ysdi_yokoze-town-boundary_v0.2.0_HN.geojson` | 横瀬町の行政区域 | CC BY 4.0（元：国土数値情報 N03） |
| `YOKOZEatlas2026_ysdi_furuhashi-lab-annex_v0.2.0_HN.geojson` | 古橋研究室ANNEX の位置と、種類別の最寄り医療機関までの直線距離 | CC BY 4.0（最寄り施設は国土数値情報 P04 の埼玉県全体から算出。OSM は使っていない） |

**ODbL の遵守について**：OSM のデータを使って作成・抽出したデータベースは、ODbL の「派生データベース」として扱い、同じ ODbL 1.0 で公開しています（このリポジトリで誰でもダウンロード可能）。医療機関データの中身は国土数値情報 P04 ですが、OSM 由来の分析対象範囲で抽出しているため、慎重な解釈として ODbL を適用しています（P04 の利用条件は加工物のライセンス選択を制限しません）。利用する際は「© OpenStreetMap contributors」と国土数値情報の出典を併記してください。Web マップの画面上にも OSM のクレジットを表示しています。

---

## 分析結果（医療機関数）

| 種類 | 件数 | うち横瀬町内 | うち横瀬町外（秩父市、横瀬川から2km以内） |
|---|---:|---:|---:|
| 病院 | **2** | 0 | 2 |
| 一般診療所 | **46** | 4 | 42 |
| 歯科診療所 | **26** | 2 | 24 |
| **合計** | **74** | **6** | **68** |

- 分析対象範囲の面積は **約 94.03 km²**（横瀬町 49.29 km² ＋ 町外の 2km バッファ部分）です。
- **横瀬町内の医療機関は 6 件**（一般診療所 4・歯科診療所 2）で、病院はありません。町内の施設は北西部（秩父市との境界付近）に集まっていて、上流の芦ヶ久保方面にはありません。
- 範囲内の **病院 2 件はどちらも秩父市** にあります：秩父市立病院（165床・救急告示病院）、秩父生協病院（75床）。
- 医療機関の約9割（68 件）は、横瀬川の下流側で 2km バッファに入る **秩父市の市街地** にあります。
- **古橋研究室ANNEX（横瀬町横瀬1180-4）から最寄りの医療機関**（直線距離。道のりではありません）：
  - 歯科診療所：（医）ノア新井歯科クリニック 約 952 m
  - 一般診療所：ヨコゼ診療所 約 1.3 km
  - 病院：本強矢整形外科病院 約 3.0 km（秩父市。分析対象範囲の外ですが、埼玉県全体の P04 から探したため表示しています）
- **診療時間を取得できた施設：0 件**。OSM の医療施設（12 件）のうち、範囲内の医療機関と照合できたのは 2 件（秩父市立病院・秩父生協病院）でしたが、どちらにも `opening_hours` は登録されていませんでした。地図上ではすべて「診療時間未登録」と表示されます。

## 使用技術
- **MapLibre GL JS** 5.24.2（Web 地図ライブラリ。CDN unpkg から読み込み）
- **OpenFreeMap**（背景地図 Positron スタイル。無料・APIキー不要）
- **Mapterhorn**（標高タイル。MapLibre の hillshade（陰影）レイヤーで地形を表示。YOKOZE Atlas 共通プロンプト [#7](https://github.com/furuhashilab/YOKOZEatlas2026/issues/7) の標高データ）
- **Python / GeoPandas / Shapely / pyproj / pyogrio**（データ加工）
- **Overpass API**（OSM データ取得）／**GitHub Actions**（Overpass API からの RAW データ取得を実行）
- **GitHub Pages**（静的ホスティング）

## Web マップの機能
- 医療機関の種類別表示（病院：赤／一般診療所：青／歯科診療所：緑、白い縁取り付きマーカー）
- 表示切替（病院・一般診療所・歯科診療所・横瀬川・横瀬町の行政境界・分析対象範囲・地形の陰影・古橋研究室ANNEX。初期状態はすべて表示）
- 地形の陰影（山の起伏を影で表現。背景地図の道路・地名より下に重ねて表示）
- 古橋研究室ANNEX の表示（深緑の丸に黄色い星のマーカーと名前ラベル。クリックで住所と最寄りの病院・一般診療所・歯科診療所までの直線距離を表示。「ANNEX の場所へ移動」ボタンで拡大表示）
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
│   ├── river/osm_yokoze_river.json（+ FETCHED_AT.txt）
│   ├── osm/osm_medical.json（+ FETCHED_AT.txt）
│   └── annex/gsi_address_search_annex.json … 古橋研究室ANNEX の住所検索結果
├── data/                       … 加工済みデータ（Web マップが読み込む。命名規則は下記）
│   ├── YOKOZEatlas2026_ysdi_medical-facilities_v0.2.0_HN.geojson
│   ├── YOKOZEatlas2026_ysdi_yokoze-town-boundary_v0.2.0_HN.geojson
│   ├── YOKOZEatlas2026_morigawa_yokoze-river_v0.2.0_HN.geojson
│   ├── YOKOZEatlas2026_morigawa_study-area_v0.2.0_HN.geojson
│   ├── YOKOZEatlas2026_ysdi_medical-opening-hours_v0.2.0_HN.json
│   ├── YOKOZEatlas2026_ysdi_medical-osm-match-report_v0.2.0_HN.json
│   └── YOKOZEatlas2026_ysdi_medical-facilities-summary_v0.2.0_HN.json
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

- **分類**：医療機関・行政界など汎用的な基盤データは `ysdi`（YOKOZE Spatial Data Infrastructure。#4 で行政界・駐車場などを収録）、横瀬川と横瀬川に基づく分析対象範囲は `morigawa`（MORIGAWA 流域マップ）
- **バージョン**：`v0.2.0`（v0.1.0 は流域界を使った旧版。分析対象範囲を変更したため全ファイルを v0.2.0 に更新）。データを更新したらバージョンを上げる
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
- 病床数・救急告示病院・災害拠点病院は病院について整備される属性で、病院（2件）のポップアップにだけ表示されます。
- 2km バッファは独自に設定した河川周辺の範囲で、水文学上の流域・医療圏・通院圏・徒歩圏ではありません。
- 横瀬川の線（OSM）は国土数値情報 平成18年の河川データを元に作られたもので、実際の流路と細部が異なる場合があります。
- 国土数値情報 P04 の位置正確度は「実寸25m」程度です。

## 今後の課題
- 2020年度より新しい医療機関データ（厚生労働省「医療情報ネット」のオープンデータ等）への更新と、ライセンスの確認
- OSM への医療機関・診療時間の登録（現地調査と連携）
- 横瀬町内の各地区から病院（秩父市街地）までの距離・アクセスの分析
- 診療科目の略称の正式名称への対応表（出典のある対応表が得られた場合）
- 商用利用可能な流域界データ（例：オープンな標高データから流域を算出）が得られた場合の、流域単位での再分析

---

## 出典・ライセンス
- **本リポジトリの自作部分**（Web マップのコード、加工スクリプト、README）と、国土数値情報だけから作成した加工データ（横瀬町の行政区域）は **[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja)** です（`LICENSE`）。
  - クレジット例：Himari Nonaka「横瀬川周辺 医療機関マップ」（YOKOZE Atlas 2026）CC BY 4.0
- **OSM 由来の加工データは ODbL 1.0 です**：`raw/river/`、`raw/osm/`、および `data/` のうち上表で ODbL としたファイル。© OpenStreetMap contributors https://www.openstreetmap.org/copyright ／ ODbL 1.0 https://opendatacommons.org/licenses/odbl/1-0/
- **外部データにはそれぞれの利用条件が適用されます。**
  - 「国土数値情報（医療機関データ）」（国土交通省）https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-P04-2020.html をもとに作成・加工
  - 「国土数値情報（行政区域データ）」（国土交通省）https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2020.html をもとに作成・加工
  - 背景地図：OpenFreeMap https://openfreemap.org / © OpenMapTiles / © OpenStreetMap contributors
  - 古橋研究室ANNEX の位置：国土地理院 アドレス検索API で住所から算出（番地の代表点）
  - 地形の陰影：© Mapterhorn https://mapterhorn.com/attribution （標高：国土地理院 基盤地図情報（数値標高モデル）ほか）
- 加工したデータを国が作成したかのように公表・利用することはできません（国土数値情報ダウンロードサイト利用規約）。
