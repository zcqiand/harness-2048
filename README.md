# harness-2048

English | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md)

Companion repo for the book *Harness Engineering: Getting Started with Codex AI Game Development* (xr-know-022) — a publishable H5 mini-game 2048, the flagship deliverable of the book's startup-in-practice part.

| Field | Value |
|---|---|
| Bound chapters | ch7 Game implementation / ch18 Packaging and release / ch19 Ad SDK / ch21 Live bug fixing |
| Tech stack | TypeScript + React 19 + Tailwind 4 + Vite |
| Tests | vitest (all green with no API keys and no network) |
| Status | Playable (2026-11-18 daily same-seed seeded-run campaign wrapped: full gameplay + undo + full-game replay + clippings scorebook) |

```bash
npm install --registry=https://registry.npmmirror.com
npm run dev && npm run build && npm test
```

See [CLAUDE.md](CLAUDE.md) for engineering discipline.

## Companion Books and Chapter Mapping

> When this case repo is later adopted by other books, add a new book subsection under this section.

### Book 1: *Harness Engineering: Getting Started with Codex AI Game Development*

- Book: xr-know-022; code blocks in the body text of chapters 7, 18, 19, and 21 carry `source=` anchors bound to this repo
- Companion version: `v0.1.1-20261120` (frozen tag in the registry; the code follows this tag)

| Ch | Chapter title | Source files |
| :--- | :--- | :--- |
| 7 | 2048 game | `src/lib/board.ts` + `src/lib/contract.ts` + `src/lib/daily.ts` + `src/lib/rng.ts` + `src/lib/game.ts` + `src/records-guard.ts` + `src/App.tsx` + `src/components/GameBoard.tsx` + `src/components/ScoreBar.tsx` + `src/components/WinBanner.tsx` |
| 18 | Packaging and release | `src/components/ReviewPage.tsx` + `src/components/ReplayBar.tsx` + `src/components/RecordsBook.tsx` |
| 19 | Ad SDK integration | `src/lib/history.ts` |
| 21 | Iteration and fixes | `src/components/ReplayBar.tsx` |
