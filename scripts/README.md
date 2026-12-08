# Scripts

放置抓取與處理 POI 資料的 Python 腳本。

參考 `ski-butler` 的 `scripts/build_pistes.py` 寫法，每個腳本：
1. 從官網或公開 API 抓取資料
2. 轉為 GeoJSON `FeatureCollection`
3. 儲存至 `data/<category>/<resort-id>.json`
