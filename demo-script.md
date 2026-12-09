# 演示稿（1–2 分钟版；官方上限 3 分钟）

> 录制前：若已接真实 API，全程用真实数据并标注 “Data by CoinGecko API”；
> 若仍是 mock，必须口头+画面明说 mock，不得冒充真实行情。

## 讲解流程
- 0:00–0:15 痛点：“Solana 每天新增大量长尾代币，人工尽调要查流动性、持仓集中、mint 权限，慢且易漏。LongTail Scout 是自动研究/监控 agent。”
- 0:15–0:40 筛选：运行 `python3 agent.py`，指简报表：“市值 <$25M、流动性 >$100k 先过滤；评分逐项可解释，只排研究顺序、不是买入信号。”
- 0:40–1:05 备忘录：打开 `output/index.html` 或单币备忘录：“每个数字标注来源字段；why-moved 对比品类涨跌，判断是个币异动还是板块联动。”
- 1:05–1:30 风险拦截：运行 `python3 agent.py --token MGAMMA`（接真实数据后换真实高风险案例）：
  “涨 64% 但 mint 权限未关、Top10 占 61%、流动性薄——agent 直接 REJECT，不进观察名单。这就是 grounded + 自主决策。”
- 1:30–1:50 观察名单与告警：`--watch add/list`，讲告警阈值（流动性-20%、权限变更等）；强调不连钱包、不签名、不自动交易，安全边界清晰。
- 1:50–2:00 收尾：“CoinGecko 提供 Solana onchain 池/持仓/安全数据，agent 做筛选、解释、监控。README 可一键复现。”

## 截图/录屏清单（README 需 2–4 张）
- [ ] 终端运行 `python3 agent.py` 的简报表全景
- [ ] `output/index.html` 卡片页（评分+风险旗标+why-moved）
- [ ] 高风险单币备忘录（REJECT 决策特写）
- [ ] 观察名单 add/list + 告警阈值
- [ ] （接 API 后）真实数据页面 + CoinGecko attribution 标注特写
- [ ] 视频：≤3 分钟、链接公开可看（YouTube/Loom/X），标题含项目名+Long Tail AI Agents
