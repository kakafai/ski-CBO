# data/ — 資料夾

各雪場周邊的餐廳、溫泉、觀景點、購物點 GeoJSON 資料。

目前只有 **二世古 / 倶知安 (Niseko / Kutchan)** 有資料。

| 檔案 | 內容 | 數量 |
|---|---|---|
| `restaurants/niseko.json` | 餐廳、咖啡店、酒吧、居酒屋 | 194 |
| `onsen/niseko.json` | 溫泉旅館、日歸溫泉、公衆浴池 | 11 |
| `viewspots/niseko.json` | 展望台、公園、美術館、觀景設施 | 22 |
| `shopping/niseko.json` | 便利店、特產店、藥妝店、滑雪用品 | 140 |

## 資料格式

每個檔案為 `FeatureCollection`，每個 feature：
- `geometry.type: "Point"`，`coordinates: [lon, lat]`
- `properties.name` / `nameEn`
- `properties.category`（`restaurant` / `onsen` / `viewspot` / `shopping`）
- `properties.address`
- `properties.hours`
- `properties.sourceUrl`（原始資料來源連結）
- `properties.tags`（原始 OSM tags）

每個檔案頂層亦有 `license: "ODbL-1.0"` 同 `attribution` 欄位。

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

## 抓取方式

```bash
python3 scripts/fetch_osm_niseko.py
```

OSMF API 使用須知（https://operations.osmfoundation.org/policies/api/）：
- 必須顯示 ODbL 授權聲明 ✅（見本檔，亦見每個 GeoJSON 內）
- 必須用可識別嘅 User-Agent ✅
- 最多 2 個下載 thread（腳本請自行節流）
