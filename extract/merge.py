"""合并多个地址结果文件并跨文件去重（CSV / Parquet 通吃）。

被 Web 界面（web/app.py）与命令行（python -m extract.merge）共用。

命令行用法：
    python -m extract.merge output/a.csv output/b.parquet --out output/merged.csv
"""

from __future__ import annotations

import argparse
import os
import sys


def _reader(path: str) -> tuple[str, str]:
    if path.endswith(".parquet"):
        return "read_parquet", ""
    # all_varchar：避免 CSV 嗅探把短 hex（如 0xaaa）误判成整数
    return "read_csv", ", header=true, all_varchar=true"


def merge_files(paths: list[str], out_path: str, fmt: str = "csv", con=None) -> dict:
    """把多个文件的 address 列合并去重写到 out_path，返回去重前后统计。

    返回 dict: {files, before, after, overlap, overlap_rate}
    可传入已有的 duckdb 连接（便于外层 interrupt 取消）；不传则自建。
    """
    import duckdb

    if not paths:
        raise ValueError("没有可合并的文件")
    for p in paths:
        if not os.path.exists(p):
            raise FileNotFoundError(p)

    if con is None:
        con = duckdb.connect()
    con.execute("SET enable_progress_bar=false;")

    selects = []
    for p in paths:
        reader, extra = _reader(p)
        selects.append(f"SELECT address FROM {reader}('{p}'{extra})")
    union = " UNION ALL ".join(selects)

    before = con.execute(
        f"SELECT COUNT(*) FROM ({union}) WHERE address IS NOT NULL"
    ).fetchone()[0]

    dformat = "PARQUET" if fmt.lower() == "parquet" else "CSV"
    header = "" if dformat == "PARQUET" else ", HEADER"
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    con.execute(
        f"COPY (SELECT DISTINCT address FROM ({union}) WHERE address IS NOT NULL) "
        f"TO '{out_path}' (FORMAT {dformat}{header});"
    )

    reader, extra = _reader(out_path)
    after = con.execute(f"SELECT COUNT(*) FROM {reader}('{out_path}'{extra})").fetchone()[0]

    overlap = int(before) - int(after)
    return {
        "files": len(paths),
        "before": int(before),
        "after": int(after),
        "overlap": overlap,
        "overlap_rate": round(overlap / before * 100, 2) if before else 0.0,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="extract.merge",
        description="合并多个地址结果文件并跨文件去重（CSV / Parquet）。",
    )
    ap.add_argument("files", nargs="+", help="要合并的结果文件（.csv / .parquet）")
    ap.add_argument("--out", required=True, help="输出文件路径（按后缀决定格式）")
    ap.add_argument("--format", choices=["csv", "parquet"],
                    help="输出格式；不填则按 --out 后缀推断")
    args = ap.parse_args(argv)

    fmt = args.format or ("parquet" if args.out.lower().endswith(".parquet") else "csv")
    print(f"[*] 合并 {len(args.files)} 个文件并去重 -> {args.out}（{fmt}）...")
    s = merge_files(args.files, args.out, fmt)
    print(
        f"[✓] 去重前 {s['before']:,} → 去重后 {s['after']:,}，"
        f"去掉重复 {s['overlap']:,}（重叠 {s['overlap_rate']}%）"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
