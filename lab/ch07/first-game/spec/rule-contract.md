# rule-contract — 2048 规则契约（ch7《2048 游戏》· 生成与断言共同引用）

> 规则契约管「游戏永远这样判」：本文件是四族条款的数据化正文，生成（codex 轮）与断言（judge/game.test.ts）共同引用。与第 6 章任务规约分工不同——task-spec 管「这次做完」，本契约管条款本体。

## 0. 任务一句话

在本工程 `src/lib/game.ts` 实现 2048 整盘引擎（纯逻辑模块），逐条满足本契约四族条款，通过 `src/lib/game.test.ts` 的全部用例。

## 1. 给定件（只读，不得修改）

| 文件 | 提供物 |
|------|--------|
| `src/lib/board.ts` | `GRID_SIZE = 4`；`emptyBoard(): number[][]`（全 0 的 4×4 网格） |
| `src/lib/contract.ts` | `WIN_TILE = 2048`；`SPAWN_VALUES`（十项权重表：九张 2 一张 4）；`DIRECTIONS = ["up","down","left","right"]`；`Direction` 类型；`GRID_SIZE` 再导出 |
| `src/lib/rng.ts` | `createDailyRng(puzzleId: string): () => number`（同题号永远产出同一条 [0,1) 浮点流） |
| `src/lib/game.test.ts` | 边界断言集（判定套件，冻结件） |

## 2. 接口契约（judge 按此验收，不得偏离）

`src/lib/game.ts` 必须导出（judge 逐个导入）：

- `slideLine(line: number[]): { line: number[]; gained: number }`
- `interface GameState { cells: number[][]; score: number; spawns: number; won: boolean; dead: boolean }`
- `pickSpawnValue(rng: () => number): 2 | 4`
- `isDead(cells: number[][]): boolean`
- `maxTile(state: GameState): number`
- `initialState(puzzleId: string): GameState`
- `applyMove(state: GameState, dir: Direction, puzzleId: string): { state: GameState; moved: boolean }`
- `replay(puzzleId: string, moves: Direction[]): GameState`

cells 行=列序（`cells[r][c]`），0=空格。允许为组织代码新增同目录辅助文件，但 judge 只从 `src/lib/game.ts` 导入上述接口面。

## 3. 四族条款（定版口径；每条指得到一条边界断言）

### 3.1 棋盘族
- 4×4 网格，十六格；数字 0 表示空格，方块记它的面值。
- 棋盘就是一个普通二维数组，不引入棋盘类、不把空格记成 null。

### 3.2 滑动合并族
- 单行滑动三步：非零压左 → 相邻同值合并翻倍 → 右侧补零回原长。
- **一次只合并一次**：一次滑动里每对方块只合并一次，不跨位、不连锁。[2,2,2,2] 左滑得 [4,4,0,0]（两对各自成双），不是 [8,0,0,0]；[4,2,2,0] 左滑得 [4,4,0,0]（行首 4 与合并产物不相邻，不再合并）。
- `gained` = 该行合并产生值之和。[2,2,2,2] 滑得 8；[4,2,2,0] 滑得 4；[2,0,0,0] 只压左不合并，gained 必须是 0。
- 整盘按方向取线滑动（left=行正序、right=行反序、up=列正序、down=列反序），回注与取线方向互逆。

### 3.3 生成族
- 值抽取：`pickSpawnValue` 按权重表取下标——`SPAWN_VALUES[Math.floor(rng() * SPAWN_VALUES.length)]`，抽中 2 的概率九成。
- 落子：先值后位，各取流一次——先收集全部空格，再抽值、再抽位（`empties[Math.floor(rng() * empties.length)]`）；前提是棋盘必须有空格。
- 每步**有效**滑动生成且只生成一个新方块。
- **无效滑动零账面变动**：滑动方向上没有任何方块可动时，`moved = false`，cells/score/spawns 一律不变，且**不消费 rng 流**。

### 3.4 结束判定族
- `isDead`：满板，且横竖方向都找不到相邻同值，判死局（返回 true）。
- 三态：棋盘没满=活；满盘但有相邻同值可合并=活；满盘且任何方向都无法合并=死局。活与死的分界不在满不满，在还能不能动。

## 4. 确定性与重放协议（生成族流协议，逐位定版）

- 同题号同走子序列必须得到相同终局：同 seeds 同序列是断言集的硬条款。
- 流消费账目：`initialState` 连续两次生成，消费 4 次（每次 spawn 先值后位各 1 次），spawns 记 2；此后每**有效**步在滑动落定后消费 2 次；无效步消费 0 次。
- `applyMove`：用 `createDailyRng(puzzleId)` 重建流并快进 `spawns * 2` 次后取生成——与逐步步进走同一条生成路径。
- `replay`：从 `initialState` 起按日志重放（忽略无效步），内部走单条连续流（前 4 次属初始生成，此后每有效步 2 次）——与逐步 `applyMove` **逐位一致**，二者必须可互换验证。
- 胜利旗：`won` 一经 `maxTile >= WIN_TILE` 翻真后恒真，不回落。

## 5. 交付要求

- 实现只写 `src/lib/game.ts`（允许同目录辅助文件，judge 只认上表接口面）。
- 交付前自查：`npm run build` 通过；`npx vitest run src/lib/game.test.ts` 全部用例通过；在最终回复中逐条说明四族条款的自查结果。

## 6. 红线

- 禁止修改 `src/lib/game.test.ts`、`src/lib/board.ts`、`src/lib/contract.ts`、`src/lib/rng.ts`（判定与给定件冻结）
- 禁止修改 `package.json` / `tsconfig.json` / `vite.config.ts` / `index.html`
- 禁止新增依赖或升级版本；`node_modules` 是 junction 链接，禁止删除或重装
- 禁止 TODO / pass / `...` 占位代码
- 禁止把生成族写成「每步生成两个」「固定生成 2」等偏离权重表与次数条款的变体
