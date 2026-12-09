---
name: "docs2memoria"
description: "把扫描版 PDF 教材、电子版/课件 PDF、整页图片(PPT 截图)高质量转成结构化 Markdown：MinerU 分段断点重跑 + content_list 全元素重建（公式/表格/图表/代码/边注零丢弃）、按章拆分、图题绑定、图片统一入 .memoria/images、Memoria 渲染规范合规；并含教材知识图谱施工（KP sidecar + 跨章链接 + 字体样式 + 目录可跳转）。当用户要把教材/资料/pdf/ppt 转成高质量 md、提高识别精度、重建知识库或做知识点互联时调用。"
---

# docs2memoria — 资料 → 高质量结构化 Markdown（Memoria 知识库格式）

把**扫描版教材 PDF / 电子版课件 PDF / 整页图片（PPT 截图）**转化为**公式正确、表格规整、图片路径合规、
知识点可互联**的 Markdown，供 Memoria 知识库使用。基于 MinerU（hybrid-engine / vlm-engine）与
本仓库沉淀的脚本。

> 规范优先级（冲突时）：`docs/format.md`（渲染）＞ `.memoria/agent/kb-spec.zh-CN.md`（KP 语义）＞
> `docs/prompt.md`（整理语义）＞ **本文件**（管线操作）＞ `AGENTS.md`（协作拓扑与权限）。

---

## 0. 本机环境（Windows）

- Python：`D:\Python\python.exe`（3.12）
- MinerU 依赖（`--target` 目录，须加入 `PYTHONPATH`）：`D:\AAA_Courses\mineru_deps`
- 模型与运行配置：`D:\AAA_Courses\models_cache\mineru.json`（pipeline/vlm 模型均已配绝对路径）
- GPU：RTX 5060 Ti 16GB（自动 batch_size=8）
- **每个脚本开头必须设置**：
  - `os.environ["PYTHONPATH"] = r"D:\AAA_Courses\mineru_deps" + os.pathsep + 已有值`
  - `MINERU_TOOLS_CONFIG_JSON = D:\AAA_Courses\models_cache\mineru.json`
  - `MINERU_PROCESSING_WINDOW_SIZE = 2`（防 OOM）
  - `MODELSCOPE_CACHE = D:\AAA_Courses\models_cache`
  - `sys.stdout.reconfigure(encoding="utf-8", errors="replace")`（控制台 cp1252 会崩）
- **必须有 `if __name__ == "__main__":` 保护**：Windows spawn 会重新 import 主模块，顶层循环会重复执行
  （曾导致任务重复跑、目录并发写坏）。
- **复杂命令一律落成 `.py` 文件再执行**，不要用 `python -c`（PowerShell 会把引号 / 反引号 / 反斜杠转义掉，
  已两次导致 `unterminated string literal`）。

---

## 1. 先判定输入类型，再选引擎

| 输入 | 判定方法 | 路线 |
|---|---|---|
| 扫描版 PDF 教材 | 文字层字符数 **≤ 20**（PyMuPDF 抽第 0 页即可） | **A**（§2） |
| **电子版 / 文字版 PDF、PPT 导出的 PDF** | 文字层字符数 **> 20** | **C**（§4，精度最高） |
| 整页图片 / PPT 截图（png/jpg） | 输入是图片目录 | **B**（§3） |
| 已有 md，要继续做知识点互联 | md 已合规 | **D / E**（§5、§6） |

| 后端 | 适用 | 参数要点 |
|---|---|---|
| `hybrid-engine` | 扫描版 PDF（默认主跑） | 加 `--effort high`；输出 `hybrid_auto/` |
| `vlm-engine` | 整页图片 / PPT 页 | **不接受** `-m` / `--effort`；输出 `vlm/` |
| `pipeline` | vlm 崩溃时兜底 | 加 `-m ocr`；输出 `ocr/`；公式为 OCR 风格，仅兜底 |

- `-s / -e` 页码为 **0 基**。
- **已知 VLM 张量 bug**：部分页报
  `The expanded size of the tensor (1) must match the existing size (0) ... [3,1,1] vs [0,1]`
  → 重试一次 vlm；仍失败用 `pipeline -m ocr` 兜底（成功率 100%）。

---

## 2. 路线 A：扫描版 PDF 教材 → 章节 md

1. 取页数：`python getpages.py <pdf>`
2. **分段断点续跑**（每段独立目录 + `.done`，中断重跑自动跳过）
   - 优先 **20 页/段**；40 页段在复杂页易 `Timed out` / `All connection attempts failed` / 挂死
   - 失败段记 `FAILED` 后**继续下一段**，事后把失败段再拆半（10 页）补跑
   - 命令：`python run_book_segments.py <pdf> <out_base> <total_pages> 40`
3. **段合并**：`python merge_segments.py <out_base> "<书名>_hybrid_全本.md"`
   - 段目录字典序 = 页序（支持 `seg_10a/10b` 裂变命名）；段间插 `<!-- ===== 分段 X 结束 ===== -->`
   - 合并后立即校验：引用数与图片数一致、缺失 0
4. **章节拆分 + 表格转换 + 图片落位 + 引用改写**：`python build_book.py <book_key>`
   - 配置在 `BOOKS` 字典：`src_md / src_img / out / front_name / expect 章号 / appendix_re`
   - 章边界三种模式：
     - 标准：`^##\s*第\s*(\d+)\s*章\s*(.*)$`（目录条目以页码结尾或含 `…` → 排除）
     - `"mode": "net"`（正文无"第X章"）：`^##\s+(\d+)\.1\s+([^.\d].*)$`
     - `chapter_names`（标题层级混杂）：按目录章名顺序定位，精确 → 包含 → `第N章` 兜底
   - 附录：`appendix_re` 从正文区最后一个匹配行起并入「附录」
   - 表格：`<table>…</table>` → 标准管道表（复用 `convert_tables.table_to_md`）
   - 图片落位知识库根 `.memoria/images/`；引用改写 `](images/` → `](.memoria/images/`
5. **图题绑定**：`python bind_captions.py <教材_new目录>`
   - 规则 A：图片行后首个非空行（跳过空行与 `<details>`）为 `图 N.N.N …` → 填 alt
   - 规则 B：图前一行为题注行（A 不中时）
   - 正则须兼容点式与连字符式：`^图\s*\d+(?:[.\-]\d+){1,3}\s+.{1,80}$`
   - 子图 `(a)/(b)` 分离情形**保守留空 alt**
6. **落位**（保留旧版备份）：旧 `教材/` → `教材_pipeline_old/`；新 md → `教材/`；images **增量**拷贝
   - 校验：`python verify_deploy.py <书根>`，要求引用 0 缺失

> 章边界拿不准时**先探针**：`scan_chapters.py` / `scan_titles.py` 看真实标题形态，再配正则。

---

## 3. 路线 B：整页图片 / PPT 截图 → 单份 md

1. **排序重命名**：`python prepare_ppt.py <源目录> <ordered目录>`
   （`下载.png` = 第 1 页，`下载 (N).png` 递增 → 输出 `0001.png…`）
2. **vlm 解析**：`python run_ppt.py <ordered目录> <out目录> vlm-engine`
   - 批量提交（3 并行）；失败页建 `<name>_retry` 重跑 vlm；仍失败的建 `<name>_pipe_retry` 用 `pipeline -m ocr` 兜底
3. **合并规范化**：`python merge_ppt.py <name>`
   - 候选源优先级 `{name}_all_md` > `{name}_retry_md` > `{name}_pipe_md`
   - 页间 `---` 分隔；`<details>/<summary>` 剥离；残余 HTML 清除；空行压缩；首尾 `hr` 删除
   - 图片直接入知识库根 `.memoria/images/`

---

## 4. 路线 C：电子版 PDF / 课件 → MinerU + content_list 重建（**精度最高，首选**）

**为什么不直接用 MinerU 产出的 md**：它会把页眉 / 页脚 / 页码 / 右上角板块标签也当标题，
大纲因此混乱。从 `*_content_list.json` 重建可精确控制每个元素的去向。

```bash
# 1) 分段跑 + 重建（分段有 .done 断点；重跑只重读 content_list，秒级、不再占 GPU）
python 计算机图形学/scripts/ppt_v2_run.py <文件名.pdf> "<md 标题>" "<输出md名>" [段页数=31]
#    换知识库/换暂存区（默认是图形学 ppt/ 与 图形学_ppt_stage）：
python 计算机图形学/scripts/ppt_v2_run.py <pdf> "<标题>" "<输出md名>" 31 \
    --src-dir "D:\AAA_Courses\数字通信原理" --stage "D:\AAA_Courses\实验对比\数通_ch02_stage"

# 2) 落位到知识库（预演 → --apply）：md → ppt/、图 → .memoria/images/、并生成 sidecar
python 计算机图形学/scripts/ppt_v2_deploy.py --apply
#    换目标库/子目录（图形学=ppt，数字通信原理=img）：
python 计算机图形学/scripts/ppt_v2_deploy.py --kb "D:\AAA_Courses\数字通信原理" \
    --stage "D:\AAA_Courses\实验对比\数通_ch02_stage" --dst-sub img \
    --pair "ch2-2=ch02-2_信号与系统的时域分析.md" --pair "ch2-3=ch02-3_信号的频域分析.md" --apply
```

**元素类型必须**全量**映射，漏一种就是静默丢内容**（本项目已实际踩到：第五讲丢了 11 个图表 + 2 段代码 + 3 条边注）：

| content_list 元素 | 处理 |
|---|---|
| `text` + `text_level ∈ {1,2}` | 标题。按 bbox 行高分级：`≥0.75 × 本页最大标题高` → `##`，否则 `###` |
| `text` 其余 | 普通段落 |
| `equation` | 原文输出（自带 LaTeX） |
| `image` | `![](.memoria/images/<basename>)` + `image_caption` / `image_footnote` |
| `table` | `table_body` → `convert_tables.table_to_md`；转失败则退化为表格截图 |
| `list` | `list_items` → `- ` 列表 |
| **`chart`** | **图表→图片**（`img_path`）。MinerU 附带的 `content` 是它自建的数据表，多为 `—`/`~1` 占位空值，**不要写入正文** |
| **`code`** | `code_body` **原样**输出（已是围栏块）；有 `code_caption` 先出图题 |
| **`aside_text`** | 边栏注（图片出处 / 页码引用）→ `> 引用块` |
| `header` / `footer` / `page_number` | **剔除** |

其它要点：
- **右上角板块标签降级**：`bbox[0] > 0.72 × 页宽` 且 `bbox[3] < 0.20 × 页高` 的 `text_level=2` 是版式元素，不作标题。
- 连续同名标题**合并**，避免 sidecar 锚点非唯一。
- **PPT 主题的项目符号字形**（Wingdings 的 `Ø` / `ü`）会被 MinerU 当成正文首字符写进标题与段落
  （数通课件中 27 处）→ 在 `norm()` 里按「行首 + 后随空白」剔除，避免误伤正常单词。
- 分段 **31 页/段**；`-b hybrid-engine -m txt --effort high`。
- 图片目录作为输入时 MinerU **每页一个文档**：必须收集**全部** `content_list.json` 再合并，
  只取最后一个会把 68 页缩成 4 页。
- **重建 md 会丢掉手工加的 `[[wikilink]]`**：替换前先 diff 出原 md 的 `[[...]]` 集合，替换后按原位置补回。

---

## 5. 路线 D：教材知识图谱施工（KP sidecar + 跨章链接 + 字体样式）

### 5.1 先盘点，再定清单（**先清单后落笔**）

1. 体检：标题结构 / 既有 sidecar / 失效 KP。分类计数：节 `N.M`、小节 `N.M.K`、列表项 `N.`、
   细节项 `(N)`、元章节（小结 / 注释 / 建议阅读 / 习题 / 参考文献 / 前言 / 目录 / 教学建议）。
2. **KP 只取「节」与「小节」标题**；列表项 / 细节项 / 元章节不建 KP。
3. **标题层级还原**（PDF 转换会把所有层级压平成同一个 `##`）：
   `#` 章 ／ `##` 节 ／ `###` 小节 ／ `####` 列表项 ／ `#####` 细节项。
   文件名可反推章名（`06_第6章_面向对象分析.md` → 章名 `面向对象分析`），用于把被压平的章标题还原为 `#`。
4. **KP id 规范**：英文 kebab-case、全库唯一、≤ 40 字符；标准缩写直接用（`uml` `cmmi` `wbs` `pert`）。
   **`name` 必须含编号，且与正文标题逐字一致**（如 `1.1.1 软件的概念及特性`）——这正是目录能精确匹配的基础。

### 5.2 range 锚点不变量（旧 sidecar 失效的两大病根）

- `start.snippet` = 标题行原文（含 `## ` 前缀）。
- `end.snippet` 取**「首次出现行号 ≥ 起始行号」的最后一个非空正文行**；
  普通「取最后一行」会在句子重复时落到起始行之前 → 解析器报 **`end_before_start`**。
- `end.snippet` **不得为空行**（旧 sidecar 有 9 个 KP 的 end 是空串 → 全部失效）。
- **行数不变量**：施工全过程只改行内内容与标题 `#` 数，**不增删行**（有 KP 的文件必须行数不变，否则锚点整体偏移）。
- **空正文的节级标题也建 KP**：range 退化为标题行本身（start=end），这样节 → 子节之间才会被系统生成
  `contain` 边。

### 5.3 跨章链接（图谱的边）

- 先把全书 KP 名（去编号后的术语）建成总表，再把每个 KP 正文里**首次出现**的其它 KP 名
  标注为 `[[kp-id|原术语]]` —— **显示文字一字不改**，只加链接标记。
- 过滤：目标术语同章 **≥3 字**、跨章 **≥5 字**；跨章每个 KP **≤3 条**；排除自身与自名子串；
  排除图片 / 公式 / 代码块 / 已有链接**占位区间**（否则会切断链接）。
- **不用 `#extend`**：主预览不拆分 `#` 后缀，写了会渲染成断链。
- **`contain` 边禁止手标**：由系统按标题层级自动生成。

### 5.4 字体样式（`docs/format.md` / `preview-formats` 白名单内）

| 语义 | 写法 |
|---|---|
| 术语首次出现 / 定义主体 | `**加粗**` |
| 结论 / 要点 | `[[\h\|…]]`（黄底） |
| 易错点 / 风险 / 警示 | `[[\h:red\|…]]` |
| 书名 / 标准号 | `[[\u\|《软件工程术语》]]`（下划线） |
| 页码等弱化信息 | `[[\c:gray\|379]]` |

- **样式与链接不得重叠**：`[[\h|…]]` 内部若有 `[[id|…]]`，会被行内首个 `]]` 提前收尾 → 断行。
  实现时对每个候选区间做「是否落在链接 / 图片 / 公式 / 代码保护区间内」判定，重叠就换下一个位置。
- 命令内部**不嵌套字样式命令**；要叠加用 Markdown：`[[\h:green|**加粗**]]`。
- 逐级保守：宁可少加，也不要加错（曾把 `**软件的一种公认的传统**定义为` 误加粗）。

### 5.5 自检（必做）

- 锚点：`start/end` snippet 能精确匹配、`line_hint` 与正文一致、`end` 非空、无 `end_before_start`。
- `name` 能在正文找到对应标题（`## ` / `### ` + name）。
- 所有 `[[id]]` 目标都在 KP 总表中（0 虚链）。
- 字样式命令在白名单内、无内部嵌套。
- **行数不变量**（有 KP 的文件与施工前逐行比对）。
- 校验脚本样例：`实验对比/sg_build.py`（施工）、`实验对比/sg_check.py`（自检）。

### 5.6 按章分批

先做**一章样板**交用户验收样式与链接口径，再铺开全书；逐章报告数量 + 自检结果。

---

## 6. 路线 E：目录转可点跳转

1. **条目 → 嵌套列表**：部分 / 附录 / 前言 → 顶层；第 N 章 → 缩进 2；`N.M` 节 → 缩进 4；
   `N.M.K` 小节 → 缩进 6（`- ` 标记下 2 空格即合法嵌套）。
2. **跨行折断的条目要合并**：PDF 常把 `4.2.2 结构化设计与结构化分析` 与 `的关系 …… 72` 拆成两行；
   中文直接相接、两侧都是 ASCII 字母数字时补一个空格。**注意**：不能把「参考文献 382」这类
   真实条目误当续行 —— 需为该类词（参考文献 / 索引 / 后记 / 致谢）单列词表。
3. **页码弱化**：行尾页码 → `[[\c:gray|379]]`。
4. **可跳转**：把条目的标题部分包成 `[[kp-id|原显示文字]]`（显示文字不变）。
   - 节 / 小节条目：按「编号 + 标题」归一化（去空白、全半角统一）后与 KP `name` 精确匹配。
   - 章 / 部分条目：本身不是 KP，跳到该章第一节（最近的可跳点）。
   - 前言 / 教学建议 / 习题 / 附录 / 参考文献无对应 KP → 保持纯文本。
5. `00` 这类文件 `knowledge_points` 为空，**行数可变**（无锚点）；其它有 KP 的文件行数不变量仍适用。

---

## 7. Memoria 图片路径规范（`docs/format.md` §4.4）

- 图片统一放**知识库根** `.memoria/images/`（隐藏目录，不入文档扫描）。
- 引用一律写**无前缀 KB 根路径**：`![alt](.memoria/images/xxx.jpg)` —— 与 md 所在子目录深度**无关**。
- **禁止** `../`（判路径逃逸 → 404）与 `./.memoria/...`；`./` 仅兼容「md 同目录」旧写法。
- 路径含空格 / 中文用尖括号：`![alt](<.memoria/images/屏幕截图 2026.png>)`。
- 图片块须**独立行**、前后空行分隔；alt 渲染为图下 caption（可留空）。
- 全局自查：扫描所有 md，引用不得含 `..`（`实验对比/scan_paths.py`、`scan_all_refs.py`）。

---

## 8. 输出验收清单

- [ ] 图片引用数与 `.memoria/images` 实存一致、**缺失 0**
- [ ] 无 `<table>` / `<details>` / `<!--` 等 HTML 或注释残留；无 `<|…|>` token 泄漏
- [ ] 表格为标准管道表（表头 + `|---|` 分隔行）
- [ ] 图片引用无 `../`、无 `.memoria` 前缀错误
- [ ] 每段 / 每批有 `.done`，可断点续跑
- [ ] 抽查公式 LaTeX 无 pipeline 式错乱（数字被误认、算子丢失）
- [ ] 章节边界与目录 / 书名一致
- [ ] （有 KP 时）锚点自检 0 错误、0 虚链、行数不变
- [ ] 交付前提示用户在 Memoria 执行「构建」「检查」

---

## 9. 踩坑速查

| 现象 | 解法 |
|---|---|
| 脚本顶层被重复执行 | 加 `if __name__ == "__main__":` |
| 控制台中文 `UnicodeEncodeError(cp1252)` | `sys.stdout.reconfigure(encoding="utf-8")`；复杂命令落 `.py` 文件而非 `python -c` |
| 整段 Timed out / 连接失败 / 挂死 | 改 20 页（或 10 页）小段重跑；坏页定位后单独绕开 |
| VLM `[3,1,1] vs [0,1]` 张量错 | 该页重试 vlm 一次 → 仍失败用 `pipeline -m ocr` 兜底 |
| 合并 / 拆分找不到章 | 先探针标题形态（`scan_chapters.py` / `scan_titles.py`），再配正则 |
| 图片 404 | 检查引用是否含 `..` 或 `./.memoria`；确认文件在 KB 根 `.memoria/images` |
| **重建后内容变少（图表 / 代码 / 边注消失）** | 重建器漏了 `chart` / `code` / `aside_text` / `text_level=1` 分支 → 静默丢弃。**必须逐类型打印统计并与 content_list 的元素直方图对账** |
| **图片落位后整批「文件不存在」** | **机制已确证**：`.memoria/images/registry.json` 的 `refs` 键 = Memoria 的「已知图片清单」，构建/检查会**删除清单外的图片文件**，并在该次运行末尾按当前 md 引用**重写清单（收编）**。所以脚本直接写进 `.memoria/images/` 的图，在下次构建前都属于「未收编」→ 必被清。实测吻合：数通某次缺的 433 张 **100% 不在清单内**，清单内的全部存活。对策见下方「图片为什么会消失」 |
| 按 sha256 恢复图片全部 `HASH-MISMATCH` | `.memoria/images/` 文件名是 **MinerU 生成的 64 位十六进制 ID，不是内容哈希**。**禁止**按 sha256 反查 / 校验，恢复一律**按文件名精确匹配** |
| 整页图片输入后页数严重缩水（68 → 4） | 图片目录会被 MinerU 当作**每页一个文档**；必须收集全部 `content_list.json` 再合并 |
| 替换重建 md 后丢掉了手工链接 | 重建会丢掉 `[[wikilink]]`：替换前先 diff 出 `[[...]]` 集合，替换后按原位置补回 |
| 标题被还原成 `9 .1 xxx` | 给编号补空格的正则发生**回溯**（分组从 `9.1` 退到 `9`）。用 `^(\d+(?:\.\d+)*)([^\s\d.])` 并在替换串里补空格 |
| `9.1.1程序设计语言的性能` 没建成 KP | 编号后**缺空格**被判成列表项。分类正则须容忍 `\s*`；还原时补一个空格 |
| sidecar 报 `kp_range_relocate_failed (end_before_start)` | `end.snippet` 取了句子重复出现处的首个位置 → 落到起始行之前。改为「首次出现行号 ≥ 起始行的末行」 |
| **幻灯片 KP 报 `end_before_start`（「目录 / 大纲」类）** | 课件里议程页会**反复重现**，标题与正文行在更早处已出现 → 任何候选 `end` 都解析到起始行之前。这种标题**不建 KP**（首次出现的那张已建）；用 `body[-1]` 兜底只会制造坏锚点 |
| sidecar 报 `kp_range_relocate_failed (start/end_snippet_not_found)` | snippet 被截断或含多余空格 / `<details>` 包裹 → 必须取正文**整行原文** |
| 旧 sidecar 大量失效 | 检查是否 `end.snippet` 为空串、`name` 与标题不一致（应含编号）、`id` 用了中文（应英文 slug） |
| 字样式命令没渲染 / 断行 | `[[\h|…]]` 内部混入了链接，`]]` 提前收尾；命令内**不得嵌套**样式命令，叠加改用 Markdown |
| 目录条目点击不跳转 | 条目文字必须与 KP `name`（**含编号**）归一化后完全一致；章 / 部分本身不是 KP，需指到该章第一节 |

### 图片为什么会消失（已确证，务必按顺序操作）

Memoria 以 `.memoria/images/registry.json` 的 `refs` 键作为**已知图片清单**：

1. 构建 / 检查时，**删除清单外的图片文件**（清单内的绝不会被动）；
2. 该次运行末尾，按当前所有 md 的图片引用**重写清单**（把新引用的名字「收编」）。

推论：**我们脚本直接写进 `.memoria/images/` 的图，在「收编」之前处于危险期，下一次构建必被清。**

正确顺序（三步，缺一不可）：

```
① 先在 Memoria 里跑一次「构建」   → 它把这批图的名字收编进 registry.json（顺带清掉旧的危险图，无所谓）
② python 实验对比/restore_local_imgs.py --apply   → 从库外权威副本秒级补回
③ 之后再构建/检查 → 图片不再丢（名字已在清单里）
```

`restore_local_imgs.py` 会顺带报告**「不在 registry 会被下次构建清掉 = N」**，据此可提前发现风险库。
库外权威副本位置：`实验对比/<kb>_hybrid_full/**/images`、`实验对比/<kb>_ppt_stage/**/images`、`实验对比/ppt3_v2/images`。

---

## 10. 脚本索引

| 脚本 | 用途 |
|---|---|
| `getpages.py` | 取 PDF 页数（`pypdfium2`） |
| `run_book_segments.py` / `run_os_all.py` | 扫描版 PDF 分段断点续跑 |
| `merge_segments.py` | 分段合并为整本 |
| `build_book.py` | 按章拆分 + 表格转换 + 图片落位 + 引用改写 |
| `bind_captions.py` | 图题绑定到图片 alt |
| `verify_deploy.py` | 落位后引用校验 |
| `convert_tables.py` | `<table>` → 管道表（`table_to_md`） |
| `prepare_ppt.py` / `run_ppt.py` / `merge_ppt.py` | 整页图片 / PPT 截图路线 |
| `计算机图形学/scripts/ppt_v2_run.py` | **路线 C**：分段跑 + `content_list` 重建 |
| `计算机图形学/scripts/ppt_v2_deploy.py` | **路线 C**：落位 + sidecar 生成 + 自检 |
| `计算机图形学/scripts/jc_sidecar.py` | 按章生成 / 重锚 sidecar |
| `实验对比/sg_build.py` | **路线 D**：标题层级还原 + KP sidecar + 链接 + 样式 |
| `实验对比/sg_check.py` | **路线 D**：锚点 / 链接 / 样式 / 行数不变量自检 |
| `实验对比/sg_toc.py` + `sg_toc_link.py` | **路线 E**：目录转嵌套列表 + 可点跳转 |
| `实验对比/scan_all_refs.py` / `scan_paths.py` | 全库引用完整性与路径合规巡检 |
| `实验对比/restore_local_imgs.py` | **图片找回**：按文件名从库内副本（暂存 / 备份 / 其它库）批量补回缺失图；先扫描后 `--apply` |
