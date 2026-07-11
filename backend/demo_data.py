import sys
sys.path.insert(0, 'C:\\Users\\Restart\\stock-detector\\backend')

import numpy as np
import pandas as pd
from datetime import datetime, timedelta


def generate_synthetic_data(symbol: str = "DEMO", days: int = 200, seed: int = None) -> pd.DataFrame:
    """Generate synthetic OHLCV data for demo/testing purposes."""
    if seed is not None:
        np.random.seed(seed)
    else:
        np.random.seed(abs(hash(symbol)) % 10000)

    n = days
    dates = [datetime.now() - timedelta(days=n - i) for i in range(n)]
    t = np.arange(n)
    trend = 100 + np.random.randn() * 0.03 * t
    cycle_amp = np.random.uniform(5, 20)
    cycle_period = np.random.uniform(30, 80)
    cycle = cycle_amp * np.sin(2 * np.pi * t / cycle_period)
    noise = np.random.randn(n) * np.random.uniform(2, 5)
    close = trend + cycle + noise

    high = close + np.abs(np.random.randn(n) * np.random.uniform(1, 5))
    low = close - np.abs(np.random.randn(n) * np.random.uniform(1, 5))
    open_p = low + np.random.rand(n) * (high - low)
    volume = np.abs(np.random.randn(n) * 1000000 + 5000000).astype(int)

    return pd.DataFrame(
        {"Open": open_p, "High": high, "Low": low, "Close": close, "Volume": volume},
        index=pd.DatetimeIndex(dates)
    )
