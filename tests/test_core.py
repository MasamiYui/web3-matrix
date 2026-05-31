"""离线冒烟测试：覆盖纯逻辑（不依赖网络/云）。

运行：  pip install pytest && pytest
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ----------------------------- 提取：过滤/SQL 构造 -----------------------------

def test_bigquery_block_filter():
    from extract.chains import CHAINS, build_block_filter
    spec = CHAINS["eth"]
    assert build_block_filter(spec, None, None, None, None) == "TRUE"
    f = build_block_filter(spec, 100, 200, None, None)
    assert "block_number >= 100" in f and "block_number <= 200" in f
    f2 = build_block_filter(spec, None, None, "2024-01-01", "2024-02-01")
    assert "2024-01-01" in f2 and "block_timestamp" in f2


def test_duck_date_filter_and_query():
    from extract import duck
    assert duck.build_date_filter(None, None) == "TRUE"
    assert duck.build_date_filter("2024-01-01", "2024-02-01") == \
        "date >= '2024-01-01' AND date < '2024-02-01'"
    q = duck.build_query("eth", "default", "2024-01-01", "2024-01-02")
    assert "read_parquet" in q and "{path}" not in q and "{date_filter}" not in q
    assert "aws-public-blockchain" in q


# ----------------------------- 合并去重 -----------------------------

def test_merge_dedup(tmp_path):
    from extract.merge import merge_files
    a = tmp_path / "a.csv"
    b = tmp_path / "b.csv"
    a.write_text("address\n0xaaa\n0xbbb\n0xccc\n")
    b.write_text("address\n0xbbb\n0xccc\n0xddd\n")
    out = tmp_path / "merged.csv"
    stats = merge_files([str(a), str(b)], str(out), "csv")
    assert stats["before"] == 6
    assert stats["after"] == 4          # 去重后 4 个唯一地址
    assert stats["overlap"] == 2
    # 校验短 hex 没被当成整数（all_varchar 修复）
    body = out.read_text()
    assert "0xaaa" in body and "2730" not in body


# ----------------------------- 钱包生成器（测试向量） -----------------------------

def test_wallet_vector():
    edu = pytest.importorskip("edu.wallet_gen")
    assert edu.self_test() is True


def test_wallet_generate_structure():
    wg = pytest.importorskip("edu.wallet_gen")
    w = wg.generate(words=12)
    assert len(w["mnemonic"].split()) == 12
    accts = wg.derive_accounts(bytes.fromhex(w["seed"]), 2)
    assert len(accts) == 2
    assert accts[0]["eth_address"].startswith("0x") and len(accts[0]["eth_address"]) == 42


# ----------------------------- 密钥空间演示 -----------------------------

def test_keyspace_collision_small():
    from edu.keyspace_demo import collision_result, keyspace_facts
    # 8 位空间塞满 256 个目标 → 必然第 1 次命中
    r = collision_result(8, 256, 1000, seed=1)
    assert r["hit"] and r["tries"] == 1
    facts = keyspace_facts()
    assert facts[0]["bits"] == 128 and facts[1]["bits"] == 256


# ----------------------------- Web API（Flask 测试客户端，离线） -----------------------------

@pytest.fixture
def client():
    from web.app import app
    app.config["TESTING"] = True
    return app.test_client()


def test_api_extract_validation(client):
    r = client.post("/api/extract", json={"chain": "doge", "engine": "duck"})
    assert r.status_code == 400


def test_api_keyspace(client):
    r = client.post("/api/keyspace", json={"funded": 500, "max_tries": 100000})
    assert r.status_code == 200
    data = r.get_json()
    assert len(data["facts"]) == 2 and len(data["scaling"]) == 6


def test_api_wallet_gen(client):
    pytest.importorskip("mnemonic")
    r = client.post("/api/wallet/gen", json={"words": 12, "count": 1})
    assert r.status_code == 200
    data = r.get_json()
    assert len(data["wallet"]["mnemonic"].split()) == 12
    assert data["accounts"][0]["btc_address"]
