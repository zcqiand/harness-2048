"""教学态：修复断言。

判定口径沿仓内惯例：[PASS]/[FAIL] 逐行 + summary 收尾，红绿硬绑
exit code（全绿 exit 0，有红 exit 1）。三条断言：
  A1 回放步数一致
  A2 逐步全等（报首个失配步号）
  A3 终局局面全等
"""

import json
import sys
from pathlib import Path

import engine


def fmt_board(board):
    # 终局局面压成 4 行斜杠分隔，便于逐字引用进书稿
    if board is None:
        return "（无）"
    return "/".join(" ".join(str(v) for v in board[r * engine.SIZE:(r + 1) * engine.SIZE])
                    for r in range(engine.SIZE))


def main():
    log_path = Path(__file__).resolve().parent / "run-log.json"
    run = json.loads(log_path.read_text(encoding="utf-8"))
    steps = engine.replay_run(run)
    recorded = run["snapshots"]
    results = []

    # A1：日志收的都是有效步，回放产出的快照数必须与记录数相等
    a1_ok = len(steps) == len(recorded)
    results.append(("A1 回放步数一致 recorded=%d replayed=%d"
                    % (len(recorded), len(steps)), a1_ok))

    # A2：逐步全等；只比到较短一边，长度差本身由 A1 承接
    first_bad = None
    for i in range(min(len(recorded), len(steps))):
        if recorded[i] != steps[i]:
            first_bad = i + 1
            break
    results.append(("A2 逐步全等 首个失配步=%s"
                    % (first_bad if first_bad is not None else "none"),
                    first_bad is None))

    # A3：终局局面是玩家可感知的最直观对账面
    fin_rec = recorded[-1] if recorded else None
    fin_rep = steps[-1] if steps else None
    results.append(("A3 终局局面全等 recorded=[%s] replayed=[%s]"
                    % (fmt_board(fin_rec), fmt_board(fin_rep)),
                    fin_rec == fin_rep))

    for line, ok in results:
        print(("[PASS] " if ok else "[FAIL] ") + line)
    p = sum(1 for _, ok in results if ok)
    f = len(results) - p
    print("summary: pass=%d fail=%d" % (p, f))
    print("all_green=%s" % ("true" if f == 0 else "false"))
    return 0 if f == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
