import json
from pathlib import Path
import yfinance as yf

SYMBOL = "00700.HK"
NAME = "騰訊控股"
OUT_PATH = Path("18-stock-kline-volume-ma/data/latest.json")

def main():
    df = yf.download(SYMBOL, period="6mo", interval="1d", auto_adjust=False, progress=False)
    if df is None or df.empty:
        raise RuntimeError(f"Empty data for {SYMBOL}")

    # 處理 yfinance 可能返回 MultiIndex 欄位
    if hasattr(df.columns, "levels"):
        df.columns = [c[0] for c in df.columns]

    df = df.dropna(subset=["Open", "High", "Low", "Close", "Volume"])

    dates = [d.strftime("%Y-%m-%d") for d in df.index]
    # ECharts candlestick 順序：[open, close, low, high]
    ohlc = [
        [round(float(o), 3), round(float(c), 3), round(float(l), 3), round(float(h), 3)]
        for o, c, l, h in zip(df["Open"], df["Close"], df["Low"], df["High"])
    ]
    volumes = [int(v) for v in df["Volume"]]

    payload = {
        "symbol": SYMBOL,
        "name": NAME,
        "dates": dates,
        "ohlc": ohlc,
        "volumes": volumes,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(dates)} rows to {OUT_PATH}")

if __name__ == "__main__":
    main()
