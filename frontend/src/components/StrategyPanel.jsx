import React from "react"

const SIGNAL_LABELS = {
  strong_buy: "强烈买入", buy: "买入", buy_light: "轻仓试探",
  hold: "观望", sell_light: "减仓", sell: "卖出", strong_sell: "强烈卖出"
}
const SIGNAL_COLORS = {
  strong_buy: "#22c55e", buy: "#4ade80", buy_light: "#86efac",
  hold: "#eab308", sell_light: "#fb923c", sell: "#f87171", strong_sell: "#ef4444"
}
const HINT = { fontSize: 11, color: "#94a3b8", marginTop: 3, lineHeight: 1.4 }

export default function StrategyPanel({ strategy, name }) {
  if (!strategy) return null
  const s = strategy
  const color = SIGNAL_COLORS[s.action] || "#eab308"
  return (
    <div style={{ padding: "24px 28px", borderRadius: 12, background: "#0f172a", border: "1px solid #1e293b", borderLeft: "6px solid " + color, boxShadow: "0 4px 20px rgba(0,0,0,0.2)" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: 20 }}>
        <div style={{ flex: "1 1 300px" }}>
          <div style={{ fontSize: 13, color: "#94a3b8", marginBottom: 6, fontWeight: 600 }}>交易信号</div>
          <div style={{ fontSize: 42, fontWeight: 900, color, letterSpacing: "-0.03em", lineHeight: 1.1 }}>{SIGNAL_LABELS[s.action] || s.action}</div>
          <div style={{ fontSize: 14, color: "#cbd5e1", marginTop: 10, lineHeight: 1.7 }}>
            <span>置信度 </span><b style={{ color, fontSize: 18 }}>{(s.confidence * 100).toFixed(0)}%</b>
            <span style={{ margin: "0 12px", color: "#334155" }}>|</span>
            <span>综合评分 </span><b style={{ color, fontSize: 18 }}>{s.score > 0 ? "+" : ""}{s.score.toFixed(0)}</b>
          </div>
          <div style={{ fontSize: 11, color: "#94a3b8", marginTop: 3, maxWidth: 500 }}>
            置信度=多个指标信号的一致性程度 | 评分=-10到+10，正值看多、负值看空
          </div>
          <div style={{ fontSize: 13, color: "#94a3b8", marginTop: 12, maxWidth: 540, lineHeight: 1.8, padding: "12px 16px", background: "rgba(255,255,255,0.03)", borderRadius: 8, border: "1px solid rgba(255,255,255,0.05)" }}>
            {s.summary}
          </div>
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(5, 1fr)", gap: 8 }}>
          <Met label="当前价格" value={"\u00a5" + s.current_price} hint="实时市场价格" />
          <Met label="目标价位" value={"\u00a5" + s.target_price} color="#22c55e" hint="上方最近阻力位，突破后看下一级" />
          <Met label="止损价位" value={"\u00a5" + s.stop_loss} color="#ef4444" hint="下方最近支撑位，跌破应止损" />
          <Met label="盈亏比" value={s.risk_reward_ratio} highlight={s.risk_reward_ratio >= 2} hint={s.risk_reward_ratio >= 2 ? "\u22652:1，值得参与" : "<2:1，需谨慎"} />
          <Met label="建议仓位" value={s.suggested_position_pct + "%"} hint="基于置信度和波动率计算" />
        </div>
      </div>
      {s.reasons && s.reasons.length > 0 && (
        <div style={{ marginTop: 22, borderTop: "1px solid #1e293b", paddingTop: 18 }}>
          <div style={{ fontSize: 13, color: "#64748b", marginBottom: 6, fontWeight: 600 }}>信号依据（各指标分析详情）</div>
          <div style={{ fontSize: 11, color: "#94a3b8", marginBottom: 12 }}>下方卡片显示了每项指标对当前信号的具体贡献</div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
            {s.reasons.map((r, i) => (
              <div key={i} style={{ padding: "10px 14px", borderRadius: 8, background: "#1e293b", border: "1px solid #334155", fontSize: 13, maxWidth: 290 }}>
                <div style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 4 }}>
                  <span style={{ fontWeight: 700, color: "#8b5cf6", fontSize: 12, background: "rgba(139,92,246,0.15)", padding: "2px 8px", borderRadius: 4 }}>{r.icon}</span>
                  <span style={{ fontWeight: 600, color: "#e2e8f0" }}>{r.signal}</span>
                </div>
                <div style={{ color: "#94a3b8", lineHeight: 1.6 }}>{r.detail}</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

function Met({ label, value, color, highlight, negative, hint }) {
  const c = highlight ? "#22c55e" : negative ? "#ef4444" : (color || "#e2e8f0")
  return (
    <div style={{ padding: "12px 14px", borderRadius: 8, background: "#1e293b", minWidth: 100, border: "1px solid #334155" }}>
      <div style={{ fontSize: 11, color: "#64748b", fontWeight: 500 }}>{label}</div>
      <div style={{ fontSize: 22, fontWeight: 800, marginTop: 4, color: c, letterSpacing: "-0.02em" }}>{value}</div>
      {hint && <div style={{ fontSize: 11, color: "#94a3b8", marginTop: 4, lineHeight: 1.4 }}>{hint}</div>}
    </div>
  )
}
