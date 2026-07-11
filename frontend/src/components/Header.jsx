import React from "react"

export default function Header({ helpOpen, setHelpOpen }) {
  return (
    <header style={{
      padding: "16px 28px", borderBottom: "1px solid #1e293b",
      display: "flex", alignItems: "center", background: "#0f172a",
      boxShadow: "0 1px 3px rgba(0,0,0,0.3)", position: "sticky", top: 0, zIndex: 50
    }}>
      <div style={{
        width: 38, height: 38, borderRadius: 10, background: "linear-gradient(135deg, #8b5cf6, #6366f1)",
        display: "flex", alignItems: "center", justifyContent: "center", marginRight: 14, fontSize: 20,
        boxShadow: "0 2px 8px rgba(139,92,246,0.3)"
      }}>
        {"📈"}
      </div>
      <div>
        <h1 style={{ margin: 0, fontSize: 18, fontWeight: 700, color: "#f1f5f9" }}>股票起落点检测系统</h1>
        <div style={{ fontSize: 12, color: "#64748b", marginTop: 2 }}>多维度峰谷识别 · 技术指标分析 · 智能策略推荐</div>
      </div>
      <div style={{ marginLeft: "auto", display: "flex", gap: 8 }}>
        <button onClick={() => setHelpOpen(!helpOpen)}
          style={{
            padding: "9px 18px", borderRadius: 8, border: "1px solid #334155",
            background: helpOpen ? "#1e293b" : "transparent", color: "#94a3b8",
            fontSize: 13, fontWeight: 600, cursor: "pointer", transition: "all 0.2s"
          }}>
          {helpOpen ? "关闭说明" : "使用说明"}
        </button>
      </div>
    </header>
  )
}
