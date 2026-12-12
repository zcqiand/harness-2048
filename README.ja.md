# harness-2048

[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | 日本語

書籍『Harnessエンジニアリング：Codex AIゲーム開発入門』（xr-know-022）の連動リポジトリ——リリース可能な H5 ミニゲーム 2048、起業実践編のフラッグシップ案件です。

| 項目 | 値 |
|---|---|
| 紐付け章 | ch7 ゲーム実装 / ch18 パッケージングとリリース / ch19 広告 SDK / ch21 本番バグ修正 |
| 技術スタック | TypeScript + React 19 + Tailwind 4 + Vite |
| テスト | vitest（キーなし・ネットワークなしで全グリーン） |
| 状態 | 遊べる状態（2026-11-18 日替わり同シード局の収官：完全なゲームプレイ＋待った＋完局リプレイ＋クリッピング成績帳） |

```bash
npm install --registry=https://registry.npmmirror.com
npm run dev && npm run build && npm test
```

エンジニアリング規律は [CLAUDE.md](CLAUDE.md) を参照してください。

## 連動書籍と章対応マップ

> 同一ケースリポジトリを今後他の書籍でも利用する場合は、この節の下に書籍小節を追加してください。

### 書籍1『Harnessエンジニアリング：Codex AIゲーム開発入門』

- 書籍位置づけ：xr-know-022。第7・18・19・21章の本文コードブロックに本リポジトリの `source=` アンカーを付けています
- 対応バージョン：`v0.1.1-20261120`（registry凍結タグ。コードはこのタグを基準とします）

| 章 | 章題 | 対応ソースファイル |
| :--- | :--- | :--- |
| 7 | 2048ゲーム | `src/lib/board.ts` + `src/lib/contract.ts` + `src/lib/daily.ts` + `src/lib/rng.ts` + `src/lib/game.ts` + `src/records-guard.ts` + `src/App.tsx` + `src/components/GameBoard.tsx` + `src/components/ScoreBar.tsx` + `src/components/WinBanner.tsx` |
| 18 | パッケージングとリリース | `src/components/ReviewPage.tsx` + `src/components/ReplayBar.tsx` + `src/components/RecordsBook.tsx` |
| 19 | 広告 SDK 組み込み | `src/lib/history.ts` |
| 21 | イテレーションと修正 | `src/components/ReplayBar.tsx` |
