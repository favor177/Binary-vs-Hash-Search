# -*- coding: utf-8 -*-
"""
哈希查找 · 步骤序列生成

作者：刘红瑶（@liu666code）
分支：feature/liu666code-hash
职责：按 key % 容量 建立散列表（链地址法处理冲突），查找目标并记录每一步。

本版本：完整实现。相对骨架新增一个返回字段 `buckets`（每个桶里有哪些 key），
        因为 render.py 要画出来。此改动已同步设计文档 4.3 节。
"""

from __future__ import annotations


def hash_search_steps(keys: list[int], target: int, size: int = 11) -> dict:
    """在容量为 size 的散列表中查找 target（链地址法）。

    返回：
        {
            "found": bool,
            "slot": int | None,       # 命中时的桶号；未命中为 None
            "steps": list[Step],
            "comparisons": int,       # 链上比对了几次
            "buckets": list[list[int]],  # 建好的表，画图要用
        }
    """
    # ---- 建表 ----
    buckets: list[list[int]] = [[] for _ in range(size)]
    for k in keys:
        buckets[k % size].append(k)

    steps: list[dict] = []
    comparisons = 0

    # 空表
    if not keys:
        return {"found": False, "slot": None, "steps": [],
                "comparisons": 0, "buckets": buckets}

    slot = target % size
    steps.append({
        "type": "probe", "lo": -1, "hi": -1, "mid": -1,
        "slot": slot, "chain_pos": -1,
        "message": f"hash({target}) = {target} % {size} = {slot}，"
                   f"进入桶 {slot}（链长 {len(buckets[slot])}）",
    })

    found = False
    for pos, k in enumerate(buckets[slot]):
        comparisons += 1
        if k == target:
            steps.append({
                "type": "hit", "lo": -1, "hi": -1, "mid": -1,
                "slot": slot, "chain_pos": pos,
                "message": f"第 {comparisons} 次比对：桶 {slot} 链上第 {pos + 1} 个元素 {k}，命中！",
            })
            found = True
            break
        steps.append({
            "type": "compare", "lo": -1, "hi": -1, "mid": -1,
            "slot": slot, "chain_pos": pos,
            "message": f"第 {comparisons} 次比对：桶 {slot} 链上第 {pos + 1} 个元素 {k} ≠ {target}",
        })

    if not found:
        steps.append({
            "type": "miss", "lo": -1, "hi": -1, "mid": -1,
            "slot": slot, "chain_pos": -1,
            "message": f"桶 {slot} 的链走完，未找到 {target}，共比较 {comparisons} 次",
        })

    return {
        "found": found,
        "slot": slot if found else None,
        "steps": steps,
        "comparisons": comparisons,
        "buckets": buckets,
    }


# ---- 自测：python algo_hash.py ----
if __name__ == "__main__":
    data = [34, 46, 25, 61, 72, 7, 18, 53]
    for t in (72, 99, 34):
        r = hash_search_steps(data, t)
        print(f"target={t:3d}  found={r['found']}  slot={r['slot']}  "
              f"comparisons={r['comparisons']}  steps={len(r['steps'])}")
        for s in r["steps"]:
            print("    ", s["message"])
        print()

    print("桶分布：")
    for i, chain in enumerate(hash_search_steps(data, 72)["buckets"]):
        if chain:
            print(f"    桶 {i}: {chain}")

    print("全冲突：", hash_search_steps([5, 10, 15, 20], 20, 5)["comparisons"], "次比较")
    print("空表：", hash_search_steps([], 5))