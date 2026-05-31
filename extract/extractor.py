"""核心：用 BigQuery 跑提取查询，先估算费用，再导出到 GCS 或本地。"""

from __future__ import annotations

from dataclasses import dataclass

from google.cloud import bigquery

from .chains import CHAINS, build_block_filter

# BigQuery 按需查询计费：约 $6.25 / TiB（2024 起的价格，旧价 $5/TB）。
# 仅供估算，实际以账单为准。
USD_PER_TIB = 6.25
TIB = 2**40


@dataclass
class ExtractRequest:
    chain: str                       # "eth" / "btc"
    variant: str | None = None       # 例如 eth 的 "typed"
    from_block: int | None = None
    to_block: int | None = None
    start_date: str | None = None    # 'YYYY-MM-DD'
    end_date: str | None = None
    location: str = "US"             # 公开数据集在 US

    def build_query(self) -> str:
        spec = CHAINS[self.chain]
        block_filter = build_block_filter(
            spec, self.from_block, self.to_block, self.start_date, self.end_date
        )
        return spec.sql(self.variant).replace("{block_filter}", block_filter)


@dataclass
class CostEstimate:
    bytes_processed: int

    @property
    def tib(self) -> float:
        return self.bytes_processed / TIB

    @property
    def usd(self) -> float:
        return self.tib * USD_PER_TIB

    def __str__(self) -> str:
        gib = self.bytes_processed / 2**30
        return (
            f"将扫描约 {gib:,.2f} GiB（{self.tib:.4f} TiB），"
            f"预计费用 ≈ ${self.usd:,.4f}（按 ${USD_PER_TIB}/TiB 估算）"
        )


class Extractor:
    def __init__(self, project: str | None = None, location: str = "US"):
        self.client = bigquery.Client(project=project)
        self.location = location

    def estimate(self, req: ExtractRequest) -> CostEstimate:
        """dry-run：不真正执行，只返回会扫描的字节数。"""
        query = req.build_query()
        job_config = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)
        job = self.client.query(query, job_config=job_config, location=self.location)
        return CostEstimate(bytes_processed=job.total_bytes_processed)

    def export_to_gcs(
        self,
        req: ExtractRequest,
        gcs_uri: str,
        fmt: str = "CSV",
        compression: str = "GZIP",
    ) -> bigquery.QueryJob:
        """
        全量提取首选：用 EXPORT DATA 把结果直接写到 GCS（分片文件）。
        gcs_uri 必须含通配符，例如 gs://my-bucket/eth/part-*.csv.gz
        """
        if "*" not in gcs_uri:
            raise ValueError("gcs_uri 必须包含通配符 '*'，例如 gs://bucket/eth/part-*.csv.gz")

        inner = req.build_query()
        opts = [
            f"uri='{gcs_uri}'",
            f"format='{fmt}'",
            "overwrite=true",
        ]
        if fmt.upper() == "CSV":
            opts.append("header=true")
        if compression and compression.upper() != "NONE":
            opts.append(f"compression='{compression}'")

        export_sql = f"EXPORT DATA OPTIONS({', '.join(opts)}) AS\n{inner}"
        job = self.client.query(export_sql, location=self.location)
        job.result()  # 阻塞直到完成
        return job

    def export_to_local(self, req: ExtractRequest, path: str) -> int:
        """
        小范围提取用：直接把查询结果流式写到本地文件（每行一个地址）。
        ⚠️ 全量（上亿行）不要用这个——会非常慢且占内存，请用 export_to_gcs。
        返回写入的行数。
        """
        query = req.build_query()
        job = self.client.query(query, location=self.location)
        rows = job.result(page_size=100_000)

        typed = req.variant == "typed"
        count = 0
        with open(path, "w", encoding="utf-8") as f:
            if typed:
                f.write("address,account_type\n")
            for row in rows:
                if typed:
                    f.write(f"{row['address']},{row['account_type']}\n")
                else:
                    f.write(f"{row['address']}\n")
                count += 1
        return count
