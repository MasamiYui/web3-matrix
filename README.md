# web3-matrix

从 **Google BigQuery 公开数据集** 提取比特币 / 以太坊上**所有发生过交易的地址**。

为什么用 BigQuery：全量规模约为 **以太坊 2.5 亿+ 地址、比特币 10 亿+ 地址**。
自己下载原始链数据要数 TB、耗时数天；而 Google 已经把数据索引好，写一条 SQL
几分钟就能跑完，一次全量提取通常只需几美元（甚至在每月 1TB 免费额度内）。

---

## 零、最快上手：本地 Web 界面 ⭐

不想记命令？直接开图形界面，选链/时间/格式点一下就行：

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install flask duckdb          # 用免费的 DuckDB 引擎只需这两个
python -m web.app                 # 然后浏览器打开 http://127.0.0.1:8765
```

也可以装成命令行工具（提供 `web3-matrix` / `w3m-duck` / `w3m-merge` 等命令）：
```bash
pip install -e .            # 核心依赖（duckdb + flask）
pip install -e ".[edu]"     # 额外装钱包教学工具所需
web3-matrix                 # 等价于 python -m web.app
```

界面有两个标签页：**地址提取**（见下）和**钱包工具 · 教学**
（给自己生成钱包、只读查看任意地址、密钥空间演示——均与资金地址数据无关，见 `edu/`）。

用 Docker 跑（会带上钱包教学工具）：
```bash
docker build -t web3-matrix .
docker run --rm -p 8765:8765 -v "$PWD/output:/app/output" web3-matrix
# 浏览器打开 http://127.0.0.1:8765
```

界面里可以：选 ETH / BTC、选数据源（DuckDB 免费 / BigQuery）、选时间范围
（近 7 天 / 近 30 天 / 2024 全年 / 全量 / 自定义）、选输出格式（CSV / Parquet），
点「开始提取」后实时看进度，跑完直接下载结果文件，并保留最近任务列表。

还包含这些实用功能：
- **完成提醒**：任务跑完弹桌面通知 + 提示音（可在界面关掉，偏好记忆在浏览器）。
- **合并去重**：勾选多次导出的结果文件，一键跨文件去重为单个文件；结果会显示
  **去重前 → 去重后 → 重叠数/重叠率**对比，文件名带地址数与时间戳。
- **中英文切换 + 暗/亮主题**：右上角一键切换，语言与主题偏好都记忆在浏览器；
  运行中进度文案也跟随语言。
- **任务历史持久化**：已完成任务写到 `output/.jobs.json`，重启服务后历史与合并候选自动恢复。
- 合并面板支持**全选 / 清空**，可选**输出格式（CSV / Parquet）**。
- 历史每条任务支持**重跑 ↻**（相同参数再来一次）和**删除 ✕**（连带删结果文件）。
- 运行中任务可**取消**（DuckDB 查询会被即时中断）。
- 侧栏**汇总面板**：累计去重地址数、结果文件数、磁盘占用。

合并去重也有命令行版（CLI 与 Web 共用同一套逻辑）：
```bash
python -m extract.merge output/a.csv output/b.parquet --out output/merged.csv
# 输出格式按 --out 后缀推断，或用 --format csv|parquet 指定
```

> 端口被占用时用 `PORT=8799 python -m web.app` 换端口。
> 命令行用法（适合脚本化 / 大批量）见下文各节。

---

## 一、准备工作（一次性）

### 1. 注册 GCP 并建项目
- 打开 https://console.cloud.google.com/ ，用 Google 账号登录。
- 新建一个项目（记下 **项目 ID**，例如 `my-web3-proj`）。新账号有约 $300 试用额度。
- 在该项目里**启用 BigQuery API** 和 **Cloud Storage API**。

### 2. 装 gcloud CLI 并登录
macOS（Homebrew）：
```bash
brew install --cask google-cloud-sdk
```
然后登录（这是交互式命令，建议在终端用 `! ` 前缀运行，输出会回到会话里）：
```bash
gcloud auth application-default login
gcloud config set project 你的项目ID
```
> `application-default login` 会生成本地凭证，Python 客户端会自动读取，无需手动管理 key 文件。

### 3. （可选）建一个 GCS 桶 —— 仅 `--gcs` 计费路线需要
**免费路线（Sandbox + `--local`）不需要这一步，可跳过。**
只有当你用计费账户、想用 `EXPORT DATA` 做超大规模/更快导出时才需要建桶：
```bash
gsutil mb -l US gs://你的桶名/
```
> 桶 location 用 **US**，与公开数据集同区域，避免跨区导出报错。

### 4. 装 Python 依赖
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

---

## 一点五、免费方式（无需信用卡）⭐

不想花钱、不想绑卡，用 **BigQuery Sandbox**：

1. 打开 https://console.cloud.google.com/bigquery ，用 Google 账号登录，
   按提示进入 **Sandbox 模式**（无需信用卡）。每月 **1 TB 查询免费** + 10 GB 存储免费。
2. 本工具的全量提取**扫描量大概率在 1TB 免费额度内**（ETH 约 250–350 GB，
   BTC 约 150–300 GB）。务必先用 `--estimate` 确认：
   ```bash
   python -m extract eth --estimate
   python -m extract btc --estimate
   ```
3. 出数据用 **`--local`（不要用 `--gcs`）**：它通过分页 API 把结果流式写到本地，
   **这一步不收费、不需要 GCS、不需要计费账户**。上亿行会慢（几十分钟级），但 $0。
   ```bash
   python -m extract eth --local output/eth_all.csv --yes
   python -m extract btc --local output/btc_all.csv --yes
   ```

> Sandbox 的唯一限制是不能用 `EXPORT DATA` 写 GCS（那才需要计费账户），
> 所以免费路线一律走 `--local`。下方“准备工作”里的建桶、`--gcs` 仅在你
> 想用计费账户做超大规模/更快导出时才需要。

**完全不碰 GCP 的免费替代**：见下方 **「方案二：DuckDB 本地读 AWS 公开数据」**。

**Dune Analytics 免费版**：能写 SQL 查 ETH/BTC，但导出行数有上限，适合计数/分析/抽样，
不适合导出全量。

---

## 二、使用

入口是 `python -m extract <chain> [选项]`。`chain` 为 `eth` 或 `btc`。

### 第一步永远先估算费用（dry-run，不花钱、不执行）
```bash
python -m extract eth --estimate
python -m extract btc --estimate
```
输出会告诉你这条查询会扫描多少数据、预计多少美元。

### 小范围试跑（按区块范围，导出到本地）
```bash
python -m extract eth --from-block 19000000 --to-block 19001000 \
    --local output/eth_sample.csv --yes
```

### 全量提取（导出到 GCS —— 上亿行的正确做法）
```bash
# 以太坊全量地址
python -m extract eth --gcs gs://你的桶名/eth/part-*.csv.gz --yes

# 比特币全量地址
python -m extract btc --gcs gs://你的桶名/btc/part-*.csv.gz --yes
```
GCS URI **必须含通配符 `*`**，BigQuery 会自动分片成多个 `.csv.gz` 文件。

下载结果到本地：
```bash
gsutil -m cp -r gs://你的桶名/eth/ ./output/eth/
```

### 区分 EOA / 合约账户（以太坊）
```bash
python -m extract eth --variant typed --gcs gs://你的桶名/eth_typed/part-*.csv.gz --yes
```
输出两列：`address,account_type`（`eoa` 或 `contract`）。

### 按日期范围
```bash
python -m extract btc --start-date 2024-01-01 --end-date 2024-02-01 \
    --gcs gs://你的桶名/btc_2024_01/part-*.csv.gz --yes
```

---

## 三、参数速查

| 参数 | 说明 |
|---|---|
| `chain` | `eth` / `btc`（必填） |
| `--variant` | SQL 变体，目前 eth 支持 `typed`（区分 EOA/合约） |
| `--from-block` / `--to-block` | 区块范围（含两端） |
| `--start-date` / `--end-date` | 日期范围 `YYYY-MM-DD`（start 含，end 不含） |
| `--gcs` | 导出到 GCS，URI 须含 `*` |
| `--local` | 导出到本地文件（仅适合小范围） |
| `--format` | GCS 格式：`CSV`/`JSON`/`PARQUET`，默认 CSV |
| `--compression` | `GZIP`/`SNAPPY`/`NONE`，默认 GZIP |
| `--estimate` | 只估算费用，不执行 |
| `--yes` | 跳过执行前的费用确认 |
| `--project` | 指定计费用的 GCP 项目 ID |

---

## 四、设计说明 & 注意事项

- **比特币是 UTXO 模型**，没有“账户”概念，只有地址；这里从 `outputs.addresses` 提取
  所有曾收到过 BTC 的地址（任何花费过的地址必然先收到过，故已覆盖全量）。
- **以太坊是账户模型**，分 EOA 和合约账户。默认变体合并 `transactions` 的
  `from_address` / `to_address` / `receipt_contract_address`（合约创建地址）。
- 默认**不含内部交易**（合约间调用）。若需要，可扩展 SQL UNION `traces` 表，
  但数据量和费用都会显著增加。
- 费用估算按约 **$6.25/TiB** 计（按需查询价，仅供参考，实际以 GCP 账单为准）。
- 凭证 / key 文件已在 `.gitignore` 中排除，**切勿提交到仓库**。

## 五点五、方案二：DuckDB 本地读 AWS 公开数据（零云费用）⭐

完全不需要 GCP / 信用卡。数据集 `s3://aws-public-blockchain`（us-east-2）公开、可匿名访问，
DuckDB 在本机直接读 Parquet 算地址，**$0 云费用**。代价是扫描走你自己的网络流量
（列式只读用到的列，但全量仍达数十~数百 GB），所以**建议按日期范围分批跑**。

> 实测（单日 2024-01-15，家用网络）：ETH ≈ 43 万地址 / 11s，BTC ≈ 57 万地址 / 18s。

### 安装
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install duckdb        # 这条路线只需要 duckdb，不需要 google-cloud-*
```
首次运行会自动 `INSTALL httpfs`（DuckDB 的 S3 扩展）。无需任何 AWS 账号或凭证。

### 用法：`python -m extract.duck <chain> [选项]`
```bash
# 先看生成的 SQL（不联网）
python -m extract.duck btc --show-sql

# 统计某段时间的去重地址数（验证连通性、估规模）
python -m extract.duck eth --start-date 2024-01-01 --end-date 2024-02-01 --count

# 导出到本地（按日期范围，推荐分批）
python -m extract.duck eth --start-date 2024-01-01 --end-date 2024-02-01 \
    --out output/eth_2024_01.parquet

# 比特币
python -m extract.duck btc --start-date 2024-01-01 --end-date 2024-02-01 \
    --out output/btc_2024_01.csv

# 以太坊区分 EOA / 合约
python -m extract.duck eth --variant typed --start-date 2024-01-01 --end-date 2024-02-01 \
    --out output/eth_typed.parquet

# 全量（不加日期；很慢、很费流量，建议先小范围验证）
python -m extract.duck eth --out output/eth_all.parquet
```

### 参数
| 参数 | 说明 |
|---|---|
| `chain` | `eth` / `btc` |
| `--variant` | eth 支持 `typed`（区分 EOA/合约） |
| `--start-date` / `--end-date` | 日期范围 `YYYY-MM-DD`（start 含，end 不含） |
| `--out` | 输出文件，`.csv` 或 `.parquet`（按后缀自动判断格式） |
| `--count` | 只统计去重地址数量，不导出 |
| `--threads` | DuckDB 线程数 |
| `--memory-limit` | DuckDB 内存上限，默认 `4GB` |
| `--temp-dir` | 大规模去重的溢写目录，默认 `output/duck_tmp` |
| `--show-sql` | 打印生成的 SQL 后退出 |

> **schema 注意**：AWS 公开数据集与 BigQuery 的 BTC schema 不同——
> AWS 把 output 地址存为单个 `address`（字段在 `outputs[].address`），
> 而 BigQuery 是数组 `outputs.addresses`。两套 SQL 已分别适配，别混用。

---

## 六、两种免费方案怎么选

| | 方案一 BigQuery Sandbox | 方案二 DuckDB + AWS |
|---|---|---|
| 要不要 Google 账号 | 要（Sandbox，免信用卡） | 不要 |
| 费用 | 1TB/月查询免费 | $0 |
| 瓶颈 | 月度 1TB 扫描额度 | 你的本机网络带宽 |
| 全量速度 | 查询快，导出（分页）慢 | 取决于带宽，全量较慢 |
| 适合 | 想要快、能接受用 Google 账号 | 完全不碰云、按日期分批 |

---

## 目录结构
```
web3-matrix/
├── README.md
├── requirements.txt
├── sql/
│   ├── ethereum_addresses.sql          # 方案一：BigQuery SQL
│   ├── ethereum_addresses_typed.sql
│   ├── bitcoin_addresses.sql
│   ├── duck_eth.sql                    # 方案二：DuckDB / AWS SQL
│   ├── duck_eth_typed.sql
│   └── duck_btc.sql
├── extract/                            # Python 包（命令行）
│   ├── __main__.py                     # 方案一 CLI（python -m extract）
│   ├── chains.py                       # BigQuery 各链配置 + 过滤构造
│   ├── extractor.py                    # BigQuery 估算 / 导出
│   ├── duck.py                         # 方案二 CLI（python -m extract.duck）
│   └── merge.py                        # 合并去重（python -m extract.merge，Web 也复用）
├── web/                                # 本地 Web 界面
│   ├── app.py                          # Flask 后端（python -m web.app）
│   ├── jobs.py                         # 后台任务管理
│   └── static/                         # 前端：index.html / style.css / app.js
├── edu/                                # 钱包工具 · 教学（与资金数据无关）
│   ├── wallet_gen.py                   # 自用钱包生成（BIP-39/44）
│   ├── address_view.py                 # 只读地址查看器
│   └── keyspace_demo.py                # 密钥空间/碰撞教学演示
└── tests/                              # 离线冒烟测试（pytest）
```

## 开发 / 测试
```bash
pip install -e ".[dev]"   # 装 pytest
pytest                    # 运行离线测试（不依赖网络/云）
```
