"""只读地址查看器：查询任意地址的**公开**链上信息（余额、交易数）。

这是区块浏览器（如 Etherscan / blockstream）做的事——链上数据本就公开，
任何人都能查任何地址的余额与交易历史；但**控制权只属于持有私钥的人**。
这是个很好的教学点：公开可见 ≠ 可动用。

只读、只用公开 API、不需要任何密钥；纯 stdlib（urllib）。

用法：
    python -m edu.address_view 0x9858EfFD232B4033E47d90003D41EC34EcaEda94
    python -m edu.address_view 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request

ETH_RPCS = [
    "https://ethereum-rpc.publicnode.com",
    "https://cloudflare-eth.com",
]
BTC_API = "https://blockstream.info/api/address/{addr}"


def _http_json(url: str, payload: dict | None = None, timeout: float = 15.0):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        url, data=data,
        headers={"Content-Type": "application/json", "User-Agent": "web3-matrix-edu/1.0"},
        method="POST" if payload is not None else "GET",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def is_eth(addr: str) -> bool:
    return bool(re.fullmatch(r"0x[0-9a-fA-F]{40}", addr))


def view_eth(addr: str) -> dict:
    last_err = None
    for rpc in ETH_RPCS:
        try:
            bal = _http_json(rpc, {"jsonrpc": "2.0", "id": 1,
                                   "method": "eth_getBalance", "params": [addr, "latest"]})
            cnt = _http_json(rpc, {"jsonrpc": "2.0", "id": 2,
                                   "method": "eth_getTransactionCount", "params": [addr, "latest"]})
            wei = int(bal["result"], 16)
            nonce = int(cnt["result"], 16)
            return {
                "chain": "ethereum", "address": addr,
                "balance": f"{wei / 1e18:.6f} ETH",
                "balance_wei": wei,
                "outgoing_tx_count": nonce,
                "source": rpc,
            }
        except (urllib.error.URLError, KeyError, ValueError, TimeoutError) as e:
            last_err = e
            continue
    raise RuntimeError(f"以太坊 RPC 查询失败：{last_err}")


def view_btc(addr: str) -> dict:
    try:
        d = _http_json(BTC_API.format(addr=addr))
    except urllib.error.URLError as e:
        raise RuntimeError(f"比特币 API 查询失败：{e}")
    cs = d.get("chain_stats", {})
    ms = d.get("mempool_stats", {})
    sats = cs.get("funded_txo_sum", 0) - cs.get("spent_txo_sum", 0)
    return {
        "chain": "bitcoin", "address": addr,
        "balance": f"{sats / 1e8:.8f} BTC",
        "balance_sats": sats,
        "tx_count": cs.get("tx_count", 0) + ms.get("tx_count", 0),
        "source": "blockstream.info",
    }


def view(addr: str) -> dict:
    return view_eth(addr) if is_eth(addr) else view_btc(addr)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="edu.address_view",
        description="只读查询地址的公开链上信息（余额 / 交易数）。",
    )
    p.add_argument("address", help="ETH（0x…）或 BTC 地址")
    p.add_argument("--json", action="store_true", help="输出原始 JSON")
    args = p.parse_args(argv)

    try:
        info = view(args.address.strip())
    except RuntimeError as e:
        print(f"[!] {e}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0

    print(f"链：{info['chain']}")
    print(f"地址：{info['address']}")
    print(f"余额：{info['balance']}")
    if "outgoing_tx_count" in info:
        print(f"发出交易数（nonce）：{info['outgoing_tx_count']}")
    else:
        print(f"交易数：{info['tx_count']}")
    print(f"数据来源：{info['source']}（公开只读）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
