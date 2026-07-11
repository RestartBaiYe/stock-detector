"""
Trading strategy recommendation engine.
Generates actionable buy/sell/hold signals with detailed reasoning
based on comprehensive technical analysis and turning point detection.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
from dataclasses import dataclass, field

from detector import DetectionResult, detect_all
from indicators import compute_all_indicators


@dataclass
class StrategySignal:
    action: str  # buy / sell / hold / strong_buy / strong_sell
    confidence: float = 0.5
    reasons: List[Dict[str, str]] = field(default_factory=list)
    target_price: float = 0.0
    stop_loss: float = 0.0
    risk_reward_ratio: float = 0.0
    suggested_position_pct: float = 0.0
    summary: str = ""


def generate_strategy(df: pd.DataFrame, swing_pct: float = 0.03,
                      extrema_order: int = 5) -> Dict:
    """
    Generate comprehensive trading strategy recommendation.

    Returns a detailed strategy report including:
    - Current signal with confidence level
    - Entry/exit price suggestions
    - Stop-loss placement
    - Position sizing recommendation
    - Risk/reward assessment
    - Detailed reasoning for the recommendation
    """
    close = df["Close"].values
    current_price = close[-1]
    dates = df.index

    # Run peak/trough detection
    detection = detect_all(df, swing_pct=swing_pct, extrema_order=extrema_order)

    # Compute all technical indicators
    indicators = compute_all_indicators(df)

    # Build signal scoring system
    score, reasons = _score_indicators(indicators, detection, current_price, df)

    # Determine action
    action, confidence, action_reason = _determine_action(score, detection, indicators)

    reasons.insert(0, action_reason)

    # Calculate target and stop-loss
    target_price, stop_loss = _calculate_targets(close, detection, indicators)
    risk = abs(current_price - stop_loss)
    reward = abs(target_price - current_price)
    risk_reward = round(reward / risk, 2) if risk > 0 else 0

    # Position sizing
    position_pct = _calculate_position_size(confidence, indicators["atr"]["risk_level"],
                                            indicators["atr"]["atr_pct"])

    # Summary
    summary = _generate_summary(action, confidence, detection, indicators, current_price)

    return {
        "action": action,
        "confidence": round(confidence, 2),
        "score": round(score, 2),
        "reasons": reasons,
        "current_price": round(float(current_price), 2),
        "target_price": round(target_price, 2),
        "stop_loss": round(stop_loss, 2),
        "risk_reward_ratio": risk_reward,
        "suggested_position_pct": round(position_pct, 1),
        "summary": summary,
        "indicators": indicators,
        "detection": {
            "peaks": [{"date": str(p.date.date()), "price": round(p.price, 2)} for p in detection.peaks],
            "troughs": [{"date": str(t.date.date()), "price": round(t.price, 2)} for t in detection.troughs],
            "support_levels": [round(s, 2) for s in detection.support_levels],
            "resistance_levels": [round(r, 2) for r in detection.resistance_levels],
        }
    }


def _score_indicators(indicators: Dict, detection: DetectionResult,
                      current_price: float, df: pd.DataFrame) -> Tuple[float, List[Dict]]:
    """Score each technical indicator and collect reasoning."""
    close = df["Close"].values
    score = 0.0
    reasons = []

    # MACD (score: -2 to +2)
    macd = indicators["macd"]
    if macd["trend"] == "????":
        score += 2.0
        reasons.append({"icon": "MACD", "signal": "强烈看涨",
                        "detail": f"MACD柱状线走强(DIF={macd['macd']})，动能增强"})
    elif macd["trend"] == "????":
        score += 1.0
        reasons.append({"icon": "MACD", "signal": "温和看涨",
                        "detail": "MACD在零轴上方但动能减弱，趋势可能放缓"})
    elif macd["trend"] == "????":
        score -= 2.0
        reasons.append({"icon": "MACD", "signal": "强烈看跌",
                        "detail": f"MACD柱状线加速走弱，下跌动能增强"})
    elif macd["trend"] == "????":
        score -= 1.0
        reasons.append({"icon": "MACD", "signal": "温和看跌",
                        "detail": "MACD在零轴下方但减速，可能酝酿反弹"})

    # RSI (score: -2 to +2)
    rsi = indicators["rsi"]
    if rsi["signal"] == "????":
        score += 2.0
        reasons.append({"icon": "RSI", "signal": f"超卖 (RSI={rsi['value']})",
                        "detail": "RSI严重超卖，历史表明反弹概率较高"})
    elif rsi["signal"] == "??":
        score += 1.0
        reasons.append({"icon": "RSI", "signal": f"偏弱 (RSI={rsi['value']})",
                        "detail": "RSI处于弱势区间，接近超卖区域"})
    elif rsi["signal"] == "????":
        score -= 2.0
        reasons.append({"icon": "RSI", "signal": f"超买 (RSI={rsi['value']})",
                        "detail": "RSI严重超买，回调风险增加"})
    elif rsi["signal"] == "??":
        score -= 1.0
        reasons.append({"icon": "RSI", "signal": f"偏强 (RSI={rsi['value']})",
                        "detail": "RSI处于强势区间，关注是否过热"})

    # Bollinger Bands (score: -1 to +1)
    bb = indicators["bollinger"]
    if bb["position"] <= 0.1:
        score += 1.0
        reasons.append({"icon": "布林带", "signal": "触及下轨",
                        "detail": f"价格在布林下轨附近(位置{bb['position']:.0%})，有反弹需求"})
    elif bb["position"] >= 0.9:
        score -= 1.0
        reasons.append({"icon": "布林带", "signal": "触及上轨",
                        "detail": f"价格在布林上轨附近(位置{bb['position']:.0%})，有回落压力"})

    # Moving Averages (score: -2 to +2)
    ma = indicators["moving_averages"]
    if ma["trend"] == "????":
        score += 2.0
        reasons.append({"icon": "均线", "signal": "多头排列",
                        "detail": "MA5>MA10>MA20>MA60，典型上升趋势"})
    elif ma["trend"] == "??":
        score += 1.0
        reasons.append({"icon": "均线", "signal": "偏多排列",
                        "detail": "短期均线在长期均线上方，趋势向上"})
    elif ma["trend"] == "????":
        score -= 2.0
        reasons.append({"icon": "均线", "signal": "空头排列",
                        "detail": "MA5<MA10<MA20<MA60，典型下降趋势"})
    elif ma["trend"] == "??":
        score -= 1.0
        reasons.append({"icon": "均线", "signal": "偏空排列",
                        "detail": "短期均线在长期均线下方，趋势向下"})

    # Volume (score: -1 to +1)
    vol = indicators["volume"]
    vol_ratio = vol["volume_ratio"]
    if current_price > close[-2] if len(df) > 1 else current_price:
        if vol_ratio > 1.5:
            score += 1.0
            reasons.append({"icon": "成交量", "signal": "放量上涨",
                            "detail": f"成交量是20日均量的{vol_ratio:.1f}倍，价涨量增"})
    else:
        if vol_ratio > 1.5:
            score -= 1.0
            reasons.append({"icon": "成交量", "signal": "放量下跌",
                            "detail": f"成交量放大{vol_ratio:.1f}倍伴随价格下跌，出货迹象"})
        if vol_ratio < 0.5:
            score += 0.5
            reasons.append({"icon": "成交量", "signal": "缩量",
                            "detail": "成交量萎缩至极低水平，可能接近底部"})

    # KDJ (score: -1 to +1)
    kdj = indicators["kdj"]
    if kdj["signal"] == "??":
        score += 1.0
        reasons.append({"icon": "KDJ", "signal": "超卖区",
                        "detail": f"KDJ({kdj['k']:.0f},{kdj['d']:.0f},{kdj['j']:.0f}) 在超卖区"})
    elif kdj["signal"] == "??":
        score -= 1.0
        reasons.append({"icon": "KDJ", "signal": "超买区",
                        "detail": f"KDJ({kdj['k']:.0f},{kdj['d']:.0f},{kdj['j']:.0f}) 在超买区"})

    # Detection signals (score: -2 to +2)
    if detection.current_signal == "buy":
        score += 2.0
        reasons.append({"icon": "起落点", "signal": "买入信号",
                        "detail": "价格接近支撑位且检测到底部形态"})
    elif detection.current_signal == "sell":
        score -= 2.0
        reasons.append({"icon": "起落点", "signal": "卖出信号",
                        "detail": "价格接近阻力位且检测到顶部形态"})

    # OBV
    if indicators["volume"]["obv_trend"] == "up":
        score += 0.5
        reasons.append({"icon": "OBV", "signal": "资金流入",
                        "detail": "能量潮(OBV)上升，资金持续入场"})
    elif indicators["volume"]["obv_trend"] == "down":
        score -= 0.5
        reasons.append({"icon": "OBV", "signal": "资金流出",
                        "detail": "能量潮(OBV)下降，资金持续离场"})

    return score, reasons


def _determine_action(score: float, detection: DetectionResult,
                      indicators: Dict) -> Tuple[str, float, Dict]:
    """Convert aggregate score to action and confidence."""
    if score >= 6:
        action = "strong_buy"
        confidence = min(0.95, 0.6 + score * 0.03)
        reason = {"icon": "综合", "signal": "强烈买入",
                  "detail": f"多项指标共振看多(评分{score:.0f})，建议积极建仓"}
    elif score >= 3:
        action = "buy"
        confidence = min(0.85, 0.5 + score * 0.05)
        reason = {"icon": "综合", "signal": "买入",
                  "detail": f"多数指标偏多(评分{score:.0f})，可择机介入"}
    elif score >= 1:
        action = "buy_light"
        confidence = 0.45 + score * 0.05
        reason = {"icon": "综合", "signal": "轻仓试探",
                  "detail": f"部分指标偏多(评分{score:.0f})，可小仓位参与"}
    elif score <= -6:
        action = "strong_sell"
        confidence = min(0.95, 0.6 + abs(score) * 0.03)
        reason = {"icon": "综合", "signal": "强烈卖出",
                  "detail": f"多项指标共振看空(评分{score:.0f})，建议清仓观望"}
    elif score <= -3:
        action = "sell"
        confidence = min(0.85, 0.5 + abs(score) * 0.05)
        reason = {"icon": "综合", "signal": "卖出",
                  "detail": f"多数指标偏空(评分{score:.0f})，应减仓或离场"}
    elif score <= -1:
        action = "sell_light"
        confidence = 0.45 + abs(score) * 0.05
        reason = {"icon": "综合", "signal": "减仓",
                  "detail": f"部分指标偏空(评分{score:.0f})，可适当降低仓位"}
    else:
        action = "hold"
        confidence = 0.5
        reason = {"icon": "综合", "signal": "观望",
                  "detail": "多空信号交织(评分近0)，建议持有现金等待更明确信号"}

    return action, confidence, reason


def _calculate_targets(close: np.ndarray, detection: DetectionResult,
                       indicators: Dict) -> Tuple[float, float]:
    """Calculate target price and stop-loss level."""
    current = close[-1]

    # Target: nearest resistance or recent swing high
    targets = [r for r in detection.resistance_levels if r > current]
    if targets:
        target = min(targets)
        # If current is very close to resistance, use next level
        if (target - current) / current < 0.02 and len(targets) > 1:
            target = sorted(targets)[1]
    else:
        # Use ATR-based projection
        atr = indicators["atr"]["atr"]
        target = current + atr * 3

    # Stop-loss: nearest support or recent swing low
    supports = [s for s in detection.support_levels if s < current]
    if supports:
        stop = max(supports)
        if (current - stop) / current < 0.02 and len(supports) > 1:
            stop = sorted(supports, reverse=True)[1]
    else:
        atr = indicators["atr"]["atr"]
        stop = current - atr * 2

    return round(float(target), 2), round(float(stop), 2)


def _calculate_position_size(confidence: float, risk_level: str, atr_pct: float) -> float:
    """Calculate suggested position size based on risk."""
    base = confidence * 100  # 0-100%

    # Adjust for volatility
    if risk_level == "high" or atr_pct > 5:
        base *= 0.5
    elif risk_level == "medium" or atr_pct > 3:
        base *= 0.7

    return min(80, max(10, base))


def _generate_summary(action: str, confidence: float, detection: DetectionResult,
                      indicators: Dict, current_price: float) -> str:
    """Generate human-readable strategy summary in Chinese."""
    action_map = {
        "strong_buy": "强烈建议买入并持有",
        "buy": "建议在回调时分批买入",
        "buy_light": "可小仓位试探性建仓",
        "hold": "当前建议观望，等待明确信号",
        "sell_light": "建议适当减仓降低风险",
        "sell": "建议逐步卖出获利了结",
        "strong_sell": "强烈建议清仓离场观望",
    }

    action_text = action_map.get(action, "保持观望")

    sup_text = ""
    if detection.support_levels:
        sup_text = f"，最近的支撑位在¥{detection.support_levels[0]:.2f}"
    res_text = ""
    if detection.resistance_levels:
        res_text = f"，最近的压力位在¥{detection.resistance_levels[0]:.2f}"

    ma = indicators["moving_averages"]
    trend_text = "当前趋势" + {
        "????": "强劲向上（多头排列）",
        "??": "向上",
        "neutral": "震荡不明",
        "??": "向下",
        "????": "强劲向下（空头排列）",
    }.get(ma["trend"], "不明")

    return (f"【交易建议】{action_text}。"
            f"当前价格¥{current_price:.2f}，{trend_text}{sup_text}{res_text}。"
            f"综合信号置信度{confidence:.0%}。")
