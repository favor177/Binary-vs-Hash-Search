# -*- coding: utf-8 -*-
"""
可视化渲染模块

作者：吴馨瑜（@WXY-codes-rgb）
分支：feature/wxy-render
职责：把算法模块吐出的 Step 序列画成画面。不关心算法逻辑，只消费数据。

本版本新增：
    1. 指针平滑滑动与格子颜色渐变（animate_array）
    2. 哈希桶改为两列排布，减少右侧留白
    3. 执行完成后绘制结论胶囊（draw_compare）

对外提供：
    draw_array(canvas, arr, step)        静态绘制数组与指针
    animate_array(canvas, arr, step)     带动画地过渡到目标步骤
    draw_buckets(canvas, buckets, step)  绘制哈希桶与冲突链
    draw_compare(canvas, b_cnt, h_cnt)   比较次数与结论
"""

from __future__ import annotations

import tkinter as tk

# ---- 配色（与设计文档 3.2 节一致）----
BLUE = "#2563EB"
BLUE_DARK = "#1D4ED8"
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
PAD_X = 34
PAD_Y = 96
GAP = 8
MIN_CELL, MAX_CELL = 32, 66
RADIUS = 10

# 动画：每帧毫秒数 × 帧数 = 总时长
FRAME_MS = 18
FRAMES = 13

# 记录每个画布上一次画的是哪一步，用于计算过渡起点
_prev_step: dict[int, dict | None] = {}


def round_rect(canvas: tk.Canvas, x1, y1, x2, y2, r=RADIUS, **kw):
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


def _hex2rgb(c: str):
    c = c.lstrip("#")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def mix(c1: str, c2: str, t: float) -> str:
    """在两个颜色之间插值，t=0 取 c1，t=1 取 c2。"""
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = _hex2rgb(c1)
    r2, g2, b2 = _hex2rgb(c2)
    return "#%02x%02x%02x" % (
        int(r1 + (r2 - r1) * t),
        int(g1 + (g2 - g1) * t),
        int(b1 + (b2 - b1) * t),
    )


def lerp(a: float, b: float, t: float) -> float:
    t = max(0.0, min(1.0, t))
    return a + (b - a) * t


def cell_size(canvas: tk.Canvas, n: int) -> int:
    """按画布可用宽度算格子边长，避免写死后窗口一缩小就被裁。"""
    w, _ = _canvas_size(canvas)
    if n <= 0:
        return MAX_CELL
    usable = w - 2 * PAD_X - (n - 1) * GAP
    return max(MIN_CELL, min(MAX_CELL, usable // n))


def _idx_x(idx: int, size: int) -> float:
    """第 idx 个格子的中心横坐标。"""
    return PAD_X + idx * (size + GAP) + size / 2.0


def draw_array(canvas: tk.Canvas, arr: list[int], step: dict | None = None,
               prog: float = 1.0, prev: dict | None = None):
    """画数组、下标与 lo/mid/hi。

    prog 在 0~1 之间时，指针位置和格子颜色会在 prev → step 之间插值。
    """
    clear(canvas)

    if not arr:
        canvas.create_text(PAD_X, PAD_Y, text="数组为空", anchor="w",
                           fill=MUTED, font=(FONT, 12))
        return

    size = cell_size(canvas, len(arr))
    _, ch = _canvas_size(canvas)
    # 垂直居中，并给指针标签和下方摘要留出空间
    base_y = max(PAD_Y, (ch - size - 54) // 2 + 10)
    PAD = base_y

    lo = step.get("lo", -1) if step else -1
    hi = step.get("hi", -1) if step else -1
    mid = step.get("mid", -1) if step else -1
    is_hit = bool(step and step.get("type") == "hit")

    p_lo = prev.get("lo", -1) if prev else lo
    p_hi = prev.get("hi", -1) if prev else hi
    p_mid = prev.get("mid", -1) if prev else mid

    # ---- 格子 ----
    for i, v in enumerate(arr):
        x = PAD_X + i * (size + GAP)
        y = PAD

        in_now = (lo <= i <= hi) if step else True
        in_prev = (p_lo <= i <= p_hi) if prev else in_now

        # 颜色按 prog 从「上一状态」过渡到「当前状态」
        t_cell = 1.0 if in_prev == in_now else prog
        if in_prev == in_now:
            t_cell = 0.0

        if in_now:
            fill = mix(CELL_DONE, CELL_ON, prog if in_prev != in_now else 1.0)
            outline = mix(FAINT, BLUE, prog if in_prev != in_now else 1.0)
            width, fg = 2, "#1F2937"
        else:
            fill = mix(CELL_ON, CELL_DONE, prog if in_prev != in_now else 1.0)
            outline = mix(BLUE, FAINT, prog if in_prev != in_now else 1.0)
            width, fg = 1, FAINT

        is_mid_now = (i == mid)
        is_mid_prev = (i == p_mid)
        if is_mid_now or is_mid_prev:
            k = prog if is_mid_now and is_mid_prev else (prog if is_mid_now else 1 - prog)
            k = max(0.0, min(1.0, k))
            fill = mix(fill, CELL_HIT, k)
            outline = mix(outline, AMBER, k)
            width = 2
            fg = "#1F2937"

        if is_hit and i == mid:
            fill, outline, width = CELL_HIT, AMBER, 2

        round_rect(canvas, x, y, x + size, y + size, r=RADIUS,
                   fill=fill, outline=outline, width=width)
        canvas.create_text(x + size / 2, y + size / 2, text=str(v),
                           font=(FONT, max(9, size // 3), "bold"), fill=fg)
        canvas.create_text(x + size / 2, y + size + 14, text=str(i),
                           font=(FONT, 8), fill=MUTED)

    # ---- 三个指针（位置做插值 → 平滑滑动）----
    if step:
        for cur_i, prev_i, label, color in (
            (lo, p_lo, "lo", BLUE),
            (mid, p_mid, "mid", AMBER),
            (hi, p_hi, "hi", BLUE),
        ):
            if cur_i is None or cur_i < 0 or cur_i >= len(arr):
                continue
            if prev_i is None or prev_i < 0 or prev_i >= len(arr):
                prev_i = cur_i

            cx = lerp(_idx_x(prev_i, size), _idx_x(cur_i, size), prog)
            ty = PAD - 40

            canvas.create_line(cx, ty + 22, cx, PAD - 6, fill=color, width=2)
            canvas.create_polygon(cx - 4, PAD - 13, cx + 4, PAD - 13,
                                  cx, PAD - 5, fill=color, outline="")

            w = 18 + len(label) * 7
            round_rect(canvas, cx - w / 2, ty - 2, cx + w / 2, ty + 22,
                       r=7, fill=color, outline="")
            canvas.create_text(cx, ty + 10, text=label,
                               font=(FONT, 9, "bold"), fill="white")

    # ---- 下方摘要：填充留白，也把当前区间讲清楚 ----
    base_y = PAD + size + 52
    if step and lo >= 0 and hi >= 0:
        span = hi - lo + 1
        canvas.create_text(PAD_X, base_y, anchor="w",
                           text=f"当前区间  [{lo}, {hi}]",
                           font=(FONT, 11), fill=MUTED)
        canvas.create_text(PAD_X + 150, base_y, anchor="w",
                           text=f"候选 {span} 个",
                           font=(FONT, 11), fill=MUTED)
        if step.get("type") == "hit":
            canvas.create_text(PAD_X + 260, base_y, anchor="w",
                               text="已命中", font=(FONT, 11, "bold"), fill=AMBER)
        elif span <= 1:
            canvas.create_text(PAD_X + 260, base_y, anchor="w",
                               text="区间已空", font=(FONT, 11, "bold"), fill=MUTED)
    else:
        canvas.create_text(PAD_X, base_y, anchor="w",
                           text=f"共 {len(arr)} 个元素，尚未开始查找",
                           font=(FONT, 11), fill=MUTED)


def animate_array(canvas: tk.Canvas, arr: list[int], step: dict | None = None):
    """从上一状态平滑过渡到 step。重复调用同一 step 不会重复动画。"""
    key = id(canvas)
    prev = _prev_step.get(key)
    first = key not in _prev_step
    _prev_step[key] = step

    if step is None or first:
        draw_array(canvas, arr, step, prog=1.0, prev=None)
        return

    def frame(i):
        t = i / FRAMES
        # ease-out，收尾更柔和
        e = 1 - (1 - t) ** 3
        draw_array(canvas, arr, step, prog=e, prev=prev)
        if i < FRAMES:
            canvas.after(FRAME_MS, lambda: frame(i + 1))

    frame(0)


def reset_animation(canvas: tk.Canvas):
    """重置后清掉上一帧记录，下次直接落到目标状态。"""
    _prev_step.pop(id(canvas), None)


def draw_buckets(canvas: tk.Canvas, buckets: list[list[int]], step: dict | None = None):
    """画哈希桶与冲突链。桶数多时自动分成两列，减少纵向留白。"""
    clear(canvas)

    if not buckets:
        canvas.create_text(PAD_X, 40, text="散列表为空", anchor="w",
                           fill=MUTED, font=(FONT, 12))
        return

    _, h = _canvas_size(canvas)
    n = len(buckets)
    cols = 2 if n > 7 else 1
    rows = (n + cols - 1) // cols

    avail = max(120, h - 60)
    row_h = max(20, min(44, avail // rows))
    box_h = max(18, min(38, row_h - 6))
    box_w = 42
    # 垂直居中
    top = max(24, (h - rows * row_h) // 2)

    w, _ = _canvas_size(canvas)
    col_w = (w - 2 * PAD_X - 16) // cols

    hot_slot = step.get("slot") if step else None
    hot_pos = step.get("chain_pos") if step else None
    is_hit = bool(step and step.get("type") == "hit")

    for i, chain in enumerate(buckets):
        c = i // rows if cols == 2 else 0
        r = i % rows

        x0 = PAD_X + c * (col_w + 16)
        y = top + r * row_h
        hl = (hot_slot == i)

        round_rect(canvas, x0, y, x0 + box_w, y + box_h, r=6,
                   fill=CELL_HIT if hl else CELL_DONE,
                   outline=AMBER if hl else BORDER,
                   width=2 if hl else 1)
        canvas.create_text(x0 + box_w / 2, y + box_h / 2, text=str(i),
                           font=(FONT, 8, "bold"),
                           fill=AMBER if hl else MUTED)

        cx = x0 + box_w + 10
        if not chain:
            canvas.create_text(cx, y + box_h / 2, text="—",
                               font=(FONT, 9), fill=FAINT)
            continue

        for pos, k in enumerate(chain):
            hit = hl and is_hit and (hot_pos == pos)
            txt = str(k)
            cw = 14 + len(txt) * 8
            round_rect(canvas, cx, y, cx + cw, y + box_h, r=6,
                       fill=CELL_HIT if hit else CHIP_BG,
                       outline=AMBER if hit else BLUE)
            canvas.create_text(cx + cw / 2, y + box_h / 2, text=txt,
                               font=(FONT, 8, "bold") if hit else (FONT, 8),
                               fill="#1F2937")
            cx += cw + 3
            if pos < len(chain) - 1:
                canvas.create_text(cx, y + box_h / 2, text="›",
                                   font=(FONT, 10), fill=MUTED)
                cx += 8


def draw_compare(canvas: tk.Canvas, b_cnt: int, h_cnt: int,
                 done: bool = False, b_total: int = 0, h_total: int = 0):
    """比较次数，以及走完后的结论胶囊。"""
    clear(canvas)
    w, h = _canvas_size(canvas, default_h=48)
    y = (h or 48) / 2

    canvas.create_text(PAD_X, y, text="比较次数", anchor="w",
                       font=(FONT, 10), fill=MUTED)

    round_rect(canvas, PAD_X + 76, y - 15, PAD_X + 186, y + 15, r=8,
               fill=CELL_ON, outline=BLUE)
    canvas.create_text(PAD_X + 131, y, text=f"二分 {b_cnt} 次",
                       font=(FONT, 10, "bold"), fill=BLUE)

    round_rect(canvas, PAD_X + 196, y - 15, PAD_X + 306, y + 15, r=8,
               fill="#E6FFFA", outline=TEAL)
    canvas.create_text(PAD_X + 251, y, text=f"哈希 {h_cnt} 次",
                       font=(FONT, 10, "bold"), fill=TEAL)

    if not done:
        canvas.create_text(PAD_X + 326, y, anchor="w", text="点「单步执行」开始",
                           font=(FONT, 9), fill=FAINT)
        return

    # 结论
    if b_cnt and h_cnt:
        if h_cnt < b_cnt:
            text, color, bg = f"哈希更快 · 少 {b_cnt - h_cnt} 次比较", TEAL, "#E6FFFA"
        elif b_cnt < h_cnt:
            text, color, bg = f"二分更快 · 少 {h_cnt - b_cnt} 次比较", BLUE, CELL_ON
        else:
            text, color, bg = "两者打平", AMBER, CELL_HIT
    else:
        text, color, bg = "未完成", MUTED, CELL_DONE

    tw = 26 + len(text) * 13
    round_rect(canvas, PAD_X + 320, y - 16, PAD_X + 320 + tw, y + 16, r=16,
               fill=bg, outline=color, width=2)
    canvas.create_text(PAD_X + 320 + tw / 2, y, text=text,
                       font=(FONT, 11, "bold"), fill=color)