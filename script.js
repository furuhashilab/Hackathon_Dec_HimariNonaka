/* 横瀬川周辺 医療機関マップ | YOKOZE Atlas 2026 */
(() => {
  "use strict";

  const BASEMAP = "https://tiles.openfreemap.org/styles/positron";
  // 地形の陰影：Mapterhorn の標高タイル（Terrarium 形式。日本は国土地理院 基盤地図情報 数値標高モデル）
  const TERRAIN_TILES = "https://tiles.mapterhorn.com/{z}/{x}/{y}.webp";
  // データはすべて相対パス（GitHub Pages / ローカルの両方で動作）
  const FILES = {
    medical: "data/YOKOZEatlas2026_ysdi_medical-facilities_v0.2.0_HN.geojson",
    river: "data/YOKOZEatlas2026_morigawa_yokoze-river_v0.2.0_HN.geojson",
    boundary: "data/YOKOZEatlas2026_ysdi_yokoze-town-boundary_v0.2.0_HN.geojson",
    study: "data/YOKOZEatlas2026_morigawa_study-area_v0.2.0_HN.geojson",
    summary: "data/YOKOZEatlas2026_ysdi_medical-facilities-summary_v0.2.0_HN.json",
    hours: "data/YOKOZEatlas2026_ysdi_medical-opening-hours_v0.2.0_HN.json",
    annex: "data/YOKOZEatlas2026_ysdi_furuhashi-lab-annex_v0.2.0_HN.geojson",
  };
  const COLORS = { hospital: "#d62839", clinic: "#1f68c9", dental: "#2e9b48" };
  const TYPES = ["hospital", "clinic", "dental"];
  const FALLBACK_BOUNDS = [[139.0846, 35.9265], [139.1786, 36.0269]];

  // 表示切替のキー -> MapLibre レイヤー ID
  const LAYER_GROUPS = {
    hospital: ["medical-hospital"],
    clinic: ["medical-clinic"],
    dental: ["medical-dental"],
    river: ["river-casing", "river-line"],
    boundary: ["boundary-line"],
    study: ["study-fill", "study-line"],
    terrain: ["terrain-hillshade"],
    annex: ["annex-symbol"],
  };

  const $ = (id) => document.getElementById(id);
  const state = { counts: { hospital: 0, clinic: 0, dental: 0 }, bounds: FALLBACK_BOUNDS, hours: {} };

  function showError(text) {
    const el = $("message");
    el.textContent = text;
    el.hidden = false;
    $("loading").hidden = true;
  }

  async function fetchJSON(url, optional = false) {
    try {
      const res = await fetch(url, { cache: "no-cache" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return await res.json();
    } catch (err) {
      if (optional) return null;
      throw new Error(`${url} の読み込みに失敗しました（${err.message}）`);
    }
  }

  function boundsOf(geojson) {
    let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
    const walk = (c) => {
      if (typeof c[0] === "number") {
        minX = Math.min(minX, c[0]); maxX = Math.max(maxX, c[0]);
        minY = Math.min(minY, c[1]); maxY = Math.max(maxY, c[1]);
      } else c.forEach(walk);
    };
    geojson.features.forEach((f) => f.geometry && walk(f.geometry.coordinates));
    return Number.isFinite(minX) ? [[minX, minY], [maxX, maxY]] : FALLBACK_BOUNDS;
  }

  function fitPadding() {
    const small = window.innerWidth <= 760;
    return small ? { top: 30, bottom: 30, left: 20, right: 20 } : { top: 50, bottom: 50, left: 50, right: 50 };
  }

  // ---------------- HTML helpers
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  const DAY = { Mo: "月", Tu: "火", We: "水", Th: "木", Fr: "金", Sa: "土", Su: "日", PH: "祝日" };

  // OSM の opening_hours を曜日ごとの行に変換（単純な書式のみ。解釈できない場合は原文を表示）
  function formatHours(oh) {
    const rules = oh.split(";").map((r) => r.trim()).filter(Boolean);
    const rows = [];
    for (const rule of rules) {
      const m = rule.match(/^((?:Mo|Tu|We|Th|Fr|Sa|Su|PH)(?:\s*[-,]\s*(?:Mo|Tu|We|Th|Fr|Sa|Su|PH))*)\s+(.+)$/);
      if (!m) return null;
      const days = m[1].replace(/\s+/g, "").replace(/Mo|Tu|We|Th|Fr|Sa|Su|PH/g, (d) => DAY[d]).replace(/-/g, "〜").replace(/,/g, "・");
      let times = m[2].trim();
      if (/^(off|closed)$/i.test(times)) times = "休診";
      else if (/^[0-9:,\-\s+]+$/.test(times)) times = times.replace(/\s*,\s*/g, " / ").replace(/-/g, "〜");
      else return null;
      rows.push([days, times]);
    }
    return rows.length ? rows : null;
  }

  function hoursHTML(id) {
    const h = state.hours[id];
    if (!h) return '<span class="pp-none">診療時間未登録</span>';
    const rows = formatHours(h.opening_hours);
    const body = rows
      ? `<table class="hours">${rows.map(([d, t]) => `<tr><td>${esc(d)}</td><td>${esc(t)}</td></tr>`).join("")}</table>`
      : `<div>${esc(h.opening_hours)}</div>`;
    return `${body}<div class="pp-small">出典：© OpenStreetMap contributors (ODbL)。受診前に公式情報をご確認ください。</div>`;
  }

  // P04 の所在地に市町村名がない場合だけ、空間結合で求めた市町村名を前に付ける
  function fullAddress(p) {
    const muni = p.municipality || "";
    const short = muni.replace(/^.*郡/, "");
    if (!muni || (short && p.address.startsWith(short)) || p.address.startsWith(muni)) return p.address;
    return `${muni} ${p.address}`;
  }

  function popupHTML(p) {
    const rows = [];
    const add = (k, v) => rows.push(`<tr><th scope="row">${k}</th><td>${v}</td></tr>`);
    add("種類", esc(p.type_label));
    add("所在地", p.address ? esc(fullAddress(p)) : '<span class="pp-none">情報なし</span>');
    add("診療科目", p.subjects ? esc(p.subjects) : '<span class="pp-none">情報なし</span>');
    add("診療時間", hoursHTML(p.id));
    if (p.beds) add("病床数", `${esc(p.beds)} 床`);
    if (p.emergency) add("救急告示", p.emergency === "救急告示病院" ? '<span class="pp-tag alert">救急告示病院</span>' : esc(p.emergency));
    if (p.disaster) add("災害拠点", p.disaster === "指定なし" ? esc(p.disaster) : `<span class="pp-tag alert">${esc(p.disaster)}</span>`);
    if (p.establisher) add("開設者", esc(p.establisher));
    return `<div class="pp-head ${esc(p.type)}"><div class="pp-type">${esc(p.type_label)}</div><div class="pp-name">${esc(p.name)}</div></div>
      <div class="pp-body"><table>${rows.join("")}</table>
      <div class="pp-small">出典：国土数値情報 医療機関データ（2020年度）</div></div>`;
  }

  function annexPopupHTML(p) {
    const rows = [];
    const add = (k, v) => rows.push(`<tr><th scope="row">${k}</th><td>${v}</td></tr>`);
    const km = (m) => (m >= 1000 ? `約 ${(m / 1000).toFixed(1)} km` : `約 ${m} m`);
    add("所在地", esc(p.address));
    add("最寄りの病院", `${esc(p.nearest_hospital_name)}（${km(p.nearest_hospital_m)}）`);
    add("最寄りの一般診療所", `${esc(p.nearest_clinic_name)}（${km(p.nearest_clinic_m)}）`);
    add("最寄りの歯科診療所", `${esc(p.nearest_dental_name)}（${km(p.nearest_dental_m)}）`);
    return `<div class="pp-head annex"><div class="pp-type">研究室拠点</div><div class="pp-name">${esc(p.name)}</div></div>
      <div class="pp-body"><table>${rows.join("")}</table>
      <div class="pp-small">距離は直線距離（道のりではありません）。最寄り施設は国土数値情報 医療機関データ（2020年度、埼玉県全体）から算出。位置は国土地理院アドレス検索APIによる${esc(p.geocoded_as)}の代表点で、実際の建物とは多少ずれることがあります。</div></div>`;
  }

  // 古橋研究室ANNEX のマーカー画像（深緑の丸に白い星）
  function annexIcon() {
    const s = 64, c = document.createElement("canvas");
    c.width = c.height = s;
    const g = c.getContext("2d");
    g.beginPath(); g.arc(s / 2, s / 2, s / 2 - 3, 0, Math.PI * 2);
    g.fillStyle = "#1b4636"; g.fill(); g.lineWidth = 5; g.strokeStyle = "#ffffff"; g.stroke();
    g.beginPath();
    for (let i = 0; i < 10; i++) {
      const r = i % 2 ? 9 : 21, a = -Math.PI / 2 + (i * Math.PI) / 5;
      g.lineTo(s / 2 + r * Math.cos(a), s / 2 + 1 + r * Math.sin(a));
    }
    g.closePath(); g.fillStyle = "#ffd447"; g.fill();
    return g.getImageData(0, 0, s, s);
  }

  function addAnnex(map, annex) {
    if (!annex) return;
    map.addSource("annex", { type: "geojson", data: annex });
    map.addImage("annex-icon", annexIcon(), { pixelRatio: 2 });
    const labelLayer = map.getStyle().layers.find((l) => l.type === "symbol" && l.layout && Array.isArray(l.layout["text-font"]) && !l.layout["text-font"].join(" ").includes("Italic"));
    map.addLayer({
      id: "annex-symbol", type: "symbol", source: "annex",
      layout: {
        "icon-image": "annex-icon", "icon-size": ["interpolate", ["linear"], ["zoom"], 10, 0.8, 15, 1.1],
        "icon-allow-overlap": true, "text-allow-overlap": true, "icon-ignore-placement": true,
        "text-field": ["get", "name"], "text-size": 12.5, "text-offset": [0, 1.6], "text-anchor": "top",
        ...(labelLayer ? { "text-font": labelLayer.layout["text-font"] } : {}),
      },
      paint: { "text-color": "#1b4636", "text-halo-color": "#ffffff", "text-halo-width": 2 },
    });
    const open = (f) =>
      new maplibregl.Popup({ maxWidth: "340px", offset: 18 }).setLngLat(f.geometry.coordinates).setHTML(annexPopupHTML(f.properties)).addTo(map);
    map.on("click", "annex-symbol", (e) => open(e.features[0]));
    map.on("mouseenter", "annex-symbol", () => (map.getCanvas().style.cursor = "pointer"));
    map.on("mouseleave", "annex-symbol", () => (map.getCanvas().style.cursor = ""));
    const btn = $("annexJump");
    if (btn) {
      btn.hidden = false;
      btn.addEventListener("click", () => {
        const f = annex.features[0];
        const cb = document.querySelector('input[data-layer="annex"]');
        if (!cb.checked) cb.click();
        // スマートフォンではパネルを閉じて地図を見えるようにする
        const panel = document.querySelector(".panel");
        if (window.matchMedia("(max-width: 760px)").matches && panel && !panel.classList.contains("collapsed")) $("panelToggle").click();
        map.flyTo({ center: f.geometry.coordinates, zoom: 15, duration: 800 });
        open(f);
      });
    }
  }

  // ---------------- counts
  function renderCounts(summary) {
    $("countTotal").textContent = summary.total;
    $("countHospital").textContent = summary.hospital;
    $("countClinic").textContent = summary.clinic;
    $("countDental").textContent = summary.dental;
    let note = `横瀬町内 ${summary.in_town} 件／横瀬町外（横瀬川から2km以内）${summary.outside_town} 件。`;
    if (summary.hospital === 0) note += "分析対象範囲内に病院（病床20床以上の施設）はありません。";
    $("countNote").textContent = note + "国土数値情報 医療機関データ（2020年度）から集計。";
    if (summary.study_area_km2) $("areaKm2").textContent = `（面積 約 ${summary.study_area_km2} km²）`;
    updateVisibleCounts();
  }

  function updateVisibleCounts() {
    let total = 0;
    const ids = { hospital: "visHospital", clinic: "visClinic", dental: "visDental" };
    for (const t of TYPES) {
      const on = document.querySelector(`input[data-layer="${t}"]`).checked;
      const n = on ? state.counts[t] : 0;
      total += n;
      $(ids[t]).textContent = n;
    }
    $("countVisible").textContent = total;
  }

  // ---------------- map
  // 標高データから陰影（山の起伏の影）を作り、背景地図の道路・文字より下に重ねる
  function addTerrain(map) {
    map.addSource("terrain-dem", {
      type: "raster-dem",
      tiles: [TERRAIN_TILES],
      tileSize: 512,
      encoding: "terrarium",
      maxzoom: 15,
      attribution:
        "<a href='https://mapterhorn.com/attribution' target='_blank' rel='noopener'>© Mapterhorn</a>（標高：国土地理院 基盤地図情報 ほか）",
    });
    const layers = map.getStyle().layers;
    const beforeRoad = layers.find((l) => l["source-layer"] === "transportation" || l.type === "symbol");
    map.addLayer(
      {
        id: "terrain-hillshade",
        type: "hillshade",
        source: "terrain-dem",
        paint: {
          "hillshade-exaggeration": 0.45,
          "hillshade-shadow-color": "#3f4a44",
          "hillshade-highlight-color": "#ffffff",
          "hillshade-accent-color": "#56635b",
          "hillshade-illumination-anchor": "viewport",
        },
      },
      beforeRoad ? beforeRoad.id : undefined
    );
  }

  function addLayers(map, d) {
    addTerrain(map);
    map.addSource("study", { type: "geojson", data: d.study });
    map.addSource("boundary", { type: "geojson", data: d.boundary });
    map.addSource("river", { type: "geojson", data: d.river });
    map.addSource("medical", { type: "geojson", data: d.medical });

    map.addLayer({ id: "study-fill", type: "fill", source: "study", paint: { "fill-color": "#9cc9a6", "fill-opacity": 0.22 } });
    map.addLayer({ id: "study-line", type: "line", source: "study", paint: { "line-color": "#6fa57b", "line-width": 1.2, "line-opacity": 0.8 } });
    map.addLayer({
      id: "boundary-line", type: "line", source: "boundary",
      layout: { "line-join": "round" },
      paint: { "line-color": "#2b2b2b", "line-width": 2.4, "line-dasharray": [3, 2], "line-opacity": 0.85 },
    });
    map.addLayer({ id: "river-casing", type: "line", source: "river", layout: { "line-cap": "round", "line-join": "round" }, paint: { "line-color": "#ffffff", "line-width": 5.5, "line-opacity": 0.8 } });
    map.addLayer({ id: "river-line", type: "line", source: "river", layout: { "line-cap": "round", "line-join": "round" }, paint: { "line-color": "#3a9ad9", "line-width": 3 } });

    // 歯科 -> 診療所 -> 病院 の順に重ね、病院を最前面に
    const radius = { hospital: 8, clinic: 6.5, dental: 6.5 };
    for (const t of ["dental", "clinic", "hospital"]) {
      map.addLayer({
        id: `medical-${t}`, type: "circle", source: "medical",
        filter: ["==", ["get", "type"], t],
        paint: {
          "circle-color": COLORS[t],
          "circle-radius": ["interpolate", ["linear"], ["zoom"], 10, radius[t] - 2, 14, radius[t], 17, radius[t] + 3],
          "circle-stroke-color": "#ffffff",
          "circle-stroke-width": 2,
        },
      });
      map.on("click", `medical-${t}`, (e) => {
        const f = e.features[0];
        new maplibregl.Popup({ maxWidth: "320px", offset: 10 })
          .setLngLat(f.geometry.coordinates)
          .setHTML(popupHTML(f.properties))
          .addTo(map);
      });
      map.on("mouseenter", `medical-${t}`, () => (map.getCanvas().style.cursor = "pointer"));
      map.on("mouseleave", `medical-${t}`, () => (map.getCanvas().style.cursor = ""));
    }
    addAnnex(map, d.annex);
  }

  function bindToggles(map) {
    document.querySelectorAll("input[data-layer]").forEach((input) => {
      input.addEventListener("change", () => {
        const vis = input.checked ? "visible" : "none";
        for (const id of LAYER_GROUPS[input.dataset.layer]) if (map.getLayer(id)) map.setLayoutProperty(id, "visibility", vis);
        updateVisibleCounts();
      });
    });
  }

  class HomeControl {
    onAdd(map) {
      this._c = document.createElement("div");
      this._c.className = "maplibregl-ctrl maplibregl-ctrl-group";
      const b = document.createElement("button");
      b.type = "button";
      b.className = "home-btn";
      b.title = "初期表示に戻す";
      b.setAttribute("aria-label", "初期表示に戻す");
      b.textContent = "⌂";
      b.addEventListener("click", () => map.fitBounds(state.bounds, { padding: fitPadding(), duration: 600 }));
      this._c.appendChild(b);
      return this._c;
    }
    onRemove() { this._c.remove(); }
  }

  function initPanelToggle() {
    const panel = $("panel");
    const btn = $("panelToggle");
    btn.addEventListener("click", () => {
      const collapsed = panel.classList.toggle("collapsed");
      btn.setAttribute("aria-expanded", String(!collapsed));
    });
  }

  async function main() {
    initPanelToggle();
    if (typeof maplibregl === "undefined") {
      showError("地図ライブラリ（MapLibre GL JS）を読み込めませんでした。ネットワーク接続を確認してページを再読み込みしてください。");
      return;
    }

    const map = new maplibregl.Map({
      container: "map",
      style: BASEMAP,
      bounds: FALLBACK_BOUNDS,
      fitBoundsOptions: { padding: fitPadding() },
      attributionControl: { compact: true },
      dragRotate: false,
      pitchWithRotate: false,
    });
    map.touchZoomRotate.disableRotation();
    window.yokozeMap = map; // 動作確認・デバッグ用
    map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");
    map.addControl(new HomeControl(), "top-right");
    map.addControl(new maplibregl.ScaleControl({ unit: "metric" }), "bottom-left");

    map.on("error", (e) => {
      // 背景地図タイルの一時的な失敗は致命的でないためコンソールのみに出す
      console.warn("map error:", e && e.error);
    });

    let data;
    try {
      const [medical, river, boundary, study, summary, hours, annex] = await Promise.all([
        fetchJSON(FILES.medical), fetchJSON(FILES.river), fetchJSON(FILES.boundary),
        fetchJSON(FILES.study), fetchJSON(FILES.summary),
        fetchJSON(FILES.hours, true), fetchJSON(FILES.annex, true),
      ]);
      data = { medical, river, boundary, study, summary, annex };
      state.hours = (hours && hours.facilities) || {};
      if (hours && hours.fetched_at) $("osmDate").textContent = hours.fetched_at.slice(0, 10);
      for (const f of medical.features) state.counts[f.properties.type] = (state.counts[f.properties.type] || 0) + 1;
      state.bounds = boundsOf(study);
      renderCounts(summary);
    } catch (err) {
      showError(`データの読み込みに失敗しました。${err.message}。時間をおいて再読み込みしてください。`);
      return;
    }

    const onReady = () => {
      try {
        addLayers(map, data);
        bindToggles(map);
        map.fitBounds(state.bounds, { padding: fitPadding(), duration: 0 });
        $("loading").hidden = true;
      } catch (err) {
        showError(`地図の描画に失敗しました（${err.message}）。`);
      }
    };
    if (map.loaded() && map.isStyleLoaded()) onReady();
    else map.once("load", onReady);

    // 背景地図が読み込めない場合の案内（データ表示は継続）
    setTimeout(() => {
      if (!map.isStyleLoaded()) showError("背景地図（OpenFreeMap）を読み込めませんでした。ネットワーク接続を確認して再読み込みしてください。");
    }, 15000);
  }

  main();
})();
