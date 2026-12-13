# AI 辅助编程记录（AI Prompts Log）

本项目在开发过程中使用 AI 辅助完成界面框架、算法实现与渲染逻辑。AI 给出的代码大部分可用，但在**涉及我们项目自己的约定**、**窗口尺寸自适应**、**控件状态管理**这三处，暴露出需要人工判断的问题。

以下记录三次最具代表性的交互，每一条都写清了「AI 给了什么 → 我们怎么发现的 → 我们怎么改」。

> 本文档随开发进展持续更新，最近更新：2026-12-13

---

## 交互一：AI 在文件头"编"了一个分支名

**负责人 / 日期**：刘硕 / 2026-11-25
**涉及文件**：`src/main.py`

### 提示词（原文）

> **你是资深 Python GUI 开发者，熟悉 Tkinter 的窗口装配与事件驱动模型。**
>
> 这是我们 6 人小组的课程项目，用 Tkinter 做「二分查找 vs 哈希查找」的可视化。
> 我负责主程序部分：入口、窗口装配，以及「单步 / 自动播放 / 重置」三个状态的切换。
>
> 请给我一份主程序骨架，要求：
> 1. 一个 `App` 类，能在 `__init__` 里建好界面、接上三个按钮的回调；
> 2. 能调用另外两个算法模块（它们返回 `{"steps": [...], "comparisons": int}`）
>    和一个渲染模块；
> 3. 文件开头写一段 docstring，说明这个文件的作者、所在分支和职责；
> 4. 只用标准库，不引入第三方依赖；代码分节注释，方便同组其他人接手。
>
> 我们组的 Git 规矩是：**任何人都不直接推 `main`**，改动一律从功能分支提 PR 再合并。

### AI 原始输出

AI 给出了一份完整的 `App` 类骨架，结构是对的，`__init__`、三个按钮回调、`_prepare()`、`_render()` 都齐了。

文件头 docstring 里关于分支的那一行，它写的是：

```python
"""
程序入口 · 窗口装配 · 执行状态机

作者：刘硕（@favor177，组长）
分支：main（通过 PR 合并）
职责：...
"""
```

### 人工介入修改

**怎么发现的**：骨架推上去之后，我在整个仓库里搜了一遍 `main`，想确认有没有哪里还在提"直接推主干"——因为我们的规矩就是不许直推。结果在 `src/main.py` 第 6 行搜到了这一句。

**问题在哪**：这句话自相矛盾。`main` 不可能是"我工作的分支"，因为我们从一开始就定了"任何人不直接推 main"；既然要提 PR，来源分支就必须是一条功能分支，我当时实际用的是 `feat/liushuo-main`。

AI 并不知道我们组的这条规矩——提示词里虽然提了，但它写 docstring 时还是按"大多数项目的默认分支"填了个 `main`，顺手加了句"通过 PR 合并"，拼出一句读着通顺、实际不成立的话。

**这类错误的特点**：不影响程序运行。跑测试、看界面、点按钮，全都发现不了，只有人工通读生成的内容才看得出来。

**怎么改的**：改成实际使用的来源分支，并另开 `fix/liushuo-docstring` 分支提 PR 合并——规矩是自己定的，自己也照做。

```python
分支：feat/liushuo-main
```

```
fix/liushuo-docstring  →  PR #3  →  merged into main
```

**教训**：AI 写注释和文档时，会**用合理的内容填补它不知道的空白**。代码逻辑对不对它能自己验证，但"我们组的分支叫什么、流程怎么规定"这种项目事实，它只能猜。凡是涉及**项目约定**的内容，生成之后必须逐条对照。

---

## 交互二：格子宽度写死，窗口一缩就裁掉最后一格

**负责人 / 日期**：吴馨瑜 / 2026-12-02
**涉及文件**：`src/render.py`

### 提示词（原文）

> **你是资深 Python GUI 开发者，精通 Tkinter Canvas 的坐标计算与图形绘制。**
>
> 用 tkinter 的 Canvas 画一个二分查找的可视化：一行 10 个方块表示数组，
> 每个方块里写数字，方块下方写它的下标。方块要圆角、有边框、间距均匀，
> 左边留一点边距。请给出绘制函数。
>
> 约束：只用标准库；窗口是可以被鼠标拖拽缩放的，所以坐标要有弹性；
> 代码里给关键的坐标常量起名字，别直接写数字。

### AI 原始输出

AI 给出了完整的常量定义和循环绘制，圆角用平滑多边形模拟，思路是对的：

```python
CELL, GAP, PAD_X, PAD_Y = 48, 6, 30, 90

for i, v in enumerate(arr):
    x = PAD_X + i * (CELL + GAP)
    y = PAD_Y
    round_rect(canvas, x, y, x + CELL, y + CELL, r=8, fill=..., outline=...)
    canvas.create_text(x + CELL / 2, y + CELL / 2, text=str(v), ...)
    canvas.create_text(x + CELL / 2, y + CELL + 14, text=str(i), ...)
```

### 人工介入修改

**怎么发现的**：默认窗口下一切正常，直到把窗口从 1280 拖窄到 1100 左右——**第 10 个格子（值 60）被裁掉了**，右下角看不到它，但日志里还在比较它，看着像程序算错了。

算一下就知道为什么：

```
10 个格子 × (48 宽 + 6 间距) = 540
加左边距 30
总计 = 570
```

而左侧面板里 Canvas 的实际可用宽度正好是 570 左右——**一点余量都没有**，窗口稍一收缩，最后一格就掉到可视区外面。

AI 是用「固定常量 + 累加」算坐标的，在窗口大小写死的场景没问题，但我们的界面是可以用鼠标拉大的，**它没有考虑动态尺寸**。

**怎么改的**：改成按画布实际宽度算格子边长，并给上下限兜底：

```python
MIN_CELL, MAX_CELL = 26, 48

def cell_size(canvas, n, gap=GAP, pad=PAD_X):
    w = canvas.winfo_width()
    if w <= 1:                      # 首次布局前拿到的是 1，给个默认值
        w = 560
    usable = w - 2 * pad - (n - 1) * gap
    return max(MIN_CELL, min(MAX_CELL, usable // n))
```

调用处改成 `size = cell_size(canvas, len(arr))`，后面所有坐标都用 `size` 算。

顺带修了另一处：`draw_array` 用 `PAD_Y = 90`，`draw_buckets` 用 `PAD_Y - 30`，两栏纵向差 30 像素，看起来像排版没对齐。统一成 `PAD_Y` 之后对齐了。

**修完再跑，又炸了一次**

格子宽度改好后重新运行，程序直接崩在启动阶段，终端甩出一段 traceback：

```
Traceback (most recent call last):
  File "src/main.py", line 61, in __init__
    self.on_reset()
  File "src/main.py", line 131, in on_reset
    self._render(append_log=False)
  File "src/main.py", line 173, in _render
    render.draw_buckets(self.widgets["canvas_hash"], self.buckets, h_step)
  File "src/render.py", line 161, in draw_buckets
    canvas.create_text(cx + w / 2, y + box_h / 2, text=txt,
  File "tkinter/__init__.py", line 2863, in _create
    return self.tk.getint(self.tk.call(...))
_tkinter.TclError: unknown font style "False"
```

我把这段**原样贴回给 AI**，并补了一句自己的猜测：「`font` 参数我写的是 `(FONT, 8, hit)`，`hit` 是布尔值」。

它一步指出根因：**Tk 的字体元组第三位只接受样式字符串**，不能塞 `True/False`；命中时要加粗必须写成 `(FONT, 8, "bold")`，不命中时干脆只给前两项。

改法：

```python
canvas.create_text(cx + w / 2, y + box_h / 2, text=txt,
                   font=(FONT, 8, "bold") if hit else (FONT, 8),
                   fill="#1F2937")
```

**这件事的启发**：报错信息本身并不指向根因——`unknown font style "False"` 既没说是哪一行，也没说是哪个参数。但把**完整 traceback + 自己的一句猜测**一起发过去，AI 能一步定位；只贴最后一行报错，反而要来回好几轮。

**教训**：AI 写的几何计算，**只要没做窗口自适应，就一定会在某个尺寸下破**。验收时不能只看默认大小，得把窗口拖窄拖宽各试一次。

---

## 交互三：日志改成只读之后，一个字都不显示了

**负责人 / 日期**：赵森森 / 2026-12-03
**涉及文件**：`src/ui_layout.py`、`src/main.py`

### 提示词（原文）

> 你是资深 Python GUI 开发者。我要在 Tkinter 界面底部做一个执行日志面板，
> 要求：
> 1. 显示每一步的中文说明，单步执行时逐条追加；
> 2. **用户不能直接编辑它**，只能看；
> 3. 内容超过可见高度时能滚动，并且总是自动滚到最新一行。
>
> 请给出控件创建和追加日志的完整写法，只用标准库。

### AI 原始输出

AI 提出了两个改动点：创建时加 `state="disabled"`，追加时先临时解锁再上锁。核心代码：

```python
log_text = tk.Text(bottom, height=6, state="disabled")

def append_log(widget, text):
    widget.configure(state="normal")
    widget.insert("end", text)
    widget.configure(state="disabled")
    widget.see("end")
```

它也提到可以配一个 `ttk.Scrollbar` 做滚动，但**没有给出具体连接方式**，只说「绑定 `yscrollcommand` 即可」。

### 人工介入修改

**问题一：照抄之后，日志一个字都不显示**

界面能正常弹出，但点「单步执行」时底部始终空白。一开始怀疑是 Text 高度设小了、或者字体颜色和背景撞了，调了很久没用。后来把 `state="disabled"` 那行注释掉，日志立刻正常——才定位到根因：**只读状态的 Text 会拒绝 `insert`**。

再回头看主程序，发现 `main.py` 里有三处直接写 `log_text.insert("end", ...)`，**一处都没走 AI 给的 `append_log`**。AI 只给了函数，没说明「已有的调用点也要一起换掉」，这是我们照抄时忽略的。

**问题二：滚动条根本没生效**

AI 说「绑定 `yscrollcommand` 即可」，但没给代码。我们自己补的时候发现，光调 `configure` 不够，还要把 `Scrollbar` 的 `command` 反向绑到 Text 的 `yview`，两边互相连上才管用；`pack` 的 `side` 和 `fill` 也得改，否则滚动条会挤在文本外面。

**怎么改的**：把封装函数挪进 `ui_layout.py` 统一导出，并补完双向绑定：

```python
log_text = tk.Text(wrap, height=6, state="disabled", wrap="none")
sb = ttk.Scrollbar(wrap, orient="vertical", command=log_text.yview)
log_text.configure(yscrollcommand=sb.set)
log_text.pack(side="left", fill="both", expand=True)
sb.pack(side="right", fill="y")

def append_log(widget, text):
    """只读 Text 的唯一正确写法：临时解锁 → 写入 → 上锁 → 滚到底"""
    widget.configure(state="normal")
    widget.insert("end", text)
    widget.configure(state="disabled")
    widget.see("end")
```

然后搜索整个 `src/`，把三处 `log_text.insert(...)` 全部改成 `append_log(log_text, ...)`。

**教训**：AI 给的函数对不对是一回事，**有没有换掉所有调用点**是另一回事。这类「局部正确、整体失效」的问题，只能靠人全局搜索才能发现。

---

## 小结

三次交互暴露的问题类型不一样：

| 交互 | 问题类型 | 一句话 |
|---|---|---|
| 一 | 编造项目事实 | 不知道我们的分支规范，自己填了个 `main` |
| 二 | 缺少边界考虑 | 坐标写死，窗口一缩就破 |
| 三 | 局部正确、整体失效 | 改了控件状态，没改所有调用点 |

共同点：**AI 给的每一段代码单独看都是对的，错在和我们项目的具体结构对接时。** 这类问题读代码看不出来，只能跑起来、拖一拖、换个输入试出来——这也是我们把「每次提交前必须先运行一次」写进团队规矩的原因。