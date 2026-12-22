# 二分查找 vs 哈希查找：可视化对比演示

> 《计算机与专业基础研讨》课程期末大作业 · 6 人小组协作
>
> **选题：二分查找 vs 哈希查找的可视化**
>
> **仓库地址：** https://github.com/favor177/Binary-vs-Hash-Search

![程序运行截图](docs/images/run-stepping.png)

## 一、项目简介

本项目是一个桌面演示程序，用 Python + Tkinter 把两种经典查找算法的完整执行过程「放慢」并画出来，帮助初学者直观理解两者的差异：

- **二分查找**：在有序数组上反复折半，用 `lo / hi / mid` 三个指针展示区间收缩过程，直到命中或区间为空。
- **哈希查找**：用取模散列把关键字映射到桶里，用链地址法处理冲突，展示一次查找经过哪些槽位、比较了几次。

两侧并排运行，**同一组数据、同一个目标值**，比较次数实时计数，最后给出对比结论。

### 主要功能

| 功能 | 说明 |
|---|---|
| **双栏对照** | 左右并排，同一组数据、同一个目标值，同时运行两种查找 |
| **单步执行** | 每点一次两侧各前进一步；也可自动播放（约每 0.5 秒一步），中途可暂停 |
| **区间可视化** | `lo / mid / hi` 三个指针标出当前区间，已排除的格子变灰 |
| **冲突链可视化** | 哈希桶按链地址法展示，命中的桶与链上元素高亮 |
| **比较次数统计** | 底部实时计数，走完给出结论（谁更快、快几次） |
| **参数可调** | 数组容量、目标值、哈希容量均可修改，重置后立即重算 |
| **只读日志** | 每一步的中文判定依据逐条追加，可滚动，用户不能编辑 |
| **键盘快捷键** | 空格 = 单步，A = 自动播放，R = 重置 |

## 二、运行截图

### 1. 启动界面

![启动界面](docs/images/run-initial.png)

程序启动后自动生成一组有序随机数据，左右两栏同时初始化：左侧是待查数组，右侧是建好的散列表，底部日志说明本次的数据、目标和预计步数。

### 2. 单步执行

![单步执行](docs/images/run-stepping.png)

点「单步执行」，两侧各前进一步：

- 左侧出现 `lo` / `mid` / `hi` 三个彩色标签，区间外的格子变灰，中点用橙色描边
- 右侧命中的桶和链上元素一起高亮
- 底部日志逐条追加中文判定依据，例如「`arr[4]=51 < 63` → 区间收缩为 `[5, 9]`」

### 3. 执行完成

![执行完成](docs/images/run-finished.png)

两个算法都走完后，中间的对比条给出结论。上图中二分比较 3 次、哈希比较 2 次，因此显示「哈希更快」——这正是散列用空间换时间的效果。

## 三、团队成员

| 姓名 | GitHub | 组内角色 | 负责模块 |
|---|---|---|---|
| 刘硕 | [@favor177](https://github.com/favor177) | 组长 / 项目经理 | `src/main.py`、README、PR 审查与合并 |
| 赵森森 | [@yuhuyuyuqun](https://github.com/yuhuyuyuqun) | 界面开发 | `src/ui_layout.py` |
| 侯果果 | [@houguoguo1106](https://github.com/houguoguo1106) | 算法 · 二分查找 | `src/algo_binary.py` |
| 刘红瑶 | [@liu666code](https://github.com/liu666code) | 算法 · 哈希查找 | `src/algo_hash.py` |
| 吴馨瑜 | [@WXY-codes-rgb](https://github.com/WXY-codes-rgb) | 可视化渲染 | `src/render.py` |
| 张谨洋 | [@pingjingdenaiwa](https://github.com/pingjingdenaiwa) | 测试与文档 | `tests/`、设计文档、AI 交互记录 |

## 四、安装与运行

### 环境要求

- Python **3.10 或更高版本**
- 仅使用标准库（`tkinter`），**无需安装任何第三方依赖**
- Windows / macOS / Linux 均可运行（Linux 需先装 `python3-tk`）

### 三步运行

```bash
# 1. 克隆仓库
git clone https://github.com/favor177/Binary-vs-Hash-Search.git
cd Binary-vs-Hash-Search

# 2. 启动程序
python src/main.py
```

### 界面怎么用

| 控件 | 作用 |
|---|---|
| **数组容量** | 生成多少个有序随机数，范围 1–20，默认 10 |
| **目标值** | 要查找的数。若不在数组中，程序会自动换成中间元素并在日志里说明 |
| **哈希容量** | 散列表的桶数，范围 3–31，默认 11 |
| **载入 / 重置** | 重新生成数据、清空日志、回到第 0 步 |
| **单步执行** | 两侧各前进一步 |
| **自动播放** | 每 450ms 自动走一步，再点一次暂停 |

### 运行测试

```bash
python -m unittest tests.test_algorithms -v
```

13 个用例覆盖正常命中、未命中、单元素、空数组、全冲突、Step 字段契约等场景，**全部通过**：

```
Ran 13 tests in 0.001s
OK
```

## 五、目录结构

```
.
├── README.md                             本文件
├── Project_Requirements_and_Design.md    项目需求与设计文档
├── AI_Prompts_Log.md                     AI 辅助编程记录
├── LICENSE                               开源协议
├── docs/                                 补充文档与图片
│   ├── images/                           界面截图与设计线框图
│   ├── screenshots/                      冲突解决的过程截图
│   └── archive/                          文档历史版本
├── src/                                  源代码
│   ├── main.py                           入口、窗口装配与状态机
│   ├── ui_layout.py                      界面布局、配色与只读日志
│   ├── algo_binary.py                    二分查找（输出步骤序列）
│   ├── algo_hash.py                      哈希查找（输出步骤序列）
│   └── render.py                         Canvas 绘制（数组、指针、桶）
└── tests/                                单元测试
```

**模块之间靠一份统一的 `Step` 结构通信**，渲染层只消费步骤序列，不关心数据来自哪个算法：

```python
Step = {
    "type": "compare" | "hit" | "miss" | "shrink" | "probe",
    "lo": int, "hi": int, "mid": int,     # 二分
    "slot": int, "chain_pos": int,        # 哈希
    "message": str,                        # 中文说明，直接进日志
}
```

## 六、Git 协作记录

六名成员各自在功能分支上开发，通过 Pull Request 合并，**没有任何人直接向 `main` 推送**。

| 分支 | 负责人 | 内容 |
|---|---|---|
| `feat/liushuo-main` | 刘硕 | 主程序装配与状态机 |
| `feature/zhaosensen-ui` | 赵森森 | 界面布局与只读日志 |
| `feature/houguoguo1106-binary` | 侯果果 | 二分查找 |
| `feature/liuhongyao-hash` | 刘红瑶 | 哈希查找与冲突链 |
| `feature/wxy-render` | 吴馨瑜 | Canvas 渲染 |
| `test/pingjingdenaiwa-qa` | 张谨洋 | 单元测试 |

完整的提交历史与 Pull Request 记录见仓库的 `Commits` 与 `Pull requests` 页面。

### 合并冲突的处理记录

第三包收尾阶段，六名成员同时向设计文档各自的章节补写内容，其中两人的插入位置相邻，合并时产生了真实的冲突。

**冲突现场**——`Project_Requirements_and_Design.md` 里出现了标准的三行标记：

![冲突标记](docs/screenshots/conflict-markers.png)

**PR 状态**——GitHub 检测到冲突，`Merge pull request` 按钮被禁用：

![合并冲突](docs/screenshots/conflict-detected.png)

**处理方式**：逐段比对两边的改动，确认内容不矛盾（一处是测试覆盖说明、一处是复杂度前提），**两段全部保留**并按逻辑顺序重排，删除 `<<<<<<<` / `=======` / `>>>>>>>` 三行标记后提交，PR 恢复可合并状态。

解决过程中还发现两处细节问题并一并修正：两段之间缺少空行、过渡句排在了错误的位置。修正记录已写入设计文档的「修订记录」表。

## 七、贡献者名单

| 成员 | 贡献内容 |
|---|---|
| 刘硕 | 项目初始化、接口契约、主程序装配、PR 审查与合并、README |
| 赵森森 | 界面布局、控件与只读日志面板 |
| 侯果果 | 二分查找算法与步骤记录 |
| 刘红瑶 | 哈希表、散列函数与冲突链 |
| 吴馨瑜 | Canvas 绘制、指针标签与桶渲染 |
| 张谨洋 | 单元测试、需求文档、AI 交互记录整理 |

## 八、开源协议

本项目采用 MIT License，详见 [LICENSE](LICENSE)。