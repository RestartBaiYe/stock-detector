import React from "react"

export default function HelpPanel({ onClose }) {
  return (
    <div style={{ position: "fixed", inset: 0, background: "rgba(0,0,0,0.6)", zIndex: 100, display: "flex", justifyContent: "center", alignItems: "flex-start", paddingTop: 40 }} onClick={onClose}>
      <div style={{ padding: 24, borderRadius: 12, background: "#0f172a", border: "1px solid #334155", maxWidth: 660, width: "90%", maxHeight: "80vh", overflowY: "auto" }} onClick={e => e.stopPropagation()}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
          <h2 style={{ margin: 0, fontSize: 18, color: "#f1f5f9" }}>系统使用说明</h2>
          <button onClick={onClose} style={{ padding: "6px 14px", borderRadius: 6, border: "1px solid #334155", background: "transparent", color: "#94a3b8", fontSize: 12, cursor: "pointer" }}>关闭</button>
        </div>
        <div style={{ lineHeight: 1.8, color: "#cbd5e1", fontSize: 13 }}>
          <Section title="一、股票选择">
            左侧面板可切换美股(95只)/A股(102只)，支持按代码、名称、行业搜索。也可直接输入任意股票代码后按回车分析。
          </Section>
          <Section title="二、分析参数">
            <B>数据周期：</B>1个月-5年，短周期适合短线，长周期适合趋势判断。<br />
            <B>摆动灵敏度：</B>控制起落点检测严格程度。越小检测越细密，越大只保留显著转折。<br />
            <B>窗口大小：</B>局部极值搜索窗口，越大越平滑。
          </Section>
          <Section title="三、购买策略建议">
            <B>1. 顺势而为：</B>只在均线多头排列时买入，不在下跌趋势中抄底。<br />
            <B>2. 支撑位建仓：</B>等价格回调到支撑位附近、RSI进入超卖区间时买入，止损设在支撑位下方2%。<br />
            <B>3. 分批进出：</B>分2-4批在不同低点买入、不同高点卖出，不要一次性满仓。<br />
            <B>4. 止损纪律：</B>每笔必须设止损。止损设在最近支撑位下方或买入价下方3%-5%。<br />
            <B>5. 盈亏比：</B>只参与预期收益/止损风险≥2:1的交易。系统在策略面板给出具体价位。<br />
            <B>6. 结合量能：</B>买入时要求成交量≥20日均量1.5倍，缩量下跌可等，放量下跌回避。<br />
            <B>7. 多周期验证：</B>日线看趋势，60分钟线找入场点，双重验证后再交易。
          </Section>
          <div style={{ fontSize: 11, color: "#475569", padding: "10px", background: "rgba(139,92,246,0.08)", borderRadius: 8, marginTop: 8 }}>
            各面板下方的灰色小字为行内注释，已解释各指标、价位、信号的具体含义，无需在此重复。
          </div>
        </div>
      </div>
    </div>
  )
}

function Section({ title, children }) {
  return (
    <div style={{ marginBottom: 16 }}>
      <h3 style={{ fontSize: 14, fontWeight: 700, color: "#8b5cf6", margin: "0 0 6px 0" }}>{title}</h3>
      <div>{children}</div>
    </div>
  )
}
function B({ children }) { return <b style={{ color: "#e2e8f0" }}>{children}</b> }
