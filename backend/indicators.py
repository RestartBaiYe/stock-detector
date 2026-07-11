"""
Advanced technical indicator analysis engine - Chinese labels version.
"""

import numpy as np
import pandas as pd
from typing import Dict


def calc_macd(close: np.ndarray, fast: int = 12, slow: int = 26, signal: int = 9) -> Dict:
    ema_fast = pd.Series(close).ewm(span=fast, adjust=False).mean()
    ema_slow = pd.Series(close).ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    cur = histogram.values[-1]
    prev = histogram.values[-2] if len(histogram) > 1 else cur
    if cur > 0 and cur > prev: trend = "强势看涨"
    elif cur > 0: trend = "温和看涨"
    elif cur < 0 and cur < prev: trend = "强势看跌"
    else: trend = "温和看跌"
    return {"macd": round(float(macd_line.values[-1]), 4), "signal": round(float(signal_line.values[-1]), 4), "histogram": round(float(histogram.values[-1]), 4), "trend": trend}


def calc_rsi(close: np.ndarray, period: int = 14) -> Dict:
    delta = pd.Series(close).diff()
    gain = delta.where(delta > 0, 0.0)
    loss = (-delta.where(delta < 0, 0.0))
    avg_gain = gain.ewm(alpha=1 / period, adjust=False).mean().values[-1]
    avg_loss = loss.ewm(alpha=1 / period, adjust=False).mean().values[-1]
    rs = avg_gain / avg_loss if avg_loss != 0 else 100
    rsi = 100 - (100 / (1 + rs))
    if rsi >= 80: sig = "严重超买"
    elif rsi >= 70: sig = "超买"
    elif rsi <= 20: sig = "严重超卖"
    elif rsi <= 30: sig = "超卖"
    else: sig = "中性"
    return {"value": round(float(rsi), 2), "signal": sig}


def calc_bollinger(close: np.ndarray, period: int = 20, std: int = 2) -> Dict:
    ma = pd.Series(close).rolling(period).mean()
    std_val = pd.Series(close).rolling(period).std()
    upper = ma + std * std_val
    lower = ma - std * std_val
    cur_price = close[-1]
    cur_upper, cur_mid, cur_lower = upper.values[-1], ma.values[-1], lower.values[-1]
    bandwidth = cur_upper - cur_lower
    position = (cur_price - cur_lower) / bandwidth if bandwidth > 0 else 0.5
    return {"upper": round(float(cur_upper), 2), "middle": round(float(cur_mid), 2), "lower": round(float(cur_lower), 2), "position": round(float(position), 2), "width_pct": round(float(bandwidth / cur_mid * 100), 2) if cur_mid > 0 else 0}


def calc_moving_averages(close: np.ndarray) -> Dict:
    series = pd.Series(close)
    ma5 = series.rolling(5).mean().values[-1]
    ma10 = series.rolling(10).mean().values[-1]
    ma20 = series.rolling(20).mean().values[-1]
    ma60 = series.rolling(60).mean().values[-1]
    trend_score = 0
    if not np.isnan(ma5) and not np.isnan(ma10) and ma5 > ma10: trend_score += 1
    if not np.isnan(ma10) and not np.isnan(ma20) and ma10 > ma20: trend_score += 1
    if not np.isnan(ma20) and not np.isnan(ma60) and ma20 > ma60: trend_score += 1
    if not np.isnan(ma5) and not np.isnan(ma20) and ma5 > ma20: trend_score += 1
    if trend_score >= 3: trend = "多头排列"
    elif trend_score >= 2: trend = "偏多"
    elif trend_score <= 0: trend = "空头排列"
    elif trend_score <= 1: trend = "偏空"
    else: trend = "中性"
    return {"ma5": round(float(ma5), 2) if not np.isnan(ma5) else None, "ma10": round(float(ma10), 2) if not np.isnan(ma10) else None, "ma20": round(float(ma20), 2) if not np.isnan(ma20) else None, "ma60": round(float(ma60), 2) if not np.isnan(ma60) else None, "trend": trend, "trend_score": trend_score}


def calc_volume_analysis(df: pd.DataFrame) -> Dict:
    volume = df["Volume"].values
    close = df["Close"].values
    vol_ma20 = pd.Series(volume).rolling(20).mean().values[-1]
    vol_ratio = volume[-1] / vol_ma20 if vol_ma20 > 0 else 1.0
    if vol_ratio > 2.0: trend = "放量激增"
    elif vol_ratio > 1.5: trend = "放量增加"
    elif vol_ratio < 0.5: trend = "缩量"
    else: trend = "正常"
    obv = [0]
    for i in range(1, min(30, len(volume))):
        idx = -(len(volume) - i)
        if close[idx] > close[idx - 1]: obv.append(obv[-1] + volume[idx])
        elif close[idx] < close[idx - 1]: obv.append(obv[-1] - volume[idx])
        else: obv.append(obv[-1])
    obv_trend = "中性"
    if len(obv) > 5:
        slope = obv[-1] - obv[0]
        obv_trend = "流入" if slope > 0 else "流出"
    return {"volume_ratio": round(float(vol_ratio), 2), "volume_trend": trend, "obv_trend": obv_trend, "avg_volume_20": int(vol_ma20) if not np.isnan(vol_ma20) else 0}


def calc_atr(df: pd.DataFrame, period: int = 14) -> Dict:
    high, low, close = df["High"].values, df["Low"].values, df["Close"].values
    prev_close = np.roll(close, 1); prev_close[0] = close[0]
    tr = np.maximum(np.maximum(high - low, np.abs(high - prev_close)), np.abs(low - prev_close))
    atr = pd.Series(tr).ewm(alpha=1 / period, adjust=False).mean().values[-1]
    atr_pct = atr / close[-1] * 100
    if atr_pct > 5: risk = "高风险"
    elif atr_pct > 3: risk = "中风险"
    else: risk = "低风险"
    return {"atr": round(float(atr), 2), "atr_pct": round(float(atr_pct), 2), "risk_level": risk}


def calc_kdj(df: pd.DataFrame, period: int = 9) -> Dict:
    high, low, close = df["High"].values, df["Low"].values, df["Close"].values
    n = len(close)
    k_vals, d_vals = [50], [50]
    for i in range(1, min(period * 3, n)):
        idx = -(n - i)
        ws = max(0, idx - period + 1)
        hh = np.max(high[ws:idx + 1]); ll = np.min(low[ws:idx + 1])
        rsv = (close[idx] - ll) / (hh - ll) * 100 if hh != ll else 50
        k_vals.append(2 / 3 * k_vals[-1] + 1 / 3 * rsv)
        d_vals.append(2 / 3 * d_vals[-1] + 1 / 3 * k_vals[-2])
    k, d_val = k_vals[-1], d_vals[-1]
    j = 3 * k - 2 * d_val
    if j > 100: sig = "超买"
    elif j < 0: sig = "超卖"
    elif k > d_val: sig = "金叉看涨"
    elif k < d_val: sig = "死叉看跌"
    else: sig = "中性"
    return {"k": round(float(k), 2), "d": round(float(d_val), 2), "j": round(float(j), 2), "signal": sig}


def compute_all_indicators(df: pd.DataFrame) -> Dict:
    close = df["Close"].values
    return {"macd": calc_macd(close), "rsi": calc_rsi(close), "bollinger": calc_bollinger(close), "moving_averages": calc_moving_averages(close), "volume": calc_volume_analysis(df), "atr": calc_atr(df), "kdj": calc_kdj(df)}
