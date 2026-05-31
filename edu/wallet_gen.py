"""教学/自用钱包生成器：标准 BIP-39 助记词 + BIP-32/44 派生 ETH / BTC 地址。

这是每个钱包 App 都有的功能：为**你自己**生成一个全新钱包。
实现为纯 Python（mnemonic + ecdsa + hashlib + pycryptodome），并用公认测试向量校验。

⚠️ 安全须知（务必讲给学生）：
  - 助记词 = 钱包的全部控制权。谁拿到助记词/私钥，谁就能动里面的钱。
  - 只给**自己的新钱包**用；绝不要把别人的助记词输进来，也绝不要把自己的助记词
    贴给任何人、任何网站、任何客服。
  - 脚本/联网机器上生成的密钥不要存放大额资金；正式使用请用硬件钱包或官方钱包 App。

用法：
    python -m edu.wallet_gen                      # 生成 12 词新钱包，派生第 0 个地址
    python -m edu.wallet_gen --words 24 --count 3 # 24 词，派生前 3 个地址
    python -m edu.wallet_gen --verify             # 用测试向量自检实现是否正确
"""

from __future__ import annotations

import argparse
import hashlib
import hmac

import base58
import ecdsa
from Crypto.Hash import keccak
from mnemonic import Mnemonic

_CURVE = ecdsa.SECP256k1
_G = _CURVE.generator
_N = _CURVE.order
HARDENED = 0x80000000


# ----------------------------- 哈希工具 -----------------------------

def _keccak256(data: bytes) -> bytes:
    h = keccak.new(digest_bits=256)
    h.update(data)
    return h.digest()


def _hmac512(key: bytes, data: bytes) -> bytes:
    return hmac.new(key, data, hashlib.sha512).digest()


# ----------------------------- BIP-32 派生 -----------------------------

def _pub_compressed(k: int) -> bytes:
    P = _G * k
    x, y = P.x(), P.y()
    return (b"\x02" if y % 2 == 0 else b"\x03") + x.to_bytes(32, "big")


def _master_key(seed: bytes) -> tuple[int, bytes]:
    I = _hmac512(b"Bitcoin seed", seed)
    return int.from_bytes(I[:32], "big"), I[32:]


def _ckd_priv(k_par: int, c_par: bytes, index: int) -> tuple[int, bytes]:
    if index & HARDENED:
        data = b"\x00" + k_par.to_bytes(32, "big") + index.to_bytes(4, "big")
    else:
        data = _pub_compressed(k_par) + index.to_bytes(4, "big")
    I = _hmac512(c_par, data)
    k_i = (int.from_bytes(I[:32], "big") + k_par) % _N
    return k_i, I[32:]


def _derive(seed: bytes, path: str) -> int:
    """按 BIP-32 路径派生出私钥标量。path 形如 m/44'/60'/0'/0/0"""
    k, c = _master_key(seed)
    for part in path.split("/")[1:]:
        hard = part.endswith("'")
        idx = int(part.rstrip("'")) + (HARDENED if hard else 0)
        k, c = _ckd_priv(k, c, idx)
    return k


# ----------------------------- 地址编码 -----------------------------

def _eth_address(k: int) -> str:
    P = _G * k
    pub = P.x().to_bytes(32, "big") + P.y().to_bytes(32, "big")
    raw = _keccak256(pub)[-20:].hex()
    # EIP-55 校验和大小写
    h = _keccak256(raw.encode()).hex()
    return "0x" + "".join(
        c.upper() if (c.isalpha() and int(h[i], 16) >= 8) else c
        for i, c in enumerate(raw)
    )


def _btc_p2pkh(k: int) -> str:
    pub = _pub_compressed(k)
    h160 = hashlib.new("ripemd160", hashlib.sha256(pub).digest()).digest()
    payload = b"\x00" + h160
    chk = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    return base58.b58encode(payload + chk).decode()


def _btc_wif(k: int) -> str:
    payload = b"\x80" + k.to_bytes(32, "big") + b"\x01"  # 压缩公钥标志
    chk = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    return base58.b58encode(payload + chk).decode()


# ----------------------------- 对外接口 -----------------------------

ETH_PATH = "m/44'/60'/0'/0/{i}"
BTC_PATH = "m/44'/0'/0'/0/{i}"


def derive_accounts(seed: bytes, count: int = 1) -> list[dict]:
    out = []
    for i in range(count):
        k_eth = _derive(seed, ETH_PATH.format(i=i))
        k_btc = _derive(seed, BTC_PATH.format(i=i))
        out.append({
            "index": i,
            "eth_path": ETH_PATH.format(i=i),
            "eth_address": _eth_address(k_eth),
            "eth_privkey": "0x" + k_eth.to_bytes(32, "big").hex(),
            "btc_path": BTC_PATH.format(i=i),
            "btc_address": _btc_p2pkh(k_btc),
            "btc_wif": _btc_wif(k_btc),
        })
    return out


def generate(words: int = 12, passphrase: str = "", mnemonic: str | None = None) -> dict:
    mnemo = Mnemonic("english")
    if mnemonic is None:
        strength = 256 if words == 24 else 128
        mnemonic = mnemo.generate(strength=strength)
    elif not mnemo.check(mnemonic):
        raise ValueError("提供的助记词未通过 BIP-39 校验")
    seed = Mnemonic.to_seed(mnemonic, passphrase=passphrase)
    return {"mnemonic": mnemonic, "passphrase": passphrase, "seed": seed.hex()}


# ----------------------------- 自检 -----------------------------

# 公认测试向量：全 0 熵的 12 词助记词，空 passphrase
_VECTOR_MNEMONIC = ("abandon abandon abandon abandon abandon abandon "
                    "abandon abandon abandon abandon abandon about")
_VECTOR_ETH = "0x9858EfFD232B4033E47d90003D41EC34EcaEda94"  # m/44'/60'/0'/0/0


def self_test() -> bool:
    w = generate(mnemonic=_VECTOR_MNEMONIC)
    seed = bytes.fromhex(w["seed"])
    acct = derive_accounts(seed, 1)[0]
    ok = acct["eth_address"] == _VECTOR_ETH
    print("BIP-39/44 实现自检：")
    print(f"  助记词: {_VECTOR_MNEMONIC}")
    print(f"  期望 ETH 地址: {_VECTOR_ETH}")
    print(f"  实测 ETH 地址: {acct['eth_address']}")
    print(f"  结果: {'✓ 通过' if ok else '✗ 不匹配'}")
    return ok


# ----------------------------- CLI -----------------------------

def _print_wallet(w: dict, accounts: list[dict]) -> None:
    print("=" * 64)
    print("  ⚠️  这是一个全新钱包，助记词即全部控制权——请安全离线保存，切勿外泄")
    print("=" * 64)
    print(f"\n助记词（{len(w['mnemonic'].split())} 词）:\n  {w['mnemonic']}")
    if w["passphrase"]:
        print(f"附加 passphrase: {w['passphrase']}")
    print(f"\n种子 seed: {w['seed']}")
    for a in accounts:
        print(f"\n— 账户 #{a['index']} —")
        print(f"  ETH  {a['eth_path']}")
        print(f"       地址: {a['eth_address']}")
        print(f"       私钥: {a['eth_privkey']}")
        print(f"  BTC  {a['btc_path']}")
        print(f"       地址: {a['btc_address']}")
        print(f"       WIF : {a['btc_wif']}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="edu.wallet_gen",
        description="为你自己生成一个 BIP-39/44 钱包（教学/自用，纯本地）。",
    )
    p.add_argument("--words", type=int, choices=[12, 24], default=12, help="助记词长度")
    p.add_argument("--passphrase", default="", help="BIP-39 附加 passphrase（可选）")
    p.add_argument("--count", type=int, default=1, help="派生地址数量（index 0..count-1）")
    p.add_argument("--mnemonic", help="用已有助记词恢复（不传则随机生成新钱包）")
    p.add_argument("--verify", action="store_true", help="用测试向量自检实现，不生成钱包")
    args = p.parse_args(argv)

    if args.verify:
        return 0 if self_test() else 1

    w = generate(words=args.words, passphrase=args.passphrase, mnemonic=args.mnemonic)
    accounts = derive_accounts(bytes.fromhex(w["seed"]), max(1, args.count))
    _print_wallet(w, accounts)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
