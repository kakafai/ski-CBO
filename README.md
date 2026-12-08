# 滑雪休息隊 — Japan Ski Resort POIs

滑雪休息之餘，好去處：餐廳、溫泉、觀景點、購物中心。

目前只收集 **日本地區**（北海道、本州、東北等），資料以 GeoJSON 格式儲存，方便地圖載入。

## 資料夾結構

```
data/
  restaurants/   各雪場附近餐廳
  onsen/         溫泉旅館、日式公共浴場
  viewspots/     觀景點、滑雪場眺望位
  shopping/      購物中心、Outlet、藥妝店
scripts/         抓取與處理資料的 Python 腳本
docs/            使用說明與資料規範
```

## 資料格式

每個 GeoJSON 為 `FeatureCollection`，每個 feature 包含：
- `geometry.type: "Point"`，`coordinates: [lon, lat]`
- `properties.name` / `nameEn`
- `properties.category`
- `properties.address`
- `properties.hours`
- `properties.sourceUrl`

## License

MIT
