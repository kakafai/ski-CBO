#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
fetch_google_places.py
⚠️  重要：Google Places API 服務條款限制如下：
   1. 必須綁定 Google Cloud 信用卡（雖然有每月免費額度，超過會扣錢）
   2. 抓取的 POI 數據**不能長期儲存**、**不能重新發布**
   3. 每次顯示都必須帶 Google 標誌與版權聲明
   4. 不適合做「靜態 GeoJSON + GitHub Pages」這種開源數據項目

此腳本僅供測試參考，抓取結果**不建議推上公開 GitHub repo**。
合法且適合 ski-CBO 的做法是繼續用 OpenStreetMap / overpass.ch。

用法：
    export GOOGLE_PLACES_API_KEY="你的 API Key"
    python3 scripts/fetch_google_places.py --category restaurant --radius 3000

輸出：data/google_places/niseko_<category>.json (GeoJSON FeatureCollection)
"""

import argparse
import json
import os
import sys
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path

JST = timezone(timedelta(hours=9))
BASE = Path(__file__).resolve().parent.parent
OUT_DIR = BASE / "data" / "google_places"

# Niseko / 俱知安 區域中心點
NISEKO_LAT = 42.8096
NISEKO_LON = 140.7127

ENDPOINT = "https://places.googleapis.com/v1/places:searchNearby"

# 你想要抓取的 Google Places 類型
CATEGORIES = {
    "restaurant": "restaurant",
    "cafe": "cafe",
    "bakery": "bakery",
    "supermarket": "supermarket",
    "spa": "spa",
    "tourist_attraction": "tourist_attraction",
}


def build_headers(api_key):
    return {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": api_key,
        # 欄位遮罩：只回傳需要的欄位，減少資料量與費用
        "X-Goog-FieldMask": ",".join([
            "places.displayName",
            "places.formattedAddress",
            "places.rating",
            "places.googleMapsUri",
            "places.types",
            "places.nationalPhoneNumber",
            "places.websiteUri",
            "places.priceLevel",
            "places.openingHours",
            "places.photos",
            "places.location",
        ]),
    }


def build_body(included_type, lat, lon, radius, max_result_count=20, page_token=None):
    body = {
        "includedTypes": [included_type],
        "maxResultCount": max_result_count,
        "locationRestriction": {
            "circle": {
                "center": {
                    "latitude": lat,
                    "longitude": lon,
                },
                "radius": float(radius),
            }
        },
    }
    if page_token:
        body["pageToken"] = page_token
    return body


def fetch_places(api_key, included_type, lat, lon, radius):
    all_places = []
    page_token = None
    page = 0

    while True:
        page += 1
        body = build_body(included_type, lat, lon, radius, page_token=page_token)
        data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            ENDPOINT, data=data, headers=build_headers(api_key), method="POST"
        )

        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                resp = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            print(f"   ❌ 第 {page} 頁 HTTP {e.code}: {e.read().decode('utf-8', errors='replace')[:200]}")
            break
        except Exception as e:
            print(f"   ❌ 第 {page} 頁請求失敗: {e}")
            break

        places = resp.get("places", [])
        all_places.extend(places)
        print(f"   📄 第 {page} 頁：取得 {len(places)} 間")

        page_token = resp.get("nextPageToken")
        if not page_token or len(places) == 0:
            break

        # Google Places API 建議分頁間隔稍微等待
        time.sleep(1.0)

        # 安全上限，避免無限分頁
        if page >= 10:
            break

    return all_places


def place_to_feature(place, category_key):
    """將 Google Places 結果轉為 GeoJSON Feature"""
    display_name = place.get("displayName", {})
    name = display_name.get("text") or "未命名"

    location = place.get("location", {})
    lat = location.get("latitude")
    lng = location.get("longitude")
    if lat is None or lng is None:
        return None

    # 照片：Google Places 照片名稱需另外呼叫 Places Photo API 才能取得圖片網址
    photos = place.get("photos", [])
    photo_names = [p.get("name", "") for p in photos if p.get("name")]

    props = {
        "name": name,
        "nameEn": name,
        "category": category_key,
        "address": place.get("formattedAddress", ""),
        "hours": "",
        "phone": place.get("nationalPhoneNumber", ""),
        "website": place.get("websiteUri", ""),
        "googleMapsUri": place.get("googleMapsUri", ""),
        "rating": place.get("rating"),
        "priceLevel": place.get("priceLevel"),
        "types": place.get("types", []),
        "photoNames": photo_names,  # 需額外呼叫 Photo API 才能取得圖片 URL
        "sourceUrl": place.get("googleMapsUri", ""),
        "source": "Google Places API",
    }
    # 營業時間文字
    opening = place.get("openingHours", {})
    if opening:
        periods = opening.get("periods", [])
        if periods:
            props["hours"] = f"{len(periods)} 時段"
        weekday_desc = opening.get("weekdayDescriptions", [])
        if weekday_desc:
            props["hours"] = " | ".join(weekday_desc[:3])

    props = {k: v for k, v in props.items() if v not in ([], "", None)}

    return {
        "type": "Feature",
        "geometry": {
            "type": "Point",
            "coordinates": [lng, lat],
        },
        "properties": props,
    }


def main():
    parser = argparse.ArgumentParser(description="Fetch POI from Google Places API (New)")
    parser.add_argument("--api-key", help="Google Places API Key (or set GOOGLE_PLACES_API_KEY env var)")
    parser.add_argument(
        "--category",
        choices=list(CATEGORIES.keys()) + ["all"],
        default="restaurant",
        help="Place type to fetch (default: restaurant)",
    )
    parser.add_argument("--lat", type=float, default=NISEKO_LAT, help="Center latitude")
    parser.add_argument("--lon", type=float, default=NISEKO_LON, help="Center longitude")
    parser.add_argument("--radius", type=int, default=3000, help="Search radius in meters")
    args = parser.parse_args()

    api_key = args.api_key or os.environ.get("GOOGLE_PLACES_API_KEY")
    if not api_key:
        print("❌ 需要 Google Places API Key")
        print("   設定環境變數：export GOOGLE_PLACES_API_KEY=\"你的 Key\"")
        print("   或直接傳入：python3 scripts/fetch_google_places.py --api-key 你的 Key")
        sys.exit(1)

    cats = [args.category] if args.category != "all" else list(CATEGORIES.keys())

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for cat in cats:
        g_type = CATEGORIES[cat]
        print(f"🔍 抓取 Google Places：{cat} ({g_type}) 半徑 {args.radius}m ...")
        try:
            places = fetch_places(api_key, g_type, args.lat, args.lon, args.radius)
            features = []
            for p in places:
                f = place_to_feature(p, cat)
                if f:
                    features.append(f)

            geojson = {
                "type": "FeatureCollection",
                "features": features,
                "properties": {
                    "category": cat,
                    "center": [args.lon, args.lat],
                    "radius_m": args.radius,
                    "fetchedAt": datetime.now(JST).strftime("%Y-%m-%d %H:%M JST"),
                    "source": "Google Places API",
                    "count": len(features),
                    "warning": "Google Places API 條款限制：數據不能長期儲存、不能重新發布，僅供測試參考",
                },
            }

            out_path = OUT_DIR / f"niseko_{cat}.json"
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(geojson, f, ensure_ascii=False, separators=(",", ":"))
            print(f"✅ {cat}: {len(features)} 間 -> {out_path}")

        except Exception as e:
            print(f"❌ {cat} 失敗: {e}")


if __name__ == "__main__":
    main()
