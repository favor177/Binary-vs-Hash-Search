# -*- coding: utf-8 -*-
"""
可视化渲染模块

作者：吴馨瑜（@WXY-codes-rgb）
分支：feature/wxy-render
职责：把算法模块吐出的 Step 序列画成画面。不关心算法逻辑，只消费数据。

对外提供三个函数：
    draw_array(canvas, arr, step)      画二分查找的数组与指针
    draw_buckets(canvas, buckets, step) 画哈希桶与冲突链
    draw_compare(canvas, b_cnt, h_cnt)  画底部比较次数对比
"""

from __future__ import annotations

import tkinter as tk

# ---- 配色（与设计文档 3.2 节一致）----
BLUE = "#2563EB"
TEAL = "#0D9488"
AMBER = "#F59E0B"
MUTED = "#64748B"
FAINT = "#CBD5E1"
BORDER = "#DDE3EC"
CELL_BG = "#FFFFFF"
CELL_ON = "#E8F0FE"
CELL_DONE = "#F3F4F6"
CELL_HIT = "#FFF7E6"
CHIP_BG = "#E8F0FE"

FONT = "Microsoft YaHei"
PAD_X = 30
PAD_Y = 96
GAP = 6
MIN_CELL, MAX_CELL = 26, 48


def round_rect(canvas: tk.Canvas, x1, y1, x2, y2, r=8, **kw):
    """Canvas 没有圆角矩形，用平滑多边形模拟。"""
    pts = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
        x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return canvas.create_polygon(pts, smooth=True, **kw)


def clear(canvas: tk.Canvas):
    canvas.delete("all")


def _canvas_size(canvas, default_w=560, default_h=420):
    w, h = canvas.winfo_width(), canvas.winfo_height()
    return (w if w > 1 else default_w), (h if h > 1 else default_h)


def cell_size(canvas: tk.Canvas, n: int) -> int:
    """按画布可用宽度算格子边长，避免写死后窗口一缩小就被裁。"""
    w, _ = _canvas_size(canvas)
    if n <= 0:
        return MAX_CELL
    usable = w - 2 * PAD_X - (n - 1) * GAP
    return max(MIN_CELL, min(MAX_CELL, usable // n))


def draw_array(canvas: tk.Canvas, arr: list[int], step: dict | None = None):
    """画二分查找的数组、下标与 lo/mid/hi 三个指针。"""
    clear(canvas)

    if not arr:
        canvas.create_text(PAD_X, PAD_Y, text="数组为空", anchor="w",
                           fill=MUTED, font=(FONT, 12))
        return

    size = cell_size(canvas, len(arr))
    lo = step.get("lo", -1) if step else -1
    hi = step.get("hi", -1) if step else -1
    mid = step.get("mid", -1) if step else -1
    is_hit = bool(step and step.get("type") == "hit")

    for i, v in enumerate(arr):
        x = PAD_X + i * (size + GAP)
        y = PAD_Y
        in_range = (lo <= i <= hi) if step else True

        if is_hit and i == mid:
            fill, outline, width, fg = CELL_HIT, AMBER, 2, "#1F2937"
        elif i == mid:
            fill, outline, width, fg = CELL_HIT, AMBER, 2, "#1F2937"
        elif in_range:
            fill, outline, width, fg = CELL_ON, BLUE, 2, "#1F2937"
        else:
            fill, outline, width, fg = CELL_DONE, BORDER, 1, FAINT

        round_rect(canvas, x, y, x + size, y + size, r=8,
                   fill=fill, outline=outline, width=width)
        canvas.create_text(x + size / 2, y + size / 2, text=str(v),
                           font=(FONT, max(9, size // 3), "bold"), fill=fg)
        canvas.create_text(x + size / 2, y + size + 13, text=str(i),
                           font=(FONT, 8), fill=MUTED)

    # 三个指针标签
    if step:
        for idx, label, color in ((lo, "lo", BLUE), (mid, "mid", AMBER), (hi, "hi", BLUE)):
            if idx is None or idx < 0 or idx >= len(arr):
                continue
            cx = PAD_X + idx * (size + GAP) + size / 2
            ty = PAD_Y - 36
            canvas.create_line(cx, ty + 20, cx, PAD_Y - 5, fill=color, width=2)
            canvas.create_polygon(cx - 4, PAD_Y - 12, cx + 4, PAD_Y - 12, cx, PAD_Y - 4,
                                  fill=color, outline="")
            w = 16 + len(label) * 7
            round_rect(canvas, cx - w / 2, ty - 2, cx + w / 2, ty + 20, r=6, fill=color, outline="")
            canvas.create_text(cx, ty + 9, text=label, font=(FONT, 9, "bold"), fill="white")


def draw_buckets(canvas: tk.Canvas, buckets: list[list[int]], step: dict | None = None):
    """画哈希桶与冲突链。buckets 是「每个桶里有哪些 key」的二维列表。"""
    clear(canvas)

    if not buckets:
        canvas.create_text(PAD_X, 40, text="散列表为空", anchor="w",
                           fill=MUTED, font=(FONT, 12))
        return

    _, h = _canvas_size(canvas)
    top = 48
    n = len(buckets)
    row_h = max(16, min(26, (h - top - 24) // n))
    box_h = max(14, row_h - 4)
    box_w = 44

    hot_slot = step.get("slot") if step else None
    hot_pos = step.get("chain_pos") if step else None
    is_hit = bool(step and step.get("type") == "hit")

    for i, chain in enumerate(buckets):
        y = top + i * row_h
        hl = (hot_slot == i)

        round_rect(canvas, PAD_X, y, PAD_X + box_w, y + box_h, r=5,
                   fill=CELL_HIT if hl else CELL_DONE,
                   outline=AMBER if hl else BORDER)
        canvas.create_text(PAD_X + box_w / 2, y + box_h / 2, text=str(i),
                           font=(FONT, 8, "bold"),
                           fill=AMBER if hl else MUTED)

        cx = PAD_X + box_w + 12
        if not chain:
            canvas.create_text(cx, y + box_h / 2, text="—", font=(FONT, 9), fill=FAINT)
            continue

        for pos, k in enumerate(chain):
            hit = hl and is_hit and (hot_pos == pos)
            txt = str(k)
            w = 12 + len(txt) * 8
            round_rect(canvas, cx, y, cx + w, y + box_h, r=5,
                       fill=CELL_HIT if hit else CHIP_BG,
                       outline=AMBER if hit else BLUE)
            canvas.create_text(cx + w / 2, y + box_h / 2, text=txt,
                               font=(FONT, 8, "bold") if hit else (FONT, 8),
                               fill="#1F2937")
            cx += w + 4
            if pos < len(chain) - 1:
                canvas.create_text(cx, y + box_h / 2, text="›",
                                   font=(FONT, 9), fill=MUTED)
                cx += 8


def draw_compare(canvas: tk.Canvas, b_cnt: int, h_cnt: int, done: bool = False):
    """底部对比条：两侧各比了几次。"""
    clear(canvas)
    w, _ = _canvas_size(canvas)
    y = 18

    canvas.create_text(PAD_X, y, text="比较次数", anchor="w",
                       font=(FONT, 10), fill=MUTED)

    round_rect(canvas, PAD_X + 76, y - 13, PAD_X + 176, y + 13, r=6,
               fill=CELL_ON, outline=BLUE)
    canvas.create_text(PAD_X + 126, y, text=f"二分 {b_cnt}", font=(FONT, 10, "bold"), fill=BLUE)

    round_rect(canvas, PAD_X + 186, y - 13, PAD_X + 286, y + 13, r=6,
               fill="#E6FFFA", outline=TEAL)
    canvas.create_text(PAD_X + 236, y, text=f"哈希 {h_cnt}", font=(FONT, 10, "bold"), fill=TEAL)

    if done:
        if h_cnt and b_cnt:
            msg = "哈希更快" if h_cnt < b_cnt else ("二分更快" if b_cnt < h_cnt else "打平")
        else:
            msg = ""
        if msg:
            canvas.create_text(PAD_X + 306, y, text=f"· {msg}", anchor="w",
                               font=(FONT, 10, "bold"), fill=AMBER)