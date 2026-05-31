-- DuckDB / 比特币：从 AWS 公开 Parquet 提取交易过的地址（展开 outputs 取 address，去重）
-- 占位符：{path}、{date_filter}
-- 注意：AWS 公开数据集里 outputs 是 list<struct(address VARCHAR, index, value, ...)>，
--       地址字段是单个 address（不是数组），所以只需一层 UNNEST。
SELECT DISTINCT t.o.address AS address
FROM read_parquet('{path}', hive_partitioning = true) AS tx,
     UNNEST(tx.outputs) AS t(o)
WHERE ({date_filter}) AND t.o.address IS NOT NULL
