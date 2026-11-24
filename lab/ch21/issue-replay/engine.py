"""教学态：教学演示用件，不入冻结 tag，机制对齐 src/lib/game.ts 的滑动合并语义。

最小 2048 引擎：单行滑行合并 + 四向移动 + 回放运行。
落子约定（教学态）：对齐真实仓「开局先发一张牌」——replay_run 先把
spawns[0] 落在行优先首个空格（空盘即索引 0）作开局子；此后每个
「走完棋盘有变化」的有效步按序消费下一个 spawn 落在首个空格。
真实仓由种子化 RNG 决定落点，这里用固定规则保证回放确定性。
"""

SIZE = 4


def slide_merge_left(row):
    """单行向左滑行合并：压实 -> 相邻等值从左配对合并一次。

    标准语义的关键约定是「合并产物不当步再参与合并」：配对合并一次后
    必须跳过两个元素继续扫描，所以 [2,2,4,0] 得到 [4,4,0,0] 而不是
    [8,0,0,0]。若让合并产物留在队尾继续与后邻比较，一次滑动就会
    连环吃掉后续等值块，一次移动产生多级合并——这正是 ch21 要抓的缺陷。
    """
    tiles = [v for v in row if v != 0]
    merged = []
    i = 0
    while i < len(tiles):
        if i + 1 < len(tiles) and tiles[i] == tiles[i + 1]:
            merged.append(tiles[i] * 2)
            i += 2  # 合并吃掉两个元素：产物不当步再合并，直接跳过后邻
        else:
            merged.append(tiles[i])
            i += 1
    return merged + [0] * (len(row) - len(merged))


def apply_move(board, direction):
    """对 4x4 棋盘（16 元素 list，行优先）应用一次移动。

    左/上 = 正序压行合并；右/下 = 反转后压行合并再反转回来，
    这样四种方向共用同一条合并路径，语义天然一致。
    """
    if direction not in ("left", "right", "up", "down"):
        raise ValueError("direction 必须是 left/right/up/down 之一: %r" % (direction,))
    out = [0] * (SIZE * SIZE)
    if direction in ("left", "right"):
        for r in range(SIZE):
            row = board[r * SIZE:(r + 1) * SIZE]
            if direction == "right":
                row = slide_merge_left(row[::-1])[::-1]
            else:
                row = slide_merge_left(row)
            out[r * SIZE:(r + 1) * SIZE] = row
    else:  # up / down：按列取数，同一条合并路径复用
        for c in range(SIZE):
            col = [board[r * SIZE + c] for r in range(SIZE)]
            if direction == "down":
                col = slide_merge_left(col[::-1])[::-1]
            else:
                col = slide_merge_left(col)
            for r in range(SIZE):
                out[r * SIZE + c] = col[r]
    return out


def replay_run(run):
    """按 run（形状见 run-log.json）逐步重放，返回每步棋盘快照列表。

    开局先落 spawns[0] 当开局子；随后只有「走完棋盘有变化」的步才算
    有效步：按序消费下一个 spawn 落在首个空格；无变化的步不落子也不
    产快照（与日志口径一致：日志只收有效步）。
    """
    board = [0] * (SIZE * SIZE)
    spawns = list(run["spawns"])
    steps = []
    si = 0
    if spawns:  # 开局子：空盘首个空格即索引 0
        board[0] = spawns[0]
        si = 1
    for move in run["moves"]:
        new_board = apply_move(board, move)
        if new_board != board:
            board = new_board
            if si < len(spawns):
                board[board.index(0)] = spawns[si]
                si += 1
            steps.append(list(board))
    return steps
