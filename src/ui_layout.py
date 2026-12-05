# -*- coding: utf-8 -*-
"""
界面布局模块

作者：赵森森（@yuhuyuyuqun）
分支：feature/zhaosensen-ui
职责：把窗口搭出来、控件摆好、样式统一。不画格子、不写算法。

对外提供：
    build_layout(root) -> dict    返回所有关键控件
    append_log(widget, text)      向只读日志追加一行（唯一正确写法）
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

# ---- 配色（与设计文档 3.2 节一致）----
BG = "#F1F4F9"
CARD = "#FFFFFF"
BORDER = "#DDE3EC"
TEXT = "#1F2937"
MUTED = "#64748B"
BLUE = "#2563EB"
TEAL = "#0D9488"
AMBER = "#F59E0B"

FONT = "Microsoft YaHei"


def apply_theme():
    """统一设置 ttk 样式。clam 主题对 background 支持最好。"""
    st = ttk.Style()
    try:
        st.theme_use("clam")
    except tk.TclError:
        pass
    st.configure(".", background=BG, foreground=TEXT, font=(FONT, 10))
    st.configure("TButton", padding=(14, 7), relief="flat", borderwidth=0,
                 background=CARD, foreground=TEXT)
    st.map("TButton", background=[("active", "#E8EEF7")])
    st.configure("Accent.TButton", background=BLUE, foreground="white")
    st.map("Accent.TButton",
           background=[("active", "#1D4ED8"), ("pressed", "#1E40AF")])
    st.configure("TEntry", fieldbackground=CARD, borderwidth=0, padding=5)


def append_log(widget: tk.Text, text: str):
    """向只读 Text 追加内容的唯一正确写法：临时解锁 → 写入 → 上锁 → 滚到底。"""
    widget.configure(state="normal")
    widget.insert("end", text)
    widget.configure(state="disabled")
    widget.see("end")


def build_layout(root: tk.Tk) -> dict:
    """搭建主窗口，返回所有关键控件。"""
    apply_theme()

    root.title("二分查找 vs 哈希查找 · 可视化对比")
    root.geometry("1280x860")
    root.minsize(1000, 700)
    root.configure(bg=BG)

    # ---------- 顶部：标题 + 控制 ----------
    header = tk.Frame(root, bg=BG)
    header.pack(side="top", fill="x", padx=20, pady=(14, 6))

    tk.Label(header, text="二分查找 vs 哈希查找", bg=BG, fg=TEXT,
             font=(FONT, 18, "bold")).pack(side="left")
    tk.Label(header, text="  同一组数据，同时跑两种查找", bg=BG, fg=MUTED,
             font=(FONT, 10)).pack(side="left")

    bar = tk.Frame(root, bg=CARD, height=64, highlightthickness=1,
                   highlightbackground=BORDER)
    bar.pack(side="top", fill="x", padx=20, pady=(0, 10))
    bar.pack_propagate(False)

    tk.Label(bar, text="数组容量", bg=CARD, fg=MUTED, font=(FONT, 9)).pack(side="left", padx=(16, 5))
    entry_size = ttk.Entry(bar, width=6)
    entry_size.insert(0, "10")
    entry_size.pack(side="left")

    tk.Label(bar, text="目标值", bg=CARD, fg=MUTED, font=(FONT, 9)).pack(side="left", padx=(16, 5))
    entry_target = ttk.Entry(bar, width=6)
    entry_target.insert(0, "40")
    entry_target.pack(side="left")

    tk.Label(bar, text="哈希容量", bg=CARD, fg=MUTED, font=(FONT, 9)).pack(side="left", padx=(16, 5))
    entry_hash = ttk.Entry(bar, width=6)
    entry_hash.insert(0, "11")
    entry_hash.pack(side="left")

    tk.Label(bar, text="散列函数  key % 容量", bg=CARD, fg=MUTED,
             font=(FONT, 9)).pack(side="left", padx=(16, 5))

    btn_step = ttk.Button(bar, text="单步执行", style="Accent.TButton")
    btn_auto = ttk.Button(bar, text="自动播放")
    btn_reset = ttk.Button(bar, text="载入 / 重置")
    btn_step.pack(side="right", padx=(0, 16))
    btn_auto.pack(side="right", padx=6)
    btn_reset.pack(side="right")

    # ---------- 中间：左右两个画布 ----------
    middle = tk.Frame(root, bg=BG)
    middle.pack(side="top", fill="both", expand=True, padx=20)

    left = tk.Frame(middle, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
    left.pack(side="left", fill="both", expand=True, padx=(0, 8))
    tk.Label(left, text="二分查找", bg=CARD, fg=TEXT,
             font=(FONT, 13, "bold")).pack(anchor="w", padx=14, pady=(10, 0))
    tk.Label(left, text="有序数组 · 区间折半", bg=CARD, fg=MUTED,
             font=(FONT, 9)).pack(anchor="w", padx=14, pady=(0, 6))
    canvas_binary = tk.Canvas(left, bg=CARD, highlightthickness=0)
    canvas_binary.pack(fill="both", expand=True, padx=8, pady=(0, 8))

    right = tk.Frame(middle, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
    right.pack(side="right", fill="both", expand=True, padx=(8, 0))
    tk.Label(right, text="哈希查找", bg=CARD, fg=TEXT,
             font=(FONT, 13, "bold")).pack(anchor="w", padx=14, pady=(10, 0))
    tk.Label(right, text="链地址法 · 冲突挂在同一槽", bg=CARD, fg=MUTED,
             font=(FONT, 9)).pack(anchor="w", padx=14, pady=(0, 6))
    canvas_hash = tk.Canvas(right, bg=CARD, highlightthickness=0)
    canvas_hash.pack(fill="both", expand=True, padx=8, pady=(0, 8))

    # ---------- 对比条 ----------
    canvas_cmp = tk.Canvas(root, bg=CARD, height=44, highlightthickness=1,
                           highlightbackground=BORDER)
    canvas_cmp.pack(side="top", fill="x", padx=20, pady=(10, 0))

    # ---------- 底部日志（只读 + 滚动条）----------
    bottom = tk.Frame(root, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
    bottom.pack(side="bottom", fill="x", padx=20, pady=(10, 14))

    head = tk.Frame(bottom, bg=CARD)
    head.pack(fill="x", padx=12, pady=(8, 2))
    tk.Label(head, text="执行日志", bg=CARD, fg=TEXT, font=(FONT, 11, "bold")).pack(side="left")
    tk.Label(head, text="  每一步的判定依据", bg=CARD, fg=MUTED,
             font=(FONT, 9)).pack(side="left")

    wrap = tk.Frame(bottom, bg=CARD)
    wrap.pack(fill="x", padx=12, pady=(0, 10))

    log_text = tk.Text(wrap, height=6, bg="#FAFBFC", relief="flat",
                       font=("Consolas", 10), fg=TEXT, wrap="none",
                       state="disabled", borderwidth=0)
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
    }