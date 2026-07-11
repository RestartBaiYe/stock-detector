import React, { useState, useCallback, useEffect } from "react"
import Header from "./components/Header"
import HelpPanel from "./components/HelpPanel"
import StrategyPanel from "./components/StrategyPanel"
import ChartPanel from "./components/ChartPanel"
import IndicatorsPanel from "./components/IndicatorsPanel"
import DetectionPanel from "./components/DetectionPanel"
import ModuleHelp from "./components/ModuleHelp"

const API_BASE = "/api"
const MARKET_LABELS = { us: "美股", cn: "A股", hk: "港股", demo: "演示" }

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
      if (!res.ok) throw new Error((await res.json()).detail || "获取失败")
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
            <label style={styles.label}>选择市场</label>
            <div style={{ display: "flex", gap: 6 }}>
              {["us","cn","hk"].map(m => (
                <button key={m} onClick={() => { setMarket(m); setResult(null); setSelectedStock(null); setSearchQuery("") }}
                  style={merge(styles.tab, market === m && styles.tabActive)}>
                  {MARKET_LABELS[m]}
                </button>
              ))}
            </div>
          </div>
          <div style={styles.section}>
            <input style={styles.input} placeholder="搜索股票代码或名称..." value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)} />
          </div>
          <div style={{ flex: 1, overflowY: "auto" }}>
            <div style={{ fontSize: 11, color: "#64748b", marginBottom: 6 }}>共 {filtered.length} 只股票</div>
            {filtered.map(s => (
              <div key={s.symbol}
                onClick={() => { setSymbol(s.symbol); runAnalysis(s.symbol) }}
                style={merge(styles.stockItem, selectedStock === s.symbol && styles.stockItemActive)}>
                <div style={{ fontWeight: 600, fontSize: 13 }}>{s.symbol} <span style={{ fontWeight: 400, color: "#94a3b8", fontSize: 12 }}>{s.name}</span></div>
                <div style={{ fontSize: 11, color: "#64748b" }}>{s.sector}</div>
              </div>
            ))}
            {filtered.length === 0 && <div style={{ color: "#64748b", padding: 12, fontSize: 13 }}>无匹配结果</div>}
          </div>
          <div style={styles.section}>
            <label style={styles.label}>自定义代码</label>
            <div style={{ display: "flex", gap: 6 }}>
              <input style={{ ...styles.input, flex: 1 }} value={symbol}
                onChange={e => setSymbol(e.target.value.toUpperCase())}
                placeholder={market === "us" ? "如 AAPL" : market === "hk" ? "如 0700" : "如 600519"}
                onKeyDown={e => e.key === "Enter" && runAnalysis(symbol)} />
              <button onClick={() => runAnalysis(symbol)} style={styles.btnSmall} disabled={loading}>分析</button>
            </div>
          </div>
          {view === "analysis" && (
            <div style={styles.section}>
              <label style={styles.label}>分析参数</label>
              <div style={styles.paramRow}><span style={styles.paramLabel}>数据周期</span>
                <select style={styles.selectSm} value={period} onChange={e => setPeriod(e.target.value)}>
                  <option value="1mo">1个月</option><option value="3mo">3个月</option>
                  <option value="6mo">6个月</option><option value="1y">1年</option><option value="2y">2年</option>
                </select>
              </div>
              <div style={styles.paramRow}><span style={styles.paramLabel}>摆动灵敏度</span>
                <input type="range" min="0.01" max="0.10" step="0.01" value={swingPct}
                  onChange={e => setSwingPct(parseFloat(e.target.value))} style={{ accentColor: "#8b5cf6", flex: 1 }} />
                <span style={{ fontSize: 11, color: "#64748b" }}>{swingPct}</span>
              </div>
              <div style={styles.paramRow}><span style={styles.paramLabel}>窗口大小</span>
                <input type="range" min="2" max="15" step="1" value={extremaOrder}
                  onChange={e => setExtremaOrder(parseInt(e.target.value))} style={{ accentColor: "#8b5cf6", flex: 1 }} />
                <span style={{ fontSize: 11, color: "#64748b" }}>{extremaOrder}</span>
              </div>
              <button onClick={() => runAnalysis(selectedStock || symbol)} style={{ ...styles.btn, width: "100%", marginTop: 8 }} disabled={loading}>
                {loading ? "分析中..." : "重新分析"}
              </button>
            </div>
          )}
        </aside>
        <main style={styles.main}>
          {error && <div style={styles.errorBanner}>{error}</div>}
          {loading && <div style={styles.loading}>正在获取数据并分析中，请稍候...</div>}
          {view === "stocks" && !loading && (
            <div style={styles.placeholder}>
              <div style={{ fontSize: 64, opacity: 0.15 }}>&#x1F4C8;</div>
              <h2 style={{ color: "#94a3b8", marginTop: 16, fontWeight: 600 }}>股票起落点检测系统</h2>
              <p style={{ color: "#64748b", marginTop: 8, fontSize: 14, maxWidth: 480, textAlign: "center", lineHeight: 1.8 }}>
                多维度技术分析 + 峰谷检测 + 策略推荐<br />左侧选择股票开始分析，或点击右上角"使用说明"了解详情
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

function merge(...objs) {
  return Object.assign({}, ...objs.filter(Boolean))
}

const styles = {
  app: { minHeight: "100vh", background: "#0b1120", color: "#e2e8f0", fontFamily: '-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Microsoft YaHei",sans-serif' },
  layout: { display: "flex", minHeight: "calc(100vh - 61px)" },
  sidebar: { width: 280, minWidth: 280, padding: 16, borderRight: "1px solid #1e293b", background: "#0f172a", display: "flex", flexDirection: "column", gap: 12, maxHeight: "calc(100vh - 61px)", overflowY: "auto" },
  main: { flex: 1, padding: 20, overflowY: "auto", maxHeight: "calc(100vh - 61px)" },
  section: { display: "flex", flexDirection: "column", gap: 6 },
  label: { fontSize: 11, fontWeight: 600, color: "#64748b", textTransform: "uppercase", letterSpacing: "0.05em" },
  input: { padding: "8px 12px", borderRadius: 6, border: "1px solid #334155", background: "#1e293b", color: "#e2e8f0", fontSize: 13, outline: "none", width: "100%", boxSizing: "border-box" },
  selectSm: { padding: "4px 8px", borderRadius: 4, border: "1px solid #334155", background: "#1e293b", color: "#e2e8f0", fontSize: 12, outline: "none", cursor: "pointer" },
  tab: { flex: 1, padding: "7px 12px", borderRadius: 6, border: "1px solid #334155", background: "#1e293b", color: "#94a3b8", fontSize: 13, cursor: "pointer", textAlign: "center" },
  tabActive: { background: "#8b5cf6", borderColor: "#8b5cf6", color: "#fff" },
  btn: { padding: "10px 16px", borderRadius: 6, border: "1px solid #334155", background: "#1e293b", color: "#e2e8f0", fontSize: 14, fontWeight: 600, cursor: "pointer", textAlign: "center" },
  btnSmall: { padding: "6px 12px", borderRadius: 6, border: "1px solid #8b5cf6", background: "#8b5cf6", color: "#fff", fontSize: 12, fontWeight: 600, cursor: "pointer", whiteSpace: "nowrap" },
  stockItem: { padding: "8px 12px", borderRadius: 6, cursor: "pointer", marginBottom: 4, border: "1px solid transparent", transition: "all 0.15s" },
  stockItemActive: { background: "#1e293b", borderColor: "#8b5cf6" },
  paramRow: { display: "flex", alignItems: "center", gap: 8 },
  paramLabel: { fontSize: 11, color: "#94a3b8", minWidth: 56 },
  placeholder: { flex: 1, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", minHeight: 500 },
  errorBanner: { padding: "12px 16px", borderRadius: 6, background: "rgba(239,68,68,0.15)", border: "1px solid rgba(239,68,68,0.3)", color: "#fca5a5", fontSize: 13 },
  loading: { padding: 40, textAlign: "center", color: "#64748b", fontSize: 14 },
}

