-- 比特币：提取所有发生过交易的地址（去重）
-- 程序会替换 WHERE 中的 block_filter 占位符（全量时为 TRUE）。
--
-- 说明：
--   * 比特币是 UTXO 模型，没有“账户”，只有地址。
--   * outputs 表的 addresses 是数组（多签/特殊脚本可能含多个地址，也可能为空）。
--   * 任何地址只要“花费”过，必然先“收到”过，所以 outputs 已覆盖
--     所有曾经持有过 BTC 的地址。若想严格区分“收过/花过”，可另外 UNION inputs 表。
SELECT DISTINCT addr AS address
FROM `bigquery-public-data.crypto_bitcoin.outputs`,
UNNEST(addresses) AS addr
WHERE ({block_filter})
