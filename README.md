# HK Quant Visualization Lab

港股量化研究與 ECharts 視覺化入口 Hub，整合現有 GitHub Pages 看板與港股升綠跌紅 K 線實驗頁。

## 包含內容
- `index.html`：港股量化看板統一入口（Hub）
- `18-stock-kline-volume-ma/`：Apache ECharts 港股 K 線 + 成交量 + MA 均線（升綠跌紅）
- `scripts/fetch_kline.py`：用 `yfinance` 抓取港股日線並輸出 `latest.json`
- `.github/workflows/update_kline.yml`：自動更新排程

## 啟用 GitHub Pages
1. 進入 Repo **Settings → Pages**
2. Source 選擇 **Deploy from a branch**
3. Branch 選擇 `main` / `/ (root)` → **Save**
