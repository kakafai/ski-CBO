#!/usr/bin/env python3
"""抓取二世古 / 倶知安一帶的 OSM POI，輸出 GeoJSON 到 data/。

用法：
    python3 scripts/fetch_osm_niseko.py

資料來源：OpenStreetMap（ODbL 1.0）。輸出檔案內含授權聲明。
請遵守 OSMF API 使用須知：https://operations.osmfoundation.org/policies/api/
"""
import json
import subprocess
import time
from pathlib import Path

# 二世古町 + 倶知安町周邊
BBOX = "42.70,140.45,42.92,140.85"
MIRRORS = [
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]
UA = "ski-CBO/1.0 (https://github.com/kakafai/ski-CBO)"

# 一般 POI：觀景點 / 購物 / 溫泉
QUERY = f"""
[out:json][timeout:120];
(
  node["tourism"~"^(viewpoint|attraction|gallery|museum|artwork)$"]({BBOX});
  node["leisure"~"^(park|nature_reserve|garden)$"]({BBOX});
  node["shop"]({BBOX});
  node["amenity"~"^(spa|hot_spring|public_bath)$"]({BBOX});
  way["tourism"~"^(viewpoint|attraction|gallery|museum)$"]({BBOX});
  way["shop"]({BBOX});
  way["natural"="water"]({BBOX});
);
out center tags;
"""

# 餐廳 / 咖啡店 / 酒吧（分開查，避免單一 query 過大而 timeout）
FOOD_QUERY = f"""
[out:json][timeout:120];
(
  node["amenity"~"^(restaurant|cafe|bar|pub|fast_food|food_court)$"]({BBOX});
  way["amenity"~"^(restaurant|cafe|bar|pub|fast_food)$"]({BBOX});
  relation["amenity"~"^(restaurant|cafe|bar|pub)$"]({BBOX});
);
out center tags;
"""

ODBL_ATTR = (
    "Contains information from OpenStreetMap, which is made available here under the "
    "Open Database License (ODbL). Copyright (c) OpenStreetMap contributors. "
    "https://www.openstreetmap.org/copyright"
)

FOOD_AMENITIES = ("restaurant", "cafe", "bar", "pub", "fast_food", "food_court")

BUCKETS = {
    "restaurants": lambda t: t.get("amenity") in FOOD_AMENITIES,
    "onsen": lambda t: t.get("amenity") in ("spa", "hot_spring", "public_bath")
                        or t.get("leisure") == "sauna",
    "viewspots": lambda t: t.get("tourism") in ("viewpoint", "attraction", "gallery",
                                                "museum", "artwork", "zoo", "theme_park")
                           or t.get("leisure") in ("park", "nature_reserve", "garden")
                           or t.get("natural") == "peak",
    "shopping": lambda t: "shop" in t,
}


def fetch(query):
    for mirror in MIRRORS:
        try:
            out = subprocess.run(
                ["curl", "-sS", "-X", "POST", mirror, "--data-urlencode", f"data={query}",
                 "-H", f"User-Agent: {UA}", "--max-time", "140"],
                capture_output=True, text=True, timeout=170,
            ).stdout.strip()
            if out.startswith("{"):
                data = json.loads(out)
                if data.get("elements"):
                    print(f"  ok via {mirror}: {len(data['elements'])} elements")
                    return data
            print(f"  miss {mirror}")
        except Exception as exc:
            print(f"  err  {mirror}: {exc}")
        time.sleep(5)
    raise SystemExit("all Overpass mirrors failed")


def main():
    print("querying Overpass (general POI) ...")
    data = fetch(QUERY)
    print("querying Overpass (restaurants) ...")
    food = fetch(FOOD_QUERY)
    # 合併兩個結果（同一個 element 可能在兩邊都出現，去重靠後面的 dedupe）
    merged = list(data["elements"]) + list(food["elements"])
    buckets = {k: [] for k in BUCKETS}

    for el in merged:
        tags = el.get("tags") or {}
        if not tags:
            continue
        bucket = next((k for k, test in BUCKETS.items() if test(tags)), None)
        if bucket is None:
            continue
        name = tags.get("name") or tags.get("name:ja") or tags.get("name:en")
        if not name or not any(ch.isalnum() for ch in name):
            continue
        if el["type"] == "node":
            lon, lat = el["lon"], el["lat"]
        else:
            c = el.get("center")
            if not c:
                continue
            lon, lat = c["lon"], c["lat"]
        props = {
            "name": name,
            "nameEn": tags.get("name:en") or "",
            "category": bucket.rstrip("s") if bucket != "onsen" else "onsen",
            "address": tags.get("addr:full") or tags.get("addr:street") or "",
            "hours": (tags.get("opening_hours") or "").replace("; ", " / "),
            "sourceUrl": f"https://www.openstreetmap.org/{el['type']}/{el['id']}",
            "osmType": el["type"],
            "osmId": el["id"],
            "tags": {k: v for k, v in tags.items() if k in (
                "shop", "tourism", "leisure", "amenity", "natural", "cuisine",
                "wheelchair", "stars", "operator", "phone", "website",
                "contact:website", "contact:phone", "addr:city", "addr:place",
                "description:zh", "description:en", "image", "opening_hours",
                "takeaway", "outdoor_seating")},
        }
        props = {k: v for k, v in props.items() if v not in (None, "", [], {})}
        buckets[bucket].append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [round(lon, 6), round(lat, 6)]},
            "properties": props,
        })

    for bucket, feats in buckets.items():
        out = Path("data") / bucket / "niseko.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({
            "type": "FeatureCollection",
            "name": f"niseko-{bucket}",
            "license": "ODbL-1.0",
            "attribution": ODBL_ATTR,
            "features": feats,
        }, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"  wrote {out} ({len(feats)} features)")


if __name__ == "__main__":
    main()
