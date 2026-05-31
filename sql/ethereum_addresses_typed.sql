-- 以太坊：提取所有交易过的地址，并标注类型（EOA / contract）
-- 程序会替换 WHERE 中的 block_filter 占位符（全量时为 TRUE）。
--
-- 通过 LEFT JOIN contracts 表判断地址是否为合约账户。
-- contracts 表收录了所有已部署合约的地址。
WITH active AS (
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
),
contracts AS (
  SELECT DISTINCT address
  FROM `bigquery-public-data.crypto_ethereum.contracts`
)
SELECT
  a.address,
  IF(c.address IS NOT NULL, 'contract', 'eoa') AS account_type
FROM active a
LEFT JOIN contracts c USING (address)
