"""命令行入口：python -m extract <chain> [选项]

示例：
  # 1) 先估算费用（dry-run，不花钱、不执行）
  python -m extract eth --estimate

  # 2) 小范围提取到本地（按区块范围）
  python -m extract eth --from-block 19000000 --to-block 19001000 \
      --local output/eth_sample.csv --yes

  # 3) 全量提取，导出到 GCS（上亿行的正确做法）
  python -m extract btc --gcs gs://my-bucket/btc/part-*.csv.gz --yes
"""

from __future__ import annotations

import argparse
import sys

from .chains import CHAINS
from .extractor import Extractor, ExtractRequest


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="extract",
        description="从 BigQuery 公开数据集提取链上交易过的地址（BTC / ETH）。",
    )
    p.add_argument("chain", choices=sorted(CHAINS.keys()), help="链：eth 或 btc")
    p.add_argument("--variant", help="SQL 变体，例如 eth 的 'typed'（区分 EOA/合约）")
    p.add_argument("--project", help="GCP 项目 ID（计费用，不填则用默认凭证里的项目）")

    rng = p.add_argument_group("范围过滤（不填 = 全量）")
    rng.add_argument("--from-block", type=int, help="起始区块（含）")
    rng.add_argument("--to-block", type=int, help="结束区块（含）")
    rng.add_argument("--start-date", help="起始日期 YYYY-MM-DD（含）")
    rng.add_argument("--end-date", help="结束日期 YYYY-MM-DD（不含）")

    out = p.add_argument_group("输出（二选一；都不填则只估算）")
    out.add_argument("--gcs", help="导出到 GCS，URI 须含通配符，如 gs://bucket/eth/part-*.csv.gz")
    out.add_argument("--local", help="导出到本地文件（仅适合小范围）")

    p.add_argument("--format", default="CSV", choices=["CSV", "JSON", "PARQUET"],
                   help="GCS 导出格式，默认 CSV")
    p.add_argument("--compression", default="GZIP", choices=["GZIP", "SNAPPY", "NONE"],
                   help="GCS 导出压缩，默认 GZIP")
    p.add_argument("--estimate", action="store_true", help="只做费用估算，不执行")
    p.add_argument("--yes", action="store_true", help="跳过执行前的费用确认")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    req = ExtractRequest(
        chain=args.chain,
        variant=args.variant,
        from_block=args.from_block,
        to_block=args.to_block,
        start_date=args.start_date,
        end_date=args.end_date,
    )

    extractor = Extractor(project=args.project)

    # 永远先估算
    print(f"[*] 链：{args.chain}  变体：{args.variant or 'default'}")
    est = extractor.estimate(req)
    print(f"[*] 费用估算：{est}")

    if args.estimate or (not args.gcs and not args.local):
        print("[*] 仅估算模式，未执行。加 --gcs 或 --local 并 --yes 来真正提取。")
        return 0

    # 执行前确认
    if not args.yes:
        ans = input("确认执行？这会产生实际查询费用 [y/N] ").strip().lower()
        if ans not in ("y", "yes"):
            print("已取消。")
            return 1

    if args.gcs:
        print(f"[*] 导出到 GCS：{args.gcs} ...")
        job = extractor.export_to_gcs(
            req, args.gcs, fmt=args.format, compression=args.compression
        )
        print(f"[✓] 完成。Job ID: {job.job_id}")
        print(f"[✓] 实际扫描：{job.total_bytes_processed / 2**30:,.2f} GiB")
    elif args.local:
        print(f"[*] 导出到本地：{args.local} ...")
        n = extractor.export_to_local(req, args.local)
        print(f"[✓] 完成，写入 {n:,} 行 -> {args.local}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
