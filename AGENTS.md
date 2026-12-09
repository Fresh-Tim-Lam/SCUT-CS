# AGENTS.md — AAA_Courses 资料整理多智能体协作规范

> 适用仓库：`D:\AAA_Courses`（Windows / Python 3.12 / MinerU 3.4.5）
> 管理对象：5 个 Memoria 知识库 —— 数字通信原理、现代操作系统、计算机图形学、计算机网路、软件工程概论。

## 规范优先级（冲突时的裁决顺序）

| 顺序 | 文件 | 权威范围 |
|---|---|---|
| 1 | `docs/format.md` | **某种写法渲染成什么**（渲染写法权威） |
| 2 | `<kb>/.memoria/agent/kb-spec.zh-CN.md` | **KP / sidecar / 链接与边**（知识语义权威） |
| 3 | `docs/prompt.md` | 整理期语义规范（不改原文、先清单后落笔） |
| 4 | `.trae/skills/docs2memoria/SKILL.md` | 转换管线操作手册（引擎、命令、踩坑） |
| 5 | **本文件 AGENTS.md** | **协作拓扑、权限隔离、真源与事件契约** |

---

## 0. 硬性平台约束（不可协商）

1. **只有 SOLO 主控智能体**能识别条件并调用子智能体；子智能体之间**禁止**互相调用。所有跨角色协作必须经主控中转。
2. 子智能体上下文**独立隔离**，其内部推理**永不回传**主控。唯一回传通道 = 子智能体的**结构化最终摘要**（≤1500 tokens，schema 见 §3.4）。
3. 主控**禁止**把大体积正文读入上下文。单章 md 可达 470KB（≈12 万 tokens）。一切取证走「指纹 / 计数 / 行区间探针」，全文只允许子智能体在自己隔离上下文里读。
4. **任何智能体禁止写入**：`.memoria/manifest.yaml`、`.memoria/pending.yaml`、`.memoria/build/**`（Memoria 产品产物，手写即指纹不一致）。
5. **禁止**用「内容哈希」解释 `.memoria/images/` 文件名——文件名是 MinerU 生成的 64 位十六进制 ID，**不是** sha256，禁止按 sha256 反查/校验，恢复一律按**文件名精确匹配**。
6. 破坏性操作（改 KP id、重命名/删除文件、跨目录移动、批量重组）**必须先问用户**（kb-spec §7.3）。

---

## 1. 目录结构与本仓库事实

```
D:\AAA_Courses\
├─ AGENTS.md                     ← 本文件（协作契约）
├─ AGENT.md                      ← 旧占位文件（内容被本文件取代）
├─ docs\format.md  docs\prompt.md ← 规范源（只读）
├─ .trae\skills\docs2memoria\SKILL.md ← 转换操作手册（只读）
├─ convert_tables.py             ← table_to_md（HTML→管道表）
├─ split_books.py
├─ mineru_deps\  ocr_deps\  models_cache\mineru.json ← 运行时依赖（只读）
├─ 实验对比\                      ← 历史一次性脚本（~30 个）+ *_hybrid_full 产物
├─ kb_ops\                       ← 【本规范新增】唯一真源与工具目录（见 §3）
└─ <知识库>\                     ← 数字通信原理 / 现代操作系统 / 计算机图形学 / 计算机网路 / 软件工程概论
   ├─ <源>.pdf
   ├─ 教材\*.md                  ← 章节正文（转换产物，智能体可写）
   ├─ img\ppt*.md  img\ppt*\      ← 课件正文与有序页图
   └─ .memoria\
      ├─ images\                 ← 图片唯一存放处（引用为无前缀 KB 根路径）
      ├─ sidecars\**\*.memoria.yaml ← KP 权威
      ├─ manifest.yaml / pending.yaml / build\  ← 【禁写】Memoria 产物
      └─ agent\                  ← kb-spec / preview-formats / fsrs.py（只读）
```

**图片引用唯一合法写法**（format.md §4.4 / kb-spec §6）：
`![alt](.memoria/images/文件名.jpg)` —— 与 md 深度无关；**禁止** `../`（路径逃逸→404）与 `./.memoria/...`；路径含空格/中文用尖括号 `<...>`；显示属性写 title 位 `"width=300,align=center"`。

---

## 2. 基础智能体集合（RISC，三角色 + 主控）

### 2.0 SOLO 主控智能体（编排者，非子智能体）

- **职责**：识别触发条件、拆解任务、调度子智能体、**唯一**写入 `kb_ops/state/{tasks,events,agents,registry}.yaml`、向用户汇报与征询。
- **唯一写者原则**：`events.jsonl` 只由主控追加 → 天然规避并发写冲突。
- **禁止**：亲自执行转换/校验脚本（应交子智能体）；把子智能体内部推理当作真源。

---

### 2.1 `kb-ingest-agent` — 资料转换执行体

| 项 | 内容 |
|---|---|
| 职责边界 | 源 PDF/整页图片 → 合规 md；表格转管道表；按章拆分；图题绑定 alt；图片落位 `.memoria/images`；应用「链接补丁」 |
| 触发条件 | ① 用户提供 pdf/图片并要求「转 md / 提高识别精度 / 重建教材知识库」；② 台账出现 `stage ∈ {segment_run,merge,split,bind,deploy,patch}` 且 `status ∈ {planned,drift}` 的任务；③ 收到主控下发的补丁应用请求 |
| 读权限 | 源 `<kb>/*.pdf`、`<kb>/img/ppt*/**`、`docs/**`、`.trae/skills/**`、既有脚本、`kb_ops/state/{registry,tasks}.yaml`、`kb_ops/state/patches/**` |
| 写权限 | `<kb>/教材/**`、`<kb>/img/**`、`<kb>/.memoria/images/**`、`实验对比/<kb>_hybrid_full/**`、`kb_ops/state/reports/<kb>/<本任务>.json` |
| **禁止** | 写 sidecar / manifest / pending / build / docs 规范文件；改 KP 语义；自调其它子智能体；回传超 2KB 正文；删除用户既有 md（仅允许既定「旧版归档」流程） |
| 工具 | `getpages` `run_book_segments` `merge_segments` `build_book` `bind_captions` `prepare_ppt` `run_ppt` `merge_ppt` `convert_tables.table_to_md` `verify_deploy`（自检用） `patch_apply` |
| 失败自愈 | 段超时/挂死 → 20→10→5→2 页逐级降级；VLM `[3,1,1] vs [0,1]` → vlm 重试 1 次 → `pipeline -m ocr` 兜底；失败段记 `FAILED` **不中断** |

### 2.2 `kb-curator-agent` — 知识语义编撰体

| 项 | 内容 |
|---|---|
| 职责边界 | KP 划分与命名、sidecar 撰写（id/name/tags/aliases/description/range）、生成 `[[id]]` 链接补丁请求、来源与存疑注释提案 |
| 触发条件 | ① 用户要求「标注知识点 / 补链接 / 整理 KP」；② guardian 上报某 md 的 `sidecar_missing` 或 `sidecar_stale`；③ 收到主控 `curation.requested` |
| 读权限 | `<kb>/**/*.md`（**按需、限行区间**）、`<kb>/.memoria/sidecars/**`、`kb-spec.zh-CN.md`、`docs/{format,prompt}.md`、`kb_ops/state/tasks.yaml` |
| 写权限 | `<kb>/.memoria/sidecars/**`、`kb_ops/state/patches/**`、`kb_ops/state/reports/**` |
| **禁止** | 直接改 md 正文（链接与注释一律以「补丁请求」交 ingest 应用）；写 images / manifest；删改原文语义；自调其它子智能体 |
| 铁律 | **先清单后落笔**：先产出「路径 + 文件名 + KP id/name + 拟链接」完整清单，经用户确认后一次性写入（prompt.md §7.1） |
| 工具 | `sidecar_lint` `patch_request` `scan_chapters` `scan_titles`（形态探针） |

### 2.3 `kb-guardian-agent` — 一致性守门体（只读）

| 项 | 内容 |
|---|---|
| 职责边界 | 引用完整性、路径合规、渲染合规、章边界、sidecar 合规、状态漂移 / 人工编辑 / 越权写入检测 |
| 触发条件 | ① 任一 ingest / curation 任务标记完成；② 用户贴出异常报告（如「引用格式正常但文件缺失」）；③ 会话开始或大批量变更后巡检 |
| 读权限 | 全库只读 |
| 写权限 | 仅 `kb_ops/state/reports/**`（报告文件） |
| **禁止** | 任何内容修改（含"顺手修一下"）；替用户做取舍决策 |
| 工具 | `scan_all_refs` `scan_paths` `verify_deploy` `schema_lint` `state_check` `scan_chapters` |
| 输出 | 结构化问题清单（missing / orphan / 越权 / drift），**只报告不修改** |

---

## 3. 全局唯一真源与不可变事件契约

### 3.1 真源目录

```
kb_ops/
├─ state/
│  ├─ registry.yaml     # 知识库注册表（书单、源文件、章节目录、预设、build_book key）
│  ├─ agents.yaml       # 智能体注册表（可插拔，含 subscribe 订阅事件）
│  ├─ tasks.yaml        # 任务台账（唯一"当前状态"真源）
│  ├─ events.jsonl      # 不可变事件流（唯一"历史"真源，仅主控追加）
│  ├─ patches/          # 链接补丁请求（curator 产出 → 主控路由 → ingest 应用）
│  └─ reports/<kb>/<task_id>.json   # 各子智能体结构化摘要
└─ tools/               # 稳定 CLI 薄封装（调用既有脚本，不搬迁、不改写原脚本）
```

> `kb_ops/` 独立于知识库之外，**不进入**任何 KB 扫描与 Memoria 图谱。真源**永不**放在 `.memoria/` 内。

### 3.2 `events.jsonl` 事件结构（固定、不可变、向后兼容）

```json
{"v":1,"event_id":"20260910T120000123+0800-00042","ts":"2026-09-10T12:00:00.123+08:00",
 "task_id":"T-20260910-001","kb":"数字通信原理","stage":"segment_run",
 "actor":"kb-ingest-agent","action":"completed","status":"ok",
 "inputs":[{"path":"数字通信原理.pdf","sha256":"…"}],
 "outputs":[{"path":"实验对比/数通_hybrid_full/seg_00/.done","sha256":"…","size":3}],
 "metrics":{"pages":20,"seconds":661,"refs":42,"missing":0},
 "error":null,"prev_event":"20260910T115900000+0800-00041","reason":""}
```

**兼容铁律**
- 只追加，**永不**修改/删除既有行；
- 字段**只新增，永不改名/删除**；消费方**必须忽略未知字段**（前向兼容）；
- `v` 仅在破坏性变更时递增，并在本文件 §7 记录迁移说明；
- `prev_event` 构成可回放的因果链；崩溃恢复时取**最后一条完整 JSON 行**续写。

### 3.3 一致性校验逻辑（`state_check`，由 guardian 执行）

| 校验 | 规则 | 失配结论 |
|---|---|---|
| 台账↔磁盘 | `tasks[].outputs[].sha256` 与磁盘实算比对 | `drift.artifact` |
| 台账↔事件 | `tasks[].events[]` 必须都在 `events.jsonl` 可查 | `drift.ledger` |
| 中断任务 | 存在 `status=running` 且无闭合事件 | `task.interrupted` → 主控重派 |
| 引用完整性 | md 图片引用 vs `.memoria/images` 实存 | `ref.missing` / `ref.orphan` |
| 路径合规 | 引用不含 `..` / `./.memoria` | `path.violation` |
| sidecar 合规 | `schema_version`、`range` snippet 精确匹配、`end` 非空行、id 全库唯一 | `sidecar.invalid` |
| **人工编辑** | 磁盘 mtime/sha256 与最近事件不一致，且**无对应事件** | `manual_edit.detected` |
| **越权写入** | 文件实际变更者 ∉ 该任务 `actor` 的写权限集 | `permission.violation` |

### 3.4 子智能体回传摘要 Schema（≤1500 tokens）

```json
{"agent":"kb-ingest-agent","task_id":"T-20260910-001","status":"ok",
 "stage":"segment_run","summary":"20 页段 3/6 完成，1 段降级 10 页后成功",
 "outputs":[{"path":"…","sha256":"…","size":0}],
 "metrics":{"pages":120,"seconds":3960,"refs":612,"missing":0},
 "event_candidates":[…],"next_suggested":"merge","blockers":[],
 "report_path":"kb_ops/state/reports/数字通信原理/T-20260910-001.json"}
```

主控**只读该摘要**（以及按需读 `report_path` 的少量字段），据此写事件、更新台账。

---

## 4. 触发条件路由表（主控唯一使用）

| 用户/系统信号 | 触发条件判定 | 调度 | 产出 |
|---|---|---|---|
| 用户给 PDF/图片，要求转 md | 无对应 task | `kb-ingest-agent` | 章节 md + 图片落位 + 自检 |
| 台账存在 `planned/drift` 的转换类任务 | 每轮会话启动扫描 | `kb-ingest-agent` | 续跑（按 `.done` 断点） |
| guardian 报 `sidecar_missing/stale` | 摘要 `status=warn` | `kb-curator-agent` | sidecar + 补丁请求 |
| 任一任务置 `done` | 台账变更 | `kb-guardian-agent` | 校验报告（只读） |
| curator 产出 `patches/*.yaml` | 补丁待应用 | `kb-ingest-agent` | md 中 `[[id]]` 写入 |
| 用户手动编辑 md 后 | `manual_edit.detected` | `kb-guardian-agent` → `kb-curator-agent` | 漂移报告 + 补丁建议（**不覆盖用户内容**） |
| 用户贴异常报告 | 报告含路径+行号 | `kb-guardian-agent` | 复现与定位 |

---

## 5. 端到端工作流（新增一本教材为例）

```
0  bootstrap  主控建 kb_ops/state 骨架 → 读 registry.yaml
1  intake     主控登记 task(planned) → 探测页数(getpages) → 写事件
2  转换       主控 → kb-ingest-agent：
              分段(20页,.done) → merge_segments → build_book → bind_captions
              → 图片落位 .memoria/images → 引用改写 → verify_deploy 自检
              ← 摘要(事件候选)  主控写事件 + 更新台账
3  守门       主控 → kb-guardian-agent（只读）
              引用完整性 / 路径合规 / HTML 残留 / 表格规范 / 章边界
              ← 摘要；不通过 → 主控把「问题清单路径」交 ingest 修复（不回传原文）
4  语义       主控 → kb-curator-agent
              先出 KP 清单 → 用户确认 → 写 sidecars + patches
5  补丁       主控路由 patches → kb-ingest-agent 应用 [[id]] → guardian 复检
6  交付       主控提示用户在 Memoria 执行「构建」「检查」
```

**数据传递点**：主控→子智能体只传「任务描述 + registry 片段 + 路径」；子智能体→主控只传**摘要 JSON**；大内容一律留在磁盘、以路径引用。**任何一方都不通过对话上下文承载全库状态。**

**用户手动编辑 IDE 文件的处理**（防止状态不一致）：
1. guardian 的 `manual_edit.detected` 捕获（sha256 ≠ 最近事件，且无对应事件）；
2. 只**报告**差异与影响面（哪些 KP 的 range 可能失效、哪些引用可能断裂）；
3. 生成**补丁建议**交 curator/ingest，**永不覆盖**用户改动；
4. 用户删图 → `ref.missing` → 先询问；不可恢复则以 `<!-- ⚠ 图片缺失：原引用 … -->` 标注；
5. 用户改 sidecar id → 全库链接断裂 → `dangling` → **先问用户**；
6. 用户误写 manifest/pending/build → **不干预**，仅提示交 Memoria 重新「构建」。

**新增可插拔 agent 如何不破坏原流程**：新角色只需在 §6 模板追加一块 + 在 `kb_ops/state/agents.yaml` 注册（含 `subscribe` 事件列表）+ 在 §4 路由表加一行。**无需**改动既有三角色的指令、事件 Schema、真源格式或工作流。

---

## 6. 可插拔智能体注册模板（复制即用，勿改动以上任何定义）

```yaml
# kb_ops/state/agents.yaml（追加式注册，不修改既有条目）
schema_version: 1
agents:
  - id: kb-ingest-agent
    kind: base
    subscribe: [task.assigned]          # 订阅事件
    emits: [convert.completed, convert.failed]
  - id: kb-curator-agent
    kind: base
    subscribe: [curation.requested, sidecar.missing]
    emits: [sidecar.written, patch.requested]
  - id: kb-guardian-agent
    kind: base
    subscribe: [task.done, drift.detected]
    emits: [verify.report]
```

```
<!--
### 新增可插拔智能体模板（复制以下块，无需改动上面任何定义）

#### <显示名> / <agent-english-id>
- 触发条件（仅 SOLO 主控可判定）：<何时触发>
- 订阅事件：<event.action 列表>
- 输入契约：<需要哪些真源字段 / 路径>
- 输出契约（回传摘要 schema）：{"agent":"<id>","task_id":"…","status":"…","outputs":[…],"metrics":{…},"blockers":[…]}
- 读权限：<glob 列表>
- 写权限：<glob 列表，必须与既有三角色写域互不重叠>
- 禁止行为：<列表；必须包含「不得调用其它子智能体」>
- 可用工具：<kb_ops/tools 下命令名>
- 注册步骤：
  1) 在本节追加该块；
  2) 在 kb_ops/state/agents.yaml 追加同名条目（含 subscribe/emits）；
  3) 在 §4 路由表追加一行触发条件；
  4) 事件 Schema 与真源格式【保持不变】，未知字段由既有消费方自动忽略。
-->
```

---

## 7. 变更日志与迁移说明

| 版本 | 日期 | 变更 | 迁移 |
|---|---|---|---|
| 1.0.0 | 2026-09-10 | 首版：三角色 RISC 基础集 + `kb_ops` 真源 + `events.jsonl` v1 | — |
