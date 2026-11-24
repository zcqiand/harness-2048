// source: harness-2048 lab/ch18/ @ v0.1.1-20261120
// h5-check.mjs —— 第 18 章 H5 适配检查（产物级检查）
// 定位说明：本脚本只检查 dist/ 打包产物（玩家实际拿到手的面），
// 与改源码后的 vitest 回归（验代码逻辑对不对）分属两道工序，互不替代。
// 零第三方依赖：只用 node 内置模块，复制即可跑：node lab/ch18/h5-check.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

// 体积自查上限（单位 KB）：这是自查清单的规约行，不是行业标准——
// 2048 这类轻交互单页游戏 500KB 已属宽松档，读者可按自家游戏体量调这个常量。
const JS_SIZE_LIMIT_KB = 500;

// ---- 路径定位：脚本在 <仓根>/lab/ch18/ 下，仓根向上两级 ----
// 为什么用 import.meta.url 而不是 process.cwd()：脚本从任何工作目录启动都应得到同一结果。
const here = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(here, "..", "..");
const distDir = path.join(repoRoot, "dist");

// ---- 统计与打印：格式与 ch17 判定口径一致（[PASS]/[FAIL]/[MANUAL] 逐行）----
let passCount = 0;
let failCount = 0;
let manualCount = 0;

function record(status, name, detail) {
  if (status === "PASS") passCount += 1;
  else if (status === "FAIL") failCount += 1;
  else manualCount += 1;
  console.log(`[${status}] ${name}: ${detail}`);
}

// 每条检查独立 try/catch：单条读文件失败不允许吃掉整份报告，
// 异常按 FAIL 落账并带原因——fail-visible，禁止静默通过。
function check(name, fn) {
  try {
    // 约定：fn 返回字符串 = PASS 要点；判定不过一律 throw Error(原因)。
    record("PASS", name, fn());
  } catch (err) {
    record("FAIL", name, err && err.message ? err.message : String(err));
  }
}

function assert(cond, msg) {
  if (!cond) throw new Error(msg);
}

// ---- dist 门禁：产物没构建，后面全免谈，exit 2 报因，绝不静默通过 ----
if (!fs.existsSync(distDir) || !fs.statSync(distDir).isDirectory()) {
  record("FAIL", "产物目录", `dist/ 不存在（${distDir}）——先跑 npm run build 再做产物级检查`);
  process.exit(2);
}

// ---- 读取与解析辅助（每条检查内部自行调用，失败各自落账）----
function readDistIndex() {
  const p = path.join(distDir, "index.html");
  assert(fs.existsSync(p), "dist/index.html 不存在");
  try {
    return fs.readFileSync(p, "utf8");
  } catch (err) {
    throw new Error(`dist/index.html 读取失败：${err.message}`);
  }
}

// 从 index.html 抽「本地资源引用」：只留会落到 dist 内的 src/href，
// 剔除外链（http/协议相对）、data: 内联、vite 客户端注入行（/@vite/...）与页内锚点；
// 去掉前导 / 后即得 dist 下的相对路径，逐个核对存在性。
function localAssetRefs(html) {
  const refs = [];
  const attrRe = /\b(?:src|href)\s*=\s*["']([^"']+)["']/g;
  let m;
  while ((m = attrRe.exec(html)) !== null) {
    let ref = m[1].trim();
    if (!ref) continue;
    if (/^(https?:)?\/\//i.test(ref)) continue; // 外链不归产物管
    if (ref.startsWith("data:")) continue; // 内联数据无盘上文件
    if (ref.startsWith("/@vite/") || ref.includes("@vite/client")) continue; // vite 客户端注入行
    if (ref.startsWith("#")) continue; // 页内锚点
    ref = ref.replace(/^\/+/, "").split("?")[0]; // query 串不参与存在性判断
    if (ref) refs.push(ref);
  }
  return refs;
}

function listAssets(ext) {
  const assetsDir = path.join(distDir, "assets");
  assert(fs.existsSync(assetsDir), "dist/assets/ 不存在——先跑 npm run build");
  return fs.readdirSync(assetsDir).filter((f) => f.endsWith(ext));
}

// ---- 自动检查 ----
console.log(`# h5-check 对象：${distDir}`);

check("dist/index.html 存在", () => {
  assert(fs.existsSync(path.join(distDir, "index.html")), "dist/index.html 不存在——先跑 npm run build");
  return "index.html 在产物根在场";
});

check("charset meta", () => {
  const html = readDistIndex();
  const tag = (html.match(/<meta\b[^>]*>/gi) || []).find((t) => /charset\s*=/i.test(t));
  assert(tag, "未找到 charset meta 标签（中文页面可能乱码）");
  const charset = tag.match(/charset\s*=\s*["']?([\w-]+)/i);
  return `charset meta 在场（${charset ? charset[1] : "已声明"}）`;
});

check("viewport meta", () => {
  const html = readDistIndex();
  const tag = (html.match(/<meta\b[^>]*>/gi) || []).find((t) => /name\s*=\s*["']viewport["']/i.test(t));
  assert(tag, "未找到 viewport meta（移动端会按 980px 桌面宽度渲染，整页缩小）");
  assert(/initial-scale/i.test(tag), "viewport meta 缺 initial-scale，移动端缩放口径不受控");
  return "viewport meta 在场且含 initial-scale";
});

check('lang="zh-CN"', () => {
  const html = readDistIndex();
  assert(/<html\b[^>]*\blang\s*=\s*["']zh-CN["']/i.test(html), '<html> 缺 lang="zh-CN"，影响读屏与字体回退');
  return 'html lang="zh-CN" 在场';
});

check("title 非空", () => {
  const html = readDistIndex();
  const m = html.match(/<title[^>]*>([\s\S]*?)<\/title>/i);
  assert(m, "未找到 <title> 标签");
  const title = m[1].trim();
  assert(title.length > 0, "<title> 为空（分享卡片与浏览器标签页无题）");
  return `title="${title}"`;
});

check("本地资源引用对账", () => {
  const html = readDistIndex();
  const refs = localAssetRefs(html);
  assert(refs.length > 0, "index.html 未引用任何本地资源（疑似异常空产物）");
  const missing = refs.filter((r) => !fs.existsSync(path.join(distDir, r)));
  assert(missing.length === 0, `引用资源在 dist 下缺失：${missing.join(", ")}`);
  return `${refs.length} 个本地引用全部在场（${refs.join(", ")}）`;
});

check("JS 总体积红线", () => {
  const jsFiles = listAssets(".js");
  assert(jsFiles.length > 0, "dist/assets/ 下没有 JS 产物");
  const totalBytes = jsFiles.reduce((sum, f) => {
    const p = path.join(distDir, "assets", f);
    try {
      return sum + fs.statSync(p).size;
    } catch (err) {
      throw new Error(`stat 失败：assets/${f}（${err.message}）`);
    }
  }, 0);
  const totalKb = totalBytes / 1024;
  assert(
    totalKb <= JS_SIZE_LIMIT_KB,
    `JS 总体积 ${totalKb.toFixed(1)}KB 超出自查上限 ${JS_SIZE_LIMIT_KB}KB（弱网首屏加载承压）`
  );
  return `JS ${jsFiles.length} 个文件合计 ${totalKb.toFixed(1)}KB ≤ ${JS_SIZE_LIMIT_KB}KB（${jsFiles.join(", ")}）`;
});

check("无开发期引用残留", () => {
  const html = readDistIndex();
  assert(
    !html.includes("/src/main.tsx"),
    "index.html 仍引用 /src/main.tsx——开发期入口漏进产物，线上白屏根源"
  );
  return "index.html 无 /src/main.tsx 开发期引用";
});

// ---- 人工检查行：脚本只提醒不判定，机器测不了真机手感 ----
record("MANUAL", "触屏可玩", "真机上滑动手势能出方向步——桌面浏览器鼠标拖拽模拟替代不了真机触摸");
record("MANUAL", "横竖屏不破版", "横屏/竖屏各开一局，棋盘与分数区不得溢出或互相遮挡");
record("MANUAL", "低端机首屏秒级可玩", "找一台低配安卓机冷启动，首屏可交互应停在秒级而不是十秒级");
record(
  "MANUAL",
  "平台规则面",
  "广告位与上报面回指第 7 章预留位；事件结构回指第 19 章规范——脚本只提醒，不代判"
);

console.log(`summary: pass=${passCount} fail=${failCount} manual=${manualCount}`);
process.exit(failCount > 0 ? 1 : 0);
