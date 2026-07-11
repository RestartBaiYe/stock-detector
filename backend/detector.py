"""
Peak and trough detection engine using multi-dimensional analysis.

Detects key turning points (highs and lows) using multiple algorithms:
1. Rolling-window local extrema
2. Zigzag / swing-point detection
3. Support & resistance level clustering
4. Volume-confirmed reversals
"""

import numpy as np
import pandas as pd
from typing import Tuple, List, Dict
from dataclasses import dataclass, field
from scipy.signal import argrelextrema
from scipy.cluster.hierarchy import fcluster, linkage


@dataclass
class TurningPoint:
    """A detected peak or trough."""
    index: int
    date: pd.Timestamp
    price: float
    tp_type: str  # "peak" or "trough"
    strength: float = 1.0
    confirmed: bool = False


@dataclass
class DetectionResult:
    peaks: List[TurningPoint] = field(default_factory=list)
    troughs: List[TurningPoint] = field(default_factory=list)
    support_levels: List[float] = field(default_factory=list)
    resistance_levels: List[float] = field(default_factory=list)
    current_signal: str = "hold"
    signal_confidence: float = 0.0


def detect_local_extrema(prices: np.ndarray, order: int = 5) -> Tuple[np.ndarray, np.ndarray]:
    """Detect local maxima and minima using rolling-window comparison."""
    if len(prices) < 2 * order + 1:
        return np.array([], dtype=int), np.array([], dtype=int)
    peak_idx = argrelextrema(prices, np.greater, order=order)[0]
    trough_idx = argrelextrema(prices, np.less, order=order)[0]
    return peak_idx, trough_idx


def detect_swing_points(df: pd.DataFrame, swing_pct: float = 0.03,
                        use_high_low: bool = True) -> Tuple[np.ndarray, np.ndarray]:
    """
    Zigzag-style swing point detection.
    Identifies turning points where price reverses by at least swing_pct.
    """
    if use_high_low:
        high = df["High"].values
        low = df["Low"].values
    else:
        high = df["Close"].values
        low = df["Close"].values

    n = len(high)
    peaks, troughs = [], []
    last_extreme_price = high[0]
    last_extreme_idx = 0
    direction = 1

    for i in range(1, n):
        if direction == 1:
            if high[i] > last_extreme_price:
                last_extreme_price = high[i]
                last_extreme_idx = i
            elif low[i] < last_extreme_price * (1 - swing_pct):
                peaks.append(last_extreme_idx)
                troughs.append(i)
                last_extreme_price = low[i]
                last_extreme_idx = i
                direction = -1
        else:
            if low[i] < last_extreme_price:
                last_extreme_price = low[i]
                last_extreme_idx = i
            elif high[i] > last_extreme_price * (1 + swing_pct):
                troughs.append(last_extreme_idx)
                peaks.append(i)
                last_extreme_price = high[i]
                last_extreme_idx = i
                direction = 1

    return np.array(peaks, dtype=int), np.array(troughs, dtype=int)


def detect_support_resistance(prices: np.ndarray, n_clusters: int = 5) -> Tuple[List[float], List[float]]:
    """Detect support/resistance levels by clustering local extrema prices."""
    peak_idx, trough_idx = detect_local_extrema(prices, order=3)
    supports, resistances = [], []

    if len(trough_idx) >= 3:
        trough_prices = prices[trough_idx].reshape(-1, 1)
        try:
            Z = linkage(trough_prices, method="ward")
            labels = fcluster(Z, n_clusters, criterion="maxclust")
            for lbl in range(1, n_clusters + 1):
                cluster_prices = trough_prices[labels == lbl]
                if len(cluster_prices) >= 2:
                    supports.append(float(np.mean(cluster_prices)))
            supports.sort()
        except Exception:
            pass

    if len(peak_idx) >= 3:
        peak_prices = prices[peak_idx].reshape(-1, 1)
        try:
            Z = linkage(peak_prices, method="ward")
            labels = fcluster(Z, n_clusters, criterion="maxclust")
            for lbl in range(1, n_clusters + 1):
                cluster_prices = peak_prices[labels == lbl]
                if len(cluster_prices) >= 2:
                    resistances.append(float(np.mean(cluster_prices)))
            resistances.sort()
        except Exception:
            pass

    return supports, resistances


def volume_confirmation(df: pd.DataFrame, peak_idx: np.ndarray,
                        trough_idx: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Filter peaks/troughs by volume confirmation."""
    volume = df["Volume"].values
    if len(volume) < 10:
        return peak_idx, trough_idx

    vol_ma = pd.Series(volume).rolling(window=20, min_periods=5).mean().values
    vol_std = pd.Series(volume).rolling(window=20, min_periods=5).std().values
    vol_threshold = vol_ma + 0.5 * vol_std

    confirmed_peaks = [i for i in peak_idx if i < len(vol_threshold) and volume[i] > vol_threshold[i]]
    confirmed_troughs = [i for i in trough_idx if i < len(vol_threshold) and volume[i] > vol_ma[i]]
    return np.array(confirmed_peaks), np.array(confirmed_troughs)


def _generate_signal(df: pd.DataFrame, peaks: List[TurningPoint],
                     troughs: List[TurningPoint],
                     supports: List[float], resistances: List[float]) -> Tuple[str, float]:
    """Generate buy/sell/hold signal from detected patterns."""
    close = df["Close"].values
    current_price = close[-1]

    near_support = any(abs(current_price - s) / s < 0.03 for s in supports)
    near_resistance = any(abs(current_price - r) / r < 0.03 for r in resistances)

    recent_troughs = [t for t in troughs if t.index > len(close) - 20]
    recent_peaks = [p for p in peaks if p.index > len(close) - 20]

    ma5 = pd.Series(close).rolling(5).mean().iloc[-1]
    ma20 = pd.Series(close).rolling(20).mean().iloc[-1]
    trend_up = ma5 > ma20

    delta = pd.Series(close).diff()
    gain = delta.where(delta > 0, 0.0).rolling(14).mean().iloc[-1]
    loss = (-delta.where(delta < 0, 0.0)).rolling(14).mean().iloc[-1]
    rs = gain / loss if loss != 0 else 10
    rsi = 100 - (100 / (1 + rs))

    confidence = 0.5
    signal = "hold"

    if near_support and recent_troughs and trend_up and rsi < 40:
        signal = "buy"
        confidence = min(0.9, 0.5 + 0.15 + 0.15 + 0.1)
    elif near_resistance and recent_peaks and not trend_up and rsi > 60:
        signal = "sell"
        confidence = min(0.9, 0.5 + 0.15 + 0.15 + 0.1)
    elif near_support and rsi < 50:
        signal = "buy"
        confidence = 0.6
    elif near_resistance and rsi > 50:
        signal = "sell"
        confidence = 0.6

    return signal, round(confidence, 2)


def detect_all(df: pd.DataFrame, swing_pct: float = 0.03,
               extrema_order: int = 5, confirm_volume: bool = True) -> DetectionResult:
    """Run all detection algorithms and merge results."""
    close = df["Close"].values
    dates = df.index

    local_peaks, local_troughs = detect_local_extrema(close, order=extrema_order)
    swing_peaks, swing_troughs = detect_swing_points(df, swing_pct=swing_pct)

    all_peak_idx = np.unique(np.concatenate([local_peaks, swing_peaks]))
    all_trough_idx = np.unique(np.concatenate([local_troughs, swing_troughs]))

    if confirm_volume:
        all_peak_idx, all_trough_idx = volume_confirmation(df, all_peak_idx, all_trough_idx)

    peak_set, trough_set = set(swing_peaks), set(swing_troughs)

    peaks = []
    for i in all_peak_idx:
        strength = 0.7 + 0.3 * (i in peak_set)
        peaks.append(TurningPoint(
            index=int(i), date=dates[i], price=float(close[i]),
            tp_type="peak", strength=strength, confirmed=True
        ))

    troughs = []
    for i in all_trough_idx:
        strength = 0.7 + 0.3 * (i in trough_set)
        troughs.append(TurningPoint(
            index=int(i), date=dates[i], price=float(close[i]),
            tp_type="trough", strength=strength, confirmed=True
        ))

    support_levels, resistance_levels = detect_support_resistance(close, n_clusters=4)
    signal, confidence = _generate_signal(df, peaks, troughs, support_levels, resistance_levels)

    return DetectionResult(
        peaks=peaks, troughs=troughs,
        support_levels=support_levels,
        resistance_levels=resistance_levels,
        current_signal=signal,
        signal_confidence=confidence
    )
