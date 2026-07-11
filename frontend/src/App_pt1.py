import React, { useState, useCallback, useEffect } from "react"
const API_BASE = "/api"

const MARKET_LABELS = { us: "??", cn: "A?", demo: "??" }
const SIGNAL_LABELS = {
  strong_buy: "????", buy: "??", buy_light: "????",
  hold: "??", sell_light: "??", sell: "??", strong_sell: "????"
}
const SIGNAL_COLORS = {
  strong_buy: "#16a34a", buy: "#22c55e", buy_light: "#4ade80",
  hold: "#eab308", sell_light: "#f97316", sell: "#ef4444", strong_sell: "#dc2626"
}

export default function App() {
  const [stocks, setStocks] = useState([])
  const [market, setMarket] = useState("us")
  const [symbol, setSymbol] = useState("")
  const [selectedStock, setSelectedStock] = useState(null)
  const [searchQuery, setSearchQuery] = useState("")
  const [period, setPeriod] = useState("6mo")
  const [swingPct, setSwingPct] = useState(0.03)
  const [extremaOrder, setExtremaOrder] = useState(5)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState("")
  const [view, setView] = useState("stocks")
  const [helpOpen, setHelpOpen] = useState(false)

  useEffect(() => {
    fetch(API_BASE + "/stocks?market=" + market)
      .then(r => r.json()).then(d => setStocks(d.stocks || [])).catch(() => {})
  }, [market])

  const filtered = searchQuery
    ? stocks.filter(s => s.symbol.toLowerCase().includes(searchQuery.toLowerCase()) || s.name.includes(searchQuery) || s.sector.includes(searchQuery))
    : stocks

  const runAnalysis = useCallback(async (sym) => {
    if (!sym) return
    setLoading(true); setError("")
    try {
      const p = new URLSearchParams({ symbol: sym, market, period, swing_pct: swingPct, extrema_order: extremaOrder })
      const res = await fetch(API_BASE + "/analyze?" + p)
      if (!res.ok) throw new Error((await res.json()).detail || "\u83b7\u53d6\u5931\u8d25")
      setResult(await res.json())
      setSelectedStock(sym)
      setView("analysis")
    } catch (err) { setError(err.message) }
    finally { setLoading(false) }
  }, [market, period, swingPct, extremaOrder])

  return (
    <div style={styles.app}>
      <Header helpOpen={helpOpen} setHelpOpen={setHelpOpen} />
      {helpOpen && <HelpPanel onClose={() => setHelpOpen(false)} />}
      <div style={styles.layout}>
        <aside style={styles.sidebar}>
          <div style={styles.section}>
            <label style={styles.label}>{'\u9009\u62e9\u5e02\u573a'}</label>
            <div style={{ display: "flex", gap: 6 }}>
              {["us","cn"].map(m => (
                <button key={m} onClick={() => { setMarket(m); setResult(null); setSelectedStock(null); setSearchQuery("") }}
                  style={{ ...styles.tab, ...(market === m ? styles.tabActive : {}) }}>
                  {MARKET_LABELS[m]}
                </button>
              ))}
            </div>
          </div>
          <div style={styles.section}>
            <input style={styles.input} placeholder={'\u641c\u7d22\u80a1\u7968\u4ee3\u7801\u6216\u540d\u79f0...'} value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)} />
          </div>
          <div style={{ flex: 1, overflowY: "auto" }}>
            <div style={{ fontSize: 11, color: "#64748b", marginBottom: 6 }}>{'\u5171'} {filtered.length} {'\u53ea\u80a1\u7968'}</div>
            {filtered.map(s => (
              <div key={s.symbol}
                onClick={() => { setSymbol(s.symbol); runAnalysis(s.symbol) }}
                style={{ ...styles.stockItem, ...(selectedStock === s.symbol ? styles.stockItemActive : {}) }}>
                <div style={{ fontWeight: 600, fontSize: 13 }}>{s.symbol} <span style={{ fontWeight: 400, color: "#94a3b8", fontSize: 12 }}>{s.name}</span></div>
                <div style={{ fontSize: 11, color: "#64748b" }}>{s.sector}</div>
              </div>
            ))}
            {filtered.length === 0 && <div style={{ color: "#64748b", padding: 12, fontSize: 13 }}>{'\u65e0\u5339\u914d\u7ed3\u679c'}</div>}
          </div>
          <div style={styles.section}>
            <label style={styles.label}>{'\u81ea\u5b9a\u4e49\u4ee3\u7801'}</label>
            <div style={{ display: "flex", gap: 6 }}>
              <input style={{ ...styles.input, flex: 1 }} value={symbol}
                onChange={e => setSymbol(e.target.value.toUpperCase())}
                placeholder={market === "us" ? "\u5982 AAPL" : "\u5982 600519"}
                onKeyDown={e => e.key === "Enter" && runAnalysis(symbol)} />
              <button onClick={() => runAnalysis(symbol)} style={styles.btnSmall} disabled={loading}>{'\u5206\u6790'}</button>
            </div>
          </div>
          {view === "analysis" && (
            <div style={styles.section}>
              <label style={styles.label}>{'\u5206\u6790\u53c2\u6570'}</label>
              <div style={styles.paramRow}><span style={styles.paramLabel}>{'\u6570\u636e\u5468\u671f'}</span>
                <select style={styles.selectSm} value={period} onChange={e => setPeriod(e.target.value)}>
                  <option value="1mo">1\u4e2a\u6708</option><option value="3mo">3\u4e2a\u6708</option>
                  <option value="6mo">6\u4e2a\u6708</option><option value="1y">1\u5e74</option><option value="2y">2\u5e74</option>
                </select>
              </div>
              <div style={styles.paramRow}><span style={styles.paramLabel}>{'\u6446\u52a8\u7075\u654f\u5ea6'}</span>
                <input type="range" min="0.01" max="0.10" step="0.01" value={swingPct}
                  onChange={e => setSwingPct(parseFloat(e.target.value))} style={styles.range} />
                <span style={{ fontSize: 11, color: "#64748b" }}>{swingPct}</span>
              </div>
              <div style={styles.paramRow}><span style={styles.paramLabel}>{'\u7a97\u53e3\u5927\u5c0f'}</span>
                <input type="range" min="2" max="15" step="1" value={extremaOrder}
                  onChange={e => setExtremaOrder(parseInt(e.target.value))} style={styles.range} />
                <span style={{ fontSize: 11, color: "#64748b" }}>{extremaOrder}</span>
              </div>
              <button onClick={() => runAnalysis(selectedStock || symbol)} style={{ ...styles.btn, width: "100%", marginTop: 8 }} disabled={loading}>
                {loading ? '\u5206\u6790\u4e2d...' : '\u91cd\u65b0\u5206\u6790'}
              </button>
            </div>
          )}
        </aside>
        <main style={styles.main}>
          {error && <div style={styles.errorBanner}>{error}</div>}
          {loading && <div style={styles.loading}>{'\u6b63\u5728\u83b7\u53d6\u6570\u636e\u5e76\u5206\u6790\u4e2d\uff0c\u8bf7\u7a0d\u5019...'}</div>}
          {view === "stocks" && !loading && (
            <div style={styles.placeholder}>
              <div style={{ fontSize: 64, opacity: 0.15 }}>&#x1F4C8;</div>
              <h2 style={{ color: "#94a3b8", marginTop: 16, fontWeight: 600 }}>{'\u80a1\u7968\u8d77\u843d\u70b9\u68c0\u6d4b\u7cfb\u7edf'}</h2>
              <p style={{ color: "#64748b", marginTop: 8, fontSize: 14, maxWidth: 480, textAlign: "center", lineHeight: 1.8 }}>
                {'\u591a\u7ef4\u5ea6\u6280\u672f\u5206\u6790 + \u5cf0\u8c37\u68c0\u6d4b + \u7b56\u7565\u63a8\u8350'}<br />{'\u5de6\u4fa7\u9009\u62e9\u80a1\u7968\u5f00\u59cb\u5206\u6790\uff0c\u6216\u70b9\u51fb\u53f3\u4e0a\u89d2\u201c\u4f7f\u7528\u8bf4\u660e\u201d\u4e86\u89e3\u8be6\u60c5'}
              </p>
            </div>
          )}
          {view === "analysis" && result && (
            <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
              <StrategyPanel strategy={result.strategy} name={result.name || result.symbol} />
              <ChartPanel data={result.data} detection={result.detection} indicators={result.indicators} />
              <IndicatorsPanel indicators={result.indicators} />
              <DetectionPanel detection={result.detection} summary={result.summary} />
              <ModuleHelp />
            </div>
          )}
        </main>
      </div>
    </div>
  )
}
