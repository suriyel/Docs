#!/usr/bin/env python3
"""从各文档 frontmatter 重生成 MANIFEST.yaml（agent 全量索引）。

用法:
    python gen_manifest.py [docs-root]   # 默认当前目录

索引对象：第四层「内容文档」(*.md)，即排除——
  - 顶层 meta 文件（README/INDEX/MANIFEST/VERSIONS/AGENTS/pull-request-template/docs-knowledge-plan）
  - 所有 README.md / INDEX.md
  - 模板骨架（文件名以 _template 开头、路径含 _template 段、或名为 template.md）
  - .git/.claude/node_modules 及 *-workspace 目录

无第三方依赖（不依赖 PyYAML），用轻量正则解析 frontmatter。
"""
import sys
import re
import datetime
from pathlib import Path

META = {
    "README.md", "INDEX.md", "MANIFEST.yaml", "VERSIONS.md",
    "AGENTS.md", "pull-request-template.md", "docs-knowledge-plan.md",
    "CHANGELOG.md",
}
SKIP_DIRS = {".git", ".claude", "node_modules"}


def split_frontmatter(text):
    """返回 (frontmatter_block, body)。无 frontmatter 时 block 为空串。"""
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            return text[3:end], text[end + 4:]
    return "", text


def fm_value(block, key):
    m = re.search(rf"^{re.escape(key)}:\s*(.*)$", block, re.M)
    return m.group(1).strip() if m else ""


def fm_inline_list(block, key):
    m = re.search(rf"^{re.escape(key)}:\s*\[(.*)\]\s*$", block, re.M)
    if m:
        return [x.strip() for x in m.group(1).split(",") if x.strip()]
    return []


def first_blockquote(body):
    for line in body.splitlines():
        s = line.strip()
        if s.startswith(">"):
            q = s.lstrip(">").strip()
            if q:
                return q
    return ""


def yaml_quote(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def is_template(rel_parts, name):
    if name.startswith("_template") or name == "template.md":
        return True
    return any(seg.startswith("_template") for seg in rel_parts)


def is_skipped(rel_parts):
    if any(seg in SKIP_DIRS for seg in rel_parts):
        return True
    return any("-workspace" in seg for seg in rel_parts)


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    if not root.is_dir():
        print(f"ERROR: 不是目录: {root}")
        return 1

    entries = []
    for p in sorted(root.rglob("*.md")):
        rel_parts = p.relative_to(root).parts
        if is_skipped(rel_parts):
            continue
        if p.name in META or p.name in ("README.md", "INDEX.md"):
            continue
        if is_template(rel_parts, p.name):
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        block, body = split_frontmatter(text)
        title = fm_value(block, "title") or p.stem
        tags = fm_inline_list(block, "tags")
        status = fm_value(block, "status") or "draft"
        summary = first_blockquote(body)
        rel = "/".join(rel_parts)
        entries.append((rel, title, tags, status, summary))

    lines = [
        "# MANIFEST.yaml —— 由 scripts/gen_manifest.py 自动生成，请勿手工编辑。",
        "version: 1",
        f"generated_at: {datetime.date.today().isoformat()}",
        "files:",
    ]
    for rel, title, tags, status, summary in entries:
        tagstr = "[" + ", ".join(tags) + "]" if tags else "[]"
        lines.append(f"  - path: {rel}")
        lines.append(f"    title: {yaml_quote(title)}")
        lines.append(f"    tags: {tagstr}")
        lines.append(f"    status: {status}")
        lines.append(f"    summary: {yaml_quote(summary)}")

    out = root / "MANIFEST.yaml"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"已写出 {out} —— 索引 {len(entries)} 篇内容文档")
    return 0


if __name__ == "__main__":
    sys.exit(main())
