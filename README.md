# web3-matrix

**English | [中文](#中文)**

Extract every address that has **transacted** on Bitcoin / Ethereum from public
datasets — with a polished local web UI, cross-file dedup, and a set of
educational wallet tools.

- 🆓 **Free path**: read AWS public Parquet locally with DuckDB — zero cloud cost, no account.
- ☁️ **Scale path**: query Google BigQuery public datasets (with cost dry-run).
- 🖥️ **Web UI**: pick chain / date range / format, one click, live progress, download.
- 🔀 **Merge & dedup** across result files (before/after + overlap rate).
- 🎓 **Wallet tools (education)**: BIP-39/44 wallet generator, read-only address
  viewer, and a keyspace/collision demo.

> **Scope & ethics.** This tool extracts *public* address data for analytics,
> research, and datasets. It deliberately **does not** match generated wallets
> against the extracted funded-address set — that would be a wallet brute-forcing
> attack (theft). The wallet generator only creates *your own* new wallet; the
> viewer only reads *public* data. That line is not crossed anywhere in the code.

---

## Why this approach

Full scale is roughly **250M+ Ethereum addresses** and **1B+ Bitcoin addresses**.
Downloading raw chain data is terabytes and takes days; instead:

| Path | Cost | Bottleneck | Best for |
|---|---|---|---|
| **DuckDB + AWS public data** | $0 | your bandwidth | no account, batch by date |
| **BigQuery (Sandbox)** | free 1 TB/mo query | monthly scan quota | faster, Google account |

---

## Quick start (free, recommended)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install flask duckdb          # free DuckDB engine needs only these
python -m web.app                 # open http://127.0.0.1:8765
```

Or install as a package (adds `web3-matrix` / `w3m-duck` / `w3m-merge` commands):

```bash
pip install -e .            # core (duckdb + flask)
pip install -e ".[edu]"     # + wallet education tools
web3-matrix                 # same as: python -m web.app
```

Port in use? `PORT=8799 python -m web.app`.

### Docker

```bash
docker build -t web3-matrix .
docker run --rm -p 8765:8765 -v "$PWD/output:/app/output" web3-matrix
```

---

## Web UI

Two tabs:

**1. Address extraction**
- Chain (ETH / BTC), engine (DuckDB free / BigQuery), account type (ETH: address-only / EOA·contract).
- Time range presets (7d / 30d / 2024 / all) or custom dates; output CSV / Parquet.
- Live progress, **cancel**, download; per-job **re-run** and **delete**.
- **Merge & dedup** panel (select all / clear, CSV/Parquet, before→after + overlap).
- Summary card: total unique addresses, files, disk usage.
- Completion notification + sound, EN/中文 toggle, light/dark theme, persisted history.

**2. Wallet tools · Education** (independent of the funded-address data)
- Wallet generator — a brand-new BIP-39/44 wallet that is *yours* (ETH + BTC).
- Address viewer — read-only public balance / tx count for any address.
- Keyspace demo — why guessing a mnemonic can't steal a wallet.

---

## Command line

```bash
# Extract (DuckDB / AWS, free) — batch by date is recommended
w3m-duck eth --start-date 2024-01-01 --end-date 2024-02-01 --out output/eth_2024_01.parquet
w3m-duck btc --start-date 2024-01-01 --end-date 2024-02-01 --count
w3m-duck eth --variant typed --start-date 2024-01-01 --end-date 2024-02-01 --out out.parquet

# Extract (BigQuery) — needs `pip install -e ".[bigquery]"` + gcloud auth
w3m-extract eth --estimate
w3m-extract eth --gcs gs://your-bucket/eth/part-*.csv.gz --yes

# Merge & dedup result files
w3m-merge output/a.csv output/b.parquet --out output/merged.csv

# Education
python -m edu.wallet_gen --count 3        # generate your own wallet
python -m edu.wallet_gen --verify         # self-test against a known vector
python -m edu.address_view 0xde0B295669a9FD93d5F28D9Ec85E40f4cB697BAe
python -m edu.keyspace_demo               # keyspace / collision demo
```

(Also runnable as `python -m extract.duck`, `python -m extract`, `python -m extract.merge`.)

---

## BigQuery notes

- Use **BigQuery Sandbox** (no credit card, 1 TB/mo free). A full ETH/BTC address
  extraction likely fits within the monthly free quota — always `--estimate` first.
- For free: use `--local` (paged download, no GCS/billing). For large/fast exports
  with a billing account: `--gcs` writes sharded files via `EXPORT DATA`.
- **Schema note**: AWS stores a BTC output address as a single `outputs[].address`,
  while BigQuery uses the array `outputs.addresses`. The two SQL sets are adapted
  accordingly — don't mix them.

---

## Project structure

```
web3-matrix/
├── sql/        # raw SQL (BigQuery + DuckDB variants)
├── extract/    # CLI: duck.py (AWS), __main__.py (BigQuery), merge.py
├── web/        # Flask backend + static SPA (index.html / style.css / app.js)
├── edu/        # wallet_gen.py, address_view.py, keyspace_demo.py
├── tests/      # offline pytest suite
├── Dockerfile  · pyproject.toml  · .github/workflows/ci.yml
```

## Development

```bash
pip install -e ".[dev,edu]"
pytest          # offline tests (no network/cloud)
```

## License

MIT — see [LICENSE](LICENSE).

---
---

# 中文

**[English](#web3-matrix) | 中文**

从公开数据集提取比特币 / 以太坊上**所有发生过交易的地址**,配套一个简约的本地 Web
界面、跨文件合并去重,以及一组钱包教学工具。

- 🆓 **免费路线**:用 DuckDB 在本机直读 AWS 公开 Parquet —— 零云费用、无需账号。
- ☁️ **规模路线**:查询 Google BigQuery 公开数据集(带费用 dry-run 估算)。
- 🖥️ **Web 界面**:选链 / 时间范围 / 格式,一键提取,实时进度,直接下载。
- 🔀 **合并去重**:跨多个结果文件去重(去重前后对比 + 重叠率)。
- 🎓 **钱包工具(教学)**:BIP-39/44 钱包生成器、只读地址查看器、密钥空间演示。

> **范围与边界。** 本工具提取的是**公开**地址数据,用于分析、研究、做数据集。它**刻意
> 不做**"把生成的钱包与提取出的资金地址库做匹配"——那是钱包爆破(盗窃)。钱包生成器
> 只生成**你自己**的新钱包;查看器只读**公开**数据。代码中任何地方都不跨这条线。

---

## 为什么这样做

全量规模约为 **以太坊 2.5 亿+ 地址、比特币 10 亿+ 地址**。自己下载原始链数据要数 TB、
耗时数天,所以:

| 路线 | 费用 | 瓶颈 | 适合 |
|---|---|---|---|
| **DuckDB + AWS 公开数据** | $0 | 自己的带宽 | 不想要账号、按日期分批 |
| **BigQuery(Sandbox)** | 每月 1 TB 查询免费 | 月度扫描额度 | 更快、有 Google 账号 |

---

## 最快上手(免费,推荐)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install flask duckdb          # 免费的 DuckDB 引擎只需这两个
python -m web.app                 # 浏览器打开 http://127.0.0.1:8765
```

也可装成命令行工具(提供 `web3-matrix` / `w3m-duck` / `w3m-merge` 等命令):

```bash
pip install -e .            # 核心(duckdb + flask)
pip install -e ".[edu]"     # 额外装钱包教学工具
web3-matrix                 # 等价于 python -m web.app
```

端口被占用:`PORT=8799 python -m web.app`。

### Docker

```bash
docker build -t web3-matrix .
docker run --rm -p 8765:8765 -v "$PWD/output:/app/output" web3-matrix
```

---

## Web 界面

两个标签页:

**1. 地址提取**
- 选链(ETH / BTC)、引擎(DuckDB 免费 / BigQuery)、账户类型(ETH:仅地址 / 区分 EOA·合约)。
- 时间范围快捷选项(近 7 天 / 30 天 / 2024 / 全量)或自定义;输出 CSV / Parquet。
- 实时进度、**取消**、下载;每条任务可**重跑**和**删除**。
- **合并去重**面板(全选 / 清空、CSV/Parquet、去重前→后 + 重叠率)。
- 汇总卡片:累计去重地址、结果文件数、磁盘占用。
- 完成提醒 + 提示音、中英文切换、暗 / 亮主题、历史持久化。

**2. 钱包工具 · 教学**(与资金地址数据无关)
- 钱包生成器 —— 生成属于**你自己**的全新 BIP-39/44 钱包(ETH + BTC)。
- 地址查看器 —— 只读查询任意地址的公开余额 / 交易数。
- 密钥空间演示 —— 讲清"为什么猜助记词偷不了钱包"。

---

## 命令行

```bash
# 提取(DuckDB / AWS,免费)—— 建议按日期分批
w3m-duck eth --start-date 2024-01-01 --end-date 2024-02-01 --out output/eth_2024_01.parquet
w3m-duck btc --start-date 2024-01-01 --end-date 2024-02-01 --count
w3m-duck eth --variant typed --start-date 2024-01-01 --end-date 2024-02-01 --out out.parquet

# 提取(BigQuery)—— 需 `pip install -e ".[bigquery]"` + gcloud 登录
w3m-extract eth --estimate
w3m-extract eth --gcs gs://你的桶/eth/part-*.csv.gz --yes

# 合并去重
w3m-merge output/a.csv output/b.parquet --out output/merged.csv

# 教学
python -m edu.wallet_gen --count 3        # 生成自己的钱包
python -m edu.wallet_gen --verify         # 用测试向量自检
python -m edu.address_view 0xde0B295669a9FD93d5F28D9Ec85E40f4cB697BAe
python -m edu.keyspace_demo               # 密钥空间 / 碰撞演示
```

(也可用 `python -m extract.duck`、`python -m extract`、`python -m extract.merge` 运行。)

---

## BigQuery 说明

- 用 **BigQuery Sandbox**(免信用卡,每月 1 TB 查询免费)。一次全量 ETH/BTC 地址提取
  大概率落在月度免费额度内 —— 跑前务必先 `--estimate`。
- 免费:用 `--local`(分页下载,不需要 GCS/计费)。计费账户做超大规模/更快导出:`--gcs`
  用 `EXPORT DATA` 写分片文件。
- **schema 提醒**:AWS 把 BTC output 地址存为单个 `outputs[].address`,而 BigQuery 是
  数组 `outputs.addresses`。两套 SQL 已分别适配,别混用。

---

## 目录结构

```
web3-matrix/
├── sql/        # 原始 SQL（BigQuery + DuckDB 两套）
├── extract/    # 命令行：duck.py(AWS)、__main__.py(BigQuery)、merge.py
├── web/        # Flask 后端 + 静态前端（index.html / style.css / app.js）
├── edu/        # wallet_gen.py、address_view.py、keyspace_demo.py
├── tests/      # 离线 pytest 测试
├── Dockerfile  · pyproject.toml  · .github/workflows/ci.yml
```

## 开发

```bash
pip install -e ".[dev,edu]"
pytest          # 离线测试（不依赖网络/云）
```

## 许可

MIT —— 见 [LICENSE](LICENSE)。
