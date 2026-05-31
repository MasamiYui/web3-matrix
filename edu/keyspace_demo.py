"""教学演示：为什么"猜助记词/私钥"偷不了钱包。

核心结论：钱包的安全不靠保密算法，而靠**密钥空间大到物理上无法穷举**。
本脚本用「可调的小密钥空间 + 合成的资金集合」让学生直观看到：
  - 熵很小时，随机碰撞几下就中；
  - 熵每增加几位，期望尝试次数指数级暴涨；
  - 到了真实钱包的 128/256 位熵，穷举所需时间远超宇宙年龄。

⚠️ 本脚本是纯合成模型（用整数模拟密钥），不生成、不推导、不比对任何真实地址，
   也不连接任何真实资金数据。它只用来讲清"为什么爆破不可行"这一课。

用法：
    python -m edu.keyspace_demo                 # 跑全套演示
    python -m edu.keyspace_demo --bits 20 --funded 1000   # 单个小空间实验
"""

from __future__ import annotations

import argparse
import math
import random

# 真实场景常见参数（仅用于打印对比，不参与任何攻击逻辑）
SECONDS_PER_YEAR = 365.25 * 24 * 3600
AGE_OF_UNIVERSE_YEARS = 1.38e10


def human_years(years: float) -> str:
    if years < 1e3:
        return f"{years:,.1f} 年"
    if years < 1e9:
        return f"{years:.2e} 年"
    return f"{years:.2e} 年（≈ 宇宙年龄的 {years / AGE_OF_UNIVERSE_YEARS:.1e} 倍）"


def brute_force_facts() -> None:
    print("=" * 64)
    print("一、真实钱包的密钥空间有多大")
    print("=" * 64)
    # BIP-39 助记词的熵：12 词 = 128 位，24 词 = 256 位
    for words, bits in [(12, 128), (24, 256)]:
        space = 2 ** bits
        print(f"\n{words} 词助记词 = {bits} 位熵 → 共 2^{bits} ≈ {space:.3e} 种可能")
        # 假设拥有极其夸张的算力，每秒尝试 N 个
        for rate, label in [(1e9, "10 亿/秒（单机极限）"),
                            (1e15, "1 千万亿/秒（全球算力级）")]:
            years = space / rate / SECONDS_PER_YEAR
            print(f"   按 {label} 穷举一半空间需要约 {human_years(years / 2)}")
    print("\n结论：哪怕拿全球算力猜到宇宙终结，也碰不到任何一个钱包。")
    print("     这就是为什么钱包不怕'被猜'——前提是助记词是真随机生成的。")


# ----------------------------- 结构化数据接口（供 Web / 复用） -----------------------------

def keyspace_facts() -> list[dict]:
    """返回 12/24 词助记词的密钥空间与穷举耗时数据。"""
    rows = []
    for words, bits in [(12, 128), (24, 256)]:
        space = 2 ** bits
        rates = [(1e9, "10 亿/秒（单机极限）"), (1e15, "1 千万亿/秒（全球算力级）")]
        rrows = [{"rate": label, "years": space / rate / SECONDS_PER_YEAR / 2}
                 for rate, label in rates]
        rows.append({"words": words, "bits": bits, "space": float(space), "rates": rrows})
    return rows


def collision_result(bits: int, funded: int, max_tries: int, seed: int) -> dict:
    """在 2^bits 小空间里随机猜，看多久撞上 funded 个合成'目标'之一。返回结构化结果。"""
    space = 2 ** bits
    funded = min(funded, space)
    rng = random.Random(seed)
    funded_set = set(rng.sample(range(space), funded))
    expected = space / funded
    tries, hit = 0, False
    while tries < max_tries:
        tries += 1
        if rng.randrange(space) in funded_set:
            hit = True
            break
    return {
        "bits": bits, "space": space, "funded": funded,
        "expected": expected, "tries": tries if hit else None,
        "hit": hit, "max_tries": max_tries,
    }


def scaling_results(funded: int, max_tries: int, seed: int,
                    bits_list=(8, 12, 16, 20, 24, 28)) -> list[dict]:
    return [collision_result(b, funded, max_tries, seed + b) for b in bits_list]


def collision_experiment(bits: int, funded: int, max_tries: int, seed: int) -> None:
    """同 collision_result，但打印给命令行。"""
    r = collision_result(bits, funded, max_tries, seed)
    print(f"\n空间 2^{bits} = {r['space']:,} | 资金集合 {r['funded']:,} 个 | "
          f"理论期望尝试 ≈ {r['expected']:,.0f} 次")
    if r["hit"]:
        print(f"   → 实测第 {r['tries']:,} 次猜中（这就是'熵太小'的危险）")
    else:
        print(f"   → 试了 {max_tries:,} 次仍未命中（空间一大就基本不可能了）")


def scaling_demo(funded: int, max_tries: int, seed: int) -> None:
    print("\n" + "=" * 64)
    print("二、把熵一点点调大，看碰撞难度如何爆炸式增长")
    print("=" * 64)
    print(f"（固定 {funded} 个合成'资金'目标，每个空间最多猜 {max_tries:,} 次）")
    for bits in (8, 12, 16, 20, 24, 28):
        collision_experiment(bits, funded, max_tries, seed + bits)
    print("\n看出规律了吗：熵每加几位，期望次数就乘上几十上百倍。")
    print("真实钱包是 128~256 位——把上表外推过去，就是'永远猜不到'。")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="edu.keyspace_demo",
        description="教学演示：为什么靠猜助记词偷不了钱包（纯合成模型，不碰真实数据）。",
    )
    p.add_argument("--bits", type=int, help="只跑单个空间实验：熵位数（建议 ≤ 28）")
    p.add_argument("--funded", type=int, default=1000, help="合成资金集合大小，默认 1000")
    p.add_argument("--max-tries", type=int, default=5_000_000, help="单空间最多猜测次数")
    p.add_argument("--seed", type=int, default=42, help="随机种子（可复现）")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.bits is not None:
        if args.bits > 36:
            print("为避免内存/耗时过大，单空间实验建议 --bits ≤ 36")
            return 2
        collision_experiment(args.bits, args.funded, args.max_tries, args.seed)
        return 0
    brute_force_facts()
    scaling_demo(args.funded, args.max_tries, args.seed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
