"""用 DuckDB 匿名读取 AWS 公开区块链 Parquet，在本机提取交易过的地址。

零云费用：数据集 s3://aws-public-blockchain（us-east-2）公开可匿名访问。
DuckDB 列式读取只拉用到的列，但全量仍会扫数十~数百 GB 网络流量，请按需用日期范围。

数据集路径：s3://aws-public-blockchain/v1.0/{chain}/{table}/date=YYYY-MM-DD/*.parquet
"""

from __future__ import annotations

import argparse
import os
import sys

S3_BASE = "s3://aws-public-blockchain/v1.0"
S3_REGION = "us-east-2"
SQL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "sql")

# chain -> (sql 文件, 该链的 transactions 表名)
VARIANTS = {
    ("eth", "default"): "duck_eth.sql",
    ("eth", "typed"): "duck_eth_typed.sql",
    ("btc", "default"): "duck_btc.sql",
}


def _load_sql(name: str) -> str:
    with open(os.path.join(SQL_DIR, name), encoding="utf-8") as f:
        return f.read()


def parquet_glob(chain: str, table: str) -> str:
    # hive_partitioning 会从 date=... 目录解析出 date 列
    return f"{S3_BASE}/{chain}/{table}/*/*.parquet"


def build_date_filter(start_date: str | None, end_date: str | None) -> str:
    clauses = []
    if start_date:
        clauses.append(f"date >= '{start_date}'")
    if end_date:
        clauses.append(f"date < '{end_date}'")  # 右开区间
    return " AND ".join(clauses) if clauses else "TRUE"


def build_query(
    chain: str,
    variant: str,
    start_date: str | None,
    end_date: str | None,
) -> str:
    key = (chain, variant)
    if key not in VARIANTS:
        raise ValueError(f"不支持的 chain/variant 组合：{key}，可选：{list(VARIANTS)}")
    sql = _load_sql(VARIANTS[key])
    date_filter = build_date_filter(start_date, end_date)
    sql = sql.replace("{path}", parquet_glob(chain, "transactions"))
    sql = sql.replace("{date_filter}", date_filter)
    if "{contracts_path}" in sql:
        sql = sql.replace("{contracts_path}", parquet_glob(chain, "contracts"))
    return sql


def connect(threads: int | None, memory_limit: str | None, temp_dir: str | None):
    import duckdb

    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs;")
    con.execute(f"SET s3_region='{S3_REGION}';")
    # 用一个无密钥的 config secret 强制匿名（unsigned）访问公开桶，
    # 避免误用环境里残留/过期的 AWS 凭证导致 403。
    try:
        con.execute(
            "CREATE OR REPLACE SECRET aws_public "
            "(TYPE s3, PROVIDER config, REGION 'us-east-2', "
            "SCOPE 's3://aws-public-blockchain');"
        )
    except Exception as e:  # 老版本不支持 secret 语法时退回到仅 region
        print(f"[!] 创建匿名 secret 失败（忽略，回退到默认匿名读）：{e}", file=sys.stderr)
    if threads:
        con.execute(f"SET threads={int(threads)};")
    if memory_limit:
        con.execute(f"SET memory_limit='{memory_limit}';")
    if temp_dir:
        os.makedirs(temp_dir, exist_ok=True)
        con.execute(f"SET temp_directory='{temp_dir}';")
    return con


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="extract.duck",
        description="用 DuckDB 在本机读 AWS 公开 Parquet 提取交易过的地址（零云费用）。",
    )
    p.add_argument("chain", choices=["eth", "btc"])
    p.add_argument("--variant", default="default",
                   help="eth 可选 'typed'（区分 EOA/合约）")
    p.add_argument("--start-date", help="起始日期 YYYY-MM-DD（含）")
    p.add_argument("--end-date", help="结束日期 YYYY-MM-DD（不含）")
    p.add_argument("--out", help="输出文件路径（.csv / .parquet）。不填则只打印行数")
    p.add_argument("--count", action="store_true", help="只统计去重地址数量，不导出")
    p.add_argument("--threads", type=int, help="DuckDB 线程数")
    p.add_argument("--memory-limit", default="4GB", help="DuckDB 内存上限，默认 4GB")
    p.add_argument("--temp-dir", default="output/duck_tmp",
                   help="溢写临时目录（大规模去重会用到），默认 output/duck_tmp")
    p.add_argument("--show-sql", action="store_true", help="打印生成的 SQL 后退出")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.chain == "btc" and args.variant != "default":
        print("[!] btc 只支持 default 变体。", file=sys.stderr)
        return 2

    query = build_query(args.chain, args.variant, args.start_date, args.end_date)

    if args.show_sql:
        print(query)
        return 0

    con = connect(args.threads, args.memory_limit, args.temp_dir)

    if args.count:
        print("[*] 正在统计去重地址数量（会扫描远端 Parquet，可能较慢）...")
        n = con.execute(f"SELECT COUNT(*) FROM ({query})").fetchone()[0]
        print(f"[✓] 去重地址数：{n:,}")
        return 0

    if not args.out:
        print("[*] 未指定 --out，默认只统计数量。加 --out 导出，或 --count 显式统计。")
        n = con.execute(f"SELECT COUNT(*) FROM ({query})").fetchone()[0]
        print(f"[✓] 去重地址数：{n:,}")
        return 0

    fmt = "PARQUET" if args.out.lower().endswith(".parquet") else "CSV"
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    header = "" if fmt == "PARQUET" else ", HEADER"
    print(f"[*] 导出到 {args.out}（格式 {fmt}）... 这会扫描远端 Parquet，请耐心等待。")
    con.execute(f"COPY ({query}) TO '{args.out}' (FORMAT {fmt}{header});")
    # 行数
    if fmt == "CSV":
        n = con.execute(f"SELECT COUNT(*) FROM read_csv('{args.out}')").fetchone()[0]
    else:
        n = con.execute(f"SELECT COUNT(*) FROM read_parquet('{args.out}')").fetchone()[0]
    print(f"[✓] 完成，写入 {n:,} 个去重地址 -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
