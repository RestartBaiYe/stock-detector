# 股票起落点检测系统 Stock Peak-Trough Detector

多维度技术分析 + 峰谷检测 + 策略推荐，支持 **美股 / A股 / 港股** 三市场实时行情。

## 快速启动

双击 `启动系统.bat`，浏览器自动打开，无需安装任何依赖。

下载地址：见 [Releases](https://github.com/YOUR_USERNAME/stock-detector/releases) 页面。

## 功能

- **310 只内置股票**（美股 106 + A 股 129 + 港股 75），支持代码/名称搜索
- **起落点检测**：滚动窗口极值 + Zigzag 摆动点 + 成交量确认 + 层次聚类支撑/阻力位
- **7 项技术指标**：MACD / RSI / 布林带 / 均线系统 / 成交量+OBV / KDJ / ATR
- **智能策略推荐**：综合评分 (-10 到 +10)，给出目标价、止损价、盈亏比、建议仓位
- **真实行情数据**：新浪财经 K 线（A股/美股）+ 东方财富（港股）

## 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Python 3.14, FastAPI, NumPy, Pandas, SciPy |
| 前端 | React 18, Vite, Plotly.js |
| 打包 | PyInstaller |
| 数据 | 新浪财经 / 东方财富 HTTP API |

## 项目结构

```
backend/
  main.py          FastAPI 服务 + 数据获取
  detector.py      起落点检测算法
  indicators.py    7项技术指标计算
  strategy.py      综合策略评分引擎
  backtest.py      回测验证
  stock_list.py    三市场 310 只股票数据库

frontend/
  src/
    App.jsx        主界面
    components/    StrategyPanel / ChartPanel / IndicatorsPanel 等
```

## 本地开发

```bash
# 后端
cd backend
pip install fastapi uvicorn numpy pandas scipy
python -m uvicorn main:app --host 127.0.0.1 --port 8000

# 前端
cd frontend
npm install
npm run dev
```

访问 `http://127.0.0.1:3000`

## 打包发布

```bash
cd frontend && npm run build
python gen_static.py   # 生成 static_data.py
pyinstaller --onedir --name StockDetector main.py
```

