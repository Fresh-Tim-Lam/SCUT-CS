#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一次性脚本：为「漏桶算法 / 令牌桶算法」建 cards.json，并登记进复习进度。

做什么（按顺序）
  1. 读 .memoria/agent/review/cards.json（不存在则新建；已存在则**只追加缺失的 card_id**，绝不覆盖已有卡）
  2. 写入 7 张候选卡：3 张漏桶（leaky-bucket）+ 3 张令牌桶（token-bucket）+ 1 张辨析
  3. 导入 .memoria/agent/fsrs.py，对每张卡执行 op_init（due 由 fsrs.py 落，不由人推算）
  4. 打印 JSON 摘要，并用 op_due 列出当前到期卡

可选：--grade <card_id>=<1..4> 可重复，用于后续评分（Again=1 / Hard=2 / Good=3 / Easy=4）

安全性：不改正文、不改 sidecar、不联网；只在 .memoria/agent/review/ 下写两个 JSON。
运行：在面板点「运行」；或 python .memoria/agent/scratch/init_review_cards.py
默认评审日期取自本次会话的本机时钟（2026-10-07），可用 --date 覆盖。
"""

from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import os
import tempfile
from pathlib import Path

DEFAULT_DATE = "2026-10-07"

SRC = "教材/05_第5章.md"

NEW_CARDS = [
    {
        "card_id": "leaky-bucket",
        "kp_id": "leaky-bucket",
        "file": SRC,
        "type": "basic",
        "front": "漏桶算法（5.6.2 区分服务的整形器）：桶里装的是什么？以什么速率出？满了怎么办？",
        "back": "桶 = 绑定在网络接口上的存储空间，里面装的是**数据分组**（不是令牌）；以一个恒定的速率 R 从网络接口输出数据分组到网络；桶有一个容量 C，满了则溢 —— 新产生的分组被丢弃。出处：教材/05_第5章.md:5150、:5152",
    },
    {
        "card_id": "leaky-bucket#1",
        "kp_id": "leaky-bucket",
        "file": SRC,
        "type": "cloze",
        "front": "漏桶有一个容量 {{c1::C}}，且以一个 {{c2::恒定的速率 R}} 从网络接口输出数据分组到网络；如果桶满了，新产生的分组 {{c3::被丢弃（满则溢）}}。",
        "back": "同卡面。出处：教材/05_第5章.md:5150、:5152",
    },
    {
        "card_id": "leaky-bucket#2",
        "kp_id": "leaky-bucket",
        "file": SRC,
        "type": "basic",
        "front": "漏桶明明能限流，为什么还说它「无法处理突发流」？代价是什么？",
        "back": "出网速率被恒定速率 R 锁死（教材原话：总是不紧不慢地推送流），突发部分只能在桶里暂存、桶满即丢 ⇒ 削平峰值的同时牺牲突发，超过漏桶容量的分组被丢弃。出处：教材/05_第5章.md:5159",
    },
    {
        "card_id": "token-bucket",
        "kp_id": "token-bucket",
        "file": SRC,
        "type": "basic",
        "front": "令牌桶里装的是什么？桶满时丢弃的是什么？（与漏桶的关键区别）",
        "back": "装的是**令牌**（不是分组）；以一个恒定速率产生令牌，**桶满时丢弃新生成的令牌**；分组只有取得令牌才能发送相应量的数据分组。出处：教材/05_第5章.md:5163",
    },
    {
        "card_id": "token-bucket#1",
        "kp_id": "token-bucket",
        "file": SRC,
        "type": "basic",
        "front": "令牌桶能突发到什么程度？突发时间 S 的公式，以及 S 与 C、T、R 的关系？",
        "back": "C + T·S = R·S ⇒ S = C /(R − T)（R > T）。S 与令牌桶容量 C 成正比（C 越大突发时间越长）；R 越大 S 越短；若 R < T，分组总能获得发送权、可一直累积令牌。出处：教材/05_第5章.md:5167-5177",
    },
    {
        "card_id": "token-bucket#2",
        "kp_id": "token-bucket",
        "file": SRC,
        "type": "basic",
        "front": "为什么要「令牌桶后接一个漏桶」？两者的速率关系是怎样的？",
        "back": "令牌桶允许一定突发，但桶大时突发量大会冲击网络；后接漏桶用来削平峰值，**代价是要花更多时间推送分组**。通常**漏桶的速率远高于令牌桶的输出速率**，用于限流峰值。出处：教材/05_第5章.md:5179",
    },
    {
        "card_id": "leaky-bucket#3",
        "kp_id": "leaky-bucket",
        "file": SRC,
        "type": "reverse",
        "front": "桶里装的是令牌、允许一定量突发的流量整形算法 —— 指哪个算法？",
        "back": "令牌桶算法。（对照：漏桶的桶装数据分组、以恒定速率 R 输出、满则溢）出处：教材/05_第5章.md:5150/5152/5163",
    },
]


def find_kb() -> Path:
    """脚本位于 <KB>/.memoria/agent/scratch/ ⇒ 往上找含 .memoria/agent/fsrs.py 的目录。"""
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        if (parent / ".memoria" / "agent" / "fsrs.py").is_file():
            return parent
    raise SystemExit("找不到知识库根（未发现 .memoria/agent/fsrs.py）")


def load_fsrs(kb: Path):
    """按路径导入 fsrs.py，避免依赖 sys.path / CWD。"""
    fsrs_py = kb / ".memoria" / "agent" / "fsrs.py"
    spec = importlib.util.spec_from_file_location("memoria_fsrs", fsrs_py)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def atomic_write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def upsert_cards(kb: Path, now_iso: str):
    """只追加缺失的 card_id；返回 (cards.json 路径, 新增的 card_id 列表, 跳过的 card_id 列表)。"""
    path = kb / ".memoria" / "agent" / "review" / "cards.json"
    if path.is_file():
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, dict):
            raise SystemExit("cards.json 顶层不是对象，已中止（请人工检查）")
    else:
        data = {"schema_version": 1, "updated_at": now_iso, "cards": []}

    cards = data.get("cards")
    if not isinstance(cards, list):
        cards = []

    existing_ids = {
        item.get("card_id") for item in cards if isinstance(item, dict)
    }
    added, skipped = [], []
    for card in NEW_CARDS:
        if card["card_id"] in existing_ids:
            skipped.append(card["card_id"])
            continue
        entry = dict(card)
        entry["source"] = "agent"
        entry["created_at"] = now_iso
        cards.append(entry)
        added.append(card["card_id"])

    data["schema_version"] = 1
    data["updated_at"] = now_iso
    data["cards"] = cards
    atomic_write_json(path, data)
    return path, added, skipped


def parse_grades(items):
    out = []
    for raw in items:
        if "=" not in raw:
            raise SystemExit(f"--grade 参数格式应为 card_id=1..4，收到：{raw}")
        card_id, value = raw.rsplit("=", 1)
        try:
            grade = int(value)
        except ValueError:
            raise SystemExit(f"--grade 的分数不是整数：{raw}")
        if grade not in (1, 2, 3, 4):
            raise SystemExit(f"--grade 的分数必须是 1..4：{raw}")
        out.append((card_id.strip(), grade))
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="建卡 + init（可选 grade）")
    parser.add_argument("--date", default=DEFAULT_DATE,
                        help=f"评审日期 YYYY-MM-DD（默认 {DEFAULT_DATE}，取自会话本机时钟）")
    parser.add_argument("--grade", action="append", default=[], metavar="CARD=1..4",
                        help="评分（Again=1 Hard=2 Good=3 Easy=4），可重复")
    args = parser.parse_args()

    try:
        review_date = dt.date.fromisoformat(args.date)
    except ValueError:
        raise SystemExit(f"--date 不是合法日期：{args.date}")

    kb = find_kb()
    fsrs = load_fsrs(kb)
    now_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    cards_path, added, skipped = upsert_cards(kb, now_iso)

    init_results = []
    for card in NEW_CARDS:
        init_results.append(fsrs.op_init(str(kb), card["card_id"], review_date))

    grade_results = []
    for card_id, grade in parse_grades(args.grade):
        grade_results.append(fsrs.op_grade(str(kb), card_id, grade, review_date))

    due = fsrs.op_due(str(kb), review_date)

    summary = {
        "kb": str(kb),
        "review_date": review_date.isoformat(),
        "cards_json": str(cards_path),
        "cards_added": added,
        "cards_skipped": skipped,
        "progress_json": str(kb / ".memoria" / "agent" / "review" / "progress.json"),
        "init": init_results,
        "grade": grade_results,
        "due": due,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print()
    print(f"[OK] cards.json 新增 {len(added)} 张、跳过 {len(skipped)} 张；"
          f"init 完成 {len(init_results)} 张；当前到期 {due.get('count')} 张。")
    if not grade_results:
        print("下一步：把本次自评分数用 --grade <card_id>=<1..4> 再跑一次，即可写入 progress.json。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
