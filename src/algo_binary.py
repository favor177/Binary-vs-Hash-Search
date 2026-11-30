# -*- coding: utf-8 -*-
"""
二分查找 · 步骤序列生成

作者：侯果果（@houguoguo1106）
分支：feature/houguoguo1106-binary
职责：在有序数组上执行二分查找，把每一次比较记录下来，
      交给 render.py 逐帧播放、ui_layout.py 的日志面板显示。

重要：函数签名和返回结构已由设计文档 4.3 节定死，不得私自修改。
      要改必须先和组长同步，并更新设计文档。
"""

from __future__ import annotations

# 统一的「一步」结构（与设计文档 4.3 节一致）
# Step = {
#     "type": "compare" | "hit" | "miss" | "shrink",
#     "lo": int,        # 当前左边界
#     "hi": int,        # 当前右边界
#     "mid": int,       # 当前中点
#     "slot": -1,       # 二分不用，填 -1
#     "chain_pos": -1,  # 二分不用，填 -1
#     "message": str,   # 中文说明，直接显示在日志面板
# }


def binary_search_steps(arr: list[int], target: int) -> dict:
    """在有序数组 arr 中查找 target，返回完整的过程记录。

    返回：
        {
            "found": bool,          # 是否找到
            "index": int | None,    # 找到时的下标，否则 None
            "steps": list[Step],    # 每一步的详细记录
            "comparisons": int,     # 总共比较了几次
        }

    示例：
        >>> binary_search_steps([3, 8, 12, 19, 25, 31, 40], 31)
        {'found': True, 'index': 5, 'steps': [...], 'comparisons': 2}
    """
    steps: list[dict] = []
    comparisons = 0

    # TODO 1：空数组直接返回未找到（不要抛异常）
    #   if not arr: return {"found": False, "index": None, "steps": [], "comparisons": 0}

    # TODO 2：初始化 lo = 0，hi = len(arr) - 1

    # TODO 3：主循环 while lo <= hi
    #   mid = lo + (hi - lo) // 2      ← 注意别写成 (lo + hi) // 2
    #   comparisons += 1
    #   往 steps 里 append 一个 dict，message 写成：
    #       f"第 {comparisons} 步：lo={lo}, hi={hi}, mid={mid}，arr[{mid}]={arr[mid]} ..."

    # TODO 4：三种分支
    #   arr[mid] == target  → type="hit"，记录 index，break
    #   arr[mid] <  target  → lo = mid + 1，message 里写「小于目标，区间收缩为 ...」
    #   arr[mid] >  target  → hi = mid - 1，message 里写「大于目标，区间收缩为 ...」

    # TODO 5：循环结束时如果没找到，steps 末尾补一条 type="miss"

    return {
        "found": False,
        "index": None,
        "steps": steps,
        "comparisons": comparisons,
    }


# ---- 自测（写完 TODO 后，直接 python algo_binary.py 就能跑）----
if __name__ == "__main__":
    data = [3, 8, 12, 19, 25, 31, 40, 47, 52, 60]
    for t in (40, 41, 3, 60):
        r = binary_search_steps(data, t)
        print(f"target={t:3d}  found={r['found']}  index={r['index']}  "
              f"comparisons={r['comparisons']}  steps={len(r['steps'])}")