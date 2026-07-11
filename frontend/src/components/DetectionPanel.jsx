import React from "react"

export default function DetectionPanel({ detection, summary }) {
  if (!detection) return null
  return (
    <div style={{ padding: "20px 24px", borderRadius: 12, background: "#0f172a", border: "1px solid #1e293b" }}>
      <h3 style={{ fontSize: 15, fontWeight: 700, color: "#cbd5e1", margin: "0 0 6px 0" }}>起落点检测详情</h3>
      <div style={{ fontSize: 11, color: "#94a3b8", marginBottom: 16 }}>
        通过滚动窗口极值 + Zigzag摆动点 + 成交量确认三维检测峰谷，层次聚类提取支撑/阻力位
      </div>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(110px, 1fr))", gap: 8 }}>
        <Met label="检测峰值" value={summary.total_peaks} color="#ef4444" hint="价格局部高点（潜在卖点）" />
        <Met label="检测谷值" value={summary.total_troughs} color="#22c55e" hint="价格局部低点（潜在买点）" />
        <Met label="当前价格" value={"\u00a5" + summary.current_price} hint="最新收盘价" />
        <Met label="区间涨幅" value={(summary.price_change_pct || 0) + "%"} hint="数据区间内价格变化" highlight={summary.price_change_pct > 0} negative={summary.price_change_pct < 0} />
        <Met label="区间最高" value={"\u00a5" + summary.highest} hint="区间内最高成交价" />
        <Met label="区间最低" value={"\u00a5" + summary.lowest} hint="区间内最低成交价" />
      </div>
      <div style={{ display: "flex", gap: 24, marginTop: 20 }}>
        <div style={{ flex: 1, padding: "12px", borderRadius: 8, background: "#1e293b" }}>
          <div style={{ fontSize: 12, color: "#22c55e", fontWeight: 700, marginBottom: 6 }}>支撑位（价格下跌时可能止跌）</div>
          <div style={{ fontSize: 11, color: "#94a3b8", marginBottom: 8 }}>历史多次触及后反弹的价格区域</div>
          {detection.support_levels.length === 0 && <div style={{ color: "#64748b", fontSize: 12 }}>未检测到</div>}
          {detection.support_levels.map((l, i) => (
            <div key={i} style={{ padding: "4px 0", fontSize: 14, fontWeight: 600, color: "#4ade80" }}>¥{l}</div>
          ))}
        </div>
        <div style={{ flex: 1, padding: "12px", borderRadius: 8, background: "#1e293b" }}>
          <div style={{ fontSize: 12, color: "#ef4444", fontWeight: 700, marginBottom: 6 }}>阻力位（价格上涨时可能受阻）</div>
          <div style={{ fontSize: 11, color: "#94a3b8", marginBottom: 8 }}>历史多次触及后回落的压力区域</div>
          {detection.resistance_levels.length === 0 && <div style={{ color: "#64748b", fontSize: 12 }}>未检测到</div>}
          {detection.resistance_levels.map((l, i) => (
            <div key={i} style={{ padding: "4px 0", fontSize: 14, fontWeight: 600, color: "#f87171" }}>¥{l}</div>
          ))}
        </div>
      </div>
    </div>
  )
}

function Met({ label, value, color, highlight, negative, hint }) {
  const c = highlight ? "#22c55e" : negative ? "#ef4444" : (color || "#e2e8f0")
  return (
    <div style={{ padding: "10px 12px", borderRadius: 8, background: "#1e293b", minWidth: 100, border: "1px solid #334155" }}>
      <div style={{ fontSize: 10, color: "#64748b", fontWeight: 500 }}>{label}</div>
      <div style={{ fontSize: 20, fontWeight: 800, marginTop: 2, color: c }}>{value}</div>
      {hint && <div style={{ fontSize: 11, color: "#94a3b8", marginTop: 3, lineHeight: 1.3 }}>{hint}</div>}
    </div>
  )
}
