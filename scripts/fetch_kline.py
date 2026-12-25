import json
from pathlib import Path
import pandas as pd
import yfinance as yf

SYMBOL = "00700.HK"
AK_CODE = "00700"
NAME = "騰訊控股"

# 兼容 repo 根目錄或巢狀 hk-quant-viz-lab/ 目錄
BASE_DIR = Path(__file__).resolve().parent.parent
OUT_PATH = BASE_DIR / "18-stock-kline-volume-ma" / "data" / "latest.json"


def fetch_from_yfinance(symbol: str) -> pd.DataFrame:
    df = yf.download(
        symbol,
        period="6mo",
        interval="1d",
        auto_adjust=False,
        progress=False,
        threads=False,
    )
    if df is None or df.empty:
        return pd.DataFrame()
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [c[0] for c in df.columns]
    return df.dropna(subset=["Open", "High", "Low", "Close", "Volume"])


def fetch_from_akshare(code: str) -> pd.DataFrame:
    try:
        import akshare as ak
    except ImportError:
        return pd.DataFrame()

    df = ak.stock_hk_daily(symbol=code, adjust="qfq")
    if df is None or df.empty:
        return pd.DataFrame()

    df = df.rename(
        columns={
            "date": "Date",
            "open": "Open",
            "high": "High",
            "low": "Low",
            "close": "Close",
            "volume": "Volume",
        }
    )
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.set_index("Date").sort_index().tail(130)
    return df.dropna(subset=["Open", "High", "Low", "Close", "Volume"])


def main():
    df = fetch_from_yfinance(SYMBOL)
    source = "yfinance"

    if df.empty:
        df = fetch_from_akshare(AK_CODE)
        source = "akshare_hk_daily"

    if df.empty:
        raise RuntimeError(f"Empty data for {SYMBOL} from both yfinance and akshare")

    dates = [d.strftime("%Y-%m-%d") for d in df.index]
    ohlc = [
        [round(float(o), 3), round(float(c), 3), round(float(l), 3), round(float(h), 3)]
        for o, c, l, h in zip(df["Open"], df["Close"], df["Low"], df["High"])
    ]
    volumes = [int(float(v)) for v in df["Volume"]]

    payload = {
        "symbol": SYMBOL,
        "name": NAME,
        "source": source,
        "dates": dates,
        "ohlc": ohlc,
        "volumes": volumes,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(dates)} rows from {source} to {OUT_PATH}")


if __name__ == "__main__":
    main()
