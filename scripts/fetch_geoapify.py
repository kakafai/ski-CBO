#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
fetch_geoapify.py
從 Geoapify Places API 抓取 Niseko 附近 POI（餐廳、溫泉、超市、景點、購物中心），
輸出為 GeoJSON 儲存於 data/<category>/<resort_id>.json

用法：
    export GEOAPIFY_API_KEY="你的 API Key"
    python3 scripts/fetch_geoapify.py

或：
    python3 scripts/fetch_geoapify.py --api-key YOUR_API_KEY --category restaurants
"""

import argparse
import json
import os
import sys
import time
import urllib.request
import urllib.parse
from datetime import datetime, timezone, timedelta
from pathlib import Path

JST = timezone(timedelta(hours=9))
BASE = Path(__file__).resolve().parent.parent

# 雪場中心點 (lat, lon) 與搜尋半徑 (公尺) — 只抓 Niseko / 俱知安區域
RESORTS = {
    "niseko": {"lat": 42.8096, "lon": 140.7127, "radius_m": 3000},
}

# 類別對照：Geoapify Places API 分類
CATEGORY_MAP = {
    "restaurants": "catering.restaurant",
    "onsen": "leisure.spa",
    "supermarket": "commercial.supermarket",
    "viewspots": "tourism.sights",
    "shopping": "commercial",
}

ENDPOINT = "https://api.geoapify.com/v2/places"

HEADERS = {
    "Accept": "application/geo+json",
    "User-Agent": "ski-CBO/1.0 (https://github.com/kakafai/ski-CBO)",
}


def build_url(api_key, category, lat, lon, radius_m, limit=500, offset=0):
    params = {
        "apiKey": api_key,
        "categories": category,
        "filter": f"circle:{lon},{lat},{radius_m}",
        "bias": f"proximity:{lon},{lat}",
        "limit": limit,
        "offset": offset,
        "lang": "en",
    }
    return ENDPOINT + "?" + urllib.parse.urlencode(params)


def fetch_places(api_key, category, lat, lon, radius_m):
    all_features = []
    offset = 0
    limit = 500

    while True:
        url = build_url(api_key, category, lat, lon, radius_m, limit, offset)
        req = urllib.request.Request(url, headers=HEADERS)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = json.loads(r.read().decode("utf-8"))
        except Exception as e:
            print(f"   ❌ 第 {offset // limit + 1} 頁請求失敗: {e}")
            break

        features = data.get("features", [])
        all_features.extend(features)

        # Geoapify 每 20 筆計為一個 request，分頁用 offset
        if len(features) < limit:
            break
        offset += limit
        time.sleep(0.5)  # 避免過快請求

    return all_features


def element_to_feature(place, category_key):
    props = place.get("properties", {})
    geometry = place.get("geometry", {})
    coords = geometry.get("coordinates", [])  # [lon, lat]

    if len(coords) < 2:
        return None

    name = props.get("name") or "未命名"
    address_parts = []
    for k in ["housenumber", "street", "postcode", "city", "state", "country"]:
        v = props.get(k)
        if v:
            address_parts.append(str(v))
    address = ", ".join(address_parts) if address_parts else ""

    # 開放時間
    hours = ""
    opening = props.get("opening_hours")
    if isinstance(opening, dict):
        hours = opening.get("text", "")
    elif isinstance(opening, str):
        hours = opening

    # 網址/來源
    website = props.get("website") or props.get("url") or ""
    source_url = website if website else "https://www.geoapify.com/"

    # 分類細項
    categories = props.get("categories", [])
    sub_cat = categories[0] if categories else ""

    feature_props = {
        "name": name,
        "nameEn": props.get("name_en") or name,
        "category": category_key,
        "subcategory": sub_cat,
        "address": address,
        "hours": hours,
        "phone": props.get("phone", ""),
        "sourceUrl": source_url,
        "source": "Geoapify Places API (OpenStreetMap data)",
    }
    feature_props = {k: v for k, v in feature_props.items() if v}

    return {
        "type": "Feature",
        "geometry": {
            "type": "Point",
            "coordinates": [coords[0], coords[1]],
        },
        "properties": feature_props,
    }


def main():
    parser = argparse.ArgumentParser(description="Fetch POI from Geoapify Places API")
    parser.add_argument("--api-key", help="Geoapify API key (or set GEOAPIFY_API_KEY env var)")
    parser.add_argument(
        "--category",
        choices=list(CATEGORY_MAP.keys()) + ["all"],
        default="all",
        help="POI category to fetch (default: all)",
    )
    args = parser.parse_args()

    api_key = args.api_key or os.environ.get("GEOAPIFY_API_KEY")
    if not api_key:
        print("❌ 需要 Geoapify API Key")
        print("   方式 1: export GEOAPIFY_API_KEY=\"你的 Key\"")
        print("   方式 2: python3 scripts/fetch_geoapify.py --api-key 你的 Key")
        print("   註冊: https://myprojects.geoapify.com/")
        sys.exit(1)

    cats = [args.category] if args.category != "all" else list(CATEGORY_MAP.keys())

    for rid, info in RESORTS.items():
        for cat in cats:
            geoapify_cat = CATEGORY_MAP[cat]
            print(f"🔍 抓取 {rid} / {cat} ({geoapify_cat}) ...")
            try:
                features = fetch_places(api_key, geoapify_cat, info["lat"], info["lon"], info["radius_m"])
                converted = []
                for f in features:
                    cf = element_to_feature(f, cat)
                    if cf:
                        converted.append(cf)

                geojson = {
                    "type": "FeatureCollection",
                    "features": converted,
                    "properties": {
                        "resort": rid,
                        "category": cat,
                        "fetchedAt": datetime.now(JST).strftime("%Y-%m-%d %H:%M JST"),
                        "source": "Geoapify Places API (OpenStreetMap data)",
                        "count": len(converted),
                    },
                }

                out_dir = BASE / "data" / cat
                out_dir.mkdir(parents=True, exist_ok=True)
                out_path = out_dir / f"{rid}.json"
                with open(out_path, "w", encoding="utf-8") as f:
                    json.dump(geojson, f, ensure_ascii=False, separators=(",", ":"))
                print(f"✅ {rid} / {cat}: {len(converted)} 間 -> {out_path}")

            except Exception as e:
                print(f"❌ {rid} / {cat} 失敗: {e}")


if __name__ == "__main__":
    main()
