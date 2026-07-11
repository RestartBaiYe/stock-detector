import React from "react"

export default function ChartPanel({ data, detection, indicators }) {
  const [Plot, setPlot] = React.useState(null)
  React.useEffect(() => { let c = false; import("react-plotly.js").then(m => { if (!c) setPlot(() => m.default) }).catch(() => {}); return () => { c = true } }, [])

  if (!data || data.length === 0) return null
  if (!Plot) return <div style={{ padding: 20, borderRadius: 12, background: "#0f172a", border: "1px solid #1e293b", height: 400, display: "flex", alignItems: "center", justifyContent: "center", color: "#64748b", fontSize: 14 }}>加载图表中...</div>

  const dates = data.map(d => d.date)
  const traces = [
    {
      x: dates, open: data.map(d => d.open), high: data.map(d => d.high),
      low: data.map(d => d.low), close: data.map(d => d.close),
      type: "candlestick", name: "K线",
      increasing: { line: { color: "#22c55e" } }, decreasing: { line: { color: "#ef4444" } },
      yaxis: "y",
    },
    {
      x: detection.peaks.map(p => p.date), y: detection.peaks.map(p => p.price),
      type: "scatter", mode: "markers", name: "峰值 (卖点)",
      marker: { color: "#ef4444", size: 12, symbol: "triangle-down" }, yaxis: "y",
    },
    {
      x: detection.troughs.map(t => t.date), y: detection.troughs.map(t => t.price),
      type: "scatter", mode: "markers", name: "谷值 (买点)",
      marker: { color: "#22c55e", size: 12, symbol: "triangle-up" }, yaxis: "y",
    },
  ]

  for (const lvl of detection.support_levels) {
    traces.push({ x: [dates[0], dates[dates.length - 1]], y: [lvl, lvl], type: "scatter", mode: "lines", name: "支撑 " + lvl, line: { dash: "dash", color: "rgba(34,197,94,0.45)", width: 1.5 }, yaxis: "y" })
  }
  for (const lvl of detection.resistance_levels) {
    traces.push({ x: [dates[0], dates[dates.length - 1]], y: [lvl, lvl], type: "scatter", mode: "lines", name: "阻力 " + lvl, line: { dash: "dash", color: "rgba(239,68,68,0.45)", width: 1.5 }, yaxis: "y" })
  }

  if (indicators && indicators.moving_averages) {
    const ma = indicators.moving_averages
    if (ma.ma5) traces.push({ x: [dates[0], dates[dates.length - 1]], y: [ma.ma5, ma.ma5], type: "scatter", mode: "lines", name: "MA5 快线", line: { color: "#f59e0b", width: 1 }, yaxis: "y" })
    if (ma.ma20) traces.push({ x: [dates[0], dates[dates.length - 1]], y: [ma.ma20, ma.ma20], type: "scatter", mode: "lines", name: "MA20 中线", line: { color: "#8b5cf6", width: 1.5 }, yaxis: "y" })
  }

  return (
    <div style={{ padding: "20px 24px", borderRadius: 12, background: "#0f172a", border: "1px solid #1e293b" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
        <h3 style={{ fontSize: 15, fontWeight: 700, color: "#cbd5e1", margin: 0 }}>价格走势与起落点</h3>
        <div style={{ display: "flex", gap: 14, fontSize: 11, color: "#64748b", flexWrap: "wrap" }}>
          <span><span style={{ color: "#ef4444", fontWeight: 700 }}>▲</span> 峰值(卖点)</span>
          <span><span style={{ color: "#22c55e", fontWeight: 700 }}>▼</span> 谷值(买点)</span>
          <span>— 虚线=支撑/阻力位</span>
          <span>— MA5/MA20=均线</span>
        </div>
      </div>
      <div style={{ fontSize: 11, color: "#94a3b8", marginBottom: 4 }}>
        鼠标滚轮缩放，拖拽平移 | 峰值/谷值由多维算法联合检测 | 虚线为聚类计算的关键价位
      </div>
      <Plot data={traces} useResizeHandler style={{ width: "100%" }}
        layout={{
          autosize: true, height: 480,
          margin: { l: 50, r: 30, t: 10, b: 50 },
          xaxis: { type: "date", gridcolor: "#1e293b", color: "#94a3b8", title: { text: "日期", font: { size: 11, color: "#64748b" } } },
          yaxis: { gridcolor: "#1e293b", color: "#94a3b8", side: "right", title: { text: "价格 (¥)", font: { size: 11, color: "#64748b" } } },
          plot_bgcolor: "#0f172a", paper_bgcolor: "#0f172a",
          font: { color: "#94a3b8" },
          legend: { x: 0.01, y: 0.99, font: { size: 10 }, bgcolor: "rgba(15,23,42,0.8)" },
          dragmode: "pan",
        }}
        config={{ responsive: true, displayModeBar: true, displaylogo: false,
          modeBarButtonsToRemove: ["lasso2d", "select2d"],
          toImageButtonOptions: { filename: "stock-analysis" } }}
      />
    </div>
  )
}
