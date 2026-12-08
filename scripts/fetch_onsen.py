#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
fetch_onsen.py
從 OpenStreetMap Overpass API 抓取 Niseko 附近溫泉，
輸出為 GeoJSON 儲存於 data/onsen/niseko.json

用法：
    python3 scripts/fetch_onsen.py
"""

import json
import os
import time
import urllib.request
import urllib.parse
import ssl
from datetime import datetime, timezone, timedelta
from pathlib import Path

JST = timezone(timedelta(hours=9))
BASE = Path(__file__).resolve().parent.parent
OUT_DIR = BASE / "data" / "onsen"

# Niseko / 俱知安 區域中心點，搜尋半徑 3000m
RESORTS = {
    "niseko": {"lat": 42.8096, "lon": 140.7127, "radius_m": 3000},
}

# overpass.ch 需要 API key，從環境變數讀取（免費註冊: https://overpass.ch/signup）
OVERPASS_CH_API_KEY = os.environ.get("OVERPASS_CH_API_KEY", "")

# 公共端點（無需 API key，但容易過載）
PUBLIC_OVERPASS_URLS = [
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass-api.de/api/interpreter",
]

# 建構 endpoint 列表：有 overpass.ch key 時優先使用
def build_overpass_urls():
    urls = []
    if OVERPASS_CH_API_KEY:
        urls.append(f"https://api.overpass.ch/v1/{OVERPASS_CH_API_KEY}/interpreter")
    urls.extend(PUBLIC_OVERPASS_URLS)
    return urls

OVERPASS_URLS = build_overpass_urls()

HEADERS = {
    "User-Agent": "ski-CBO/1.0 (https://github.com/kakafai/ski-CBO)",
    "Accept": "application/json",
}

MAX_RETRIES = 3
RETRY_DELAY = 5  # 秒


def build_query(lat, lon, radius_m):
    return f"""[out:json][timeout:25];
(
  node["amenity"="onsen"](around:{radius_m},{lat},{lon});
  way["amenity"="onsen"](around:{radius_m},{lat},{lon});
  node["tourism"="onsen"](around:{radius_m},{lat},{lon});
  way["tourism"="onsen"](around:{radius_m},{lat},{lon});
);
out center tags;
"""


def fetch_overpass(query):
    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        for url in OVERPASS_URLS:
            try:
                data = urllib.parse.urlencode({"data": query}).encode("utf-8")
                req = urllib.request.Request(
                    url, data=data, headers=HEADERS, method="POST"
                )
                ctx = ssl.create_default_context()
                with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
                    return json.loads(r.read().decode("utf-8"))
            except Exception as e:
                last_error = e
                print(f"   ⚠️ 第 {attempt} 次嘗試 {url} 失敗: {e}")
        time.sleep(RETRY_DELAY)
    raise last_error


def element_to_feature(el):
    if el["type"] == "node":
        coords = [el["lon"], el["lat"]]
    elif el["type"] == "way" and "center" in el:
        coords = [el["center"]["lon"], el["center"]["lat"]]
    else:
        return None

    tags = el.get("tags", {})
    name = tags.get("name") or tags.get("name:en") or "未命名溫泉"
    props = {
        "name": name,
        "nameEn": tags.get("name:en", ""),
        "category": "onsen",
        "address": tags.get("addr:full") or tags.get("addr:street", ""),
        "hours": tags.get("opening_hours", ""),
        "sourceUrl": f"https://www.openstreetmap.org/{el['type']}/{el['id']}",
    }
    props = {k: v for k, v in props.items() if v}
    return {
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": coords},
        "properties": props,
    }


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for rid, info in RESORTS.items():
        print(f"🔍 抓取 {rid} 溫泉...")
        try:
            q = build_query(info["lat"], info["lon"], info["radius_m"])
            raw = fetch_overpass(q)
            elements = raw.get("elements", [])
            features = []
            for el in elements:
                f = element_to_feature(el)
                if f:
                    features.append(f)
            geojson = {
                "type": "FeatureCollection",
                "features": features,
                "properties": {
                    "resort": rid,
                    "fetchedAt": datetime.now(JST).strftime("%Y-%m-%d %H:%M JST"),
                    "source": "OpenStreetMap Overpass API",
                },
            }
            out_path = OUT_DIR / f"{rid}.json"
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(geojson, f, ensure_ascii=False, separators=(",", ":"))
            print(f"✅ {rid}: {len(features)} 間溫泉 -> {out_path}")
        except Exception as e:
            print(f"❌ {rid} 失敗: {e}")


if __name__ == "__main__":
    main()
