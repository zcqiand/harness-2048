#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ch7 first-game closed-loop round runner (codex generation rounds).

沿第 6 章 harness-starter lab/ch06/first-loop/run_closedloop.py 同一条链，
语义零新增；差异仅三处（路径/被测对象/判定映射），逐条：
  1. REPO = harness-2048 仓根；TEMP_BASE = ch07loop；提示词指向 spec/rule-contract.md
  2. 被测对象 = 引擎模块 src/lib/game.ts（非 React 页面）：轮工作目录放进
     给定件 src/lib/{board,contract,rng}.ts（仓根原样拷入）+ 判定件
     src/lib/game.test.ts（judge/ 冻结件逐字拷入）+ 起点模板 src/lib/game.ts
     （template-min 判红模板拷入，codex 从零重写）
  3. 判定映射：ch7 断言集无「构建与渲染/结构N/行为N」前缀组，三级改为
     ①render_ok = npm run build 过 且 套件可收集（collection 无错）
     ②structure_ok = 套件可收集（模块导入与导出面成立）
     ③behavior_ok = 全部用例通过；轮次通过 = ③全绿。classify 口径与 ch6 同源。

Usage:
  python run_closedloop.py -n 1            # run round 1 (real codex exec)
  python run_closedloop.py -n 3            # rounds 1..3
  python run_closedloop.py -n 1 --dry-run  # self-test, codex never touched
  python run_closedloop.py -n 1 --keep     # keep the round workdir after run

Round workdir: %TEMP%/ch07loop/impl-r<N>, composed at prepare time:
  - scaffold copied from repo root: package.json, tsconfig.json, vite.config.ts,
    index.html
  - src/main.tsx: runner-written entry shim（引擎轮无 UI，占位入口保 vite build 可走通）
  - src/lib/{board,contract,rng}.ts: given files verbatim from repo
  - src/lib/game.test.ts: judge/game.test.ts verbatim（冻结断言集）
  - src/lib/game.ts: start point from template-min/lib/game.ts（判红模板）
  - spec/rule-contract.md: copied verbatim; AGENTS.md: round template from
    spec/AGENTS.round.md（五节骨架与第 5/6 章一致）
  - node_modules: junction -> repo node_modules (no full copy)

codex exec params frozen from ch5/ch6 precedent (零改动照抄):
  -C <workdir> -s workspace-write --skip-git-repo-check --color never -o <msg>
  codex resolves to the codex.CMD shim -> cmd /c (CreateProcess can't exec .cmd).
  --dry-run never invokes codex in any form (no --version either).

Judge: npx vitest run src/lib/game.test.ts --reporter=json (10 条边界断言).
Evidence: evidence/run-r<N>.json — three-level verdict + per-test list +
  stage timings (formal artifact). Round artifacts (codex stdout log,
  last message, impl snapshot) go to _work/runs/r<N>/ (transient).
  --dry-run receipts go to _work/dryrun/ and never block real rounds.

detect_infra_fail(): codex 401/auth-type failures are recorded as infra_fail
  — a separate category that never pollutes game-verdict statistics
  (ch5 B2 试跑判例, ch6 同款). On infra_fail the round workdir is kept
  for debugging even without --keep.

Idempotent: a real round whose evidence/run-r<N>.json exists is skipped.
Default cleans the round workdir after a normal run; --keep preserves it.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent          # .../harness-2048/lab/ch07/first-game
REPO = HERE.parents[2]                          # .../harness-2048
TEMPLATE = HERE / "template-min"
JUDGE = HERE / "judge"
SPEC = HERE / "spec"
EVIDENCE = HERE / "evidence"
RUNS = HERE / "_work" / "runs"
DRYRUN_OUT = HERE / "_work" / "dryrun"
TEMP_BASE = Path(os.environ.get("TEMP", os.environ.get("TMP", "."))) / "ch07loop"

# ch5 dual-arm 实测定版参数（零改动照抄）
CODEX_SANDBOX_FLAGS = ["-s", "workspace-write"]
CODEX_EXTRA_FLAGS = ["--skip-git-repo-check", "--color", "never"]
CODEX_TIMEOUT_S = 1800
BUILD_TIMEOUT_S = 600
VITEST_TIMEOUT_S = 600

ROUND_PROMPT = "阅读当前目录 AGENTS.md 与 spec/rule-contract.md，按其完成本任务。"

# 轮工作目录所需脚手架（自仓根原样拷入；template-min/ fixture/ 目录本体绝不入轮）
SCAFFOLD_FILES = [
    "package.json",
    "tsconfig.json",
    "vite.config.ts",
    "index.html",
]

# 给定件（契约常量与类型单源，轮内只读）
GIVEN_LIB_FILES = ["board.ts", "contract.ts", "rng.ts"]

# 入口 shim：引擎轮无 UI，vite build 需要一个入口；tsc 不检查本文件语义
MAIN_TSX_SHIM = "// ch07 engine round: headless entry shim (vite build entry only)\nconsole.log(\"first-game engine round\");\n"

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def run(cmd, **kw):
    """subprocess.run that resolves .cmd/.bat shims via cmd /c on Windows."""
    exe = Path(cmd[0])
    if exe.suffix.lower() in (".cmd", ".bat"):
        cmd = ["cmd", "/c"] + cmd
    return subprocess.run(cmd, text=True, encoding="utf-8", errors="replace", **kw)


def codex_exe():
    found = shutil.which("codex")
    if not found:
        raise RuntimeError("codex CLI not found on PATH")
    return found


def codex_version():
    p = run([codex_exe(), "--version"], capture_output=True, timeout=30)
    return (p.stdout or p.stderr or "").strip()


def make_junction(link: Path, target: Path):
    if link.exists():
        return
    r = subprocess.run(
        ["cmd", "/c", "mklink", "/J", str(link), str(target)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if not link.exists():
        raise RuntimeError(f"junction create failed: {r.stdout} {r.stderr}")


def prepare_workdir(round_no: int) -> Path:
    work = TEMP_BASE / f"impl-r{round_no}"
    if work.exists():
        shutil.rmtree(work)
    for d in ("src", "src/lib", "spec"):
        (work / d).mkdir(parents=True)
    for rel in SCAFFOLD_FILES:
        shutil.copy2(REPO / rel, work / rel)
    for name in GIVEN_LIB_FILES:
        shutil.copy2(REPO / "src" / "lib" / name, work / "src" / "lib" / name)
    (work / "src" / "main.tsx").write_text(MAIN_TSX_SHIM, encoding="utf-8")
    shutil.copy2(TEMPLATE / "lib" / "game.ts", work / "src" / "lib" / "game.ts")
    shutil.copy2(JUDGE / "game.test.ts", work / "src" / "lib" / "game.test.ts")
    shutil.copy2(SPEC / "rule-contract.md", work / "spec" / "rule-contract.md")
    shutil.copy2(SPEC / "AGENTS.round.md", work / "AGENTS.md")
    if (work / "fixture").exists() or (work / "template-min").exists():
        raise RuntimeError("fixture/template leaked into round workdir")  # 防答案泄漏红线
    make_junction(work / "node_modules", REPO / "node_modules")
    return work


def run_codex(work: Path, artifacts: Path) -> int:
    prompt = ROUND_PROMPT
    exe = codex_exe()
    cmd = [
        exe, "exec",
        "-C", str(work),
        *CODEX_SANDBOX_FLAGS,
        *CODEX_EXTRA_FLAGS,
        "-o", str(artifacts / "codex-last-message.txt"),
        prompt,
    ]
    if exe.lower().endswith((".cmd", ".bat")):
        cmd = ["cmd", "/c"] + cmd  # CreateProcess can't exec .cmd/.bat directly
    with open(artifacts / "codex-stdout.log", "w", encoding="utf-8") as logf:
        try:
            p = subprocess.run(
                cmd, stdout=logf, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace",
                cwd=str(work), timeout=CODEX_TIMEOUT_S,
            )
            return p.returncode
        except subprocess.TimeoutExpired:
            logf.write(f"\n[codex timed out after {CODEX_TIMEOUT_S}s]\n")
            return 124


def detect_infra_fail(artifacts: Path, codex_exit) -> str | None:
    """ch5 B2 试跑判例：codex 认证过期等基础设施失败不得计入游戏判定类别。

    codex_exit != 0 且 stdout 呈 401/token 过期特征、last-message 为空 → 本轮作废。
    """
    if codex_exit in (None, 0):
        return None
    try:
        log = (artifacts / "codex-stdout.log").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    auth_markers = (
        "refresh token has expired",
        "status=401",
        "invalid_jwt",
        "Unauthorized",
    )
    if not any(m in log for m in auth_markers):
        return None
    msg = artifacts / "codex-last-message.txt"
    if msg.exists() and msg.stat().st_size > 0:
        return None
    return "codex_infra_fail（认证/运行时失败，本轮无效，不计入游戏判定）"


def run_build(work: Path, artifacts: Path):
    t0 = datetime.now()
    p = run(["npm.cmd", "run", "build"], cwd=str(work), capture_output=True,
            timeout=BUILD_TIMEOUT_S)
    sec = round((datetime.now() - t0).total_seconds(), 1)
    (artifacts / "build.log").write_text(
        (p.stdout or "") + "\n--- stderr ---\n" + (p.stderr or ""), encoding="utf-8")
    return p.returncode == 0, p.returncode, sec


def run_judge(work: Path, artifacts: Path):
    """vitest json 判定：返回 (vitest_exit, tests, collection_error, 三级布尔, 耗时)。"""
    t0 = datetime.now()
    out = work / "judge-result.json"
    p = run(["npx.cmd", "vitest", "run", "src/lib/game.test.ts",
             "--reporter=json", f"--outputFile={out}"],
            cwd=str(work), capture_output=True, timeout=VITEST_TIMEOUT_S)
    sec = round((datetime.now() - t0).total_seconds(), 1)
    (artifacts / "judge-run.log").write_text(
        (p.stdout or "") + "\n--- stderr ---\n" + (p.stderr or ""), encoding="utf-8")
    vitest_exit = p.returncode
    tests = {}
    collection_error = None
    if out.exists():
        try:
            data = json.loads(out.read_text(encoding="utf-8"))
            for tr in data.get("testResults", []):
                if tr.get("status") == "failed" and not tr.get("assertionResults"):
                    collection_error = (tr.get("message") or "")[:800]
                for a in tr.get("assertionResults", []):
                    tests[a.get("title", "")] = a.get("status", "unknown")
        except Exception as e:
            collection_error = f"judge-result.json unreadable: {e}"
    else:
        collection_error = "judge-result.json not produced"

    # ch7 判定映射（见文件头差异 3）：断言集无前缀组，三级按 构建/收集/全绿 划分
    all_passed = bool(tests) and all(s == "passed" for s in tests.values())
    render_ok = collection_error is None
    structure_ok = collection_error is None
    behavior_ok = collection_error is None and all_passed
    levels = {"render_ok": render_ok, "structure_ok": structure_ok,
              "behavior_ok": behavior_ok}
    return vitest_exit, tests, collection_error, levels, sec


def classify(build_ok: bool, levels: dict) -> str:
    if levels["behavior_ok"]:
        return "通过（③全绿）"
    if not levels["structure_ok"]:
        return "接口/结构不匹配（②）"
    if not build_ok:
        return "构建失败（①）"
    return "行为断言未全绿（③）"


def run_round(round_no: int, ver: str, dry_run: bool, keep: bool) -> dict:
    tag = f"r{round_no}"
    receipt_path = (EVIDENCE if not dry_run else DRYRUN_OUT) / f"run-{tag}.json"
    if receipt_path.exists() and not dry_run:
        print(f"[skip] run-{tag}: evidence already exists")
        return {}
    artifacts = RUNS / tag
    artifacts.mkdir(parents=True, exist_ok=True)
    print(f"[prep] run-{tag}{' (dry-run)' if dry_run else ''}: composing workdir ...")
    work = prepare_workdir(round_no)
    t0 = datetime.now()

    if dry_run:
        codex_exit = None
        codex_sec = 0.0
        (artifacts / "codex-stdout.log").write_text(
            "[dry-run] codex exec skipped (auth blocked / self-test mode)\n",
            encoding="utf-8")
        print(f"[skip] run-{tag}: codex exec skipped (dry-run)")
    else:
        tc = datetime.now()
        codex_exit = run_codex(work, artifacts)
        codex_sec = round((datetime.now() - tc).total_seconds(), 1)

    build_ok, build_exit, build_sec = run_build(work, artifacts)
    vitest_exit, tests, coll_err, levels, judge_sec = run_judge(work, artifacts)
    infra_fail = detect_infra_fail(artifacts, codex_exit)
    category = infra_fail or classify(build_ok, levels)
    t1 = datetime.now()

    src = work / "src" / "lib"
    if src.exists():
        shutil.copytree(src, artifacts / "impl-snapshot", dirs_exist_ok=True)

    receipt = {
        "round": round_no,
        "dry_run": dry_run,
        "codex_skipped": dry_run,
        "infra_fail": infra_fail is not None,
        "workdir": str(work),
        "workdir_kept": bool(keep or infra_fail),
        "start": t0.isoformat(timespec="seconds"),
        "end": t1.isoformat(timespec="seconds"),
        "duration_sec": round((t1 - t0).total_seconds(), 1),
        "codex_sec": codex_sec,
        "build_sec": build_sec,
        "judge_sec": judge_sec,
        "codex_exit": codex_exit,
        "codex_version": ver,
        "build_ok": build_ok,
        "build_exit": build_exit,
        "levels": levels,
        "passed": bool(levels["behavior_ok"]),
        "category": category,
        "judge_collection_error": coll_err,
        "tests": tests,
        "vitest_exit": vitest_exit,
    }
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    receipt_path.write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")

    if keep or infra_fail:
        print(f"[keep] run-{tag}: workdir kept at {work}")
    else:
        shutil.rmtree(work, ignore_errors=True)
    print(f"[done] run-{tag}{' (dry-run)' if dry_run else ''}: "
          f"build={build_ok} structure={levels['structure_ok']} "
          f"behavior={levels['behavior_ok']} -> {category}")
    print(f"       evidence: {receipt_path}")
    return receipt


def main():
    ap = argparse.ArgumentParser(description="ch7 first-game closed-loop round runner")
    ap.add_argument("-n", "--rounds", type=int, default=1,
                    help="round count; round i uses workdir impl-r<i>")
    ap.add_argument("--keep", action="store_true",
                    help="keep round workdir after run (default: clean up)")
    ap.add_argument("--dry-run", action="store_true",
                    help="self-test mode: compose workdir + judge chain only, "
                         "codex is never invoked (no exec, no --version)")
    args = ap.parse_args()

    if args.dry_run:
        ver = "dry-run (codex not touched)"
    else:
        ver = codex_version()
    print(f"codex: {ver}  repo: {REPO}  temp base: {TEMP_BASE}")
    for i in range(1, args.rounds + 1):
        run_round(i, ver, args.dry_run, args.keep)


if __name__ == "__main__":
    main()
