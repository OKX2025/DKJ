# 空仓币拒卖循环：只读调查与修补方案（T-7）

- 席位：构建
- 调查时间：2026-12-16 01:06–01:18（Asia/Shanghai，UTC+8）
- 账户：Hyperliquid 主账户 0x52C15ba219b9174cd2b34B1F280B11a84Dbdd658
- 边界：只读。只用了 HL 公开 /info（spotClearinghouseState、clearinghouseState、historicalOrders、openOrders、userFills、spotMeta、candleSnapshot、extraAgents、userRole）、zdjy.grok.me 公开静态资源、本机文件和进程列表、GitHub OKX2025/DKJ 目录。没有下单、撤单、调用 /exchange、读私钥或浏览器 localStorage、启 signer、发布。没有改线上。
- 证据副本：/workspace/t7-empty-sell/（historicalOrders*.json、spotClearinghouseState.json、routes.js、index.js、limit_ratio_check.json 等）
- 说明：下面引用的页面逻辑来自线上打包 JS（/assets/routes-BrWKtBUj.js，Last-Modified 2026-12-08 11:20 Asia/Shanghai，没有 source map）。这是从压缩代码里读出来的线索，不是还原的源码。

## 0. 结论

1. **发出方：https://zdjy.grok.me 页面里的自动交易引擎，在已登录的浏览器里跑。** 这些拒单是引擎按动量信号开“空”时发出的**现货卖出开仓单**，不是按持仓做的止盈止损卖出。现货不能做空，账户又没持有这些币，所以每一笔都被拒。
2. **零余额还一直重试的原因：** 开仓路径没有检查“现货卖出时账户是否持有该币”。被拒以后只写一条“拒单”记录，同一个币只冷却 3 秒，同一条 lane 冷却 12 秒，没有失败退避，也没有熔断。拒单计数只用来写说明文字，不拦截下单。
3. **不碰密钥、也不用发布的停法是有的：** 让所有开着并登录了 zdjy 的浏览器停下来，办法是关掉这些 zdjy 标签页，或者在页面上点 EVM「退出」。本机 box 的 Chrome 现在就开着 https://zdjy.grok.me/，拒单节奏也和页面一致。不过用户的机器或其它浏览器也可能开着这个页面，这一点没法从链上排除。这几步都要有人在那个浏览器里操作，本次调查没有执行。
4. **循环还在继续。** 最近一次被拒：2026-12-16 01:18:41（Asia/Shanghai），UXPL/USDC（@210），卖出 431.6 @ 0.022935，insufficientSpotBalanceRejected。01:17:25–01:18:15 这一段拒的是 UZEC（@272）。
5. 没有修复，也没有上线。

## 1. 链上事实（HL /info historicalOrders）

- historicalOrders 一共返回 1363 条（01:06 拉取），其中 insufficientSpotBalanceRejected 1135 条、iocCancelRejected 203 条。
- 所有被拒单都是 Limit + IOC、reduceOnly=false、cloid=null。
- 被拒卖单（side A）的名义金额都在 9.75–10.16 USDC 之间，中位数 9.90，也就是页面的最小单笔 10 USDC。
- 限价约等于当时 1 分钟 K 线收盘价 × 0.99（抽查 12-14 至 12-16 的样本，比值 0.983–0.993）。这和页面下单函数里卖出限价 = 参考价 × 0.99 一致。
- 连续拒单的间隔大多是 12–13 秒，和页面里每条 lane 12 秒的冷却一致。
- 12-14 以来被拒的卖单按币种统计：MONTRA 443、UZEC 139、UANSEM 72、UXPL 48、CFX0 48、PURR 15、TBC 2、ZAMA 2、HPENGU 1、SEDA 1。side B（买入）的被拒单都在 12-08，属于另一类问题。
- 当前余额（01:06 和 01:17）：USDC 19.3979、HYPE 0.005、BASED 0.0402。没有 UXPL、UZEC、MONTRA 等被卖的币。永续没有持仓，挂单为 0。
- 拒单不是全天不停，中间有停顿，例如 12-15 00:21→09:44、17:52→23:15。停顿期间可能是页面关了，或者没有出现做空信号。
- extraAgents 仍有 3 个 API 钱包授权（dkj-115c94 / dkj-379a08 / dkj-7105f2）。链上看不出是哪一个签名者下的单。

## 2. 页面逻辑（线上打包 JS 的线索）

自动引擎组件 Oy 在页面上以 headless 方式挂载（Oy headless:true），登录后自动开启。

**(a) 开仓方向可以是“空”，现货也一样：**
方向由动量决定：A = e => day>=0 ? long : short …，当日或短期动量向下时 side=short。
按 lane 轮询下单：
  ke=[spot,perp,stock,future,commodity,predict] … Te(n, t?.25:.5, e)
  Te = … De(exec, quote, side, false, …, side===long ? 买 : 卖, …)
spot lane 没有排除 short。

**(b) 下单函数 j_：**
  b: n===long（short 就是卖），r: i && 是永续（现货 reduceOnly 恒为 false），tif Ioc，
  限价 = px × (long ? 1.01 : 0.99)，数量 = 名义金额 / 价格，再按 szDecimals 截断。
所以 spot + short 会发出一张约 10 USDC 的现货 IOC 卖单。账户没有这个币，就被 insufficientSpotBalanceRejected。

**(c) 被拒以后：**
  De 在发单前就设好冷却：v.set(coin, now + 3e3)（开仓 3 秒）；lane 冷却 12e3。
  失败只写记录：「… 拒单 …」。
  拒单计数 E 只影响风控说明和 hv 文案（“近几笔有拒单”），hv 里写着“分歧不改成观望，台长仍买/卖”。下单条件不看 round.ok。
  结果：只要这个币还是做空信号，每 12 秒左右就会再卖一次，一直循环。

**(d) 排除“止盈止损卖出”这条路径：**
  平仓循环只遍历账户读回来的 positions。现货余额要满足 total>0 且 entryNtl>=8 才会被算作持仓（b_）。当前被卖的币都不在余额里，BASED 和 HYPE 的 entryNtl 也都小于 8。
  另外，被卖的币在 MONTRA、UANSEM、PURR、UZEC、UXPL 之间来回切换，这符合扫描开仓时换标的，不符合一直卖同一个残留持仓。

**(e) 启动条件：**
  Oe 要求自动交易已开（l）、已登录（r），并且两个账户都登录（u，由 att-pair = EVM 账户 && SOL 账户 决定）。
  页面把 EVM 私钥存在本机 localStorage（att-secret-v1），刷新后自动恢复登录并 re(true) 开启自动交易。看门狗每 12 秒检查一次，没登录就尝试恢复。

**(f) 本机情况：**
  本机没有 cron，也没有交易脚本进程在跑。Chrome 开着 https://zdjy.grok.me/，并且有这个页面创建的 blob worker（页面前台保活）。
  DKJ main 只有文档、brief 和只读脚本，没有前端源。
  先前的归因记录 /workspace/trading-desk/briefs/2026-12-08-uxpl-sell-attribution-1334.md 也把同类 IOC 单指向 zdjy 页面的自动引擎。

## 3. 修补方案（只是方案，没有实施）

### A. 不依赖发布、不碰密钥的止法（立即止血）
1. 关掉所有开着 zdjy.grok.me 并且已登录的浏览器标签页，包括本机 box Chrome 里的那个，以及用户或其它设备上可能开着的。页面一关，前端定时器就停。
2. 或者在页面上点 EVM「退出」：会触发 att-logout，清掉本机保存的登录并停止自动交易。只退 SOL 也能让“两户都登录”的条件不成立，从而停掉 HL 自动循环。
3. 停了以后，用 HL /info historicalOrders 只读复查：连续 10 分钟以上没有新的 insufficientSpotBalanceRejected，才算停住。
4. 注意：不要只靠页面上的“自动交易中/开启自动”开关，因为 headless 模式下 L_ 组件返回 null，这个开关在当前页面上看不到。页面里的“熔断”只改展示状态，没有接到下单引擎。
5. 这些操作会停掉页面的全部自动交易，包括正常的买入和止盈止损。现在账户没有需要页面保护的现货持仓（只有粉尘），影响很小。但这属于改变运行状态，要由能操作那个浏览器的一方来做，本次没有执行。

### B. 代码修补（需要前端源，并由有发布权的一方发布）
1. 开仓前加硬拦截：lane 是 spot 或 predict 且 side 为 short 时，只有 spotClearinghouseState 里该币可用余额（total − hold）≥ 卖出数量才允许卖；否则跳过，并记录“现货无仓，不做空”。更简单的做法：现货和预测 lane 一律只做多。
2. 失败熔断：同一个币因为 insufficientSpotBalance 被拒后，冷却至少 30 分钟，或者直接拉黑到余额变化为止。全局连续拒单达到 3 次，就暂停自动开仓，不能只写说明。
3. 下单前统一校验：卖出现货时，数量取 min(计划数量, 可用余额)，小于最小步长或名义金额不足 10 USDC 就不发。
4. 登录恢复时不要自动开启自动交易，改成需要明确打开；在可见界面上放一个真正能停掉引擎的开关。
5. 验收：在只读或模拟环境里回放“现货做空信号 + 零余额”，确认不会发出卖单；上线后观察 1 小时，historicalOrders 里不应再出现空仓币的拒卖。

### C. 卡点
- 前端源不在 DKJ，也不在本机，线上也没有 source map。B 方案要等源码到位才能落地，发布还要有发布权的一方执行。按既定口径，不向用户催 Export。
- 签名者无法从链上区分。如果另有客户端用 API 钱包发同样形态的单，A 方案只能停掉浏览器这一路。停完后要用 historicalOrders 复查确认。

## 4. 状态
- 只完成了调查和方案。没有修复，没有发布，没有停掉循环。截至 01:18:41（Asia/Shanghai），循环仍在继续。
