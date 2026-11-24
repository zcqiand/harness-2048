/** 判红自测模板——可构建、可运行断言集，但违反滑动合并族「一次只合并一次」条款。
 *  用法：拷入 impl 槽位（生成轮工作目录 src/lib/game.ts 起点）。断言集应逐条转红。
 *  唯一改坏点 = slideLine 一路合并到底（[2,2,2,2] 左滑得 [8,0,0,0]），其余引擎
 *  骨架照契约实现——判红只判条款改坏，不判接口缺席。 */
// @template-min ch07 first-game — red-direction selftest fixture

import { emptyBoard } from "./board";
import { SPAWN_VALUES, WIN_TILE } from "./contract";
import type { Direction } from "./contract";
import { createDailyRng } from "./rng";

/** 单行左滑动——改坏版：反复合并首个相邻同值对直至不动点（一路合并到底）。
 *  判例：[2,2,2,2] 左滑得 [8,0,0,0]（守约实现应得 [4,4,0,0]）。 */
export function slideLine(line: number[]): { line: number[]; gained: number } {
  const arr = line.filter((v) => v !== 0);
  let gained = 0;
  let changed = true;
  while (changed) {
    changed = false;
    for (let i = 0; i + 1 < arr.length; i++) {
      if (arr[i] === arr[i + 1]) {
        arr[i] = arr[i] * 2; // 违约点：合并产物留在原位参与下一次扫描合并
        gained += arr[i];
        arr.splice(i + 1, 1);
        changed = true;
        break; // 重扫：一路合并到底
      }
    }
  }
  while (arr.length < line.length) {
    arr.push(0);
  }
  return { line: arr, gained };
}

export interface GameState {
  cells: number[][];
  score: number;
  spawns: number;
  won: boolean;
  dead: boolean;
}

export function pickSpawnValue(rng: () => number): 2 | 4 {
  return SPAWN_VALUES[Math.floor(rng() * SPAWN_VALUES.length)];
}

function spawnInto(cells: number[][], rng: () => number): void {
  const empties: Array<[number, number]> = [];
  for (let r = 0; r < cells.length; r++) {
    for (let c = 0; c < cells[r].length; c++) {
      if (cells[r][c] === 0) empties.push([r, c]);
    }
  }
  const value = pickSpawnValue(rng);
  const [r, c] = empties[Math.floor(rng() * empties.length)];
  cells[r][c] = value;
}

export function isDead(cells: number[][]): boolean {
  const n = cells.length;
  for (let r = 0; r < n; r++) {
    for (let c = 0; c < cells[r].length; c++) {
      if (cells[r][c] === 0) return false;
      if (c + 1 < cells[r].length && cells[r][c] === cells[r][c + 1]) return false;
      if (r + 1 < n && cells[r][c] === cells[r + 1][c]) return false;
    }
  }
  return true;
}

function maxTileOf(cells: number[][]): number {
  let max = 0;
  for (const row of cells) {
    for (const v of row) {
      if (v > max) max = v;
    }
  }
  return max;
}

export function maxTile(state: GameState): number {
  return maxTileOf(state.cells);
}

function extractLine(cells: number[][], dir: Direction, i: number): number[] {
  switch (dir) {
    case "left":
      return cells[i].slice();
    case "right":
      return cells[i].slice().reverse();
    case "up":
      return cells.map((row) => row[i]);
    case "down":
      return cells.map((row) => row[i]).reverse();
  }
}

function writeBackLine(cells: number[][], dir: Direction, i: number, line: number[]): void {
  const horizontal = dir === "left" || dir === "right";
  const reversed = dir === "right" || dir === "down";
  for (let k = 0; k < line.length; k++) {
    const idx = reversed ? line.length - 1 - k : k;
    if (horizontal) cells[i][idx] = line[k];
    else cells[idx][i] = line[k];
  }
}

function slideBoard(
  cells: number[][],
  dir: Direction,
): { cells: number[][]; gained: number; moved: boolean } {
  const n = cells.length;
  const next = cells.map((row) => row.slice());
  let gained = 0;
  for (let i = 0; i < n; i++) {
    const r = slideLine(extractLine(cells, dir, i));
    gained += r.gained;
    writeBackLine(next, dir, i, r.line);
  }
  let moved = false;
  outer: for (let r = 0; r < n; r++) {
    for (let c = 0; c < next[r].length; c++) {
      if (next[r][c] !== cells[r][c]) {
        moved = true;
        break outer;
      }
    }
  }
  return { cells: next, gained, moved };
}

function advance(state: GameState, dir: Direction, rng: () => number): { state: GameState; moved: boolean } {
  const m = slideBoard(state.cells, dir);
  if (!m.moved) return { state, moved: false };
  spawnInto(m.cells, rng);
  return {
    state: {
      cells: m.cells,
      score: state.score + m.gained,
      spawns: state.spawns + 1,
      won: state.won || maxTileOf(m.cells) >= WIN_TILE,
      dead: isDead(m.cells),
    },
    moved: true,
  };
}

export function initialState(puzzleId: string): GameState {
  const cells = emptyBoard();
  const rng = createDailyRng(puzzleId);
  spawnInto(cells, rng);
  spawnInto(cells, rng);
  return { cells, score: 0, spawns: 2, won: false, dead: isDead(cells) };
}

function fastForwardedRng(state: GameState, puzzleId: string): () => number {
  const rng = createDailyRng(puzzleId);
  for (let i = 0; i < state.spawns * 2; i++) rng();
  return rng;
}

export function applyMove(
  state: GameState,
  dir: Direction,
  puzzleId: string,
): { state: GameState; moved: boolean } {
  return advance(state, dir, fastForwardedRng(state, puzzleId));
}

export function replay(puzzleId: string, moves: Direction[]): GameState {
  let state = initialState(puzzleId);
  const rng = fastForwardedRng(state, puzzleId);
  for (const dir of moves) {
    state = advance(state, dir, rng).state;
  }
  return state;
}
