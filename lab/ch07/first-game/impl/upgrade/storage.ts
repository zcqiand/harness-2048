// 本地存储：最高分与残局写入 localStorage，刷新后读回（落位形态照正文 7.4 / 清单7-9）。
// 还第 2 章案例五「分数要不要跨局保留」的欠账：最高分跨局留，残局跨会话续；不引后端、不加存储依赖。
const BEST_KEY = "first-game.best";
const RESUME_KEY = "first-game.resume";

export function loadBest(): number {
  return Number(localStorage.getItem(BEST_KEY) ?? "0");
}

export function saveBest(best: number): void {
  localStorage.setItem(BEST_KEY, String(best));
}

export function loadResume<T>(): T | null {
  const raw = localStorage.getItem(RESUME_KEY);
  return raw === null ? null : (JSON.parse(raw) as T);
}

export function saveResume(state: unknown): void {
  localStorage.setItem(RESUME_KEY, JSON.stringify(state));
}
