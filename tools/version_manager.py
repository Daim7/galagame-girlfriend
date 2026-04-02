#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
galgame-girlfriend-skill — 女友 Skill 版本管理
为 girlfriends/<slug>/ 下的 meta.json 维护 semver 与更新记录字段。
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GIRLFRIENDS_DIR = ROOT / "girlfriends"

SEMVER_RE = re.compile(r"^(?P<major>0|[1-9]\d*)\.(?P<minor>0|[1-9]\d*)\.(?P<patch>0|[1-9]\d*)$")


def parse_semver(s: str) -> tuple[int, int, int]:
    m = SEMVER_RE.match(s.strip())
    if not m:
        raise ValueError(f"非法版本号: {s!r}（需要 major.minor.patch）")
    return int(m["major"]), int(m["minor"]), int(m["patch"])


def bump(ver: str, part: str) -> str:
    major, minor, patch = parse_semver(ver)
    if part == "major":
        major += 1
        minor = 0
        patch = 0
    elif part == "minor":
        minor += 1
        patch = 0
    elif part == "patch":
        patch += 1
    else:
        raise ValueError(part)
    return f"{major}.{minor}.{patch}"


def load_meta(path: Path) -> dict:
    if not path.is_file():
        raise FileNotFoundError(f"找不到 meta.json: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def save_meta(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="女友 Skill meta.json 版本管理")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_get = sub.add_parser("get", help="读取当前版本")
    p_get.add_argument("slug", help="girlfriends/ 下子目录名")

    p_set = sub.add_parser("set", help="设置版本（完整 semver）")
    p_set.add_argument("slug")
    p_set.add_argument("version", help="例如 1.2.0")

    p_bump = sub.add_parser("bump", help="递增 major / minor / patch")
    p_bump.add_argument("slug")
    p_bump.add_argument("part", choices=["major", "minor", "patch"])

    p_note = sub.add_parser("note", help="追加一条更新说明到 change_log")
    p_note.add_argument("slug")
    p_note.add_argument("message", help="更新说明（女友 Skill 变更记录）")

    args = parser.parse_args(argv)
    meta_path = GIRLFRIENDS_DIR / args.slug / "meta.json"
    now = datetime.now(timezone.utc).isoformat()

    if args.cmd == "get":
        meta = load_meta(meta_path)
        print(meta.get("version", "0.0.0"))
        return 0

    meta = load_meta(meta_path)

    if args.cmd == "set":
        parse_semver(args.version)
        meta["version"] = args.version
        meta["updated_at"] = now
        save_meta(meta_path, meta)
        print(f"女友 [{args.slug}] 版本已设为 {args.version}")
        return 0

    if args.cmd == "bump":
        current = str(meta.get("version", "0.0.0"))
        new_ver = bump(current, args.part)
        meta["version"] = new_ver
        meta["updated_at"] = now
        changelog = meta.get("change_log")
        if not isinstance(changelog, list):
            changelog = []
        changelog.append({"at": now, "version": new_ver, "note": f"bump {args.part}"})
        meta["change_log"] = changelog
        save_meta(meta_path, meta)
        print(f"女友 [{args.slug}] {current} → {new_ver}")
        return 0

    if args.cmd == "note":
        meta["updated_at"] = now
        changelog = meta.get("change_log")
        if not isinstance(changelog, list):
            changelog = []
        ver = str(meta.get("version", "0.0.0"))
        changelog.append({"at": now, "version": ver, "note": args.message})
        meta["change_log"] = changelog
        save_meta(meta_path, meta)
        print(f"已记录女友 [{args.slug}] 更新说明（版本 {ver}）")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
