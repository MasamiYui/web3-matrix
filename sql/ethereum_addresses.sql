-- 以太坊：提取所有发生过交易的地址（from / to 去重）
-- 程序会把下方括号里的 block_filter 占位符替换为区块/日期过滤条件（全量时为 TRUE）。
--
-- 说明：
--   * transactions 表覆盖了所有“外部交易”（EOA 发起的交易）。
--   * 合约创建交易的 to_address 为 NULL，新合约地址在 receipt_contract_address。
--   * 如需包含“内部交易”（合约间调用 / 内部转账）涉及的地址，
--     需额外 UNION traces 表的 from_address/to_address（数据量更大、更贵）。
SELECT address
FROM (
  SELECT from_address AS address
  FROM `bigquery-public-data.crypto_ethereum.transactions`
  WHERE from_address IS NOT NULL AND ({block_filter})

  UNION DISTINCT

  SELECT to_address AS address
  FROM `bigquery-public-data.crypto_ethereum.transactions`
  WHERE to_address IS NOT NULL AND ({block_filter})

  UNION DISTINCT

  SELECT receipt_contract_address AS address
  FROM `bigquery-public-data.crypto_ethereum.transactions`
  WHERE receipt_contract_address IS NOT NULL AND ({block_filter})
)
