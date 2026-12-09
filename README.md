# harness-2048

简体中文 | [繁體中文](README.zh-TW.md) | [English](README.en.md) | [日本語](README.ja.md)

书《Harness 工程：Codex 智能游戏开发入门》（xr-know-022）配套仓——可上架 H5 小游戏 2048，创业落地篇旗舰载体。

| 字段 | 值 |
|---|---|
| 绑定章节 | ch7 游戏实现 / ch18 打包上线 / ch19 广告 SDK / ch21 线上 bug 修复 |
| 技术栈 | TypeScript + React 19 + Tailwind 4 + Vite |
| 测试 | vitest（无 Key 无网全绿） |
| 状态 | 可玩（2026-11-18 每日同题种子局收官：完整玩法+悔棋+完赛回放+剪报成绩册） |

```bash
npm install --registry=https://registry.npmmirror.com
npm run dev && npm run build && npm test
```

工程纪律见 [CLAUDE.md](CLAUDE.md)。

## 配套书籍及章节映射

> 同一案例仓后续接入其他书籍时，在此节下新增书籍小节。

### 书一《Harness 工程：Codex 智能游戏开发入门》

- 书稿定位：xr-know-022，第 7、18、19、21 章正文代码块挂本仓 `source=` 锚点
- 配套版本：`v0.1.1-20261120`（registry 冻结 tag，代码以此为准）

| 章 | 章题 | 对应源文件 |
| :--- | :--- | :--- |
| 7 | 2048 游戏 | `src/lib/board.ts` + `src/lib/contract.ts` + `src/lib/daily.ts` + `src/lib/rng.ts` + `src/lib/game.ts` + `src/records-guard.ts` + `src/App.tsx` + `src/components/GameBoard.tsx` + `src/components/ScoreBar.tsx` + `src/components/WinBanner.tsx` |
| 18 | 打包与上线 | `src/components/ReviewPage.tsx` + `src/components/ReplayBar.tsx` + `src/components/RecordsBook.tsx` |
| 19 | 广告 SDK 接入 | `src/lib/history.ts` |
| 21 | 迭代与修复 | `src/components/ReplayBar.tsx` |

