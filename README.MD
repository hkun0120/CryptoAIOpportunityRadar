我计划做链上研究型的赚钱系统，包括：
链上机会发现
比如大钱包异动、CEX 充值/提现、稳定币流入、协议 TVL/收入变化、新池子收益异常。
风险过滤
比如识别貔貅盘、老鼠仓、持仓过度集中、合约权限异常、假 AI Agent 项目、土狗高危启动模式。
交易辅助
比如 funding rate 套利、现货/合约价差、链上事件驱动交易、新闻与链上数据交叉验证。
空投/积分研究
用 AI 整理项目、任务、交互成本、融资背景、GitHub 活跃度、潜在反女巫规则。
做工具或服务卖给别人
这是最适合的方向：有 AI、数据平台、调度、Agent、工程化背景，不一定非要靠交易赚钱，也可以靠“帮别人发现机会/避坑”的产品赚钱。

最值得优先研究的 5 个方向
1. 稳定币、RWA、支付基础设施

这个方向不是最性感的，但最像长期主线。DeFiLlama 当前显示稳定币总市值约 3150 亿美元，USDT 占比约 59%；a16z 也把稳定币视为互联网结算层的重要方向。

赚钱机会不是“买稳定币”，而是：

找稳定币收益池：Aave、Morpho、Pendle、Spark、Curve 等；
比较 APY、TVL、池子深度、历史脱锚、协议风险；
监控某条链稳定币净流入，作为生态热度信号；
做“稳定币收益雷达”工具。

适合做的 AI Agent：

每天抓 DeFiLlama yields、stablecoin supply、protocol revenue，输出“收益异常但风险可控”的池子名单，并给每个池子打风险分。

这个方向收益不会极高，但适合建立系统能力。

2. Perp DEX / Funding Rate / Delta Neutral

这是更接近“真实交易收益”的方向。Hyperliquid 官方文档说明，funding 是按小时支付，其公式基于 premium index，并且 API 能取 predicted funding 和历史 funding。

机会模式是：

某币合约多头拥挤，资金费率很高；
做空合约，同时买入现货或等值对冲；
赚 funding，但承担基差、滑点、爆仓、交易所/链上风险。

适合做的 AI Agent：

监控 Hyperliquid、Binance、Bybit 等 funding rate，计算年化收益、OI、深度、价格波动、对冲成本，筛选“值得人工确认”的机会。

这比让 AI 猜涨跌更靠谱，因为它有明确的收益来源。但注意：不是无风险套利，尤其是极端行情会被插针、基差扩大、保证金不足打穿。

3. 链上 Smart Money / 钱包行为分析

Arkham 这类平台的核心价值就是钱包追踪、实体标签、交易流向、交易提醒。Arkham 官方介绍它可以分析链上交易、钱包、实体和资金流。

但不能简单“聪明钱买什么我买什么”。真正要做的是：

过滤历史 PnL 好的钱包；
排除项目方、做市商、刷量钱包；
看买入后是否继续加仓；
看是否分批从 CEX 提币；
看是否和其他高胜率钱包共振；
看它买的是低流动性小币还是主流币。

适合做的 AI Agent：

建立钱包画像：历史胜率、平均持仓周期、买入后最大回撤、卖出纪律、偏好赛道、是否喜欢土狗、是否经常接盘。

这个方向最适合做成工具，因为它是典型的数据工程 + 标签系统 + Agent 总结。

4. 空投 / 积分 / 早期项目研究

空投还可以做，但不能再用“多号机械刷”的旧思路。现在反女巫越来越强，学术研究也专门讨论了空投 Sybil 地址识别问题。

AI 在这里的价值是：

汇总融资信息；
追踪 testnet、mainnet、points 活动；
分析项目方是否有发币动机；
估算交互成本；
识别“投入产出比太差”的项目；
帮写交互 SOP。

适合做的 AI Agent：

项目雷达：抓 Twitter/X、Discord、Mirror、GitHub、DefiLlama、Dune，给每个项目打分：融资强度、活跃度、发币概率、交互成本、反女巫风险。

这个方向适合小资金，但不适合把它当主业。

5. Memecoin / 新币风险检测

这个方向最刺激，但也最容易亏。最新研究显示，Solana memecoin 市场存在大量高风险启动模式，相关数据集用 122 个特征刻画交易活动、持仓集中度、时间序列、bundle 行为等；还有研究指出 Pump.fun 类新币“毕业”概率可以通过结构和行为变量预测。

这里 AI 的正确用法不是“预测哪个土狗百倍”，而是：

先过滤 90% 不能碰的币；
再用小仓位做概率游戏；
永远不要让 AI 自动实盘无限买。

一个关于自动 memecoin 交易的 2026 研究显示，策略盈利非常脆弱，去掉极少数头部大赢家后，累计收益会翻成亏损。

所以这个方向我给的建议是：可以研究，不要重仓，不要高杠杆，不要一开始实盘。

最应该做的周末项目：Crypto AI Opportunity Radar

不要泛泛研究，直接做一个最小系统。

模块 1：市场温度计

抓这些数据：

BTC、ETH、BNB、SOL 价格；
BTC dominance；
稳定币总市值和 7 日变化；
各链 TVL 变化；
协议收入变化；
funding rate；
CEX 净流入/流出；
新币发行数量。

目标是判断当前市场是：

风险偏好上升；
主流币震荡；
山寨季；
土狗季；
去杠杆风险；
稳定币观望。
模块 2：机会榜单

每天输出 4 个榜：

收益池榜：稳定币/ETH/SOL 收益池，按 APY、TVL、风险排序。
Funding 榜：资金费率异常但可对冲的币。
Smart Money 榜：高胜率钱包新买入标的。
新项目榜：有融资、有增长、有空投可能的协议。
模块 3：风险过滤器

每个机会都要问 10 个问题：

流动性够不够？
TVL 是真增长还是短期激励？
收益来自真实收入还是发币补贴？
合约有没有审计？
大户持仓是否集中？
是否有解锁/增发？
是否被 CEX 大量充值？
funding 是否只是短时异常？
这个项目是否只是 AI 概念包装？
如果亏，最大亏损路径是什么？
模块 4：LLM 总结

让 AI 输出：

今天最值得研究的 3 个机会；
今天最危险的 3 个陷阱；
每个机会的证据链；
每个机会的反证；
只允许给“观察 / 小仓试错 / 放弃”，不要让模型直接给“梭哈”。

具体包括：
搭数据源

先用这些：

DeFiLlama：TVL、yields、stablecoins、fees、revenue；
Dune：链上 SQL 查询和仪表盘；
Arkham：钱包追踪和资金流；
Hyperliquid API：funding、OI、价格、账户数据。

Dune 官方文档明确支持用 SQL 查询链上数据、执行查询、获取结果、搭建自定义分析流水线。

做第一个榜单

建议先做 Funding Rate Scanner，因为它最容易量化。

字段：

symbol
exchange
mark_price
funding_rate
annualized_funding
open_interest
24h_volume
spot_available
hedge_cost
volatility
liquidity_score
risk_score
final_decision

输出：

机会：xxx
资金费率：xx%
年化：xx%
是否可对冲：是/否
主要风险：流动性、插针、基差扩大、交易所风险
建议：观察 / 小仓 / 放弃

做钱包画像

选择 20 个厉害的钱包，不要多。

给每个钱包打标签：

钱包类型：巨鲸 / 做市商 / 土狗玩家 / 空投党 / 机构 / 项目方
历史胜率
平均持仓周期
买入后最大回撤
是否经常追高
是否经常买完砸盘
偏好赛道
最近 7 天动作

周日下午：形成策略文档

最后输出一个 crypto-ai-opportunity-radar.md：

1. 当前市场状态
2. 本周主线
3. 可研究机会
4. 不碰的机会
5. 数据源
6. 打分规则
7. 下一步自动化计划

---

## 当前已实现的系统

这个仓库已经落成一个可运行的最小版 Crypto AI Opportunity Radar。它默认不自动交易、不接触私钥、不下单，只做研究信号、风险过滤和自动报告。

已实现模块：

- 市场温度计：抓 BTC/ETH/BNB/SOL 价格、稳定币总供应和 7 日变化、主要链 TVL 7 日变化、协议收入变化。
- Funding Scanner：抓 Hyperliquid 永续合约 mark price、funding、OI、24h volume、premium，计算年化 funding、流动性分、风险分和人工确认建议。
- 收益池榜：抓 DeFiLlama yields，按 APY、TVL、稳定币属性、无常损失、协议白名单、凭证复杂度做风险过滤。
- 高收益观察榜：单独筛 8%+ APY 机会，默认只给“观察”，用于发现线索，不和保守稳定币收益池混在一起。
- 风险过滤器：报告内固定输出 10 个复核问题，所有机会只允许输出“观察 / 小仓试错 / 放弃”。
- LLM 总结：可接 OpenAI-compatible API；没有 API key 时自动使用规则摘要。
- Smart Money / 空投项目：先用本地 YAML watchlist 管理，后续可通过 Dune 查询或 Arkham 导出补数据。
- 自动化：支持 Docker Compose 长驻调度、cron/systemd timer、Webhook 推送和 SSH 部署脚本。

## 本地运行

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
Copy-Item config.example.yaml config.yaml
Copy-Item .env.example .env
crypto-radar doctor --config config.yaml
crypto-radar run --config config.yaml --no-llm --print
```

生成文件：

- `reports/latest.md`
- `reports/latest.json`

报告读法：

- `收益池榜` 是保守收益池，偏稳定币、偏大 TVL、偏白名单协议，5% 左右很正常。
- `高收益观察榜` 是 8%+ APY 线索池，收益更高，但通常有补贴、低流动性、复杂凭证、非稳定币敞口或合约权限风险。
- `Funding 榜` 是资金费率异常机会，不是无风险套利，必须人工确认现货对冲、滑点、保证金和极端行情风险。

如果暂时不想安装包，也可以用：

```powershell
$env:PYTHONPATH='src'
python -m crypto_ai_radar run --config config.example.yaml --no-llm
```

## 配置 LLM 和推送

编辑 `.env`：

```env
LLM_API_KEY=你的 API key
LLM_BASE_URL=https://api.openai.com
LLM_MODEL=你要使用的模型
RADAR_WEBHOOK_URL=你的 webhook 地址
RADAR_WEBHOOK_KIND=generic
```

运行并推送：

```powershell
crypto-radar run --config config.yaml --notify
```

`RADAR_WEBHOOK_KIND` 支持 `generic`、`discord`、`slack`。

## 钱包画像和空投项目

复制样例文件后手动维护小而精的列表：

```powershell
Copy-Item data\wallets.example.yaml data\wallets.yaml
Copy-Item data\airdrop_projects.example.yaml data\airdrop_projects.yaml
```

原则：钱包不要超过 20 个；项目不要超过你真的会跟进的数量。系统会把它们并入日报，但不会伪造链上 PnL。

## 服务器自动化部署

目标服务器需要 Linux、Docker、Docker Compose、SSH。第一次部署前在本机设置服务器：

```powershell
.\scripts\deploy.ps1 -Server user@your-server-ip
```

或者在 Git Bash / WSL / Linux 上：

```bash
export RADAR_SERVER=user@your-server-ip
export RADAR_SERVER_PATH=/opt/crypto-ai-opportunity-radar
bash scripts/deploy.sh
```

部署脚本会在服务器上：

- 创建 `/opt/crypto-ai-opportunity-radar`
- 上传项目文件
- 如果不存在则生成 `.env` 和 `config.yaml`
- 构建 Docker 镜像
- 启动 `scheduler` 服务，每 `RUN_INTERVAL_SECONDS` 秒运行一次，默认 86400 秒

服务器上调整配置：

```bash
cd /opt/crypto-ai-opportunity-radar
nano .env
nano config.yaml
docker compose -f ops/docker-compose.yml up -d scheduler
docker compose -f ops/docker-compose.yml logs -f scheduler
```

如果更喜欢系统级定时器，可以参考 `ops/systemd/crypto-ai-radar.service` 和 `ops/systemd/crypto-ai-radar.timer`。如果更喜欢 cron，可以参考 `ops/crontab.example`。

## 当前边界

- CEX 净流入/流出、新币发行数量、Arkham 实体标签没有默认匿名数据源，当前通过 Dune/Arkham 导出或后续 API key 扩展。
- Funding 榜只接了 Hyperliquid；Binance/Bybit 可按现有 collector 模式继续加。
- 系统不会自动实盘。要做交易执行，需要另开模块，并把风控、仓位、熔断、私钥隔离和审计作为单独项目处理。
