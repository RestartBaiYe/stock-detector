import React from "react"

export default function IndicatorsPanel({ indicators }) {
  if (!indicators) return null
  const { macd = {}, rsi = {}, bollinger = {}, moving_averages: ma = {}, volume: vol = {}, atr = {}, kdj = {} } = indicators

  return (
    <div style={{ padding: "20px 24px", borderRadius: 12, background: "#0f172a", border: "1px solid #1e293b" }}>
      <h3 style={{ fontSize: 15, fontWeight: 700, color: "#cbd5e1", margin: "0 0 4px 0" }}>技术指标详情</h3>
      <div style={{ fontSize: 11, color: "#94a3b8", marginBottom: 18 }}>七项核心指标综合评估，每项独立展示当前值和趋势方向</div>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(230px, 1fr))", gap: 14, fontSize: 13 }}>
        <Card title="MACD 趋势" color="#3b82f6" icon="📊" hint="DIF上穿DEA=金叉看涨，柱状线放大=趋势加速">
          <R l="DIF(快线)" v={macd.macd} /><R l="DEA(慢线)" v={macd.signal} /><R l="柱状线" v={macd.histogram} />
          <Badge v={macd.trend} good="bullish" />
        </Card>
        <Card title="RSI 强弱" color="#f59e0b" icon="📈" hint="<30超卖(买点)，>70超买(卖点)，50为中枢">
          <R l="RSI(14)" v={rsi.value} />
          <Badge v={rsi.signal} good="oversold" bad="overbought" />
        </Card>
        <Card title="布林带 波动" color="#8b5cf6" icon="〰️" hint="价格在下轨附近=超跌反弹，在上轨附近=超买回调">
          <R l="上轨" v={bollinger.upper} /><R l="中轨(MA20)" v={bollinger.middle} /><R l="下轨" v={bollinger.lower} />
          <R l="位置" v={((bollinger.position || 0) * 100).toFixed(0) + "%"} />
        </Card>
        <Card title="均线系统" color="#06b6d4" icon="📉" hint="MA5>MA10>MA20=多头排列，反之为空头排列">
          <R l="MA5(周线)" v={ma.ma5} /><R l="MA10(双周)" v={ma.ma10} /><R l="MA20(月线)" v={ma.ma20} />
          {ma.ma60 && <R l="MA60(季线)" v={ma.ma60} />}
          <Badge v={ma.trend} good="uptrend" />
        </Card>
        <Card title="成交量分析" color="#10b981" icon="📊" hint="量比>1.5=放量，<0.5=缩量；OBV上升=资金流入">
          <R l="量比(vs20日)" v={vol.volume_ratio} /><R l="成交趋势" v={vol.volume_trend} />
          <R l="OBV方向" v={vol.obv_trend === "up" ? "资金流入 ↑" : "资金流出 ↓"} />
        </Card>
        <Card title="KDJ 摆动" color="#ec4899" icon="🔄" hint="J>100超买，J<0超卖；K上穿D=金叉">
          <R l="K/D/J" v={`${kdj.k?.toFixed(0) || "-"}/${kdj.d?.toFixed(0) || "-"}/${kdj.j?.toFixed(0) || "-"}`} />
          <Badge v={kdj.signal} />
        </Card>
        <Card title="ATR 风险" color="#ef4444" icon="⚠️" hint="平均真实波幅，>5%=高波动，<3%=低波动">
          <R l="ATR值" v={atr.atr} /><R l="波动率" v={(atr.atr_pct || 0) + "%"} />
          <div style={{ marginTop: 6, fontWeight: 700, fontSize: 13, color: atr.risk_level === "high" ? "#ef4444" : atr.risk_level === "medium" ? "#f59e0b" : "#22c55e" }}>
            {atr.risk_level === "high" ? "⚠ 高风险" : atr.risk_level === "medium" ? "⚡ 中等风险" : "✓ 低风险"}
          </div>
        </Card>
      </div>
    </div>
  )
}

function Card({ title, color, icon, hint, children }) {
  return (
    <div style={{ padding: "14px 16px", borderRadius: 10, background: "#1e293b", border: "1px solid #334155" }}>
      <div style={{ fontSize: 12, fontWeight: 800, color, marginBottom: 2, display: "flex", alignItems: "center", gap: 6 }}>
        <span>{icon}</span>{title}
      </div>
      {hint && <div style={{ fontSize: 11, color: "#94a3b8", marginBottom: 10, lineHeight: 1.4 }}>{hint}</div>}
      {children}
    </div>
  )
}

function R({ l, v }) {
  return <div style={{ display: "flex", justifyContent: "space-between", padding: "2px 0", color: "#cbd5e1", fontSize: 12 }}>
    <span style={{ color: "#64748b" }}>{l}</span><span style={{ fontWeight: 500 }}>{v != null ? v : "-"}</span>
  </div>
}

function Badge({ v, good, bad }) {
  if (!v) return null
  // Backend now returns Chinese labels, determine color from content
  const text = String(v)
  const isGood = text.includes("?") || text.includes("?") || text.includes("?") || text.includes("??") || text.includes("??")
  const isBad = text.includes("?") || text.includes("?") || text.includes("?") || text.includes("??") || text.includes("??") || text.includes("???")
  const c = isGood ? "#22c55e" : isBad ? "#ef4444" : "#94a3b8"
  return <div style={{ marginTop: 6, fontWeight: 700, fontSize: 12, color: c, background: c + "15", padding: "4px 10px", borderRadius: 6, display: "inline-block" }}>{text}</div>
}
