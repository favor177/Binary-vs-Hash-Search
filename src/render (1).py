# -*- coding: utf-8 -*-
"""
可视化渲染模块

作者：吴馨瑜（@WXY-codes-rgb）
分支：feature/wxy-render
职责：我是唯一一个「画东西」的人。两个算法模块吐出 Step 序列，
      我负责把它变成画面。不关心算法逻辑，只消费数据。
"""

from __future__ import annotations

import tkinter as tk

# ---- 配色（与设计文档 3.2 节一致）----
BLUE = "#2563EB"
AMBER = "#F59E0B"
MUTED = "#6B7280"
BORDER = "#DDE3EC"
CELL_BG = "#FFFFFF"
CELL_ACTIVE = "#E8F0FE"
CELL_DONE = "#F3F4F6"
CELL_HIT = "#FFF7E6"

CELL = 48          # 格子边长
GAP = 6            # 格子间距
PAD_X = 30         # 左边距
PAD_Y = 90         # 上边距


def round_rect(canvas: tk.Canvas, x1, y1, x2, y2, r=8, **kw):
    """Canvas 没有圆角矩形，用平滑多边形模拟。"""
    pts = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
        x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return canvas.create_polygon(pts, smooth=True, **kw)


def clear(canvas: tk.Canvas):
    """清空画布。注意：动画过程中不要每帧都调用它，会很卡。"""
    canvas.delete("all")


def draw_array(canvas: tk.Canvas, arr: list[int], step: dict | None = None):
    """画出二分查找的数组与指针。

    参数：
        arr  —— 数组内容，例如 [3, 8, 12, 19, 25, 31, 40]
        step —— 来自 algo_binary.binary_search_steps() 的某一步；
                None 表示初始状态（三个指针都不画）
    """
    clear(canvas)

    lo = step["lo"] if step else -1
    hi = step["hi"] if step else -1
    mid = step["mid"] if step else -1

    for i, v in enumerate(arr):
        x = PAD_X + i * (CELL + GAP)
        y = PAD_Y

        # TODO 1：根据 i 是否在 [lo, hi] 区间内，选择背景色
        #   in_range = lo <= i <= hi
        #   fill = CELL_ACTIVE if in_range else CELL_DONE
        fill = CELL_BG
        outline = BORDER
        width = 1

        # TODO 2：i == mid 时用 CELL_HIT + AMBER 描边，宽度 2
        # TODO 3：step["type"] == "hit" 且 i == step 命中的下标时，用 CELL_HIT

        round_rect(canvas, x, y, x + CELL, y + CELL, r=8,
                   fill=fill, outline=outline, width=width)

        # 数组数字（居中）
        canvas.create_text(x + CELL / 2, y + CELL / 2,
                           text=str(v), font=("Microsoft YaHei", 13, "bold"),
                           fill=MUTED)

        # 下标（格子下方）
        canvas.create_text(x + CELL / 2, y + CELL + 14,
                           text=str(i), font=("Microsoft YaHei", 9), fill=MUTED)

    # TODO 4：画 lo / mid / hi 三个标签和箭头，调用下面的 draw_pointer()


def draw_pointer(canvas: tk.Canvas, arr_len: int, index: int,
                 label: str, color: str):
    """在数组第 index 个格子上方画一个带箭头的标签。

    TODO：实现它。提示：
        x = PAD_X + index * (CELL + GAP) + CELL / 2
        ty = PAD_Y - 34
        canvas.create_line(x, ty + 20, x, PAD_Y - 4, fill=color, width=2)
        canvas.create_polygon(...)          # 箭头三角
        round_rect(canvas, x - w/2, ty - 4, x + w/2, ty + 18, r=5, fill=color)
        canvas.create_text(x, ty + 7, text=label, fill="white",
                           font=("Microsoft YaHei", 9, "bold"))
    """
    pass


def draw_buckets(canvas: tk.Canvas, buckets: list[list[int]],
                 step: dict | None = None):
    """画出哈希桶与冲突链。

    参数：
        buckets —— 每个元素是一条链，例如 [[], [34], [46], [25], ...]
        step    —— 来自 algo_hash.hash_search_steps() 的某一步
    """
    clear(canvas)

    bx = PAD_X
    by = PAD_Y - 30
    row_h = 26
    box_w = 50

    for i, chain in enumerate(buckets):
        y = by + i * row_h

        # TODO 5：step 里 slot == i 时高亮这个桶
        hl = bool(step and step.get("slot") == i)

        round_rect(canvas, bx, y, bx + box_w, y + 20, r=5,
                   fill=CELL_HIT if hl else CELL_DONE,
                   outline=AMBER if hl else BORDER)
        canvas.create_text(bx + box_w / 2, y + 10, text=str(i),
                           font=("Microsoft YaHei", 9, "bold"),
                           fill=AMBER if hl else MUTED)

        # TODO 6：把链上的每个元素画成小方块，横向排开，中间加箭头
        #   cx = bx + box_w + 14
        #   for pos, k in enumerate(chain): ...
        if not chain:
            canvas.create_text(bx + box_w + 24, y + 10, text="—",
                               font=("Microsoft YaHei", 9), fill=BORDER)


# ---- 自测：直接 python render.py 能看到静态画面 ----
if __name__ == "__main__":
    root = tk.Tk()
    root.configure(bg="white")
    cv = tk.Canvas(root, width=600, height=420, bg="white", highlightthickness=0)
    cv.pack(padx=10, pady=10)

    demo = [3, 8, 12, 19, 25, 31, 40]
    fake_step = {"type": "compare", "lo": 0, "hi": 6, "mid": 3}
    draw_array(cv, demo, fake_step)

    demo_buckets = [[], [34], [46], [25], [], [], [61, 72], [7, 18], [], [53], []]
    draw_buckets(cv, demo_buckets, {"slot": 6})

    root.mainloop()