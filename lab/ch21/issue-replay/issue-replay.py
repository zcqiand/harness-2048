"""教学态：问题回放工具。

读同目录 run-log.json，用 engine.replay_run 重放，逐步与日志里的
snapshots（真相面）比对。用途是「线上 bug 问题回放」：引擎带缺陷时
重放会在失配步与现场记录分叉，从而把缺陷暴露出来。
退出码语义：有失配 exit 1（重现现场），全对 exit 0（回放对上）。
"""

import json
import sys
from pathlib import Path

import engine


def fmt_row(row, r):
    # 失配行打印成 r1..r4 标注 + 4 个数空格分隔，方便书稿排版直接引用
    return "r%d: %s" % (r, " ".join(str(v) for v in row))


def first_diff_row(recorded, replayed):
    # 返回该步 4 行中第一处不同的行号（1-based）；无差异返回 None
    for r in range(engine.SIZE):
        if recorded[r * engine.SIZE:(r + 1) * engine.SIZE] != \
                replayed[r * engine.SIZE:(r + 1) * engine.SIZE]:
            return r + 1
    return None


def main():
    log_path = Path(__file__).resolve().parent / "run-log.json"
    run = json.loads(log_path.read_text(encoding="utf-8"))
    print("# issue-replay 对象：run-log.json（教学态）")
    steps = engine.replay_run(run)
    recorded = run["snapshots"]
    print("[REPLAY] puzzle=%s steps=%d spawns=%d"
          % (run["puzzle_id"], len(recorded), len(run["spawns"])))

    diverge = None
    for i in range(max(len(recorded), len(steps))):
        rec = recorded[i] if i < len(recorded) else None
        rep = steps[i] if i < len(steps) else None
        if rec != rep:
            diverge = i + 1
            break

    if diverge is None:
        print("[SUMMARY] steps=%d diverge_at=none match=true" % len(recorded))
        return 0

    move = run["moves"][diverge - 1] if diverge - 1 < len(run["moves"]) else "?"
    print("[DIVERGE] step=%d move=%s" % (diverge, move))
    rec = recorded[diverge - 1] if diverge - 1 < len(recorded) else None
    rep = steps[diverge - 1] if diverge - 1 < len(steps) else None
    r = first_diff_row(rec, rep) if (rec is not None and rep is not None) else 1
    print("  recorded: " + (fmt_row(rec[(r - 1) * engine.SIZE:r * engine.SIZE], r)
                           if rec is not None else "（无该步）"))
    print("  replayed: " + (fmt_row(rep[(r - 1) * engine.SIZE:r * engine.SIZE], r)
                           if rep is not None else "（无该步）"))
    print("[SUMMARY] steps=%d diverge_at=%d match=false" % (len(recorded), diverge))
    return 1


if __name__ == "__main__":
    sys.exit(main())
