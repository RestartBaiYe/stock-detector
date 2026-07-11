"""
Backtesting engine to evaluate peak/trough detection strategy performance.
Simulates trading based on detected signals and compares against buy-and-hold.
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Tuple
from dataclasses import dataclass, field

from detector import DetectionResult, detect_all


@dataclass
class Trade:
    entry_date: pd.Timestamp
    exit_date: pd.Timestamp
    entry_price: float
    exit_price: float
    shares: int = 100
    profit_pct: float = 0.0
    profit_amount: float = 0.0


@dataclass
class BacktestResult:
    total_return_pct: float = 0.0
    total_trades: int = 0
    win_rate_pct: float = 0.0
    avg_profit_pct: float = 0.0
    max_drawdown_pct: float = 0.0
    sharpe_ratio: float = 0.0
    buy_hold_return_pct: float = 0.0
    trades: List[Trade] = field(default_factory=list)
    equity_curve: List[float] = field(default_factory=list)
    signal_returns: List[Dict] = field(default_factory=list)


def run_backtest(df: pd.DataFrame, swing_pct: float = 0.03,
                 extrema_order: int = 5, initial_capital: float = 100000,
                 shares_per_trade: int = 100) -> BacktestResult:
    """
    Run backtest using detected turning points as trading signals.
    Strategy: Buy at confirmed troughs, sell at confirmed peaks.
    """
    result = detect_all(df, swing_pct=swing_pct, extrema_order=extrema_order)
    close = df["Close"].values
    dates = df.index

    signals = ["hold"] * len(df)
    for p in result.peaks:
        if p.confirmed and p.index < len(signals):
            signals[p.index] = "sell"
    for t in result.troughs:
        if t.confirmed and t.index < len(signals):
            signals[t.index] = "buy"

    cash = initial_capital
    position = 0
    equity = []
    trades = []
    trade_start = None

    for i in range(len(close)):
        sig = signals[i]
        if sig == "buy" and position == 0 and cash >= close[i] * shares_per_trade:
            position = shares_per_trade
            cash -= close[i] * shares_per_trade
            trade_start = i
        elif sig == "sell" and position > 0:
            cash += close[i] * position
            if trade_start is not None:
                profit_pct = (close[i] - close[trade_start]) / close[trade_start] * 100
                trades.append(Trade(
                    entry_date=dates[trade_start], exit_date=dates[i],
                    entry_price=close[trade_start], exit_price=close[i],
                    shares=position, profit_pct=round(profit_pct, 2),
                    profit_amount=round((close[i] - close[trade_start]) * position, 2)
                ))
            position = 0
            trade_start = None
        equity.append(cash + position * close[i])

    if position > 0:
        cash += close[-1] * position
        if trade_start is not None:
            profit_pct = (close[-1] - close[trade_start]) / close[trade_start] * 100
            trades.append(Trade(
                entry_date=dates[trade_start], exit_date=dates[-1],
                entry_price=close[trade_start], exit_price=close[-1],
                shares=position, profit_pct=round(profit_pct, 2),
                profit_amount=round((close[-1] - close[trade_start]) * position, 2)
            ))
        position = 0

    final_equity = equity[-1] if equity else initial_capital
    total_return = (final_equity - initial_capital) / initial_capital * 100
    buy_hold_return = (close[-1] - close[0]) / close[0] * 100

    winners = [t for t in trades if t.profit_pct > 0]
    win_rate = len(winners) / len(trades) * 100 if trades else 0
    avg_profit = np.mean([t.profit_pct for t in trades]) if trades else 0

    equity_arr = np.array(equity)
    peak = np.maximum.accumulate(equity_arr)
    drawdown = (equity_arr - peak) / peak * 100
    max_dd = float(np.min(drawdown)) if len(drawdown) > 0 else 0.0

    returns = np.diff(equity_arr) / equity_arr[:-1]
    sharpe = float(np.mean(returns) / np.std(returns) * np.sqrt(252)) if np.std(returns) > 0 else 0.0

    signal_returns = _build_signal_returns(df, result)

    return BacktestResult(
        total_return_pct=round(total_return, 2),
        total_trades=len(trades),
        win_rate_pct=round(win_rate, 2),
        avg_profit_pct=round(avg_profit, 2),
        max_drawdown_pct=round(max_dd, 2),
        sharpe_ratio=round(sharpe, 2),
        buy_hold_return_pct=round(buy_hold_return, 2),
        trades=trades,
        equity_curve=[round(float(e), 2) for e in equity],
        signal_returns=signal_returns
    )


def _build_signal_returns(df: pd.DataFrame, result: DetectionResult) -> List[Dict]:
    """Build list of signal points with forward returns for evaluation."""
    close = df["Close"].values
    dates = df.index
    items = []
    forward_periods = [1, 3, 5, 10]

    for tp in result.peaks + result.troughs:
        item = {
            "date": str(tp.date.date()),
            "price": tp.price,
            "type": tp.tp_type,
            "strength": tp.strength,
        }
        idx = tp.index
        for period in forward_periods:
            future_idx = idx + period
            if future_idx < len(close):
                fwd_return = (close[future_idx] - close[idx]) / close[idx] * 100
                item[f"fwd_{period}d"] = round(fwd_return, 2)
            else:
                item[f"fwd_{period}d"] = None
        items.append(item)
    return items


def optimize_params(df: pd.DataFrame) -> Dict[str, float]:
    """Simple grid search to find optimal detection parameters."""
    best_return = -np.inf
    best_params = {"swing_pct": 0.03, "extrema_order": 5}
    for swing_pct in [0.01, 0.02, 0.03, 0.05, 0.07]:
        for order in [3, 5, 7, 10]:
            bt = run_backtest(df, swing_pct=swing_pct, extrema_order=order)
            if bt.total_return_pct > best_return:
                best_return = bt.total_return_pct
                best_params = {"swing_pct": swing_pct, "extrema_order": order}
    return best_params
