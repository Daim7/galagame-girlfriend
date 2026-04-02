#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
galgame-girlfriend-skill — 女友 Skill 写入工具
将 persona / dialogue / meta 写入 girlfriends/<slug>/ 目录。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GIRLFRIENDS_DIR = ROOT / "girlfriends"


def slugify(name: str) -> str:
    """ASCII slug; 中文名会 fallback 为 gf_<hash 短码> 或用户指定 slug。"""
    s = name.strip().lower()
    ascii_part = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    if ascii_part:
        return ascii_part[:64]
    # 非 ASCII：用稳定短码
    h = abs(hash(name)) % (16**8)
    return f"gf_{h:08x}"


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def write_text(path: Path, content: str) -> None:
    path.write_text(content.strip() + "\n", encoding="utf-8")


def write_meta(path: Path, meta: dict) -> None:
    meta = dict(meta)
    meta.setdefault("schema_version", 1)
    meta.setdefault("updated_at", datetime.now(timezone.utc).isoformat())
    path.write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def build_banner(slug: str, display_name: str) -> str:
    return (
        f"<!-- 女友 Skill 片段 | slug={slug} | 显示名={display_name} | "
        f"工具: tools/skill_writer.py -->\n"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="写入女友 persona / dialogue / meta 到 girlfriends/ 目录",
    )
    parser.add_argument("--name", required=True, help="角色显示名（中文可）")
    parser.add_argument("--slug", default="", help="目录名（默认由 name 生成）")
    parser.add_argument("--persona-file", type=Path, help="persona.md 源文件路径")
    parser.add_argument("--dialogue-file", type=Path, help="dialogue.md 源文件路径")
    parser.add_argument("--meta-file", type=Path, help="meta.json 源文件路径")
    parser.add_argument(
        "--persona-stdin",
        action="store_true",
        help="从 stdin 读取 persona 正文（与 --persona-file 二选一）",
    )
    parser.add_argument(
        "--dialogue-stdin",
        action="store_true",
        help="从 stdin 读取 dialogue 正文",
    )
    parser.add_argument("--dry-run", action="store_true", help="只打印目标路径，不写盘")
    args = parser.parse_args(argv)

    slug = args.slug.strip() or slugify(args.name)
    target = GIRLFRIENDS_DIR / slug

    persona_text = ""
    dialogue_text = ""
    meta_obj: dict | None = None

    if args.persona_file:
        persona_text = args.persona_file.read_text(encoding="utf-8")
    elif args.persona_stdin:
        persona_text = sys.stdin.read()

    if args.dialogue_file:
        dialogue_text = args.dialogue_file.read_text(encoding="utf-8")
    elif args.dialogue_stdin:
        dialogue_text = sys.stdin.read()

    if args.meta_file:
        meta_obj = json.loads(args.meta_file.read_text(encoding="utf-8"))

    if args.dry_run:
        print(f"[dry-run] 目标目录: {target}")
        print(f"  persona.md: {bool(persona_text)}")
        print(f"  dialogue.md: {bool(dialogue_text)}")
        print(f"  meta.json: {meta_obj is not None}")
        return 0

    if not any([persona_text, dialogue_text, meta_obj is not None]):
        parser.error("至少提供 --persona-file / --dialogue-file / --meta-file 之一")

    ensure_dir(target)

    if persona_text:
        write_text(
            target / "persona.md",
            build_banner(slug, args.name) + persona_text,
        )
    if dialogue_text:
        write_text(
            target / "dialogue.md",
            build_banner(slug, args.name) + dialogue_text,
        )
    if meta_obj is not None:
        meta_obj.setdefault("name", args.name)
        meta_obj.setdefault("slug", slug)
        write_meta(target / "meta.json", meta_obj)

    print(f"已写入女友 Skill：{target}")
    print("提示：可将该目录作为 Skill 资源引用，或在对话中 @ 对应 persona / dialogue 文件。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
