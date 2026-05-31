-- DuckDB / 以太坊：交易过的地址 + 标注 EOA / contract
-- 占位符：{path}（transactions 路径）、{contracts_path}（contracts 路径）、{date_filter}
WITH active AS (
  SELECT DISTINCT address FROM (
    SELECT UNNEST([from_address, to_address, receipt_contract_address]) AS address
    FROM read_parquet('{path}', hive_partitioning = true)
    WHERE ({date_filter})
  )
  WHERE address IS NOT NULL
),
contracts AS (
  SELECT DISTINCT address
  FROM read_parquet('{contracts_path}', hive_partitioning = true)
)
SELECT
  a.address,
  IF(c.address IS NOT NULL, 'contract', 'eoa') AS account_type
FROM active a
LEFT JOIN contracts c USING (address)
