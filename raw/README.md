# raw/ — 元データ（変更しないこと）

| フォルダ | ファイル | 内容 | 出典 | 利用条件 |
|---|---|---|---|---|
| medical/ | P04-20_11_GML.zip | 国土数値情報 医療機関データ 2020年度 埼玉県（ダウンロードしたZIPそのまま） | 国土交通省 https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-P04-2020.html | オープンデータ（CC BY 4.0）／国土数値情報ダウンロードサイト利用規約 |
| boundary/ | N03-20200101_11_GML.zip | 国土数値情報 行政区域データ 2020年（令和2年1月1日）埼玉県（ZIPそのまま） | 国土交通省 https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2020.html | オープンデータ／国土数値情報ダウンロードサイト利用規約 |
| watershed/ | YOKOZEriverWatershed.geojson | YOKOZE Atlas 2026 正式の横瀬川流域界（コピー。詳細は watershed/README.md） | YOKOZE Atlas 2026（元：国土数値情報 W12 1977） | 商用利用・再配布の可否は未確認（元データ W12 に使用許諾条件の記載なし。watershed/README.md 参照） |
| river/ | osm_yokoze_river.json | OpenStreetMap の横瀬川（waterway=river）Overpass API 応答そのまま | © OpenStreetMap contributors | ODbL 1.0 |
| osm/ | osm_medical.json | OpenStreetMap の医療施設（opening_hours 等）Overpass API 応答そのまま | © OpenStreetMap contributors | ODbL 1.0 |

- 国土数値情報の ZIP は国土数値情報ダウンロードサイトから取得したファイルを無加工で保存しています（SHA-256 は README.md を参照）。
- OSM データは `scripts/fetch_osm.py`（GitHub Actions `.github/workflows/fetch-osm.yml` からも実行可）で取得し、取得日時を `FETCHED_AT.txt` に記録しています。
- 国土数値情報 河川データ（W05）は使用許諾条件が「非商用」で、YOKOZE Atlas の「商用利用可能なオープンデータのみ」という方針に合わないため、本リポジトリには含めていません。
