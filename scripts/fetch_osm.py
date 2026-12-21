"""OpenStreetMap (Overpass API) から RAW データを取得して raw/ に保存するスクリプト。

取得するもの
  1. 横瀬川（waterway=river, name=横瀬川）の河川中心線   -> raw/river/osm_yokoze_river.json
  2. 医療機関（病院・診療所・歯科）の opening_hours など -> raw/osm/osm_medical.json

どちらも © OpenStreetMap contributors / ODbL 1.0 のデータです。
取得日時は各ファイルの "osm3s.timestamp_osm_base" と raw/osm/FETCHED_AT.txt に記録します。

使い方（リポジトリのルートで実行）:
    python scripts/fetch_osm.py
"""

from __future__ import annotations

import datetime as dt
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENDPOINT = "https://overpass-api.de/api/interpreter"
# 横瀬町と横瀬川本流の2kmバッファを十分に含む矩形（南, 西, 北, 東）
BBOX = "35.88,139.03,36.09,139.22"

QUERIES = {
    ROOT / "raw/river/osm_yokoze_river.json": f"""
[out:json][timeout:120];
(
  way["waterway"="river"]["name"="横瀬川"]({BBOX});
);
out tags geom;
""",
    ROOT / "raw/osm/osm_medical.json": f"""
[out:json][timeout:120];
(
  nwr["amenity"~"^(hospital|clinic|doctors|dentist)$"]({BBOX});
  nwr["healthcare"~"^(hospital|clinic|doctor|dentist)$"]({BBOX});
);
out center tags;
""",
}


def run(query: str) -> dict:
    data = urllib.parse.urlencode({"data": query}).encode()
    req = urllib.request.Request(
        ENDPOINT, data=data, headers={"User-Agent": "yokoze-medical-map/1.0 (study project)"}
    )
    last_err: Exception | None = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=180) as res:
                return json.load(res)
        except Exception as e:  # noqa: BLE001 - ネットワーク失敗時は待って再試行
            last_err = e
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"Overpass API の取得に失敗しました: {last_err}")


def main() -> None:
    for path, query in QUERIES.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        result = run(query)
        path.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"saved {path.relative_to(ROOT)} ({len(result.get('elements', []))} elements)")
    stamp = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).isoformat(timespec="seconds")
    (ROOT / "raw/osm/FETCHED_AT.txt").write_text(stamp + "\n", encoding="utf-8")
    (ROOT / "raw/river/FETCHED_AT.txt").write_text(stamp + "\n", encoding="utf-8")
    print("fetched at", stamp)


if __name__ == "__main__":
    main()
