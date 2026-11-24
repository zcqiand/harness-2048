// source: harness-2048 lab/ch18/ @ v0.1.1-20261120
// release-check.mjs —— 第 18 章上线自查（发布前验收断言）
// 口径同源、对象换了：红绿打印形态沿仓内既有判定口径（[PASS]/[FAIL] 逐行），
// 但验的是产物不是代码——判据组织沿证据闭环，结果落 JSON 回执供事后追溯。
// 零第三方依赖：只用 node 内置模块，复制即可跑：node lab/ch18/release-check.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

// 体积红线（单位 KB）：与 h5-check.mjs 同一常量口径——这是自查清单的规约行，
// 不是行业标准；2048 这类轻交互游戏 500KB 已属宽松档，按自家游戏体量调。
const JS_SIZE_LIMIT_KB = 500;

// 绑定功能探活的招牌文案：分别来自完赛回看页 / 回放条 / 剪报成绩册三个组件
// （ReviewPage / ReplayBar / RecordsBook）。断言它们进了产物 = 功能面没在打包途中丢失。
const BRAND_STRINGS = [
  "剪报成绩册",
  "个人最佳",
  "连胜",
  "总局数",
  "完赛",
  "上一步",
  "下一步",
  "本局成绩",
];

// ---- 路径定位：脚本在 <仓根>/lab/ch18/ 下，仓根向上两级 ----
// 用 import.meta.url 而非 process.cwd()：从任何工作目录启动结果一致。
const here = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(here, "..", "..");
const distDir = path.join(repoRoot, "dist");
const evidencePath = path.join(repoRoot, "_work", "evidence", "release-check-latest.json");

// ---- 统计、打印与登记（checks[] 同步进证据回执）----
const results = [];

function record(status, name, detail) {
  results.push({ name, status, detail });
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

// ---- dist 门禁：产物没构建，验收无从谈起，exit 2 报因，绝不静默通过 ----
if (!fs.existsSync(distDir) || !fs.statSync(distDir).isDirectory()) {
  record("FAIL", "产物目录", `dist/ 不存在（${distDir}）——先跑 npm run build 再做上线自查`);
  console.log(`all_green=false evidence=${evidencePath}`);
  process.exit(2);
}

// ---- 读取与解析辅助 ----
function readDistIndex() {
  const p = path.join(distDir, "index.html");
  assert(fs.existsSync(p), "dist/index.html 不存在");
  try {
    return fs.readFileSync(p, "utf8");
  } catch (err) {
    throw new Error(`dist/index.html 读取失败：${err.message}`);
  }
}

// 从 index.html 抽「本地资源引用」：剔除外链（http/协议相对）、data: 内联、
// vite 客户端注入行（/@vite/...）与页内锚点；去掉前导 / 后即得 dist 下相对路径。
function localAssetRefs(html) {
  const refs = [];
  const attrRe = /\b(?:src|href)\s*=\s*["']([^"']+)["']/g;
  let m;
  while ((m = attrRe.exec(html)) !== null) {
    let ref = m[1].trim();
    if (!ref) continue;
    if (/^(https?:)?\/\//i.test(ref)) continue;
    if (ref.startsWith("data:")) continue;
    if (ref.startsWith("/@vite/") || ref.includes("@vite/client")) continue;
    if (ref.startsWith("#")) continue;
    ref = ref.replace(/^\/+/, "").split("?")[0];
    if (ref) refs.push(ref);
  }
  return refs;
}

function listAssets(ext) {
  const assetsDir = path.join(distDir, "assets");
  assert(fs.existsSync(assetsDir), "dist/assets/ 不存在");
  return fs.readdirSync(assetsDir).filter((f) => f.endsWith(ext));
}

// 压缩器（esbuild 默认 charset=ascii）会把中文字面量转成 \uXXXX 转义，
// 直接在原始产物文本里找中文会假阴性——所以先展开转义再做字面量断言。
function unescapeUnicode(s) {
  return s.replace(/\\u([0-9a-fA-F]{4})/g, (_, hex) => String.fromCharCode(parseInt(hex, 16)));
}

function readAllJsNormalized() {
  const jsFiles = listAssets(".js");
  assert(jsFiles.length > 0, "dist/assets/ 下没有 JS 产物，无法探活");
  return jsFiles.map((f) => {
    const p = path.join(distDir, "assets", f);
    let raw;
    try {
      raw = fs.readFileSync(p, "utf8");
    } catch (err) {
      throw new Error(`读取 assets/${f} 失败：${err.message}`);
    }
    return { file: f, text: unescapeUnicode(raw) };
  });
}

// ---- 检查 1：产物清单完整性（index.html + ≥1 JS + ≥1 CSS）----
check("产物清单完整性", () => {
  assert(fs.existsSync(path.join(distDir, "index.html")), "dist/index.html 缺失——产物不完整，禁止发布");
  const js = listAssets(".js");
  const css = listAssets(".css");
  assert(js.length >= 1, "dist/assets/ 下 JS 产物数为 0（页面无逻辑可跑）");
  assert(css.length >= 1, "dist/assets/ 下 CSS 产物数为 0（页面裸奔无样式）");
  return `index.html + JS×${js.length} + CSS×${css.length} 齐备`;
});

// ---- 检查 2：index.html 引用对账（缺失点名文件名）----
check("index.html 引用对账", () => {
  const html = readDistIndex();
  const refs = localAssetRefs(html);
  assert(refs.length > 0, "index.html 未引用任何本地资源（疑似异常空产物）");
  const missing = refs.filter((r) => !fs.existsSync(path.join(distDir, r)));
  assert(missing.length === 0, `引用资源在 dist 下缺失：${missing.join(", ")}`);
  return `${refs.length} 个本地引用全部在场`;
});

// ---- 检查 3：体积红线（JS 总 raw 字节 ≤ 上限，与 h5-check 同口径）----
check("JS 体积红线", () => {
  const jsFiles = listAssets(".js");
  const totalBytes = jsFiles.reduce((sum, f) => {
    const p = path.join(distDir, "assets", f);
    try {
      return sum + fs.statSync(p).size;
    } catch (err) {
      throw new Error(`stat 失败：assets/${f}（${err.message}）`);
    }
  }, 0);
  const totalKb = totalBytes / 1024;
  assert(totalKb <= JS_SIZE_LIMIT_KB, `JS 总体积 ${totalKb.toFixed(1)}KB 超出红线 ${JS_SIZE_LIMIT_KB}KB`);
  return `JS 合计 ${totalKb.toFixed(1)}KB ≤ ${JS_SIZE_LIMIT_KB}KB`;
});

// ---- 检查 4：绑定功能探活（8 条招牌文案逐条断言）----
// 8 条探活共用一次产物读取：先统一读+归一化，读失败时逐条探活各自落 FAIL，
// 不让一个读文件的异常吃掉整份报告。
let normalizedBundles = [];
let bundlesError = null;
try {
  normalizedBundles = readAllJsNormalized();
} catch (err) {
  bundlesError = err && err.message ? err.message : String(err);
}

for (const s of BRAND_STRINGS) {
  check(`绑定文案探活：${s}`, () => {
    assert(!bundlesError, `JS 产物读取失败：${bundlesError}`);
    const hit = normalizedBundles.filter((b) => b.text.includes(s));
    assert(
      hit.length > 0,
      `字面量「${s}」未进任何 JS 产物——对应功能面可能在打包途中丢失，禁止发布`
    );
    return `在场（命中 ${hit.map((b) => b.file).join(", ")}）`;
  });
}

// ---- 证据回执：目录不存在则递归创建；写失败也按 FAIL 落账，不让异常裸奔 ----
const allGreen = results.every((r) => r.status === "PASS");
const evidence = {
  generated_at: new Date().toISOString(),
  dist: distDir,
  checks: results,
  all_green: allGreen,
};

let evidenceWritten = false;
try {
  fs.mkdirSync(path.dirname(evidencePath), { recursive: true });
  fs.writeFileSync(evidencePath, JSON.stringify(evidence, null, 2), "utf8");
  evidenceWritten = true;
} catch (err) {
  record("FAIL", "证据回执", `写 ${evidencePath} 失败：${err.message}`);
}

// 末行固定形态：all_green + 回执绝对路径，一眼可判；exit 与之硬绑定（fail-visible）。
console.log(`all_green=${allGreen} evidence=${evidencePath}`);
process.exit(allGreen && evidenceWritten ? 0 : 1);
