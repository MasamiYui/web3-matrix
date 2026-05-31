-- DuckDB / 以太坊：从 AWS 公开 Parquet 提取交易过的地址（from/to/合约创建，去重）
-- 程序替换占位符：{path}（read_parquet 路径）、{date_filter}（日期过滤，全量时为 TRUE）
SELECT DISTINCT address FROM (
  SELECT UNNEST([from_address, to_address, receipt_contract_address]) AS address
  FROM read_parquet('{path}', hive_partitioning = true)
  WHERE ({date_filter})
)
WHERE address IS NOT NULL
