"""组装操作系统复习课程.md — 考纲 + 5 章学长笔记 + 图解引用"""
import json, os
from pathlib import Path

BASE = Path(r"D:\AAA_Courses\现代操作系统\os_review_materials")

# 关键图解映射（课号 → 学长章节）
CHAPTER_MAP = {
    "进程管理":   ["2026_01", "2026_02"],  # 09-01, 09-08
    "内存管理":   ["2026_03", "2026_04"],  # 09-20, 09-24
    "文件管理":   ["2026_05"],            # 10-08
    "设备管理":   ["2026_05", "2026_02"],  # 10-15, 10-20
}

# 读学长笔记（从临时文件路径）
BASE = Path(r"D:\AAA_Courses\现代操作系统\os_review_materials")
SRC = BASE / "学长笔记"

def load_note(name):
    files = {
        "process": SRC / "进程管理_学长.md",
        "memory":  SRC / "内存管理_学长.md",
        "file":    SRC / "文件管理_学长.md",
        "device":  SRC / "设备管理_学长.md",
        "exercise":Path(r"C:\Users\Lam Tim\.trae-cn\work\.trae\toolcall-output\call_cj5D3AHFm0rSiQtUqVITlRq0.txt"),
    }
    try:
        text = files[name].read_text(encoding="utf-8")
        text = text.split("\nSearchCtrl + J")[0] if "\nSearchCtrl" in text else text
        text = text.split("\n---\n\n<!-- ToolCall")[0] if "<!-- ToolCall" in text else text
        return text.strip()
    except Exception as e:
        return f"<!-- 加载失败 {e} -->"

# 读关键图解清单
slides = json.loads((BASE / "关键图解" / "_key_slides.json").read_text(encoding="utf-8"))

def chapter_slides(prefixes):
    """找出属于某章节的 PPT 图"""
    picked = []
    for folder_key in prefixes:  # e.g. "2026_01"
        # folder_key → 找 slides 里 folder 名以对应日期开头的
        folder = next((s for s in slides if s["folder"].startswith("2026-09-01") and folder_key.endswith("01")), None)
        if folder:
            picked.extend([s["file"] for s in folder["key_slides"][:3]])
    return picked[:3]

# ============ 组装主文件 ============

HEADER = """# 操作系统复习课程

> 杨灿老师 2026 秋 · 华南理工大学计算机学院
> 本文件 = 学长 @kk2025 语雀笔记全文 + 考纲重点 + PPT 关键图解

---

## 🧭 使用方式

1. **先看第 0 章考纲**（背熟名词解释 + 简答题要点）
2. **逐章走**：文字正文 → 每章下的 PPT 图解 → 章节自测
3. **最后刷第 6 章真题**（8 简答 + 计算 + 伪代码）

"""

# ============ 第 0 章：考纲 ============
CH0 = """
## 第 0 章 · 必考清单（直接背）

### 🔴 名词解释（4×5 = 20 分）— 以下 6 个里挑 4 个

1. **缺页中断** — MMU 访问合法虚拟地址但页不在物理内存时触发的硬件异常；页表项无效、权限不符或已被换出都可能触发。核心特点是**指令重执行**。
2. **原子操作** — 要么全做要么全不做、执行过程中绝不被打断的操作；是消除竞态条件的基础。
3. **SPOOLing 技术** — 假脱机：在磁盘上开输入井/输出井模拟脱机 I/O，把独占设备虚拟为多台逻辑设备；**请求暂存 → 入队 → 后台调度**。
4. **逻辑地址空间** — 程序编译后生成的地址集合（虚拟地址），每个进程独立；MMU 硬件将其转换为物理地址。
5. **银行家算法** — 死锁避免：利用 Available / Max / Allocation / Need 四个矩阵动态检测安全状态，决定是否分配资源。
6. **快表（TLB）** — MMU 内部的高速相联存储器，缓存页号→帧号映射；**硬件并行查找**，避免每次访存都查内存页表。

### 🟠 简答题（8×5 = 40 分）— 以下 8 道全覆盖

| # | 题目 | 学长笔记里的位置 |
|---|---|---|
| 1 | 进程与线程的区别及线程适用场景 | 第 2 章 · 线程（末尾） |
| 2 | SPOOLing 技术基本思想 + 网络应用 | 第 5 章 · SPOOLing |
| 3 | 缺页中断产生原因及处理过程 | 第 0 章 · 名词解释 1 + 第 3 章 · 虚拟内存 |
| 4 | 为什么分页要引入快表 | 第 3 章 · TLB |
| 5 | 死锁四个必要条件 | 第 2 章 · 死锁 |
| 6 | LRU 与 FIFO 的差异 | 第 3 章 · 页面置换 |
| 7 | 为什么需要两级调度 | 第 0 章 · 复习题 |
| 8 | 写时复制 COW 的工作原理 | 第 3 章 · 写时复制 |

### 🟡 计算与分析（2 题 = 30 分）

| 类型 | 考什么 | 解题要点 |
|---|---|---|
| 调度算法 | FCFS vs SJF，画甘特图 + 平均等待/周转 | 甘特图 + `等待时间 = 开始 - 到达`；抢占式 SJF 注意抢占时机 |
| 存储管理 | 页表内容 + 访存指令 → 物理地址/LRU 置换 | 页号 = 逻辑地址 >> 页大小位宽；查页表 → 拼帧号 + 偏移；LRU 选最久未用 |

### 🟢 综合题（10 分）

**IPC 信号量伪代码**：停车场 / 植树 / 生产者-消费者 变体。核心口诀：`mutex 一定是最靠近临界区的锁`，DOWN(mutex) 在 DOWN(empty/full) 之后（反过来会死锁），循环条件用 **while** 不用 if（防虚假唤醒）。

---
"""

# ============ 第 2 章：进程管理 ============
proc_note = load_note("process")
CH2 = f"""
## 第 2 章 · 进程管理（148 行正文，最详细的一章）

### 📌 考纲重点

- [ ] 进程三态转换图（Ready → Running → Waiting → Ready）
- [ ] fork / exec / COW 的关系和实现
- [ ] 僵尸进程 vs 孤儿进程的区别 + 处理
- [ ] 调度算法：FCFS（护送效应）、SJF（抢占 vs 非抢占）、RR（时间片大小）、优先级（老化）
- [ ] 生产者-消费者三信号量 + DOWN 顺序（**mutex 必须在 empty/full 之后**）
- [ ] 死锁四条件 + 预防 vs 避免 + 银行家算法四矩阵

### 🖼 关键 PPT 图解

- PCB 结构图（学长笔记内联图）
- 资源分配图（学长笔记内联图）
- 进程切换示意图（学长笔记内联图）

### 📖 学长笔记正文

{proc_note}

---
"""

# ============ 第 3 章：内存管理 ============
mem_note = load_note("memory")
CH3 = f"""
## 第 3 章 · 内存管理

### 📌 考纲重点

- [ ] 分页 vs 分段：连续内存分配的碎片问题（外部碎片 / 内部碎片）
- [ ] 逻辑地址 → 物理地址：页号 + 页内偏移 → 查页表 → 帧号 + 偏移
- [ ] TLB 的作用：每次访存需要两次内存访问的问题 → 硬件并行查找
- [ ] 两级页表 / 多级页表：解决页表本身太大的问题
- [ ] 页面置换算法：**Optimal（理论最优）、NRU、FIFO（Belady 异常）、Second Chance、LRU**
- [ ] 抖动 vs 工作集模型

### 🖼 关键 PPT 图解

- 单层页表 / 多级页表小结图（10-08 课封面）
- 磁盘物理几何图（10-15 课封面）

### 📖 学长笔记正文

{mem_note}

---
"""

# ============ 第 4 章：文件管理 ============
file_note = load_note("file")
CH4 = f"""
## 第 4 章 · 文件管理

### 📌 考纲重点

- [ ] 目录结构：单级 → 两级 → 树形 → 无环图（软/硬链接）
- [ ] UNIX 权限：owner/group/others × read/write/execute
- [ ] FCB / inode 的概念
- [ ] 磁盘块分配三方案对比：连续（寻道好但扩展难）/ 链表（无外部碎片但随机访问差）/ 索引（inode + 混合索引）
- [ ] **UNIX 混合索引（15 个指针）**：12 direct + 1 级 + 1 二级 + 1 三级

### 🖼 关键 PPT 图解

- 磁盘块分配策略对比图
- inode 结构图

### 📖 学长笔记正文

{file_note}

---
"""

# ============ 第 5 章：设备管理 ============
dev_note = load_note("device")
CH5 = f"""
## 第 5 章 · 设备管理

### 📌 考纲重点

- [ ] HDD 三参数：寻道时间、旋转延迟、传输速率
- [ ] 磁盘调度四算法：FCFS → SSTF → SCAN（电梯）→ C-SCAN
- [ ] RAID 各级别原理
- [ ] I/O 三层：轮询 → 中断 → DMA
- [ ] **SPOOLing 假脱机三步**：请求暂存 → 入队 → 后台调度

### 🖼 关键 PPT 图解

- 磁盘调度算法图（学长笔记内联）
- SPOOLing 打印流程图

### 📖 学长笔记正文

{dev_note}

---
"""

# ============ 第 6 章：真题演练 ============
ex_note = load_note("exercise")
CH6 = f"""
## 第 6 章 · 真题演练

### 📌 使用方式

1. 名词解释 6 个：直接背考纲清单里的版本
2. 简答题 8 道：对照学长笔记每章位置过一遍
3. 计算题：甘特图 + 伪代码（停车场/植树）

### 📖 学长复习题正文

{ex_note}

---
"""

# ============ 绪论（从进程管理里提到的"操作系统知识结构矩阵"扩展） ============
CH1 = """
## 第 1 章 · 绪论（快速过，考得少）

### 📌 考纲重点

- 操作系统定义：**用户/程序** 和 **硬件** 之间的接口，资源管理者 + 控制程序执行
- 操作系统四大特征：**并发 / 共享 / 虚拟 / 异步**
- 操作系统功能概述：进程管理、内存管理、文件管理、I/O 管理、用户接口
- 内核态 vs 用户态 / 特权指令 vs 非特权指令

### 🖼 关键 PPT 图解

- 操作系统知识结构矩阵图（09-01 课）

### 📖 补充阅读

这一章考得少，快速过完即可。408 真题里绪论题通常是 1-2 道选择/判断。

---
"""

# ============ 写文件 ============
output = HEADER + CH0 + CH1 + CH2 + CH3 + CH4 + CH5 + CH6
out_path = BASE / "复习课程.md"
out_path.write_text(output, encoding="utf-8")

print(f"✅ 复习课程.md 已生成：{len(output)} 字符")
print(f"   路径：{out_path}")
print(f"\\n文件体积分布：")
print(f"  考纲清单：约 {len(CH0)} 字符")
print(f"  第1章 绪论：约 {len(CH1)} 字符")
print(f"  第2章 进程管理：约 {len(CH2)} 字符")
print(f"  第3章 内存管理：约 {len(CH3)} 字符")
print(f"  第4章 文件管理：约 {len(CH4)} 字符")
print(f"  第5章 设备管理：约 {len(CH5)} 字符")
print(f"  第6章 真题演练：约 {len(CH6)} 字符")
