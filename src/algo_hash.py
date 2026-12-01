# -*- coding: utf-8 -*-
"""
哈希查找 · 步骤序列生成

作者：刘红瑶（@liu666code）
分支：feature/liu666code-hash
职责：按 key % 容量 建立散列表（链地址法处理冲突），
      查找给定目标，并把每一步记录下来。

重要：函数签名和返回结构已由设计文档 4.3 节定死，不得私自修改。
      和侯果果的 algo_binary.py 必须保持 Step 结构完全一致。
"""

from __future__ import annotations

# Step 结构与 algo_binary.py 完全相同，此处不再重复定义。
# 二分不用的字段填 -1：
#   "slot": 桶号        "chain_pos": 链上第几个（从 0 开始）


def hash_search_steps(keys: list[int], target: int, size: int = 11) -> dict:
    """在容量为 size 的散列表中查找 target（链地址法）。

    返回：
        {
            "found": bool,
            "slot": int | None,     # 命中时的桶号
            "steps": list[Step],
            "comparisons": int,     # 链上比对了几次
        }

    示例：
        >>> hash_search_steps([34, 46, 25, 72], 72, 11)
        {'found': True, 'slot': 6, 'steps': [...], 'comparisons': 2}
    """
    steps: list[dict] = []
    comparisons = 0

    # TODO 1：建表 —— buckets 是一个长度为 size 的列表，每个元素是一条链（list）
    #   buckets = [[] for _ in range(size)]
    #   for k in keys:
    #       buckets[k % size].append(k)

    # TODO 2：空表直接返回
    #   if not keys: return {"found": False, "slot": None, "steps": [], "comparisons": 0}

    # TODO 3：算目标落在哪个桶
    #   slot = target % size
    #   往 steps 里 append 一条 type="probe"，message 写：
    #       f"hash({target}) = {target} % {size} = {slot}，进入桶 {slot}"

    # TODO 4：沿链比对
    #   for pos, k in enumerate(buckets[slot]):
    #       comparisons += 1
    #       append 一条 type="compare"（或命中时 "hit"），chain_pos=pos
    #       相等则 found=True，记录 slot，break

    # TODO 5：链走完没找到 → 末尾补一条 type="miss"，message 写「桶 X 链上无匹配」

    return {
        "found": False,
        "slot": None,
        "steps": steps,
        "comparisons": comparisons,
    }


# ---- 自测（写完 TODO 后，直接 python algo_hash.py 就能跑）----
if __name__ == "__main__":
    data = [34, 46, 25, 61, 72, 7, 18, 53]
    for t in (72, 99, 34):
        r = hash_search_steps(data, t)
        print(f"target={t:3d}  found={r['found']}  slot={r['slot']}  "
              f"comparisons={r['comparisons']}  steps={len(r['steps'])}")