# -*- coding: utf-8 -*-
"""
二分查找 · 步骤序列生成

作者：侯果果（@houguoguo1106）
分支：feature/houguoguo1106-binary
职责：在有序数组上执行二分查找，把每一次比较记录下来，
      交给 render.py 逐帧播放、ui_layout.py 的日志面板显示。

本版本：完整实现（骨架的 TODO 已全部填掉）
"""

from __future__ import annotations


def binary_search_steps(arr: list[int], target: int) -> dict:
    """在有序数组 arr 中查找 target，返回完整的过程记录。

    返回：
        {
            "found": bool,
            "index": int | None,
            "steps": list[Step],
            "comparisons": int,
        }
    """
    steps: list[dict] = []
    comparisons = 0

    # 空数组：直接返回，不抛异常
    if not arr:
        return {"found": False, "index": None, "steps": [], "comparisons": 0}

    lo, hi = 0, len(arr) - 1
    found_index = None

    while lo <= hi:
        mid = lo + (hi - lo) // 2      # 不用 (lo + hi) // 2，避免大数相加
        comparisons += 1
        cur = arr[mid]

        if cur == target:
            steps.append({
                "type": "hit", "lo": lo, "hi": hi, "mid": mid,
                "slot": -1, "chain_pos": -1,
                "message": f"第 {comparisons} 步：lo={lo}, hi={hi}, mid={mid}，"
                           f"arr[{mid}]={cur} == {target}，命中！",
            })
            found_index = mid
            break

        if cur < target:
            steps.append({
                "type": "compare", "lo": lo, "hi": hi, "mid": mid,
                "slot": -1, "chain_pos": -1,
                "message": f"第 {comparisons} 步：lo={lo}, hi={hi}, mid={mid}，"
                           f"arr[{mid}]={cur} < {target} → 区间收缩为 [{mid + 1}, {hi}]",
            })
            lo = mid + 1
        else:
            steps.append({
                "type": "compare", "lo": lo, "hi": hi, "mid": mid,
                "slot": -1, "chain_pos": -1,
                "message": f"第 {comparisons} 步：lo={lo}, hi={hi}, mid={mid}，"
                           f"arr[{mid}]={cur} > {target} → 区间收缩为 [{lo}, {mid - 1}]",
            })
            hi = mid - 1

    if found_index is None:
        steps.append({
            "type": "miss", "lo": lo, "hi": hi, "mid": -1,
            "slot": -1, "chain_pos": -1,
            "message": f"循环结束：lo={lo} > hi={hi}，区间为空，未找到 {target}",
        })

    return {
        "found": found_index is not None,
        "index": found_index,
        "steps": steps,
        "comparisons": comparisons,
    }


# ---- 自测：python algo_binary.py ----
if __name__ == "__main__":
    data = [3, 8, 12, 19, 25, 31, 40, 47, 52, 60]
    for t in (40, 41, 3, 60, 25):
        r = binary_search_steps(data, t)
        print(f"target={t:3d}  found={r['found']}  index={r['index']}  "
              f"comparisons={r['comparisons']}  steps={len(r['steps'])}")
        for s in r["steps"]:
            print("    ", s["message"])
        print()
    print("空数组：", binary_search_steps([], 5))
