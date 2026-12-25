import json
from pathlib import Path
import pandas as pd
import requests
import yfinance as yf

SYMBOL = "00700.HK"
AK_CODE = "00700"
NAME = "騰訊控股"

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_PATH = BASE_DIR / "18-stock-kline-volume-ma" / "data" / "latest.json"


def fetch_from_yfinance(symbol: str) -> pd.DataFrame:
    try:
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
    except Exception as e:
        print(f"[yfinance] failed: {e}")
        return pd.DataFrame()


def fetch_from_akshare(code: str) -> pd.DataFrame:
    try:
        import akshare as ak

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
    except Exception as e:
        print(f"[akshare] failed: {e}")
        return pd.DataFrame()


def fetch_from_qq_kline(code: str) -> dict | None:
    url = "https://web.ifzq.gtimg.cn/appstock/app/hkfqkline/get"
    params = {"param": f"hk{code},day,,,130,qfq"}
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        r = requests.get(url, params=params, headers=headers, timeout=15)
        r.raise_for_status()
        data = r.json()
        rows = (
            data.get("data", {})
            .get(f"hk{code}", {})
            .get("qfqday")
            or data.get("data", {}).get(f"hk{code}", {}).get("day")
        )
        if not rows:
            return None

        dates, ohlc, volumes = [], [], []
        for row in rows:
            # [date, open, close, high, low, volume]
            d = row[0]
            o, c, h, l = float(row[1]), float(row[2]), float(row[3]), float(row[4])
            v = int(float(row[5])) if len(row) > 5 else 0
            dates.append(d)
            ohlc.append([round(o, 3), round(c, 3), round(l, 3), round(h, 3)])
            volumes.append(v)

        return {
            "symbol": SYMBOL,
            "name": NAME,
            "source": "qq_hkfqkline",
            "dates": dates,
            "ohlc": ohlc,
            "volumes": volumes,
        }
    except Exception as e:
        print(f"[qq_kline] failed: {e}")
        return None


def main():
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    df = fetch_from_yfinance(SYMBOL)
    if not df.empty:
        payload = {
            "symbol": SYMBOL,
            "name": NAME,
            "source": "yfinance",
            "dates": [d.strftime("%Y-%m-%d") for d in df.index],
            "ohlc": [
                [round(float(o), 3), round(float(c), 3), round(float(l), 3), round(float(h), 3)]
                for o, c, l, h in zip(df["Open"], df["Close"], df["Low"], df["High"])
            ],
            "volumes": [int(float(v)) for v in df["Volume"]],
        }
        OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Saved {len(payload['dates'])} rows from yfinance")
        return

    df = fetch_from_akshare(AK_CODE)
    if not df.empty:
        payload = {
            "symbol": SYMBOL,
            "name": NAME,
            "source": "akshare_hk_daily",
            "dates": [d.strftime("%Y-%m-%d") for d in df.index],
            "ohlc": [
                [round(float(o), 3), round(float(c), 3), round(float(l), 3), round(float(h), 3)]
                for o, c, l, h in zip(df["Open"], df["Close"], df["Low"], df["High"])
            ],
            "volumes": [int(float(v)) for v in df["Volume"]],
        }
        OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Saved {len(payload['dates'])} rows from akshare_hk_daily")
        return

    qq_payload = fetch_from_qq_kline(AK_CODE)
    if qq_payload and qq_payload["dates"]:
        OUT_PATH.write_text(json.dumps(qq_payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Saved {len(qq_payload['dates'])} rows from qq_hkfqkline")
        return

    if OUT_PATH.exists():
        print("All sources empty; keeping existing latest.json.")
        return

    fallback = {
        "symbol": SYMBOL,
        "name": f"{NAME} (Fallback)",
        "source": "fallback",
        "dates": ["2026-12-22", "2026-12-23", "2026-12-24"],
        "ohlc": [
            [409.0, 405.0, 402.0, 411.5],
            [406.0, 412.0, 404.5, 414.0],
            [412.0, 418.0, 410.0, 420.0],
        ],
        "volumes": [15400000, 21000000, 24500000],
    }
    OUT_PATH.write_text(json.dumps(fallback, ensure_ascii=False, indent=2), encoding="utf-8")
    print("All sources empty; wrote initial fallback latest.json.")


if __name__ == "__main__":
    main()
