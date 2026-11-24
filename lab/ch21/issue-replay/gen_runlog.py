"""教学态：run-log.json 生成器（真相面）。

用固定种子 random.Random(20261124) 走模拟：开局先落 spawns[0] 当开局子
（对齐 engine.replay_run 语义），此后有效步才落子（行优先首个空格）；
snapshots / final_score 一律由标准语义（即修复后的 engine.slide_merge_left）
生成；buggy（当步二次合并）语义仅以本地副本参与搜索——挑一条能让
buggy 重放与真相面分歧、且首个失配步落在中后段的序列。
运行：python -X utf8 gen_runlog.py（幂等，重复运行输出逐字节一致）

三处工程护栏/口径（实测踩过）：
1. 空盘上任何移动都无变化、永不落子 = 空盘死锁——开局必须先发牌；
2. 纯随机走 18 步内合并太少、16 格易落满僵死——走法偏置左下角策略
   （65% 走 left/down），另加连续 60 步无进步作废 trial 兜底防死循环；
3. 计分口径：2048 官方计分是「每次合并加合并产物值」（2+2→4 记 4 分），
   用「合并前后非零和之差」算分恒为 0（合并不改变总和），首版即踩此坑。
"""

import json
import random
from pathlib import Path

import engine as E

SIZE = 4
SEED = 20261124
TARGET_STEPS = 18  # moves 长度落在任务规定的 16~22 区间
MAX_IDLE_MOVES = 60  # 连续无进步上限，超过即放弃本条 trial


def merge_std(row):
    # 标准语义：配对合并一次后跳过两个元素，合并产物不当步再合并。
    # 返回 (行, 本次合并得分)：得分 = 各合并产物值之和（官方计分口径）
    tiles = [v for v in row if v != 0]
    merged = []
    gain = 0
    i = 0
    while i < len(tiles):
        if i + 1 < len(tiles) and tiles[i] == tiles[i + 1]:
            merged.append(tiles[i] * 2)
            gain += tiles[i] * 2
            i += 2
        else:
            merged.append(tiles[i])
            i += 1
    return merged + [0] * (len(row) - len(merged)), gain


def merge_cascade(row):
    # buggy 语义本地副本：与 engine.py 缺陷埋点行为逐字一致，仅用于搜索
    tiles = [v for v in row if v != 0]
    merged = []
    for v in tiles:
        if merged and merged[-1] == v:
            merged[-1] *= 2
        else:
            merged.append(v)
    return merged + [0] * (len(row) - len(merged)), 0


def apply_move(board, direction, merge_fn):
    # 与 engine.apply_move 同构，但合并函数作为参数传入，便于双语义对比；
    # 返回 (新棋盘, 本步合并得分)
    out = [0] * (SIZE * SIZE)
    gain = 0
    if direction in ("left", "right"):
        for r in range(SIZE):
            row = board[r * SIZE:(r + 1) * SIZE]
            if direction == "right":
                row, g = merge_fn(row[::-1])
                row = row[::-1]
            else:
                row, g = merge_fn(row)
            gain += g
            out[r * SIZE:(r + 1) * SIZE] = row
    else:
        for c in range(SIZE):
            col = [board[r * SIZE + c] for r in range(SIZE)]
            if direction == "down":
                col, g = merge_fn(col[::-1])
                col = col[::-1]
            else:
                col, g = merge_fn(col)
            gain += g
            for r in range(SIZE):
                out[r * SIZE + c] = col[r]
    return out, gain


def replay(board_empty, moves, spawns, merge_fn):
    # 与 engine.replay_run 同口径（含开局子）：有效步才落子+产快照
    board = list(board_empty)
    steps = []
    si = 0
    score = 0
    if spawns:
        board[0] = spawns[0]
        si = 1
    for move in moves:
        nb, gain = apply_move(board, move, merge_fn)
        if nb != board:
            score += gain
            board = nb
            if si < len(spawns):
                board[board.index(0)] = spawns[si]
                si += 1
            steps.append(list(board))
    return steps, score


def pick_move(rng):
    # 走法偏置：左下角策略让棋盘保持紧凑、持续出合并（纯随机会在 16 格
    # 落满后整盘僵死）；余下 35% 均匀随机保持序列自然
    if rng.random() < 0.65:
        return rng.choice(["left", "down"])
    return rng.choice(["left", "right", "up", "down"])


def build_one_run(rng):
    # 走一条标准语义下的有效步序列；落子值 90% 取 2（偏 2 提高可合并性）
    # 返回 None 表示本条 trial 撞上无进步护栏，作废重抽
    board = [0] * (SIZE * SIZE)
    moves, spawns, snapshots = [], [], []
    score = 0
    idle = 0
    spawns.append(2)  # 开局子
    board[0] = 2
    while len(snapshots) < TARGET_STEPS:
        move = pick_move(rng)
        nb, gain = apply_move(board, move, merge_std)
        if nb == board:
            idle += 1
            if idle > MAX_IDLE_MOVES:
                return None
            continue  # 无效步不入日志（口径：只收有效步）
        idle = 0
        score += gain
        board = nb
        spawn = 2 if rng.random() < 0.9 else 4
        board[board.index(0)] = spawn
        moves.append(move)
        spawns.append(spawn)
        snapshots.append(list(board))
    return moves, spawns, snapshots, score


def first_diverge(std_steps, buggy_steps):
    # 逐步比对，返回 1-based 首个失配步号；长度不等也算失配
    for i in range(max(len(std_steps), len(buggy_steps))):
        a = std_steps[i] if i < len(std_steps) else None
        b = buggy_steps[i] if i < len(buggy_steps) else None
        if a != b:
            return i + 1
    return None


def main():
    rng = random.Random(SEED)
    picked = None
    for _trial in range(100000):
        built = build_one_run(rng)
        if built is None:
            continue
        moves, spawns, snapshots, score = built
        buggy_steps, _ = replay([0] * (SIZE * SIZE), moves, spawns,
                                merge_cascade)
        k = first_diverge(snapshots, buggy_steps)
        # 挑选标准：确实失配，且首个失配步在中后段（≥第 8 步且非末步）
        if k is not None and 8 <= k < TARGET_STEPS:
            picked = (moves, spawns, snapshots, score, k)
            break
    if picked is None:
        raise SystemExit("seeded search failed to find a diverging run")

    moves, spawns, snapshots, score, k = picked
    run = {
        "_note": "教学态：回放运行记录（模拟状态捕获留下的步日志+逐步快照）；"
                 "snapshots 由标准语义引擎生成，是回放对账的真相面。",
        "puzzle_id": "p-20261124",
        "moves": moves,
        "spawns": spawns,
        "snapshots": snapshots,
        "final_score": score,
    }
    out = Path(__file__).resolve().parent / "run-log.json"
    out.write_text(json.dumps(run, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    print("run-log.json written: steps=%d spawns=%d score=%d buggy_diverge_at=%d"
          % (len(moves), len(spawns), score, k))
    print("moves =", moves)
    print("spawns =", spawns)


if __name__ == "__main__":
    main()
