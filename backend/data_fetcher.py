"""
Stock data fetcher supporting US stocks (yfinance) and Chinese A-shares (akshare).
"""

import pandas as pd
import yfinance as yf
from typing import Optional
from datetime import datetime, timedelta


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure consistent column naming across different data sources."""
    cols = {str(c).lower().strip(): str(c) for c in df.columns}
    rename_map = {}
    if "open" in cols:
        rename_map[cols["open"]] = "Open"
    if "high" in cols:
        rename_map[cols["high"]] = "High"
    if "low" in cols:
        rename_map[cols["low"]] = "Low"
    if "close" in cols:
        rename_map[cols["close"]] = "Close"
    if "volume" in cols:
        rename_map[cols["volume"]] = "Volume"
    if rename_map:
        df = df.rename(columns=rename_map)
    return df


def fetch_us_stock(symbol: str, period: str = "6mo", interval: str = "1d") -> Optional[pd.DataFrame]:
    """
    Fetch US stock data via yfinance.
    Args:
        symbol: Stock ticker, e.g. "AAPL", "TSLA", "SPY"
        period: Data period: 1d,5d,1mo,3mo,6mo,1y,2y,5y,10y,ytd,max
        interval: Data interval: 1m,2m,5m,15m,30m,60m,90m,1h,1d,5d,1wk,1mo,3mo
    """
    ticker = yf.Ticker(symbol)
    df = ticker.history(period=period, interval=interval)
    if df.empty:
        return None
    df = _normalize_columns(df)
    df.index = pd.to_datetime(df.index)
    return df[["Open", "High", "Low", "Close", "Volume"]]


def fetch_cn_stock(symbol: str, period: str = "daily", start_date: Optional[str] = None,
                   end_date: Optional[str] = None) -> Optional[pd.DataFrame]:
    """
    Fetch Chinese A-share stock data via akshare.
    Args:
        symbol: Stock code, e.g. "000001" (Ping An Bank), "600519" (Kweichow Moutai)
        period: Data frequency: daily, weekly, monthly
        start_date: Start date in YYYYMMDD format
        end_date: End date in YYYYMMDD format
    """
    try:
        import akshare as ak
    except ImportError:
        return None

    if end_date is None:
        end_date = datetime.now().strftime("%Y%m%d")
    if start_date is None:
        start_date = (datetime.now() - timedelta(days=365)).strftime("%Y%m%d")

    try:
        df = ak.stock_zh_a_hist(symbol=symbol, period=period,
                                start_date=start_date, end_date=end_date, adjust="qfq")
        if df is None or df.empty:
            return None
        col_map = {
            "RIQi": "Date", "KaiPan": "Open", "ShouPan": "Close",
            "ZuiGao": "High", "ZuiDi": "Low", "ChengJiaoLiang": "Volume"
        }
        df = df.rename(columns=col_map)
        df["Date"] = pd.to_datetime(df["Date"])
        df = df.set_index("Date")
        for c in ["Open", "High", "Low", "Close", "Volume"]:
            df[c] = pd.to_numeric(df[c], errors="coerce")
        return df[["Open", "High", "Low", "Close", "Volume"]].dropna()
    except Exception:
        return None


def fetch_stock(symbol: str, market: str = "us", **kwargs) -> Optional[pd.DataFrame]:
    """Unified interface for fetching stock data."""
    if market == "us":
        return fetch_us_stock(symbol, **kwargs)
    elif market == "cn":
        return fetch_cn_stock(symbol, **kwargs)
    else:
        raise ValueError(f"Unsupported market: {market}")
