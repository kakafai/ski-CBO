# 滑雪休息隊 — Ski CBO

> 「下咗雪，唔想淨係返酒店。」— 滑雪場周邊的餐廳、溫泉、觀景點、購物點。

一個以 **Leaflet + OpenStreetMap** 為底的地圖 App，集中整理滑雪場周邊「值得去」的地點。

## 目前的資料範圍

| 地區 | 狀態 | 餐廳 | 溫泉 | 觀景點 | 購物 |
|---|---|---|---|---|---|
| **二世古 / 倶知安 (Niseko / Kutchan)** | ✅ 已整理 | 194 | 11 | 22 | 140 |
| 白馬 (Hakuba) | 🚧 規劃中 | – | – | – | – |
| 富良野 (Furano) | 🚧 規劃中 | – | – | – | – |
| 留壽都 (Rusutsu) | 🚧 規劃中 | – | – | – | – |
| 手稻 (Teine) | 🚧 規劃中 | – | – | – | – |

> 地區切換掣已就位，但只有二世古有資料。其他地區按下會提示未有資料。

## 資料夾結構

```
data/
  restaurants/niseko.json   餐廳、咖啡店、居酒屋
  onsen/niseko.json         溫泉旅館、日歸溫泉、公衆浴池
  viewspots/niseko.json     展望台、公園、美術館
  shopping/niseko.json      便利店、特產店、藥妝店、滑雪用品
scripts/                    抓取與處理資料的 Python 腳本
```

## 資料格式

每個 GeoJSON 為 `FeatureCollection`，每個 feature 包含：
- `geometry.type: "Point"`，`coordinates: [lon, lat]`
- `properties.name` / `nameEn`
- `properties.category`（`restaurant` / `onsen` / `viewspot` / `shopping`）
- `properties.address`
- `properties.hours`
- `properties.sourceUrl`（原始資料來源連結）
- `properties.tags`（原始 OSM tags，保留以便日後分類）

每個檔案頂層亦有 `license` 與 `attribution` 欄位（見下方授權）。

## 資料來源與授權 / Data sources and licence

本資料夾中的 GeoJSON 檔案為 **OpenStreetMap** 資料的衍生資料庫
(derivative database)，依 **Open Database License (ODbL) 1.0** 授權。

- Contains information from OpenStreetMap, which is made available here
  under the [Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/1-0/).
- 資料授權全文 / Full licence text: [`data/LICENSE`](data/LICENSE)
- 著作權聲明 / Copyright: © OpenStreetMap contributors
- 來源 / Source: https://www.openstreetmap.org/copyright

`data/` 內的所有衍生資料庫僅以 ODbL 授權發佈（ODbL §4.4 share-alike）；
本倉庫的 **程式碼** 則以 MIT 授權發佈（見根目錄 `LICENSE`）。

Data in this directory is derived from OpenStreetMap data © OpenStreetMap
contributors, available under the Open Database License (ODbL) 1.0. All
derivative databases in this directory are distributed under the ODbL only
(ODbL §4.4). The repository's source code is licensed separately under MIT.

地圖圖磚使用 OpenStreetMap 標準圖層，頁面已顯示相應署名。

## 抓取方式 / How this data was fetched

```bash
python3 scripts/fetch_osm_niseko.py
```

查詢範圍為二世古町與倶知安町一帶
（bbox `42.70,140.45,42.92,140.85`），抓取 OSM 的
餐廳 / 咖啡店 / 酒吧、溫泉與浴池、展望台與公園、商店。

遵守 OSMF API 使用須知（https://operations.osmfoundation.org/policies/api/）：
- 顯示 ODbL 授權聲明 ✅
- 使用可識別嘅 User-Agent ✅
- 請求之間有節流 ✅

## 開發

無需 build。直接開 `index.html` 即可（需經 HTTP 伺服器，因為會 `fetch()` JSON）：

```bash
python3 -m http.server 8000
# 然後開 http://localhost:8000
```

## License

程式碼：MIT（見 [`LICENSE`](LICENSE)）
資料：ODbL 1.0（見 [`data/LICENSE`](data/LICENSE)）
