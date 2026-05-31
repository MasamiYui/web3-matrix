"""各链的提取配置：SQL 模板、过滤字段、估算用的数据集元信息。"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

SQL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "sql")


def _load_sql(name: str) -> str:
    with open(os.path.join(SQL_DIR, name), encoding="utf-8") as f:
        return f.read()


@dataclass(frozen=True)
class ChainSpec:
    name: str
    # 不同变体的 SQL：key -> 文件名
    sql_variants: dict[str, str]
    # 用于区块过滤的列名
    block_column: str = "block_number"
    # 用于日期过滤的列名（timestamp 类型）
    timestamp_column: str = "block_timestamp"
    # 默认变体
    default_variant: str = "default"

    def sql(self, variant: str | None = None) -> str:
        key = variant or self.default_variant
        if key not in self.sql_variants:
            raise ValueError(
                f"{self.name} 不支持变体 '{key}'，可选：{list(self.sql_variants)}"
            )
        return _load_sql(self.sql_variants[key])


CHAINS: dict[str, ChainSpec] = {
    "eth": ChainSpec(
        name="ethereum",
        sql_variants={
            "default": "ethereum_addresses.sql",
            "typed": "ethereum_addresses_typed.sql",
        },
    ),
    "btc": ChainSpec(
        name="bitcoin",
        sql_variants={
            "default": "bitcoin_addresses.sql",
        },
    ),
}


def build_block_filter(
    spec: ChainSpec,
    from_block: int | None,
    to_block: int | None,
    start_date: str | None,
    end_date: str | None,
) -> str:
    """根据区块/日期参数构造 WHERE 子句片段。无任何过滤时返回 'TRUE'（全量）。"""
    clauses: list[str] = []
    if from_block is not None:
        clauses.append(f"{spec.block_column} >= {int(from_block)}")
    if to_block is not None:
        clauses.append(f"{spec.block_column} <= {int(to_block)}")
    if start_date is not None:
        clauses.append(f"{spec.timestamp_column} >= TIMESTAMP('{start_date}')")
    if end_date is not None:
        clauses.append(f"{spec.timestamp_column} < TIMESTAMP('{end_date}')")
    return " AND ".join(clauses) if clauses else "TRUE"
