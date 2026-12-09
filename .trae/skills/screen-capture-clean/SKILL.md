---
name: screen-capture-clean
description: Clean up projector capture folders by classifying each frame and dropping non-PPT content. Use when the user asks to filter or clean recordings of classroom projections, PPT screens, or lecture screenshots that also contain recorder UIs, blank slides, desktop, or browser pages. Do not use for single PPT/PDF files.
---

# Screen Capture Clean

`软件工程课件/` → `软件工程课件_clean/` 的流水线。

## 什么时候用

用户说"录屏/投影仪课件清洗"、"帮我挑 PPT 页"、"文件夹里混入了桌面/录屏器界面"——触发。输入是**一个或多个文件夹，里面全是 .jpg 截图，按页码 page_001.jpg…page_NNN.jpg 命名**。

## 5 步流程

### 1. 扫描分类

```bash
python 实验对比/sg_make_clean.py   # 输出 clean 目录 + manifest
```

或只扫描不写盘：

```bash
python 实验对比/sg_classify.py     # 终端打印每文件夹的分类计数
```

### 2. 查验丢弃样本

**不要直接落 clean**。先把"要丢的"拷出来给人看：

```bash
python 实验对比/sg_discard_audit.py   # → _discarded/ 目录
```

人翻一遍 `_discarded/` 里的图，确认：深色 PPT 没被误杀、Edge 浏览器教材 PDF 没被误杀、桌面截图都在里面。

### 3. 落 clean

人确认没问题后：

```bash
python 实验对比/sg_make_clean.py   # 重新跑 → 复制保留帧到 clean 目录
```

原图**永远不动**（脚本里只有 `shutil.copy2`，没有 `rm`/`move`）。clean 目录里保留**原文件夹名 + 原文件名**。整文件夹全丢弃的（比如空白 PPT 那节课）**不创建目录**。

### 4. 追溯

`_clean_manifest.json` 逐帧记录 `action`（keep / discard）+ `label` + `reason` + 亮度指标。某张为什么被丢/留，翻一页就知道。

### 5. 原图保护

原始 `软件工程课件/` 目录作为**不可变快照**保留。任何时候 clean 结果不满意，重跑第 3 步即可。

## 分类规则链（sg_classify.py）

顺序 = 优先级。先命中的规则生效。所有指标基于中心 64×64 / 边缘 4 区域（64×64）亮度均值与对比度（std）。

| 规则 | 判据 | 打什么标签 | 决策 |
|---|---|---|---|
| 录屏器深色 UI | `bright_all<0.40` AND `edge_center_gap<0.10` AND **`contrast_center<0.20`** | recorder_ui | 丢 |
| 深色 PPT 幻灯片（深蓝底） | `bright_all<0.45` AND **`contrast_center>0.25`** | ppt_show | **留** |
| Edge 浏览器教材 PDF（白纸+灰工具栏） | `bright_center>0.75` AND `bright_edge>0.55` AND `gap<0.25` AND `contrast>0.08` | browser_pdf | **留** |
| PowerPoint 编辑模式 | 有左侧缩略图栏（`has_left_thumb=True`） AND `bright_center>0.55` | ppt_edit | 留 |
| 空白 PPT 编辑页 | 全灰（`contrast_center<0.10`） AND 有缩略图栏 | ppt_blank | 丢 |
| 黑屏/待机 | `bright_all<0.08` | dark_screen | 丢 |
| 其它（桌面、浏览器非 Edge、文件夹窗口） | 以上都没命中 | other_window | 丢 |
| 最常见（默认） | 中间亮、边缘略暗、中心有对比 | ppt_show | 留 |

**关键对比区分点**：

| 类型 | bright_all | contrast_center | gap |
|---|---|---|---|
| 深色 PPT（深蓝底+白字） | 0.34–0.38 | **≥0.25** | 0.01–0.05 |
| 录屏器深色 UI（整屏同色） | 0.10–0.16 | **≤0.13** | -0.05–0.03 |
| Edge UML PDF | ≥0.83 | 0.16–0.20 | 0.10–0.15 |
| 桌面截图（微信弹窗等） | 0.40–0.45 | 0.20–0.25 | 0.10 |

## 去重默认关闭

三迭代结论：811 张/84MB 体量下，"和前一张像素几乎相同"的帧**仍然保留**——因为老师光标移动/点击动画就是 diff≈0.004–0.014 的帧，每张都是有效授课信息。去重阈值如果要重新启用，设 **< 0.002**（像素级完全一致）。脚本里去重代码默认 `dup_flags = [False] * N`。

## 阈值调参诊断

看到误判，先**打指标再改规则**：

```bash
python 实验对比/sg_probe.py   # 抽样打印指定路径的 bright/contrast/gap/has_left_thumb/reason
python 实验对比/sg_dup_debug.py  # 看 duplicate 候选的实际 diff 分布
```

调完规则 → 重跑 `sg_classify.py` → 看 summary 计数 → 再跑 `sg_discard_audit.py` 给人翻。**不改规则之前先翻数值**，不要盲调阈值。

## 可配置常量（sg_make_clean.py 顶部）

```python
SRC_ROOT = r"... 原始录屏目录 ..."
DST_ROOT = r"... clean 目录 ..."
DISCARD_LABELS = {"ppt_blank", "recorder_ui", "other_window", "dark_screen"}
```

换一批文件夹清洗，只改这三个常量。

## 脚本索引（都在 实验对比/）

| 文件 | 职责 |
|---|---|
| sg_classify.py | 单张图打标签（6 类规则链） |
| sg_make_clean.py | 全量扫描 + 生成 clean 目录（copy） |
| sg_discard_audit.py | 把丢弃样本拷到 `_discarded/` 供人工查验 |
| sg_probe.py | 抽样打印指定路径的指标，调规则时用 |
| sg_dup_debug.py | duplicate 候选的 diff 分布诊断 |
| sg_show.py | 读 manifest 筛选特定文件夹/标签 |

## 踩坑速查

1. **深色 PPT 被误杀成 recorder_ui** → recorder_ui 规则缺 `contrast_center<0.20`，深色 PPT 的白/黄字会让 contrast ≥ 0.25。
2. **Edge 里的教材 PDF 被当成 other_window** → 这是**教学内容的一部分**，必须建 `browser_pdf` 保留类。区分 Edge vs 桌面：Edge 中心极亮（≥0.75，白纸）且边缘也亮（≥0.55，工具栏），桌面截图边缘暗。
3. **去重阈值 0.015 把光标帧丢了** → 光标移动的 diff≈0.004–0.014，像素级相同才是真重复（<0.002）。体量小就**关闭去重**。
4. **原图被移动了** → 查脚本有没有 `shutil.move`，应该只有 `copy2`。
5. **AGENTS.md 硬性约束**：破坏性操作（删图）必须先问用户。本 skill 采用**复制而非删除**。
