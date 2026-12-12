# harness-2048

[English](README.md) | [简体中文](README.zh-CN.md) | 繁體中文 | [日本語](README.ja.md)

書《Harness 工程：Codex 智慧遊戲開發入門》（xr-know-022）配套倉——可上架 H5 小遊戲 2048，創業落地篇旗艦載體。

| 欄位 | 值 |
|---|---|
| 繫結章節 | ch7 遊戲實現 / ch18 打包上線 / ch19 廣告 SDK / ch21 線上 bug 修復 |
| 技術棧 | TypeScript + React 19 + Tailwind 4 + Vite |
| 測試 | vitest（無 Key 無網全綠） |
| 狀態 | 可玩（2026-11-18 每日同題種子局收官：完整玩法+悔棋+完賽回放+剪報成績冊） |

```bash
npm install --registry=https://registry.npmmirror.com
npm run dev && npm run build && npm test
```

工程紀律見 [CLAUDE.md](CLAUDE.md)。

## 配套書籍及章節對映

> 同一案例倉後續接入其他書籍時，在此節下新增書籍小節。

### 書一《Harness 工程：Codex 智慧遊戲開發入門》

- 書稿定位：xr-know-022，第 7、18、19、21 章正文程式碼塊掛本倉 `source=` 錨點
- 配套版本：`v0.1.1-20261120`（registry 凍結 tag，程式碼以此為準）

| 章 | 章題 | 對應原始檔 |
| :--- | :--- | :--- |
| 7 | 2048 遊戲 | `src/lib/board.ts` + `src/lib/contract.ts` + `src/lib/daily.ts` + `src/lib/rng.ts` + `src/lib/game.ts` + `src/records-guard.ts` + `src/App.tsx` + `src/components/GameBoard.tsx` + `src/components/ScoreBar.tsx` + `src/components/WinBanner.tsx` |
| 18 | 打包與上線 | `src/components/ReviewPage.tsx` + `src/components/ReplayBar.tsx` + `src/components/RecordsBook.tsx` |
| 19 | 廣告 SDK 接入 | `src/lib/history.ts` |
| 21 | 迭代與修復 | `src/components/ReplayBar.tsx` |

