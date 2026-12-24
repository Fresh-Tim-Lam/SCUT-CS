---
name: yuketang-course-fetch
description: Fetch Yuketang (雨课堂) slides, recordings and quiz questions; transcribe audio with FunASR. Use for yuketang 课件/PPT/录音下载, PPT 题目/弹幕抽取, or exam syllabus summary from a recording. Do not use for non-yuketang resources.
---

# 雨课堂课程资源获取（Yuketang Course Fetch）

抓取雨课堂（长江雨课堂 `changjiang.yuketang.cn`）课堂回放的 **PPT 缩略图、课堂录音、PPT 题目**，并用 FunASR 转写录音。

## 0. 前置：登录态与页面入口

- 登录态只在用户自己的 Edge 里：**不要**用 Playwright 开新 profile（会丢登录）；也不要用 shell 启动 msedge 子进程（对话结束会被 Trae 杀）。让用户在已登录 Edge 上操作，或用 `Start-Process msedge.exe <url>` 复用现有实例。
- 回放 URL：`https://changjiang.yuketang.cn/v2/web/student-lesson-report/{classroom_id}/{courseware_id}/{activity_id}`
- 课节列表 API：`/v2/api/web/logs/learn/{classroom_id}?actype=14&page=0&offset=20&sort=-1`；每节课有 `courseware_id` + `activity_id`。
- 页面结构：桌面壳 + 内嵌 `<iframe>`（移动端总览 `/m/v2/lesson/student/{courseware_id}/overview?role=5&act_id={activity_id}`），缩略图/音频都在 iframe DOM 里。

## 1. 抓 PPT 缩略图（全部幻灯片）

1. 打开回放页，等 iframe 加载完。
2. 在 Console（或地址栏 `javascript:`）对每节课切 iframe：
   ```js
   Array.from(document.querySelectorAll('img'))
     .filter(i => /common_uploads|\/slide\//.test(i.src))
     .map(i => i.src)
   ```
   逐课收集（桌面端可循环切 iframe `src`，或用移动端 overview 页 `#lesson-iframe` 切课），POST 到本地 `http://127.0.0.1:8765/save`（`ykt_receiver.py`）。
3. 图片 URL 带 `auth_key` 签名，`requests.get(url)` 可直接下，**不需要 cookie**；顺序即播放顺序，命名 `P001.jpg`...
4. 注意：不同课可能用另一个 CDN `changjiang-private-qn.yuketang.cn/slide/...`，过滤要兼容；漏图为 0 时换宽松过滤重扫。
5. 产物：`<KB>/yuketang_ppt_images/<课堂名>/Pxxx.jpg`。

## 2. 抓课堂录音（整堂课一个 mp3）

每个课堂播放器在 iframe 里只有一个 `<audio data-is-player data-liveid="..." src="https://yangtse-pri-bs2.aliyuncs.com/transform-audio/....mp3?sign...">`；缩略图上的悬浮播放键只是 seek 到这个音频。

**可靠办法（绕开 DevTools 键盘/CUA 不稳）**：

1. Edge 菜单：`...` → 更多工具 → 将页面另存为 → 保存类型「网页，全部」。
2. 保存后的 `_files/<courseware_id>.html` 里搜 `<audio` / `transform-audio`，`html.unescape` 后取 `src`。
3. `requests.get(src, stream=True)` 直接下（签名 OSS，无需 cookie；带 `Referer: https://changjiang.yuketang.cn/` 更稳）。
4. 产物：`<KB>/yuketang_recordings/<课堂名>_<日期>.mp3`。

菜单/对话框可走 Computer Use（UIA `click`/`set_value`/`perform_action invoke`）；CU 键盘事件常送不进 DevTools，不要死磕 console 输入。

## 3. OCR + 抽题目/热身弹幕

- 工具：`rapidocr_onnxruntime`（CPU）。全量 819 张时**必须**给每进程 onnxruntime 限 1 线程（复制 `config.yaml` 把 `intra_op_num_threads`/`inter_op_num_threads` 改成 `1`，`RapidOCR(config_path=...)`），24 workers + 缩到 960 宽，约 1.7–2.7s/张。
- 课前热身弹幕：通常位于每堂课开头 `P001`~`P003`（标题「课前热身弹幕 / 热身弹幕 / 弹幕」）；先扫前 2 张，无命中的课补扫 P003–P010。
- 抽题：OCR 结果按 `y` 聚类成行（tol≈0.022*maxy），同行按 `x` 排序；相邻项 `x` 间距 > 0.13*maxx 分成不同栏；行尾无句末标点且与下一行同起点则合并续行；取含 `？/?` 的片段，过滤校徽/日期/页码，剔除纯 `?`。标题行不并入题干。
- 产物示例：`<KB>/PPT题目汇总.md`、`<KB>/课前热身弹幕汇总.md`；抽取脚本参考 `实验对比/ykt_extract_questions.py`、`实验对比/ykt_ocr_all.py`。

## 4. 录音转文字（FunASR，GPU 推荐）

依赖：`pip install funasr modelscope soundfile imageio-ffmpeg`（无 ffmpeg 时用 `imageio_ffmpeg.get_ffmpeg_exe()`）。

```bash
python -c "import subprocess,imageio_ffmpeg as f; subprocess.run([f.get_ffmpeg_exe(),'-y','-i','in.mp3','-ac','1','-ar','16000','out.wav'])"
```

```python
from funasr import AutoModel
import soundfile as sf
model = AutoModel(model="paraformer-zh", vad_model="fsmn-vad", punc_model="ct-punc",
                  device="cuda:0", disable_update=True)
wav, sr = sf.read("out.wav", dtype="float32")
# 分块 300s 喂入，逐块落盘便于断点续跑
res = model.generate(input=wav[i:i+300*16000], batch_size_s=300)
print(res[0]["text"])
```

参考脚本：`实验对比/ykt_transcribe.py`（分 300s 块、每块写 jsonl、总文本写 txt；输出 `<KB>/yuketang_recordings/<名>_transcript.txt`）。

## 5. 考纲整理

转写完成后先 grep 关键词：`考纲|大纲|考试|期末|重点|考点|题型|分值|闭卷|开卷|复习|平时分|占比`。
- 有命中：按「考核方式 / 考试范围 / 题型分值 / 复习重点」四栏整理，并附引用原句+时间段（分块时间 = `index*300` 秒）。
- 没命中：明确告诉用户「录音里没有考纲/考试安排相关内容」，不要编造。

## 6. 本仓库落盘约定

- KB 目录：`D:\AAA_Courses\计算机网路\`（注意原仓库拼写是「网路」；不要新建「计算机网络」）。
- 新抓资源：`yuketang_ppt_images/<课堂名>/`、`yuketang_recordings/`、`PPT题目汇总.md`、`课前热身弹幕汇总.md`。
- 脚本与中间产物放 `D:\AAA_Courses\实验对比\`（`ykt_*.py`、`ykt_ocr_all.json` 等）。
- 大文件（mp3/pptx 等）走 git-lfs；不写 `.memoria/manifest.yaml|pending.yaml|build/**`。
