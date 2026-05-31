// ---------- i18n ----------
const I18N = {
  zh: {
    brand_sub: "提取比特币 / 以太坊上发生过交易的地址",
    nav_source: "数据源", cfg_title: "提取配置",
    f_chain: "链", chain_eth: "⟠ 以太坊 ETH", chain_btc: "₿ 比特币 BTC",
    f_engine: "数据源",
    eng_duck_title: "DuckDB · AWS 公开数据", eng_duck_badge: "免费 · 无需账号",
    eng_duck_desc: "本机直接读取公开 Parquet，零云费用",
    eng_bq_title: "BigQuery", eng_bq_badge: "需 Google 账号",
    eng_bq_desc: "查询更快，按扫描量计费 / 免费额度",
    f_variant: "账户类型（仅 ETH）", var_addr: "仅地址", var_typed: "区分 EOA / 合约",
    f_range: "时间范围", p7: "近 7 天", p30: "近 30 天", py2024: "2024 全年", pall: "全量",
    d_start: "起始日期", d_end: "结束日期（不含）",
    range_hint: "全量会扫描很多数据、较慢，建议先选一段时间试跑。",
    f_format: "输出格式", f_mode: "模式", mode_export: "导出文件", mode_count: "只统计数量",
    advanced: "高级选项", adv_threads: "DuckDB 线程数", adv_mem: "DuckDB 内存上限",
    adv_project: "BigQuery 项目 ID", ph_auto: "自动",
    notify_label: "完成后提醒（桌面通知 + 提示音）", run_btn: "开始提取", run_submitting: "提交中…",
    cur_title: "当前任务", cur_empty: "还没有任务。配置好后点「开始提取」。",
    result_unit: "个去重地址", download_btn: "⬇ 下载结果文件",
    merge_title: "合并去重", merge_sub: "跨多个结果文件去重为一个",
    merge_empty: "先成功导出至少一个文件",
    hist_title: "最近任务", hist_empty: "暂无记录",
    foot: "本地工具 · 数据来自", foot_and: "与",
    st_running: "运行中", st_done: "已完成", st_error: "失败", st_pending: "排队中", st_cancelled: "已取消",
    cancel: "取消", cancelling: "取消中…",
    stats_title: "汇总", stats_addr: "累计去重地址", stats_files: "结果文件", stats_disk: "磁盘占用",
    notify_done: "提取完成 ✅", notify_fail: "提取失败 ❌",
    meta_file: "文件", meta_size: "大小", meta_time: "用时",
    merge_label: "合并去重", merge_files_n: (n) => `合并 ${n} 个文件`,
    merge_btn_0: "合并所选并下载", merge_btn_1: "合并所选并下载（去重单个）",
    merge_btn_n: (n) => `合并所选 ${n} 个并下载`,
    count_suffix: "个", range_full: "全量", err_prefix: "⚠ ",
    submitting: "提交中…", typed_tag: "·类型",
    stat_before: "去重前", stat_after: "去重后", stat_overlap: "重叠",
    addr_unit: "个唯一地址",
    sel_all: "全选", sel_clear: "清空",
    rerun_title: "用相同参数重跑", del_title: "删除任务及结果文件",
    confirm_del: "删除此任务及其结果文件？",
    stage_connecting: "连接 DuckDB / 加载 httpfs …",
    stage_counting: "扫描远端 Parquet 统计去重地址数 …",
    stage_scanning: "扫描远端 Parquet 并写出结果 …",
    stage_bq_estimating: "BigQuery 费用预估（dry-run）…",
    stage_bq_fetching: "拉取查询结果 …",
    stage_merging: (n) => `合并 ${n} 个文件并去重 …`,
    tab_extract: "地址提取", tab_edu: "钱包工具 · 教学",
    edu_banner: "⚠️ 这些是教学/自用工具：钱包生成只产生属于你自己的新钱包；地址查看只读公开数据。不会、也不应把它们与资金地址库做匹配——那属于盗窃。",
    wg_title: "钱包生成器", wg_desc: "为你自己生成一个全新的 BIP-39/44 钱包（纯本地）。",
    wg_words: "助记词长度", wg_count: "派生地址数", wg_pass: "passphrase（可选）",
    wg_btn: "生成新钱包", wg_busy: "生成中…",
    wg_warn: "⚠️ 助记词即全部控制权，请离线安全保存，切勿外泄或输入他人助记词。",
    wg_mnemonic: "助记词", wg_seed: "种子", copy: "复制", copied: "已复制",
    av_title: "地址查看器", av_desc: "只读查询任意地址的公开余额 / 交易数。",
    av_btn: "查询", av_busy: "查询中…", av_txcount: "交易数", av_source: "数据来源",
    ks_title: "密钥空间演示", ks_desc: "为什么“猜助记词”偷不了钱包——熵越大，碰撞越不可能。",
    ks_btn: "运行演示", ks_busy: "运行中…",
    ks_col_bits: "熵(位)", ks_col_space: "空间", ks_col_exp: "期望次数", ks_col_res: "实测",
    ks_hit: (n) => `第 ${n.toLocaleString()} 次撞中`, ks_miss: (n) => `${n.toLocaleString()} 次未中`,
  },
  en: {
    brand_sub: "Extract addresses that have transacted on Bitcoin / Ethereum",
    nav_source: "Data source", cfg_title: "Extraction config",
    f_chain: "Chain", chain_eth: "⟠ Ethereum ETH", chain_btc: "₿ Bitcoin BTC",
    f_engine: "Data source",
    eng_duck_title: "DuckDB · AWS public data", eng_duck_badge: "Free · no account",
    eng_duck_desc: "Read public Parquet locally, zero cloud cost",
    eng_bq_title: "BigQuery", eng_bq_badge: "Google account",
    eng_bq_desc: "Faster queries, billed by scanned bytes / free tier",
    f_variant: "Account type (ETH only)", var_addr: "Address only", var_typed: "EOA / contract",
    f_range: "Time range", p7: "Last 7d", p30: "Last 30d", py2024: "Year 2024", pall: "All",
    d_start: "Start date", d_end: "End date (exclusive)",
    range_hint: "“All” scans a lot of data and is slow — try a date range first.",
    f_format: "Output format", f_mode: "Mode", mode_export: "Export file", mode_count: "Count only",
    advanced: "Advanced", adv_threads: "DuckDB threads", adv_mem: "DuckDB memory limit",
    adv_project: "BigQuery project ID", ph_auto: "auto",
    notify_label: "Notify when done (desktop + sound)", run_btn: "Start extraction", run_submitting: "Submitting…",
    cur_title: "Current job", cur_empty: "No job yet. Configure and hit “Start extraction”.",
    result_unit: "unique addresses", download_btn: "⬇ Download result file",
    merge_title: "Merge & dedup", merge_sub: "Dedup across multiple result files",
    merge_empty: "Export at least one file first",
    hist_title: "Recent jobs", hist_empty: "No records",
    foot: "Local tool · data from", foot_and: "and",
    st_running: "Running", st_done: "Done", st_error: "Failed", st_pending: "Queued", st_cancelled: "Cancelled",
    cancel: "Cancel", cancelling: "Cancelling…",
    stats_title: "Summary", stats_addr: "Total unique addrs", stats_files: "Result files", stats_disk: "Disk used",
    notify_done: "Extraction done ✅", notify_fail: "Extraction failed ❌",
    meta_file: "File", meta_size: "Size", meta_time: "Time",
    merge_label: "Merge & dedup", merge_files_n: (n) => `Merge ${n} files`,
    merge_btn_0: "Merge selected & download", merge_btn_1: "Merge selected & download (dedup one)",
    merge_btn_n: (n) => `Merge ${n} selected & download`,
    count_suffix: "", range_full: "All", err_prefix: "⚠ ",
    submitting: "Submitting…", typed_tag: "·typed",
    stat_before: "Before", stat_after: "After", stat_overlap: "Overlap",
    addr_unit: "unique addresses",
    sel_all: "Select all", sel_clear: "Clear",
    rerun_title: "Re-run with same params", del_title: "Delete job & result file",
    confirm_del: "Delete this job and its result file?",
    stage_connecting: "Connecting DuckDB / loading httpfs…",
    stage_counting: "Scanning remote Parquet to count unique addresses…",
    stage_scanning: "Scanning remote Parquet & writing results…",
    stage_bq_estimating: "Estimating BigQuery cost (dry-run)…",
    stage_bq_fetching: "Fetching query results…",
    stage_merging: (n) => `Merging ${n} files & dedup…`,
    tab_extract: "Address extraction", tab_edu: "Wallet tools · Education",
    edu_banner: "⚠️ These are educational/personal tools: wallet generation only creates a brand-new wallet that is yours; the viewer only reads public data. They are not — and must not be — matched against the funded-address data; that would be theft.",
    wg_title: "Wallet generator", wg_desc: "Generate a brand-new BIP-39/44 wallet for yourself (fully local).",
    wg_words: "Mnemonic length", wg_count: "Addresses to derive", wg_pass: "passphrase (optional)",
    wg_btn: "Generate new wallet", wg_busy: "Generating…",
    wg_warn: "⚠️ The mnemonic IS full control. Store it offline & safely; never share it or enter someone else's.",
    wg_mnemonic: "Mnemonic", wg_seed: "Seed", copy: "Copy", copied: "Copied",
    av_title: "Address viewer", av_desc: "Read-only: public balance / tx count for any address.",
    av_btn: "Look up", av_busy: "Looking up…", av_txcount: "Tx count", av_source: "Source",
    ks_title: "Keyspace demo", ks_desc: "Why guessing a mnemonic can't steal a wallet — more entropy, collision becomes impossible.",
    ks_btn: "Run demo", ks_busy: "Running…",
    ks_col_bits: "Entropy(bits)", ks_col_space: "Space", ks_col_exp: "Expected", ks_col_res: "Actual",
    ks_hit: (n) => `hit at try ${n.toLocaleString()}`, ks_miss: (n) => `no hit in ${n.toLocaleString()}`,
  },
};
let lang = localStorage.getItem("w3m_lang") || "zh";
const t = (k, ...a) => {
  const v = (I18N[lang] || I18N.zh)[k];
  return typeof v === "function" ? v(...a) : (v ?? k);
};

function applyLang() {
  document.documentElement.lang = lang === "zh" ? "zh-CN" : "en";
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const k = el.dataset.i18n;
    if (I18N[lang][k] !== undefined) el.textContent = t(k);
  });
  document.querySelectorAll("[data-i18n-ph]").forEach((el) => {
    el.placeholder = t(el.dataset.i18nPh);
  });
  document.getElementById("lang-label").textContent = lang === "zh" ? "EN" : "中";
  updateMergeBtn();
  loadHistory();
}

document.getElementById("lang").addEventListener("click", () => {
  lang = lang === "zh" ? "en" : "zh";
  localStorage.setItem("w3m_lang", lang);
  applyLang();
});

// ---------- 主题（暗/亮）----------
function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  document.getElementById("theme-icon").textContent = theme === "dark" ? "☀️" : "🌙";
}
let theme = localStorage.getItem("w3m_theme") || "light";
applyTheme(theme);
document.getElementById("theme").addEventListener("click", () => {
  theme = theme === "dark" ? "light" : "dark";
  localStorage.setItem("w3m_theme", theme);
  applyTheme(theme);
});

// ---------- 状态 ----------
const state = {
  chain: "eth", engine: "duck", variant: "default",
  format: "csv", mode: "export", preset: "all", mergeFormat: "csv",
};
let jobsById = {};
let pollTimer = null, tickTimer = null, tickStart = 0;
let currentJobId = null;
const notified = new Set();

// ---------- 分段控件通用绑定 ----------
function bindSegment(id, key, onChange) {
  const root = document.getElementById(id);
  root.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-val]");
    if (!btn || btn.disabled) return;
    root.querySelectorAll("[data-val]").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    state[key] = btn.dataset.val;
    if (onChange) onChange(btn.dataset.val);
  });
}
bindSegment("chain", "chain", (v) => {
  const vRoot = document.getElementById("variant");
  const disabled = v === "btc";
  vRoot.querySelectorAll(".seg").forEach((b) => (b.disabled = disabled));
  document.getElementById("variant-field").style.opacity = disabled ? 0.4 : 1;
  if (disabled) {
    state.variant = "default";
    vRoot.querySelectorAll(".seg").forEach((b) => b.classList.toggle("active", b.dataset.val === "default"));
  }
});
bindSegment("variant", "variant");
bindSegment("format", "format");
bindSegment("mode", "mode");
bindSegment("engine", "engine", (v) =>
  document.querySelectorAll(".bq-only").forEach((el) => (el.style.display = v === "bigquery" ? "" : "none")));
bindSegment("merge-format", "mergeFormat");

// ---------- 日期预设 ----------
const fmt = (d) => d.toISOString().slice(0, 10);
document.getElementById("presets").addEventListener("click", (e) => {
  const chip = e.target.closest("[data-preset]");
  if (!chip) return;
  document.querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
  chip.classList.add("active");
  state.preset = chip.dataset.preset;
  const s = document.getElementById("start_date"), en = document.getElementById("end_date");
  const today = new Date();
  if (chip.dataset.preset === "all") { s.value = ""; en.value = ""; }
  else if (chip.dataset.preset === "year2024") { s.value = "2024-01-01"; en.value = "2025-01-01"; }
  else {
    const days = parseInt(chip.dataset.preset, 10);
    const start = new Date(today); start.setDate(today.getDate() - days);
    s.value = fmt(start); en.value = fmt(today);
  }
});
["start_date", "end_date"].forEach((id) =>
  document.getElementById(id).addEventListener("input", () =>
    document.querySelectorAll(".chip").forEach((c) => c.classList.remove("active"))));

// ---------- 提交提取 ----------
const notifyBox = document.getElementById("notify");
notifyBox.checked = localStorage.getItem("w3m_notify") !== "0";
notifyBox.addEventListener("change", () =>
  localStorage.setItem("w3m_notify", notifyBox.checked ? "1" : "0"));

document.getElementById("run").addEventListener("click", async () => {
  const btn = document.getElementById("run");
  if (notifyBox.checked && "Notification" in window && Notification.permission === "default") {
    Notification.requestPermission();
  }
  const payload = {
    chain: state.chain, engine: state.engine, variant: state.variant,
    format: state.format, mode: state.mode,
    start_date: document.getElementById("start_date").value,
    end_date: document.getElementById("end_date").value,
    threads: document.getElementById("threads").value,
    memory_limit: document.getElementById("memory_limit").value,
    project: document.getElementById("project").value,
  };
  btn.disabled = true; btn.textContent = t("run_submitting");
  try {
    const res = await fetch("/api/extract", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "提交失败");
    startPolling(data.job.id);
  } catch (err) { showError(err.message); }
  finally { btn.disabled = false; btn.textContent = t("run_btn"); }
});

// ---------- 轮询（提取 / 合并共用）----------
function startPolling(jid) {
  currentJobId = jid;
  document.getElementById("current-empty").style.display = "none";
  document.getElementById("current-detail").style.display = "block";
  document.getElementById("result").style.display = "none";
  document.getElementById("error-box").style.display = "none";
  document.getElementById("bar").classList.remove("hidden");
  document.getElementById("cancel-btn").style.display = "inline-block";
  document.getElementById("cancel-btn").disabled = false;
  document.getElementById("cancel-btn").textContent = t("cancel");

  tickStart = Date.now();
  clearInterval(tickTimer);
  tickTimer = setInterval(() => {
    document.getElementById("elapsed").textContent = ((Date.now() - tickStart) / 1000).toFixed(1) + "s";
  }, 100);

  clearInterval(pollTimer);
  const poll = async () => {
    const r = await fetch(`/api/jobs/${jid}`);
    const { job } = await r.json();
    renderCurrent(job);
    if (["done", "error", "cancelled"].includes(job.status)) {
      clearInterval(pollTimer); clearInterval(tickTimer);
      if (job.status !== "cancelled") maybeNotify(job);
      loadHistory(); loadStats();
    }
  };
  poll();
  pollTimer = setInterval(poll, 1000);
}

function renderCurrent(job) {
  const badge = document.getElementById("status-badge");
  const cls = { done: "done", error: "error" }[job.status] || "";
  badge.textContent = t("st_" + job.status);
  badge.className = "status-badge " + cls;
  // 运行中：优先用 stage key 按语言翻译，回退到后端消息；完成后清掉避免语言混杂
  let runMsg = "";
  if (job.status === "running") {
    if (job.stage === "merging") runMsg = t("stage_merging", (job.params.merge_ids || []).length);
    else if (job.stage) runMsg = t("stage_" + job.stage);
    else runMsg = job.message || "";
  }
  document.getElementById("job-msg").textContent = runMsg;
  document.getElementById("elapsed").textContent = (job.elapsed || 0).toFixed(1) + "s";
  document.getElementById("cancel-btn").style.display = job.status === "running" ? "inline-block" : "none";

  if (job.status === "cancelled") {
    document.getElementById("bar").classList.add("hidden");
    document.getElementById("result").style.display = "none";
    document.getElementById("error-box").style.display = "none";
    return;
  }

  const statsGrid = document.getElementById("stats-grid");
  if (job.status === "done") {
    document.getElementById("bar").classList.add("hidden");
    document.getElementById("result").style.display = "block";
    document.getElementById("count-num").textContent = (job.count ?? 0).toLocaleString();
    document.getElementById("count-unit").textContent = t("result_unit");

    // 合并任务：展示去重前后对比 + 重叠率
    if (job.stats) {
      const s = job.stats;
      statsGrid.style.display = "grid";
      statsGrid.innerHTML = `
        <div class="stat"><div class="sv">${s.before.toLocaleString()}</div><div class="sl">${t("stat_before")}</div></div>
        <div class="stat accent"><div class="sv">${s.after.toLocaleString()}</div><div class="sl">${t("stat_after")}</div></div>
        <div class="stat"><div class="sv">${s.overlap_rate}%</div><div class="sl">${t("stat_overlap")} ${s.overlap.toLocaleString()}</div></div>`;
    } else { statsGrid.style.display = "none"; statsGrid.innerHTML = ""; }

    const meta = [];
    if (job.out_path) meta.push(t("meta_file") + "：" + job.out_path.split("/").pop());
    if (job.out_size) meta.push(t("meta_size") + "：" + (job.out_size / 1048576).toFixed(2) + " MB");
    meta.push(t("meta_time") + "：" + (job.elapsed || 0).toFixed(1) + "s");
    document.getElementById("result-meta").textContent = meta.join(" · ");
    const dl = document.getElementById("download");
    if (job.out_path) { dl.style.display = "block"; dl.onclick = () => (window.location = `/api/download/${job.id}`); }
    else { dl.style.display = "none"; }
  } else if (job.status === "error") {
    document.getElementById("bar").classList.add("hidden");
    showError(job.error || "未知错误");
  }
}

function showError(msg) {
  document.getElementById("current-empty").style.display = "none";
  document.getElementById("current-detail").style.display = "block";
  document.getElementById("bar").classList.add("hidden");
  const box = document.getElementById("error-box");
  box.style.display = "block"; box.textContent = t("err_prefix") + msg;
}

// ---------- 完成提醒 ----------
function beep(ok = true) {
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    (ok ? [660, 880] : [330, 220]).forEach((f, i) => {
      const o = ctx.createOscillator(), g = ctx.createGain();
      o.type = "sine"; o.frequency.value = f; o.connect(g); g.connect(ctx.destination);
      const tm = ctx.currentTime + i * 0.16;
      g.gain.setValueAtTime(0.0001, tm);
      g.gain.exponentialRampToValueAtTime(0.18, tm + 0.02);
      g.gain.exponentialRampToValueAtTime(0.0001, tm + 0.15);
      o.start(tm); o.stop(tm + 0.16);
    });
  } catch (e) { /* 忽略 */ }
}
function maybeNotify(job) {
  if (!notifyBox.checked || notified.has(job.id)) return;
  notified.add(job.id);
  const ok = job.status === "done";
  beep(ok);
  if ("Notification" in window && Notification.permission === "granted") {
    const body = ok ? `${(job.count ?? 0).toLocaleString()} · ${(job.elapsed || 0).toFixed(1)}s` : (job.error || "");
    new Notification(ok ? t("notify_done") : t("notify_fail"), { body });
  }
}

// ---------- 历史 + 合并列表 ----------
function jobLabel(p) {
  if (p.engine === "merge") return t("merge_label");
  return `${(p.chain || "").toUpperCase()}${p.variant === "typed" ? " " + t("typed_tag") : ""}`;
}
function jobSub(p) {
  if (p.engine === "merge") return t("merge_files_n", (p.merge_ids || []).length);
  const range = p.start_date ? `${p.start_date}→${p.end_date || "…"}` : t("range_full");
  return `${p.engine === "duck" ? "DuckDB" : "BigQuery"} · ${range}`;
}

async function loadHistory() {
  const r = await fetch("/api/jobs");
  const { jobs } = await r.json();
  jobsById = Object.fromEntries(jobs.map((j) => [j.id, j]));

  const ul = document.getElementById("job-list");
  if (!jobs.length) ul.innerHTML = `<li class="empty">${t("hist_empty")}</li>`;
  else ul.innerHTML = jobs.map((j) => {
    const cnt = j.count != null ? `${j.count.toLocaleString()} ${t("count_suffix")}`
      : (j.status === "error" ? t("st_error") : (j.status === "cancelled" ? t("st_cancelled") : "…"));
    const rerun = j.params.engine !== "merge"
      ? `<button class="iconbtn act-rerun" data-id="${j.id}" title="${t("rerun_title")}">↻</button>` : "";
    return `<li class="item">
      <span class="ji-left"><span class="ji-text">
        <span class="ji-title"><span class="dot ${j.status}"></span>${jobLabel(j.params)}</span>
        <span class="ji-sub">${jobSub(j.params)}</span>
      </span></span>
      <span class="ji-right">
        <span class="ji-sub">${cnt}</span>
        <span class="ji-actions">${rerun}<button class="iconbtn act-del" data-id="${j.id}" title="${t("del_title")}">✕</button></span>
      </span></li>`;
  }).join("");

  const files = jobs.filter((j) => j.status === "done" && j.out_path && j.params.engine !== "merge");
  const ml = document.getElementById("merge-list");
  if (!files.length) ml.innerHTML = `<li class="empty">${t("merge_empty")}</li>`;
  else ml.innerHTML = files.map((j) => `
    <li class="item">
      <span class="ji-left">
        <input type="checkbox" class="merge-cb" value="${j.id}" />
        <span class="ji-text">
          <span class="ji-title">${jobLabel(j.params)}</span>
          <span class="ji-sub">${j.out_path.split("/").pop()}</span>
        </span>
      </span><span class="ji-sub">${(j.count ?? 0).toLocaleString()} ${t("count_suffix")}</span>
    </li>`).join("");
  updateMergeBtn();
  document.querySelectorAll(".merge-cb").forEach((cb) => cb.addEventListener("change", updateMergeBtn));
}

function updateMergeBtn() {
  const n = document.querySelectorAll(".merge-cb:checked").length;
  const btn = document.getElementById("merge-run");
  btn.disabled = n < 1;
  btn.textContent = n >= 2 ? t("merge_btn_n", n) : (n === 1 ? t("merge_btn_1") : t("merge_btn_0"));
}

document.getElementById("sel-all").addEventListener("click", () => {
  document.querySelectorAll(".merge-cb").forEach((cb) => (cb.checked = true));
  updateMergeBtn();
});
document.getElementById("sel-clear").addEventListener("click", () => {
  document.querySelectorAll(".merge-cb").forEach((cb) => (cb.checked = false));
  updateMergeBtn();
});

document.getElementById("merge-run").addEventListener("click", async () => {
  const ids = [...document.querySelectorAll(".merge-cb:checked")].map((cb) => cb.value);
  if (!ids.length) return;
  const btn = document.getElementById("merge-run");
  btn.disabled = true; btn.textContent = t("submitting");
  try {
    const res = await fetch("/api/merge", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ merge_ids: ids, format: state.mergeFormat }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "合并失败");
    startPolling(data.job.id);
  } catch (err) { showError(err.message); }
  finally { updateMergeBtn(); }
});

// ---------- 历史项操作：重跑 / 删除 ----------
document.getElementById("job-list").addEventListener("click", async (e) => {
  const rerun = e.target.closest(".act-rerun");
  const del = e.target.closest(".act-del");
  if (rerun) {
    const job = jobsById[rerun.dataset.id];
    if (!job) return;
    const res = await fetch("/api/extract", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(job.params),
    });
    const data = await res.json();
    if (res.ok) startPolling(data.job.id);
    else showError(data.error || "重跑失败");
  } else if (del) {
    if (!confirm(t("confirm_del"))) return;
    await fetch(`/api/jobs/${del.dataset.id}`, { method: "DELETE" });
    loadHistory(); loadStats();
  }
});

// ---------- 取消当前任务 ----------
document.getElementById("cancel-btn").addEventListener("click", async () => {
  if (!currentJobId) return;
  const btn = document.getElementById("cancel-btn");
  btn.disabled = true; btn.textContent = t("cancelling");
  await fetch(`/api/jobs/${currentJobId}/cancel`, { method: "POST" });
});

// ---------- 汇总统计 ----------
function fmtBytes(b) {
  if (!b) return "0 B";
  const u = ["B", "KB", "MB", "GB", "TB"];
  const i = Math.floor(Math.log(b) / Math.log(1024));
  return (b / Math.pow(1024, i)).toFixed(i ? 1 : 0) + " " + u[i];
}
async function loadStats() {
  try {
    const s = await (await fetch("/api/stats")).json();
    document.getElementById("stat-addr").textContent = (s.total_addresses || 0).toLocaleString();
    document.getElementById("stat-files").textContent = (s.files || 0).toLocaleString();
    document.getElementById("stat-disk").textContent = fmtBytes(s.disk_bytes || 0);
  } catch (_) { /* ignore */ }
}

// ---------- 标签切换 ----------
document.querySelector(".tabs").addEventListener("click", (e) => {
  const tab = e.target.closest(".tab");
  if (!tab) return;
  document.querySelectorAll(".tab").forEach((b) => b.classList.toggle("active", b === tab));
  const isEdu = tab.dataset.tab === "edu";
  document.getElementById("page-extract").style.display = isEdu ? "none" : "";
  document.getElementById("page-edu").style.display = isEdu ? "" : "none";
});

// ---------- 钱包工具页 ----------
bindSegment("wg-words", "wgWords");
state.wgWords = "12";

document.getElementById("wg-run").addEventListener("click", async () => {
  const btn = document.getElementById("wg-run");
  btn.disabled = true; btn.textContent = t("wg_busy");
  try {
    const res = await fetch("/api/wallet/gen", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        words: Number(state.wgWords),
        count: Number(document.getElementById("wg-count").value) || 1,
        passphrase: document.getElementById("wg-pass").value,
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "生成失败");
    document.getElementById("wg-result").style.display = "block";
    document.getElementById("wg-mnemonic").textContent = data.wallet.mnemonic;
    document.getElementById("wg-accounts").innerHTML = data.accounts.map((a) => `
      <div class="acct">
        <div class="acct-h">#${a.index}</div>
        <div class="row"><span class="lbl">ETH ${a.eth_path}</span><br><code class="mono">${a.eth_address}</code></div>
        <div class="row"><span class="lbl">ETH privkey</span><br><code class="mono">${a.eth_privkey}</code></div>
        <div class="row"><span class="lbl">BTC ${a.btc_path}</span><br><code class="mono">${a.btc_address}</code></div>
        <div class="row"><span class="lbl">BTC WIF</span><br><code class="mono">${a.btc_wif}</code></div>
      </div>`).join("");
  } catch (err) {
    alert(t("err_prefix") + err.message);
  } finally { btn.disabled = false; btn.textContent = t("wg_btn"); }
});

// 复制按钮（事件委托）
document.getElementById("page-edu").addEventListener("click", async (e) => {
  const cb = e.target.closest(".copybtn");
  if (!cb) return;
  const el = document.getElementById(cb.dataset.copy);
  try { await navigator.clipboard.writeText(el.textContent); cb.textContent = t("copied"); }
  catch (_) { /* ignore */ }
  setTimeout(() => (cb.textContent = t("copy")), 1200);
});

// 地址查看器
document.getElementById("av-run").addEventListener("click", async () => {
  const btn = document.getElementById("av-run");
  const out = document.getElementById("av-result");
  btn.disabled = true; btn.textContent = t("av_busy");
  try {
    const res = await fetch("/api/address/view", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ address: document.getElementById("av-addr").value }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "查询失败");
    const i = data.info;
    const txc = i.outgoing_tx_count != null ? i.outgoing_tx_count : i.tx_count;
    out.style.display = "block";
    out.innerHTML = `
      <div class="av-big">${i.balance}</div>
      <div class="av-sub">${i.chain.toUpperCase()} · ${i.address}<br>
        ${t("av_txcount")}: ${txc.toLocaleString()} · ${t("av_source")}: ${i.source}</div>`;
  } catch (err) {
    out.style.display = "block";
    out.innerHTML = `<div class="warn-box">${t("err_prefix")}${err.message}</div>`;
  } finally { btn.disabled = false; btn.textContent = t("av_btn"); }
});

// 密钥空间演示
document.getElementById("ks-run").addEventListener("click", async () => {
  const btn = document.getElementById("ks-run");
  const out = document.getElementById("ks-result");
  btn.disabled = true; btn.textContent = t("ks_busy");
  try {
    const res = await fetch("/api/keyspace", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ funded: 1000, max_tries: 2000000 }),
    });
    const data = await res.json();
    const facts = data.facts.map((f) =>
      `${f.words} 词 = ${f.bits} 位 → 2^${f.bits} ≈ ${f.space.toExponential(2)} 种`).join("<br>");
    const rows = data.scaling.map((r) => {
      const res2 = r.hit ? `<td class="hit">${t("ks_hit", r.tries)}</td>` : `<td class="safe">${t("ks_miss", r.max_tries)}</td>`;
      return `<tr><td>${r.bits}</td><td>2^${r.bits}</td><td>${Math.round(r.expected).toLocaleString()}</td>${res2}</tr>`;
    }).join("");
    out.style.display = "block";
    out.innerHTML = `
      <div class="ks-fact">${facts}</div>
      <table class="ks-table"><thead><tr>
        <th>${t("ks_col_bits")}</th><th>${t("ks_col_space")}</th><th>${t("ks_col_exp")}</th><th>${t("ks_col_res")}</th>
      </tr></thead><tbody>${rows}</tbody></table>`;
  } catch (err) {
    out.style.display = "block";
    out.innerHTML = `<div class="warn-box">${t("err_prefix")}${err.message}</div>`;
  } finally { btn.disabled = false; btn.textContent = t("ks_btn"); }
});

// ---------- 初始化 ----------
applyLang();
loadStats();
