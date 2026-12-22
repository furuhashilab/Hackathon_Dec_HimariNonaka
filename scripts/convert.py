"""横瀬川周辺 医療機関マップ：RAW データ -> Webマップ用 GeoJSON 変換スクリプト

処理の流れ
  1. RAW データの読み込み（raw/ 以下。元ファイルは変更しない）
  2. 属性・座標参照系の確認（ログに出力）
  3. 横瀬町の行政区域を抽出（N03, 行政区域コード 11361）
  4. 横瀬川本流を抽出（OpenStreetMap, waterway=river & name=横瀬川）
  5. メートル単位の投影座標系（JGD2011 平面直角座標系 第IX系 EPSG:6677）に変換
  6. 横瀬川本流から 2km のバッファを生成し、分析対象範囲 = 横瀬町の行政区域 ∪ 横瀬川2kmバッファ
     （2kmバッファは独自に設定した河川周辺の範囲で、水文学上の流域・医療圏・徒歩圏ではない）
  7. 分析対象範囲に含まれる医療機関を空間抽出（境界線上も含む・二重集計なし）
  8. 医療機関を種類別（病院・一般診療所・歯科診療所）に分類・集計
  9. OpenStreetMap の opening_hours を、確実に照合できた施設だけ別ファイルに出力
 10. Webマップ用 GeoJSON（WGS84 / EPSG:4326）として data/ に出力

使い方（リポジトリのルートで実行）:
    pip install -r requirements.txt
    python scripts/fetch_osm.py   # OSM の RAW データを取り直す場合のみ
    python scripts/convert.py
"""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.geometry import LineString, mapping
from shapely.ops import linemerge, unary_union

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw"
OUT = ROOT / "data"

GEO_CRS = "EPSG:6668"  # JGD2011 地理座標系（国土数値情報の原データ）
METRIC_CRS = "EPSG:6677"  # JGD2011 平面直角座標系 第IX系（埼玉県を含む。単位 m）
WEB_CRS = "EPSG:4326"  # WGS84（GeoJSON 出力）

YOKOZE_CODE = "11361"  # 全国地方公共団体コード：埼玉県秩父郡横瀬町

P04_ZIP = RAW / "medical/P04-20_11_GML.zip"
N03_ZIP = RAW / "boundary/N03-20200101_11_GML.zip"
OSM_RIVER = RAW / "river/osm_yokoze_river.json"
OSM_MEDICAL = RAW / "osm/osm_medical.json"
ANNEX_RAW = RAW / "annex/gsi_address_search_annex.json"

# 出力ファイル名：YOKOZE Atlas 命名規則（Issue #18）
#   YOKOZEatlas2026_{分類}_{テーマ}_v{x.x.x}_{作成者イニシャル}.{拡張子}
VERSION = "v0.2.0"  # v0.2.0: 分析対象範囲を「横瀬町 ∪ 横瀬川2kmバッファ」に変更
AUTHOR = "HN"  # Himari Nonaka


def out_name(category: str, theme: str, ext: str) -> str:
    return f"YOKOZEatlas2026_{category}_{theme}_{VERSION}_{AUTHOR}.{ext}"


OUT_MEDICAL = out_name("ysdi", "medical-facilities", "geojson")
OUT_BOUNDARY = out_name("ysdi", "yokoze-town-boundary", "geojson")
OUT_RIVER = out_name("morigawa", "yokoze-river", "geojson")
OUT_STUDY = out_name("morigawa", "study-area", "geojson")
OUT_SUMMARY = out_name("ysdi", "medical-facilities-summary", "json")
OUT_HOURS = out_name("ysdi", "medical-opening-hours", "json")
OUT_MATCH = out_name("ysdi", "medical-osm-match-report", "json")
OUT_ANNEX = out_name("ysdi", "furuhashi-lab-annex", "geojson")

BUFFER_M = 2000  # 横瀬川本流からの直線距離（m）

ODBL_META = {
    "license": "ODbL-1.0",
    "license_url": "https://opendatacommons.org/licenses/odbl/1-0/",
    "attribution": "© OpenStreetMap contributors",
}

TYPE_LABEL = {1: "病院", 2: "一般診療所", 3: "歯科診療所"}
TYPE_KEY = {1: "hospital", 2: "clinic", 3: "dental"}
ESTABLISHER = {
    1: "国",
    2: "公的医療機関",
    3: "社会保険関係団体",
    4: "医療法人",
    5: "個人",
    6: "その他",
}  # 9 = 分類対象外（診療所・歯科診療所など）は表示しない
DISASTER = {1: "基幹災害拠点病院", 2: "地域災害拠点病院"}

# OSM 照合の条件
MATCH_MAX_DIST_M = 200


def log(*args) -> None:
    print(*args, flush=True)


def vsizip(zip_path: Path, inner: str) -> str:
    return f"/vsizip/{zip_path.as_posix()}/{inner}"


def round_coords(geojson: dict, ndigits: int = 6) -> dict:
    """ファイルサイズ削減のため座標を小数6桁（約0.1m）に丸める。"""

    def _r(c):
        if isinstance(c, (list, tuple)) and c and isinstance(c[0], (int, float)):
            return [round(v, ndigits) for v in c]
        return [_r(x) for x in c]

    for f in geojson["features"]:
        if f.get("geometry"):
            f["geometry"]["coordinates"] = _r(f["geometry"]["coordinates"])
    return geojson


def write_geojson(gdf: gpd.GeoDataFrame, name: str, meta: dict | None = None) -> None:
    gj = json.loads(gdf.to_crs(WEB_CRS).to_json(drop_id=True, ensure_ascii=False))
    gj = round_coords(gj)
    if meta:
        # GeoJSON のトップレベルにライセンス・出典情報を付与（RFC 7946 の foreign members）
        gj = {"type": gj["type"], **meta, "features": gj["features"]}
    path = OUT / name
    path.write_text(json.dumps(gj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    log(f"  -> {path.relative_to(ROOT)} ({len(gj['features'])} features, {path.stat().st_size/1024:.1f} KB)")


# ---------------------------------------------------------------- 1-3. 行政区域
def load_n03() -> gpd.GeoDataFrame:
    n03 = gpd.read_file(vsizip(N03_ZIP, "N03-20_11_200101.geojson"))
    log(f"[N03] {len(n03)} features, CRS={n03.crs}, columns={list(n03.columns)}")
    if n03.crs is None:
        n03 = n03.set_crs(GEO_CRS)
    return n03[["N03_001", "N03_003", "N03_004", "N03_007", "geometry"]]


def load_town(n03: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    town = n03[n03["N03_007"] == YOKOZE_CODE]
    if town.empty:
        raise SystemExit("横瀬町（11361）が N03 に見つかりません")
    town = town.to_crs(METRIC_CRS)
    geom = unary_union(town.geometry.make_valid())
    log(f"[N03] 横瀬町 polygon parts={len(town)}, area={geom.area/1e6:.2f} km2")
    return gpd.GeoDataFrame(
        {
            "name": ["横瀬町"],
            "pref": ["埼玉県"],
            "county": ["秩父郡"],
            "code": [YOKOZE_CODE],
            "source": ["国土数値情報 行政区域データ（N03）2020年（令和2年1月1日時点）"],
        },
        geometry=[geom],
        crs=METRIC_CRS,
    )


# ---------------------------------------------------------------- 4. 横瀬川
def load_river() -> gpd.GeoDataFrame:
    raw = json.loads(OSM_RIVER.read_text(encoding="utf-8"))
    lines, ids = [], []
    for el in raw["elements"]:
        tags = el.get("tags", {})
        if el["type"] != "way" or tags.get("waterway") != "river" or tags.get("name") != "横瀬川":
            continue
        coords = [(p["lon"], p["lat"]) for p in el.get("geometry", [])]
        if len(coords) >= 2:
            lines.append(LineString(coords))
            ids.append(el["id"])
    if not lines:
        raise SystemExit("OSM に横瀬川（waterway=river）が見つかりません")
    merged = linemerge(unary_union(lines))
    gdf = gpd.GeoDataFrame(
        {
            "name": ["横瀬川"],
            "osm_way_ids": [",".join(map(str, sorted(ids)))],
            "source": ["© OpenStreetMap contributors (ODbL 1.0)"],
            "osm_timestamp": [raw.get("osm3s", {}).get("timestamp_osm_base", "")],
        },
        geometry=[merged],
        crs=WEB_CRS,
    ).to_crs(METRIC_CRS)
    log(f"[OSM river] {len(ids)} ways, total length={gdf.length.iloc[0]/1000:.2f} km")
    return gdf


# ---------------------------------------------------------------- 医療機関
def load_medical() -> gpd.GeoDataFrame:
    p04 = gpd.read_file(vsizip(P04_ZIP, "P04-20_11_GML/P04-20_11.geojson"))
    log(f"[P04] {len(p04)} features, CRS={p04.crs}, columns={list(p04.columns)}")
    if p04.crs is None:
        p04 = p04.set_crs(GEO_CRS)
    p04 = p04.reset_index(drop=True)
    # 元データの行番号を ID にする（元データを変更しない限り再実行しても同じ ID）
    p04["id"] = [f"P04-20_11-{i:05d}" for i in range(len(p04))]
    log("[P04] 医療機関分類 内訳:", p04["P04_001"].value_counts().sort_index().to_dict())
    return p04.to_crs(METRIC_CRS)


def clean(v):
    if v is None:
        return None
    if isinstance(v, float) and pd.isna(v):
        return None
    s = str(v).strip()
    return s or None


def build_medical(p04: gpd.GeoDataFrame, area_geom, town_geom, n03: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    # 境界線上の点も含めるため intersects を使用（within だと境界上が除外される）
    # 結合済み（dissolve 済み）の1つのポリゴンで判定するため、町域とバッファの重複部分でも二重集計されない
    sel = p04[p04.geometry.intersects(area_geom)].copy()
    log(f"[P04] 分析対象範囲内: {len(sel)} 件")

    # 完全に同一のレコード（全属性・座標が同じ）のみを重複とみなす。
    # 同一地点の別医療機関（名称が異なる）は削除しない。
    key_cols = [c for c in sel.columns if c.startswith("P04_")]
    sel["_wkt"] = sel.geometry.to_wkt()
    dup = sel.duplicated(subset=key_cols + ["_wkt"], keep="first")
    if dup.any():
        log(f"[P04] 完全重複レコードを {int(dup.sum())} 件除外")
    sel = sel[~dup].drop(columns="_wkt")
    same_xy = sel.geometry.to_wkt().duplicated(keep=False)
    if same_xy.any():
        log(f"[P04] 同一座標に複数の医療機関: {int(same_xy.sum())} 件（別施設として保持）")

    # P04 の所在地には市町村名が省略されているものがあるため、N03 との空間結合で所在市町村を付与
    muni = gpd.sjoin(sel[["geometry"]], n03.to_crs(METRIC_CRS), how="left", predicate="intersects")
    muni = muni[~muni.index.duplicated(keep="first")]
    sel["municipality"] = (muni["N03_003"].fillna("") + muni["N03_004"].fillna("")).reindex(sel.index)

    rows = []
    for _, r in sel.iterrows():
        code = int(r["P04_001"])
        subjects = " ".join(filter(None, [clean(r["P04_004"]), clean(r["P04_005"]), clean(r["P04_006"])]))
        beds = int(r["P04_008"]) if pd.notna(r["P04_008"]) else None
        est = int(r["P04_007"]) if pd.notna(r["P04_007"]) else None
        emer = int(r["P04_009"]) if pd.notna(r["P04_009"]) else None
        dis = int(r["P04_010"]) if pd.notna(r["P04_010"]) else None
        rows.append(
            {
                "id": r["id"],
                "name": clean(r["P04_002"]),
                "type_code": code,
                "type": TYPE_KEY.get(code, "other"),
                "type_label": TYPE_LABEL.get(code, "その他"),
                "address": clean(r["P04_003"]),
                "municipality": clean(r["municipality"]),
                "subjects": subjects or None,
                # 病床数：0 は「病床なし/記載なし」とみなし、1以上のときだけ表示
                "beds": beds if beds and beds > 0 else None,
                "establisher": ESTABLISHER.get(est),
                # 救急告示・災害拠点は病院について元データに値があるときだけ表示
                "emergency": "救急告示病院" if emer == 1 else ("指定なし" if code == 1 and emer == 9 else None),
                "disaster": DISASTER.get(dis) if dis in DISASTER else ("指定なし" if code == 1 and dis == 9 else None),
                "in_town": bool(r.geometry.intersects(town_geom)),
                "geometry": r.geometry,
            }
        )
    out = gpd.GeoDataFrame(rows, geometry="geometry", crs=METRIC_CRS)
    order = {"hospital": 0, "clinic": 1, "dental": 2}
    out = out.sort_values(by=["type", "id"], key=lambda s: s.map(order) if s.name == "type" else s)
    return out.reset_index(drop=True)


# ---------------------------------------------------------------- 古橋研究室ANNEX
def build_annex(p04: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """住所を国土地理院アドレス検索APIで座標化した結果（raw）から地点を作り、
    種別ごとに最も近い医療機関（国土数値情報 P04 全体から）までの直線距離を付ける。"""
    raw = json.loads(ANNEX_RAW.read_text(encoding="utf-8"))
    feat = raw["response"][0]
    lon, lat = feat["geometry"]["coordinates"]
    pt = gpd.GeoSeries.from_xy([lon], [lat], crs=GEO_CRS).to_crs(METRIC_CRS).iloc[0]
    props = {
        "name": raw["name"],
        "address": raw["address"],
        "geocoded_as": feat["properties"]["title"],
        "precision": "番地の代表点（枝番「-4」までは特定していないため、実際の建物位置と多少ずれることがあります）",
        "geocoder": "国土地理院 アドレス検索API",
    }
    for code, key in TYPE_KEY.items():
        sub = p04[p04["P04_001"] == code]
        dist = sub.geometry.distance(pt)
        i = dist.idxmin()
        props[f"nearest_{key}_name"] = clean(sub.loc[i, "P04_002"])
        props[f"nearest_{key}_m"] = int(round(dist.loc[i]))
    log("[Annex]", props)
    return gpd.GeoDataFrame([{**props, "geometry": pt}], geometry="geometry", crs=METRIC_CRS)


# ---------------------------------------------------------------- 9. OSM 診療時間
def norm_name(s: str | None) -> str:
    if not s:
        return ""
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(r"\s+", "", s)
    # 法人格の前置き（例：医療法人社団〇〇会）を除去して施設名部分で比較
    s = re.sub(r"^(医療法人社団|医療法人財団|社会医療法人|医療法人|一般財団法人|公益財団法人|社会福祉法人)[^　 ]*?会", "", s)
    s = re.sub(r"^(医療法人社団|医療法人財団|社会医療法人|医療法人)", "", s)
    return s


def osm_type_ok(tags: dict, code: int) -> bool:
    a, h = tags.get("amenity"), tags.get("healthcare")
    if code == 3:
        return a == "dentist" or h == "dentist"
    if code == 1:
        return a == "hospital" or h == "hospital"
    return a in ("clinic", "doctors") or h in ("clinic", "doctor")


def build_opening_hours(med: gpd.GeoDataFrame) -> tuple[dict, list]:
    if not OSM_MEDICAL.exists():
        log("[OSM medical] RAW ファイルがないため診療時間はスキップ")
        return {}, []
    raw = json.loads(OSM_MEDICAL.read_text(encoding="utf-8"))
    osm = []
    for el in raw["elements"]:
        t = el.get("tags", {})
        lat = el.get("lat") or el.get("center", {}).get("lat")
        lon = el.get("lon") or el.get("center", {}).get("lon")
        if lat is None or not t.get("name"):
            continue
        osm.append({"osm": f"{el['type']}/{el['id']}", "tags": t, "lat": lat, "lon": lon})
    log(f"[OSM medical] 名称付き医療施設 {len(osm)} 件, opening_hours あり {sum('opening_hours' in o['tags'] for o in osm)} 件")
    if not osm:
        return {}, []
    og = gpd.GeoDataFrame(osm, geometry=gpd.points_from_xy([o["lon"] for o in osm], [o["lat"] for o in osm]), crs=WEB_CRS).to_crs(METRIC_CRS)

    candidates = []
    for i, m in med.iterrows():
        n1 = norm_name(m["name"])
        for j, o in og.iterrows():
            d = m.geometry.distance(o.geometry)
            if d > MATCH_MAX_DIST_M:
                continue
            n2 = norm_name(o["tags"].get("name"))
            if len(n2) < 2 or len(n1) < 2:
                continue
            name_ok = n1 == n2 or n2 in n1 or n1 in n2
            if name_ok and osm_type_ok(o["tags"], int(m["type_code"])):
                candidates.append((d, i, j))
    # 1対1 になるよう距離の近い順に確定
    used_m, used_o, matches = set(), set(), []
    for d, i, j in sorted(candidates):
        if i in used_m or j in used_o:
            continue
        used_m.add(i)
        used_o.add(j)
        matches.append((i, j, d))

    hours, report = {}, []
    for i, j, d in matches:
        m, o = med.loc[i], og.loc[j]
        report.append({"id": m["id"], "name": m["name"], "osm": o["osm"], "osm_name": o["tags"].get("name"), "distance_m": round(d, 1), "opening_hours": o["tags"].get("opening_hours")})
        if o["tags"].get("opening_hours"):
            hours[m["id"]] = {
                "opening_hours": o["tags"]["opening_hours"],
                "osm": o["osm"],
                "osm_name": o["tags"].get("name"),
                "distance_m": round(d, 1),
            }
    log(f"[OSM medical] 照合成功 {len(matches)} 件 / うち opening_hours あり {len(hours)} 件")
    return hours, report


# ---------------------------------------------------------------- main
def main() -> None:
    OUT.mkdir(exist_ok=True)
    n03 = load_n03()
    town = load_town(n03)
    river = load_river()
    p04 = load_medical()

    town_geom = town.geometry.iloc[0]
    river_geom = river.geometry.iloc[0]
    # 投影座標系（m）で 2km バッファ。resolution=32 で円弧をなめらかに近似
    buffer_geom = river_geom.buffer(BUFFER_M, resolution=32)
    area_geom = unary_union([town_geom, buffer_geom]).buffer(0)
    overlap = town_geom.intersection(buffer_geom).area
    log(
        f"[Area] 横瀬川2kmバッファ={buffer_geom.area/1e6:.2f} km2, 横瀬町との重なり={overlap/1e6:.2f} km2, "
        f"分析対象範囲(和集合)={area_geom.area/1e6:.2f} km2"
    )
    study = gpd.GeoDataFrame(
        {
            "name": ["分析対象範囲"],
            "definition": [
                "横瀬町の行政区域（国土数値情報 N03 2020）と、OpenStreetMap の横瀬川本流から直線距離2km以内の範囲の和集合。"
                "2kmバッファは独自に設定した河川周辺の分析対象範囲であり、水文学上の流域・医療圏・徒歩圏を示すものではない。"
            ],
            "buffer_m": [BUFFER_M],
            "area_km2": [round(area_geom.area / 1e6, 2)],
            "source": ["国土数値情報 行政区域データ（N03）2020年（国土交通省）を加工; © OpenStreetMap contributors (ODbL 1.0)"],
        },
        geometry=[area_geom],
        crs=METRIC_CRS,
    )

    med = build_medical(p04, area_geom, town_geom, n03)
    counts = med["type"].value_counts().to_dict()
    summary = {
        "total": int(len(med)),
        "hospital": int(counts.get("hospital", 0)),
        "clinic": int(counts.get("clinic", 0)),
        "dental": int(counts.get("dental", 0)),
        "in_town": int(med["in_town"].sum()),
        "outside_town": int((~med["in_town"]).sum()),
        "study_area_km2": round(area_geom.area / 1e6, 2),
        "town_area_km2": round(town_geom.area / 1e6, 2),
        "river_buffer_km2": round(buffer_geom.area / 1e6, 2),
        "town_buffer_overlap_km2": round(overlap / 1e6, 2),
        "buffer_m": BUFFER_M,
        "river_length_km": round(river_geom.length / 1000, 2),
        "license": "ODbL-1.0（OSM 由来の分析対象範囲で抽出した集計のため）",
    }

    hours, report = build_opening_hours(med)
    summary["opening_hours_matched"] = len(hours)
    summary["osm_matched"] = len(report)
    osm_ts = ""
    if OSM_MEDICAL.exists():
        osm_ts = json.loads(OSM_MEDICAL.read_text(encoding="utf-8")).get("osm3s", {}).get("timestamp_osm_base", "")
    fetched = (RAW / "osm/FETCHED_AT.txt").read_text(encoding="utf-8").strip() if (RAW / "osm/FETCHED_AT.txt").exists() else ""

    log("[Summary]", summary)
    log("[Write]")
    # OSM（ODbL）由来の範囲で抽出・作成したデータは ODbL 1.0 で提供する
    write_geojson(
        med,
        OUT_MEDICAL,
        {
            **ODBL_META,
            "attribution": "国土数値情報（医療機関データ）（国土交通省）を加工して作成; 抽出範囲に © OpenStreetMap contributors のデータを使用",
            "note": "施設の属性・位置は国土数値情報 P04（2020年度）。OSM 由来の分析対象範囲で抽出したため ODbL 1.0 で提供。",
        },
    )
    write_geojson(river, OUT_RIVER, ODBL_META)
    write_geojson(
        town,
        OUT_BOUNDARY,
        {"license": "CC-BY-4.0", "attribution": "国土数値情報（行政区域データ）（国土交通省）を加工して作成"},
    )
    write_geojson(
        study,
        OUT_STUDY,
        {**ODBL_META, "attribution": "© OpenStreetMap contributors; 国土数値情報（行政区域データ）（国土交通省）を加工して作成"},
    )
    (OUT / OUT_SUMMARY).write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / OUT_HOURS).write_text(
        json.dumps(
            {
                "license": "ODbL 1.0",
                "attribution": "© OpenStreetMap contributors",
                "source": "OpenStreetMap opening_hours タグ（Overpass API で取得）",
                "fetched_at": fetched,
                "osm_timestamp": osm_ts,
                "match_rule": f"施設名（法人格を除いて正規化）の一致・包含 + 施設種別の一致 + 距離 {MATCH_MAX_DIST_M}m 以内 + 1対1",
                "facilities": hours,
            },
            ensure_ascii=False,
            indent=1,
        ),
        encoding="utf-8",
    )
    (OUT / OUT_MATCH).write_text(
        json.dumps({**ODBL_META, "matches": report}, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    write_geojson(
        build_annex(p04),
        OUT_ANNEX,
        {
            "license": "CC-BY-4.0",
            "attribution": "位置：国土地理院 アドレス検索API で住所から算出; 最寄り医療機関：国土数値情報（医療機関データ）（国土交通省）を加工して作成",
            "note": "最寄り医療機関までの距離は直線距離（道のりではない）。",
        },
    )
    log("done.")


if __name__ == "__main__":
    main()
