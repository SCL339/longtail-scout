# 官方规则核实（2026-12-09）

来源（优先官方）：
- AI Agents 赛道页：https://superteam.fun/earn/listing/long-tail-ai-agents-with-coingecko-data/
- 黑客松主页：https://superteam.fun/earn/hackathon/long-tail
- CoinGecko 排除国家名单（赛道页链接）：https://support.coingecko.com/hc/en-us/articles/51759637961881-Excluded-Countries-List
- Builder Kit（赛道页链接的官方配套）：https://faint-thicket-5vqq.here.now/start/index.html

## 截止与结果
- 构建期 2026-12-01 至 12-15；提交截止 **2026-12-15 23:59 UTC = 北京时间 2026-12-16（周三）07:59**。
- 结果公布 2026-12-22（主页只写日期；第三方称 12:00 UTC，未在官方页正文核实到时刻）。
- 免费 Analyst API key 领取截止 **2026-12-12 23:59 UTC = 北京时间 12-13（周日）07:59**，免费至 12-31。

## 奖金/赛道
- 全场 5 赛道（Analytics、AI Agents、Consumer、Trading、Seeker Mobile Apps），每赛道 5 名、共 25 名；
  总池 $125,000+（$31,250 USDC + API 套餐估值 $90,432 + 8 台 Seeker 手机）。
- AI Agents 赛道：第1名 $3,000 USDC + 1年 Lite 套餐（估值 $5,988）；第2名 $2,000 + 同套餐；
  第3名 $1,250 + 同套餐；第4/5名仅 1年 Analyst 套餐（估值 $1,548，非现金）。
  套餐不可折现/转让，须在 12-22 公布后 14 天内提供 CoinGecko 账户邮箱激活。名次可空缺。

## 评分（官方 What judges look for）
Usefulness（真实用户问题）、CoinGecko data at work（数据驱动产品）、Execution（端到端可跑、评委能按 README 运行）、
Solana integration（链上数据/钱包/支付/程序/Actions/Blinks）、Design and demo（清晰 UX + 3 分钟故事）。
本赛道视角：agent 能否可靠自主运行、答案是否 grounded in data。无需交易，研究/监控/报告型同样欢迎。

## API 领取方式
- 需先注册 Superteam Earn，再填官方 access form（需 Earn profile），官方邮件发送 Analyst key
  （500k calls、500 RPM，含 REST + WebSocket、onchain megafilter 等），免费至 12-31。
- 官方未写付费或绑卡要求；也未写审核标准/发放时延（风险：临近 12-12 填表可能来不及）。
- key 不得分享/出售/公开；泄漏 key 或伪造结果取消资格。

## 提交要求
- Live app/demo 链接（无 UI 则链仓库）；**公开 GitHub 仓库**；≤3 分钟演示视频（YouTube/Loom/X，链接可公开看）；
- README：安装步骤、`.env.example`（无真实 key）、“How CoinGecko API is used”、“How Solana is used”、
  2–4 张截图/GIF；既有项目须说明 12-01 后新建部分。
- 展示 CoinGecko 数据处须按 attribution guide 标注。
- 不予考虑：只有 PPT/mockup/概念视频无可运行构建；只提 CoinGecko 不实质用 API；模板/Builder Kit 换皮；一项目投多赛道。

## 资格/地区/KYC
- 个人与团队、全球开放；受 Superteam Earn 条款与 CoinGecko 地区资格约束。
- CoinGecko 排除名单（已核实）：阿富汗、白俄罗斯、缅甸、中非、古巴、刚果、埃塞俄比亚、伊朗、伊拉克、
  黎巴嫩、利比亚、马里、尼加拉瓜、朝鲜、俄罗斯、索马里、南苏丹、苏丹、叙利亚、委内瑞拉、也门、津巴布韦
  及乌克兰三地区——**中国不在名单内**。
- 项目须黑客松期间构建（既有项目仅限 12-01 后清晰独立的新功能）；一项目一赛道，团队可用不同项目投多赛道、每赛道赢一次；
  CoinGecko API 数据须为核心；必须用 Solana（链上数据，或连钱包/签名/支付/用 Solana 程序，任一即可）。
- 官方页未提 KYC；USDC 经 Superteam Earn 发放，领奖环节是否要身份/税务信息未在赛道页说明，提交前需再确认。
