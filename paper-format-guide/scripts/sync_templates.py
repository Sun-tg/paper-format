#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""同步项目根目录模板到 Skill 资源目录，或检查两者是否一致。"""
import argparse
import filecmp
import shutil
import sys
from pathlib import Path

TEMPLATES = [
    '实验报告格式模板（精简版）.docx',
    '毕业论文格式模板（精简版）.docx',
]


def sha256(path: Path) -> str:
    import hashlib
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    skill_root = Path(__file__).resolve().parents[1]
    default_source = skill_root.parent
    ap = argparse.ArgumentParser(description='同步根目录 Word 模板到 Skill 的 assets/templates 目录')
    ap.add_argument('--source-dir', default=str(default_source), help='根目录模板所在目录，默认为项目根目录')
    ap.add_argument('--check', action='store_true', help='只检查是否一致，不复制文件')
    args = ap.parse_args()

    source_dir = Path(args.source_dir).resolve()
    dest_dir = skill_root / 'assets' / 'templates'
    missing = [name for name in TEMPLATES if not (source_dir / name).is_file()]
    if missing:
        print('源模板不存在：' + '、'.join(str(source_dir / name) for name in missing))
        return 2

    dest_dir.mkdir(parents=True, exist_ok=True)
    changed = []
    for name in TEMPLATES:
        src = source_dir / name
        dst = dest_dir / name
        if dst.is_file() and filecmp.cmp(src, dst, shallow=False):
            print('一致：' + name)
            continue
        if args.check:
            print('不一致：' + name)
            changed.append(name)
        else:
            shutil.copy2(src, dst)
            same = dst.is_file() and filecmp.cmp(src, dst, shallow=False)
            print(('已同步：' if same else '同步失败：') + name)
            if not same:
                return 1
            changed.append(name)

    if args.check:
        if changed:
            print('检查未通过：%d 个模板需要同步，请运行 python3 %s' % (len(changed), Path(__file__).name))
            return 1
        print('检查通过：%d 个模板与根目录一致（SHA-256 校验和：%s）' % (
            len(TEMPLATES), '、'.join(sha256(source_dir / name)[:12] for name in TEMPLATES)))
        return 0

    print('同步完成：开始同步的模板 %d 个' % len(changed))
    return 0


if __name__ == '__main__':
    sys.exit(main())
