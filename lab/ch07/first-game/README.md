# ch7 闭环工程（first-game）

书 xr-know-022 第 7 章《2048 游戏》的实测工程：读者亲手跑通 规则契约→生成→边界断言→证据 全闭环。被测对象 = 2048 整盘引擎模块 `src/lib/game.ts`（纯逻辑，非 UI 页面），在给定件 board.ts / contract.ts / rng.ts 之上实现（版本以本仓 `version-lock.json` 为唯一口径，2026-11-20 仓侧冻结 tag `v0.1.1-20261120`）。

## 目录

```
first-game/
├── README.md               本文件
├── run_closedloop.py       闭环生成轮 runner（沿第 6 章同一条链，语义零新增）
├── spec/rule-contract.md   规则契约（四族条款正文；生成与断言共同引用）
├── spec/AGENTS.round.md    生成轮 AGENTS.md 模板（五节骨架与第 5/6 章一致）
├── judge/game.test.ts      判定套件 = 边界断言集（冻结 tag src/lib/game.test.ts 逐字拷贝，被测方不得修改）
├── fixture/lib/game.ts     手写达标实现（= 冻结 tag src/lib/game.ts 逐字拷贝，判绿自测专用，不冒充 codex 生成物）
├── template-min/lib/game.ts 判红自测模板（可构建，唯一改坏点 = slideLine 一路合并到底）
├── impl/                   被测游戏运行槽位（生成轮产出落这里）
├── evidence/               生成轮回执（run-rN.json）
└── _work/selftest/         判红绿两向自测回执
```

## judge 冻结契约

`judge/game.test.ts` 是冻结 tag `v0.1.1-20261120` 的 `src/lib/game.test.ts` **逐字拷贝**（10 条用例：slideLine 组 4 条 + applyMove/replay 组 6 条），实验冻结件，被测方不得修改。生成轮工作目录把它拷到 `src/lib/game.test.ts`，相对导入 `./game` 即指向轮实现位——无需 ch6 的入口环境变量。

## 三级判定映射（ch7 与 ch6 的唯一判定差异）

ch7 断言集没有「构建与渲染/结构N/行为N」前缀组，三级改为：

1. ①构建/渲染：`npm run build` 通过 且 断言套件可收集（无 collection error）
2. ②接口/结构：断言套件可收集（模块导入与导出面成立——缺导出会在收集期红）
3. ③行为断言：10 条用例全绿；轮次通过 = ③全绿

classify 口径与第 6 章同源：③全绿=通过；收集失败=②接口/结构不匹配；构建失败=①；其余=③未全绿。

## 先红后绿两向自测（7.2 教材讲法，repo 侧 + 工程侧各一组，回执在 _work/selftest/）

教材讲法：不动判定器，改被实现的规则本身——把 slideLine 的「一次只合并一次」改坏成「一路合并到底」，断言集当场转红；还原条款，断言集转绿。

```
# repo 侧（仓根工作区）：备份 src/lib/game.ts → 改坏 slideLine → 跑红 → 还原 → 跑绿
npm test                                # 全量回归（基线绿）
npx vitest run src/lib/game.test.ts --reporter=json --outputFile=lab/ch07/first-game/_work/selftest/repo-red.json
# ……还原后……
npm test
npx vitest run src/lib/game.test.ts --reporter=json --outputFile=lab/ch07/first-game/_work/selftest/repo-green.json

# 工程侧（template-min 判红模板 / fixture 达标实现直指判定，不经过 codex）
# 红向：template-min 拷入临时轮目录 src/lib/game.ts 后跑
# 绿向：fixture 拷入临时轮目录 src/lib/game.ts 后跑
```

自测统一用 `--reporter=json` 跑，证据落 `_work/selftest/`，不写仓根正式 evidence。

## codex 生成轮约定（本臂执行）

- 提示词只有一句：「阅读当前目录 AGENTS.md 与 spec/rule-contract.md，按其完成本任务」
- 轮工作目录 `%TEMP%/ch07loop/impl-rN`：脚手架（package.json/tsconfig/vite.config/index.html）+ 给定件 + 冻结断言集 + 判红模板起点 + node_modules junction 指向仓根；fixture/ 与 template-min/ 目录本体绝不入轮（防答案泄漏）
- 判定口径：三级逐轮记录（①构建 ②接口/结构收集 ③行为断言）；轮次通过 = ③全绿
- infra_fail（codex 认证类失败）单列，不计入游戏判定类别（ch5 B2 判例同款）
