#!/usr/bin/env python3
"""知识库管理 结构 lint：校验四层导航契约的完整性。

用法:
    python check_docs.py [docs-root]   # 默认当前目录

检查项：
  ERROR  顶层 README.md > 50 行
  ERROR  内容文档缺少 frontmatter（--- 块）
  WARN   子目录 README.md > 30 行 / INDEX.md > 200 行
  WARN   内容文档为 orphan（所在目录有 README 却未把它登记进去，也不在 INDEX）
  WARN   superseded_by 指向不存在的文件

跳过：模板骨架（_template* / template.md）、日志/索引类（README/INDEX/CHANGELOG 等 meta）、
      .git/.claude/node_modules 及 *-workspace 目录。

orphan 检查是「保守」的：只在文档**所在目录本身有 README.md** 时判断（如 rules/、
architecture/*/）。嵌套叶子（如 playbooks/<pattern>/、domain/<scenario>/）的登记发生在
父级 README 或同级 overview.md，粒度不同，本脚本不强判——这类登记请按 operations.md 自查。

退出码：有 ERROR 返回 1，否则 0。无第三方依赖。
"""
import sys
import re
from pathlib import Path

# 这些文件名不当作「需 frontmatter 的内容文档」：地图/路由/索引/日志/参考。
META = {
    "README.md", "INDEX.md", "MANIFEST.yaml", "VERSIONS.md",
    "AGENTS.md", "pull-request-template.md", "docs-knowledge-plan.md",
    "CHANGELOG.md",
}
SKIP_DIRS = {".git", ".claude", "node_modules"}


def is_skipped(rel_parts):
    if any(seg in SKIP_DIRS for seg in rel_parts):
        return True
    return any("-workspace" in seg for seg in rel_parts)


def is_template(rel_parts, name):
    if name.startswith("_template") or name == "template.md":
        return True
    return any(seg.startswith("_template") for seg in rel_parts)


def read(p):
    return p.read_text(encoding="utf-8", errors="replace")


def frontmatter_block(text):
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            return text[3:end]
    return None


def fm_value(block, key):
    m = re.search(rf"^{re.escape(key)}:\s*(.*)$", block, re.M)
    if not m:
        return ""
    val = m.group(1)
    i = val.find(" #")          # 去掉行内 YAML 注释
    if i != -1:
        val = val[:i]
    return val.strip()


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    if not (root / "INDEX.md").exists():
        print(f"ERROR: 未找到 {root/'INDEX.md'}；这里似乎不是 docs 根。")
        return 1

    md_files = [p for p in root.rglob("*.md")
                if not is_skipped(p.relative_to(root).parts)]
    readme_text = {p.parent: read(p) for p in md_files if p.name == "README.md"}
    index_text = read(root / "INDEX.md")

    errors, warns = [], []

    # 行数上限
    top_readme = root / "README.md"
    if top_readme.exists():
        n = len(read(top_readme).splitlines())
        if n > 50:
            errors.append(f"README.md: {n} 行 > 50（顶层地图须精简）")
    for d, txt in readme_text.items():
        if d == root:
            continue
        n = len(txt.splitlines())
        if n > 30:
            warns.append(f"{d.relative_to(root)}/README.md: {n} 行 > 30")
    n_index = len(index_text.splitlines())
    if n_index > 200:
        warns.append(f"INDEX.md: {n_index} 行 > 200")

    # 逐内容文档
    for p in md_files:
        rel = p.relative_to(root)
        name = p.name
        if name in META or is_template(rel.parts, name):
            continue
        block = frontmatter_block(read(p))
        if block is None:
            errors.append(f"{rel}: 缺少 frontmatter（--- 块）")
            continue
        sup = fm_value(block, "superseded_by")
        if sup and not sup.startswith("<"):
            if not (p.parent / sup).resolve().exists():
                warns.append(f"{rel}: superseded_by 指向不存在的 {sup}")
        dir_readme = readme_text.get(p.parent)
        if dir_readme is not None and name not in dir_readme and name not in index_text:
            warns.append(f"{rel}: orphan —— 未登记到 {p.parent.relative_to(root)}/README.md 或 INDEX.md")

    for e in errors:
        print("ERROR:", e)
    for w in warns:
        print("WARN :", w)
    print(f"\n汇总: {len(errors)} errors, {len(warns)} warnings, 扫描 {len(md_files)} 个 .md")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
