# LongTail Scout — Solana 长尾代币研究/监控 Agent（原型）

> **状态：Superteam profile 已建、CoinGecko 免费 Analyst key 已邮件收到（key 不入库、不入仓库，仅进程环境使用）；live 已于 2026-12-09 14:11 北京时间跑通真实数据（Solana trending pools，12 个代币过筛，6 测试通过），真实报告在 `output/live-report.md`，截图在 `output/screenshots/`。未公开仓库、未提交。**
> mock 模式代币、地址、价格均为虚构数据，标注 `[MOCK DATA]`；live 模式标注 `[LIVE DATA]` 并注明 Data by CoinGecko API。不得把 mock 当真实行情或成绩展示（官方规则：伪造结果取消资格）。

## 它解决什么问题
Solana 长尾代币数量巨大，人工尽调慢且易踩坑（mint 权限未关、流动性薄、持仓集中、新池）。
本 agent 自动：筛选小市值代币 → 风险旗标 → 透明评分（只排研究顺序，非买入信号）→
“为什么涨跌”解释（对比品类涨跌）→ 研究备忘录 → 观察名单与告警阈值建议。
每个数字都标注来源字段，符合 AI Agents 赛道 “grounded in data” 的评审视角。

## 运行（无需 API key，零依赖，Python 3.10+）
```bash
cd coingecko-long-tail
python3 agent.py                      # 生成 output/report.md + output/index.html 并打印简报
python3 agent.py --exclude-high-risk  # 只看无 HIGH 风险旗标的
python3 agent.py --max-mcap 10000000 --min-liquidity 300000
python3 agent.py --token MGAMMA       # 单币备忘录（演示被拒案例）
python3 agent.py --watch add --symbol MALPHA
python3 agent.py --watch list
COINGECKO_API_KEY=... python3 agent.py --live   # 真实 Solana trending pools -> output/live-report.md/html
python3 -m unittest discover -s tests -v
# 静态页：直接用浏览器打开 output/index.html
```

## 功能
- 筛选：市值上限（默认 $25M）、流动性下限（默认 $100k）、可选排除 HIGH 风险
- 风险规则：mint/freeze authority、Top10 持仓集中、薄流动性、池龄 <7 天、FDV>2×市值、24h 剧烈波动
- 评分：0–100 透明公式，逐项打印加减分原因（流动性/换手/持仓分散/池龄/风险扣分）
- Why-moved：个币 24h vs 品类 24h、1h、买卖比、新池数，判断个币特异还是品类联动
- 决策：有 HIGH 旗标 → REJECT 进观察名单；否则 ELIGIBLE + 告警阈值（流动性-20%、Top10+5pp、1h±15%、权限变更）
- 观察名单：本地 `output/watchlist.json`；不连接/不签名钱包、不交易
- Solana 接入点：Solana 地址 base58 格式校验；live 模式走 CoinGecko Solana onchain 数据（network=solana）

## 文件
`agent.py` 主程序 · `coingecko_client.py` API 接入点 · `mock_data.json` 虚构数据 ·
`tests/test_agent.py` 6 个单元测试 · `.env.example` · `RULES.md` 官方规则核实 ·
`demo-script.md` 演示稿 · `output/` 生成的报告/网页/观察名单

## How CoinGecko API is used
live 模式调用（端点已对照官方 docs 核实，2026-12-09）：
- `GET /onchain/networks/solana/trending_pools?include=base_token,quote_token,dex&duration=24h`：价格、市值/FDV、流动性（reserve_in_usd）、池龄、1h/24h 涨跌、24h 成交量与买卖笔数。
- `GET /onchain/networks/solana/tokens/{address}/info`：持有人数、Top-10 分布、mint/freeze authority、GT score。
筛选：市值（未验证时回退 FDV 并在报告中注明）≤$25M、流动性 ≥$100k，排除 SOL/稳定币，去重后最多 enrich 12 个。
key 只从环境变量 `COINGECKO_API_KEY` 读取，不写文件、不打日志。报告标注 “Data by CoinGecko API”。
真实调用已于 2026-12-09 跑通（12 个代币过筛），真实截图在 `output/screenshots/`。

## How Solana is used
监控对象为 Solana 长尾代币与 DEX 池（onchain 数据）；地址校验与观察名单围绕 Solana 代币地址。
提交前建议再加只读钱包观察（粘贴公开地址看持仓风险，不签名）以强化 Solana 集成深度。

## Screenshots (live data, 2026-12-09)
![Live ranking — Data by CoinGecko API](output/screenshots/01-live-ranking.svg)
![Research memo — Data by CoinGecko API](output/screenshots/02-live-memo.svg)

## 剩余步骤
1. ~~跑通 `--live` 真实报告 + 截图~~ 已完成（2026-12-09）。
2. ~~≤3 分钟演示视频~~ 已完成 v2（1分46秒，未上传）。
3. 公开 GitHub 仓库 + 上传视频 + 在 Superteam Earn AI Agents 赛道提交（均需用户确认具体内容；截止 2026-12-16 07:59 北京时间）。

## 已知局限
mock 数据为单快照、无历史序列；评分权重未经回测；live 已跑通但为单次快照；无定时监控/推送。
