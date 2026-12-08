# data/ — 資料夾

各雪場周邊的餐廳、溫泉、觀景點、購物點 GeoJSON 資料。

## 資料格式

每個檔案為 `FeatureCollection`，每個 feature：
- `geometry.type: "Point"`，`coordinates: [lon, lat]`
- `properties.name` / `nameEn`
- `properties.category`（`restaurant` / `onsen` / `viewspot` / `shopping`）
- `properties.address`
- `properties.hours`
- `properties.sourceUrl`（原始資料來源連結）
- `properties.osmType` / `osmId`（OSM 物件，可回溯到 openstreetmap.org）

## 資料來源與授權 / Data sources and licence

本資料夾中的 GeoJSON 檔案為 **OpenStreetMap** 資料的衍生資料庫
(derivative database)，依 **Open Database License (ODbL) 1.0** 授權。

- Contains information from OpenStreetMap, which is made available here
  under the [Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/1-0/).
- 資料授權全文 / Full licence text: [`data/LICENSE`](LICENSE)
- 著作權聲明 / Copyright: © OpenStreetMap contributors
- 來源 / Source: https://www.openstreetmap.org/copyright

`data/` 內的所有衍生資料庫僅以 ODbL 授權發佈（ODbL §4.4 share-alike）；
本倉庫的 **程式碼** 則以 MIT 授權發佈（見根目錄 `LICENSE`）。

Data in this directory is derived from OpenStreetMap data © OpenStreetMap
contributors, available under the Open Database License (ODbL) 1.0. All
derivative databases in this directory are distributed under the ODbL only
(ODbL §4.4). The repository's source code is licensed separately under MIT.

## 資料範圍 / Coverage

目前只涵蓋 **北海道二世古 / 倶知安** 一帶：

| 檔案 | 內容 |
|---|---|
| `viewspots/viewspots.json` | 觀景台、展望台、公園、美術館等 |
| `shopping/shopping.json` | 便利店、特產店、精品店、滑雪用品店等 |
| `onsen/onsen.json` | 溫泉旅館、日歸溫泉、公衆浴池 |
| `restaurants/restaurants.json` | 餐廳、咖啡店、居酒屋 |

## 其他來源 / Other sources

| 來源 | 檔案 | 授權與署名要求 |
|---|---|---|
| OpenStreetMap（via Overpass API） | `viewspots/`, `shopping/`, `onsen/` | ODbL 1.0 — 見上 |
| 手動整理 / manual curation | 個別 feature | MIT（由本項目創作） |

## 抓取方式 / How this data was fetched

```bash
# Overpass API — OSM 資料
curl -sS -X POST https://overpass-api.de/api/interpreter \
  --data-urlencode 'data=[out:json];node["shop"](42.70,140.45,42.92,140.85);out center tags;' \
  -H 'User-Agent: ski-CBO/1.0 (https://github.com/kakafai/ski-CBO)'
```

OSMF API 使用須知（https://operations.osmfoundation.org/policies/api/）：
- 必須顯示 ODbL 授權聲明 ✅（見本檔）
- 必須用可識別嘅 User-Agent ✅
- 最多 2 個下載 thread（腳本請自行節流）
