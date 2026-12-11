# -*- coding: utf-8 -*-
"""
程序入口 · 窗口装配 · 执行状态机

作者：刘硕（@favor177，组长）
分支：feat/liushuo-main
职责：把 ui_layout、algo_binary、algo_hash、render 四块拼起来，
      并管理「单步 / 自动播放 / 重置」三个状态的切换。

本版本新增：
    1. 调用 render.animate_array 做过渡动画（重置时清掉动画状态）
    2. 每次渲染刷新两侧的步骤进度点
    3. 键盘快捷键：空格=单步，A=自动播放，R=重置
"""

from __future__ import annotations

import os
import random
import sys
import tkinter as tk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ui_layout
import render
from algo_binary import binary_search_steps
from algo_hash import hash_search_steps


def build_array(size: int) -> list[int]:
    """生成一个升序数组，值为 10~99 之间不重复的随机数。"""
    size = max(1, min(20, size))
    picked = random.sample(range(10, 100), size)
    picked.sort()
    return picked


class App:
    """四块模块的胶水层。"""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.widgets = ui_layout.build_layout(root)

        # 数据
        self.arr: list[int] = []
        self.keys: list[int] = []
        self.buckets: list[list[int]] = []
        self.target = 40

        # 步骤与游标（两侧各自独立，互不干扰）
        self.b_steps: list[dict] = []
        self.h_steps: list[dict] = []
        self.cursor_b = 0
        self.cursor_h = 0
        self.playing = False
        self._after_id = None

        self.widgets["btn_step"].configure(command=self.on_step)
        self.widgets["btn_auto"].configure(command=self.on_auto)
        self.widgets["btn_reset"].configure(command=self.on_reset)

        # 键盘快捷键
        root.bind("<space>", lambda e: self.on_step())
        root.bind("<Key-a>", lambda e: self.on_auto())
        root.bind("<Key-r>", lambda e: self.on_reset())

        self.on_reset()

    # ---------------- 日志 ----------------
    def _log(self, text: str):
        ui_layout.append_log(self.widgets["log_text"], text)

    # ---------------- 数据准备 ----------------
    def _read_int(self, key: str, default: int) -> int:
        raw = self.widgets[key].get().strip()
        try:
            return int(raw)
        except ValueError:
            self._log(f"提示：「{raw}」不是整数，已按 {default} 处理\n")
            self.widgets[key].delete(0, "end")
            self.widgets[key].insert(0, str(default))
            return default

    def _prepare(self):
        size = self._read_int("entry_size", 10)
        self.target = self._read_int("entry_target", 40)
        hsize = self._read_int("entry_hash", 11)
        hsize = max(3, min(31, hsize))

        self.arr = build_array(size)

        # 目标值尽量落在数组里；取不到就换成中间元素，并把输入框同步过来，
        # 避免出现「框里写着 40，实际在查 82」这种对不上的情况。
        self.adjust_note = None
        if self.arr and self.target not in self.arr:
            adjusted = self.arr[len(self.arr) // 2]
            self.adjust_note = (self.target, adjusted)
            self.target = adjusted
            self.widgets["entry_target"].delete(0, "end")
            self.widgets["entry_target"].insert(0, str(adjusted))

        b = binary_search_steps(self.arr, self.target)
        # 哈希用和二分完全相同的一组数据建表，才是公平对比
        h = hash_search_steps(self.arr, self.target, hsize)

        self.b_steps = b["steps"]
        self.h_steps = h["steps"]
        self.bucket_table = h.get("buckets", [])
        self.b_result = b
        self.h_result = h

        # 哈希那边要展示的链表：只保留桶，不展示原始 keys 列表
        self.buckets = self.bucket_table

    # ---------------- 三个按钮 ----------------
    def on_step(self):
        self.playing = False
        self._cancel()
        moved = False
        if self.cursor_b < len(self.b_steps):
            self.cursor_b += 1
            moved = True
        if self.cursor_h < len(self.h_steps):
            self.cursor_h += 1
            moved = True
        # 已经走完还继续点，就不重复往日志里写同一条了
        self._render(append_log=moved)

    def on_auto(self):
        if self.playing:
            self.playing = False
            self._cancel()
            self._log("— 已暂停 —\n")
            return
        self.playing = True
        self._log("— 自动播放开始 —\n")
        self._tick()

    def on_reset(self):
        self.playing = False
        self._cancel()
        self.cursor_b = 0
        self.cursor_h = 0
        self.widgets["log_text"].configure(state="normal")
        self.widgets["log_text"].delete("1.0", "end")
        self.widgets["log_text"].configure(state="disabled")

        self._prepare()
        render.reset_animation(self.widgets["canvas_binary"])
        self._render(append_log=False)

        self._log(f"数据：{self.arr}\n")
        if getattr(self, "adjust_note", None):
            old, new = self.adjust_note
            self._log(f"提示：{old} 不在数组中，已自动改为 {new}\n")
        self._log(f"目标：{self.target}　哈希容量：{len(self.buckets)}\n")
        if self.b_steps or self.h_steps:
            self._log(f"二分需 {len(self.b_steps)} 步，哈希需 {len(self.h_steps)} 步\n")
            self._log("点击「单步执行」逐步查看，或「自动播放」。\n")
            self._log("快捷键：空格=单步　A=自动播放　R=重置\n")
        else:
            self._log("算法模块没有返回步骤，请检查目标值是否在数据中。\n")

    # ---------------- 内部 ----------------
    def _cancel(self):
        if self._after_id:
            try:
                self.root.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None

    def _finished(self) -> bool:
        return (self.cursor_b >= len(self.b_steps)) and (self.cursor_h >= len(self.h_steps))

    def _tick(self):
        if not self.playing:
            return
        if self._finished():
            self.playing = False
            self._log("— 播放结束 —\n")
            self._render(append_log=False)
            return
        if self.cursor_b < len(self.b_steps):
            self.cursor_b += 1
        if self.cursor_h < len(self.h_steps):
            self.cursor_h += 1
        self._render(append_log=True)
        self._after_id = self.root.after(520, self._tick)

    def _render(self, append_log: bool):
        b_step = self.b_steps[self.cursor_b - 1] if self.cursor_b > 0 else None
        h_step = self.h_steps[self.cursor_h - 1] if self.cursor_h > 0 else None

        # 数组带过渡动画，桶直接落到目标状态
        render.animate_array(self.widgets["canvas_binary"], self.arr, b_step)
        render.draw_buckets(self.widgets["canvas_hash"], self.buckets, h_step)

        b_cnt = self.cursor_b if self.cursor_b > 0 else 0
        h_cnt = self.cursor_h if self.cursor_h > 0 else 0
        render.draw_compare(self.widgets["canvas_cmp"], b_cnt, h_cnt,
                            done=self._finished(),
                            b_total=len(self.b_steps), h_total=len(self.h_steps))

        # 进度点是界面模块升级后才提供的特性：旧版 ui_layout 既没有这两个控件，
        # 也没有 update_progress 函数。这里做一次兼容判断，保证两侧任意先后合并
        # 都不会让程序起不来。
        b_prog = self.widgets.get("b_progress")
        h_prog = self.widgets.get("h_progress")
        if b_prog is not None and h_prog is not None and hasattr(ui_layout, "update_progress"):
            ui_layout.update_progress(b_prog, self.cursor_b, len(self.b_steps))
            ui_layout.update_progress(h_prog, self.cursor_h, len(self.h_steps))

        if append_log:
            if b_step:
                self._log("[二分] " + b_step["message"] + "\n")
            if h_step:
                self._log("[哈希] " + h_step["message"] + "\n")


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()