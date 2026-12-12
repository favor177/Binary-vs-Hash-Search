# -*- coding: utf-8 -*-
"""
界面布局模块

作者：赵森森（@yuhuyuyuqun）
分支：feature/zhaosensen-ui
职责：把窗口搭出来、控件摆好、样式统一。不画格子、不写算法。

本版本新增：
    1. 左右面板标题右侧的步骤进度点（update_progress）
    2. 卡片圆角、边框与配色的整体打磨
    3. 底部日志区高度略增，滚动条常显

对外提供：
    build_layout(root) -> dict
    append_log(widget, text)
    update_progress(canvas, done, total)
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

# ---- 配色（与设计文档 3.2 节一致）----
BG = "#EEF2F8"
CARD = "#FFFFFF"
BORDER = "#DDE3EC"
BORDER_SOFT = "#E8EDF5"
TEXT = "#1F2937"
MUTED = "#64748B"
FAINT = "#CBD5E1"
BLUE = "#2563EB"
TEAL = "#0D9488"
AMBER = "#F59E0B"

FONT = "Microsoft YaHei"
RADIUS = 10

# 进度点配色
DOT_ON_B = "#2563EB"
DOT_ON_H = "#0D9488"
DOT_OFF = "#E2E8F0"


def apply_theme():
    """统一设置 ttk 样式。clam 主题对 background 支持最好。"""
    st = ttk.Style()
    try:
        st.theme_use("clam")
    except tk.TclError:
        pass
    st.configure(".", background=BG, foreground=TEXT, font=(FONT, 10))
    st.configure("TButton", padding=(16, 8), relief="flat", borderwidth=0,
                 background=CARD, foreground=TEXT)
    st.map("TButton", background=[("active", "#E4EBF6")])
    st.configure("Accent.TButton", background=BLUE, foreground="white")
    st.map("Accent.TButton",
           background=[("active", "#1D4ED8"), ("pressed", "#1E40AF")])
    st.configure("TEntry", fieldbackground="#F8FAFD", borderwidth=0, padding=6)
    st.configure("TScrollbar", background="#E2E8F0", troughcolor="#F8FAFD",
                 borderwidth=0, arrowsize=12)


def append_log(widget: tk.Text, text: str):
    """向只读 Text 追加内容的唯一正确写法：临时解锁 → 写入 → 上锁 → 滚到底。"""
    widget.configure(state="normal")
    widget.insert("end", text)
    widget.configure(state="disabled")
    widget.see("end")


def update_progress(canvas: tk.Canvas, done: int, total: int):
    """在标题右侧画一排小圆点，表示当前走到第几步。"""
    canvas.delete("all")
    if total <= 0:
        return
    r = 4
    gap = 11
    x = 6
    y = 8
    for i in range(total):
        on = i < done
        color = DOT_ON_B if on else DOT_OFF
        canvas.create_oval(x - r, y - r, x + r, y + r,
                           fill=color, outline="")
        x += gap


def card(parent, **kw):
    """统一卡片样式：白底 + 细边框。"""
    return tk.Frame(parent, bg=CARD, highlightthickness=1,
                    highlightbackground=BORDER_SOFT, **kw)


def build_layout(root: tk.Tk) -> dict:
    """搭建主窗口，返回所有关键控件。"""
    apply_theme()

    root.title("二分查找 vs 哈希查找 · 可视化对比")
    root.geometry("1280x860")
    root.minsize(1000, 700)
    root.configure(bg=BG)

    # ---------- 顶部：标题 ----------
    header = tk.Frame(root, bg=BG)
    header.pack(side="top", fill="x", padx=22, pady=(16, 8))

    tk.Label(header, text="二分查找 vs 哈希查找", bg=BG, fg=TEXT,
             font=(FONT, 19, "bold")).pack(side="left")
    tk.Label(header, text="   同一组数据，同时跑两种查找", bg=BG, fg=MUTED,
             font=(FONT, 10)).pack(side="left")

    # ---------- 控制条 ----------
    bar = card(root, height=68)
    bar.pack(side="top", fill="x", padx=22, pady=(0, 12))
    bar.pack_propagate(False)

    tk.Label(bar, text="数组容量", bg=CARD, fg=MUTED, font=(FONT, 9)).pack(side="left", padx=(18, 6))
    entry_size = ttk.Entry(bar, width=6)
    entry_size.insert(0, "10")
    entry_size.pack(side="left")

    tk.Label(bar, text="目标值", bg=CARD, fg=MUTED, font=(FONT, 9)).pack(side="left", padx=(18, 6))
    entry_target = ttk.Entry(bar, width=6)
    entry_target.insert(0, "40")
    entry_target.pack(side="left")

    tk.Label(bar, text="哈希容量", bg=CARD, fg=MUTED, font=(FONT, 9)).pack(side="left", padx=(18, 6))
    entry_hash = ttk.Entry(bar, width=6)
    entry_hash.insert(0, "11")
    entry_hash.pack(side="left")

    tk.Label(bar, text="散列函数  key % 容量", bg=CARD, fg=FAINT,
             font=(FONT, 9)).pack(side="left", padx=(20, 6))

    btn_step = ttk.Button(bar, text="单步执行", style="Accent.TButton")
    btn_auto = ttk.Button(bar, text="自动播放")
    btn_reset = ttk.Button(bar, text="载入 / 重置")
    btn_step.pack(side="right", padx=(0, 18))
    btn_auto.pack(side="right", padx=8)
    btn_reset.pack(side="right")

    # ---------- 中间：左右两个画布 ----------
    middle = tk.Frame(root, bg=BG)
    middle.pack(side="top", fill="both", expand=True, padx=22)

    # 左：二分
    left = card(middle)
    left.pack(side="left", fill="both", expand=True, padx=(0, 10))

    lhead = tk.Frame(left, bg=CARD)
    lhead.pack(fill="x", padx=16, pady=(12, 2))
    tk.Label(lhead, text="二分查找", bg=CARD, fg=TEXT,
             font=(FONT, 13, "bold")).pack(side="left")
    tk.Label(lhead, text="有序数组 · 区间折半", bg=CARD, fg=MUTED,
             font=(FONT, 9)).pack(side="left", padx=(10, 0))
    b_progress = tk.Canvas(lhead, bg=CARD, height=16, width=140,
                           highlightthickness=0)
    b_progress.pack(side="right")

    canvas_binary = tk.Canvas(left, bg=CARD, highlightthickness=0)
    canvas_binary.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    # 右：哈希
    right = card(middle)
    right.pack(side="right", fill="both", expand=True, padx=(10, 0))

    rhead = tk.Frame(right, bg=CARD)
    rhead.pack(fill="x", padx=16, pady=(12, 2))
    tk.Label(rhead, text="哈希查找", bg=CARD, fg=TEXT,
             font=(FONT, 13, "bold")).pack(side="left")
    tk.Label(rhead, text="链地址法 · 冲突挂在同一槽", bg=CARD, fg=MUTED,
             font=(FONT, 9)).pack(side="left", padx=(10, 0))
    h_progress = tk.Canvas(rhead, bg=CARD, height=16, width=140,
                           highlightthickness=0)
    h_progress.pack(side="right")

    canvas_hash = tk.Canvas(right, bg=CARD, highlightthickness=0)
    canvas_hash.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    # ---------- 对比条 ----------
    canvas_cmp = tk.Canvas(root, bg=CARD, height=50, highlightthickness=1,
                           highlightbackground=BORDER_SOFT)
    canvas_cmp.pack(side="top", fill="x", padx=22, pady=(12, 0))

    # ---------- 底部日志 ----------
    bottom = card(root)
    bottom.pack(side="bottom", fill="x", padx=22, pady=(12, 16))

    bhead = tk.Frame(bottom, bg=CARD)
    bhead.pack(fill="x", padx=14, pady=(10, 4))
    tk.Label(bhead, text="执行日志", bg=CARD, fg=TEXT,
             font=(FONT, 11, "bold")).pack(side="left")
    tk.Label(bhead, text="   每一步的判定依据", bg=CARD, fg=FAINT,
             font=(FONT, 9)).pack(side="left")

    wrap = tk.Frame(bottom, bg=CARD)
    wrap.pack(fill="x", padx=14, pady=(0, 12))

    log_text = tk.Text(wrap, height=9, bg="#F8FAFD", relief="flat",
                       font=("Consolas", 10), fg=TEXT, wrap="none",
                       state="disabled", borderwidth=0, padx=10, pady=8)
    sb = ttk.Scrollbar(wrap, orient="vertical", command=log_text.yview)
    log_text.configure(yscrollcommand=sb.set)
    log_text.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")

    return {
        "canvas_binary": canvas_binary,
        "canvas_hash": canvas_hash,
        "canvas_cmp": canvas_cmp,
        "log_text": log_text,
        "btn_step": btn_step,
        "btn_auto": btn_auto,
        "btn_reset": btn_reset,
        "entry_size": entry_size,
        "entry_target": entry_target,
        "entry_hash": entry_hash,
        "b_progress": b_progress,
        "h_progress": h_progress,
    }