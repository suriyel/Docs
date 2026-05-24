#!/usr/bin/env python3
"""为 iteration-2 生成 eval_metadata.json 并为每个 (eval, config) 复制干净 docs 树。"""
import json
import shutil
from pathlib import Path

ROOT = Path(r"D:\03PyDemo\Docs")
WS = ROOT / ".claude" / "skills" / "docs-crud-workspace" / "iteration-2"
EVALS = json.loads((ROOT / ".claude" / "skills" / "kb-manager" / "evals" / "evals.json").read_text(encoding="utf-8"))
ignore = shutil.ignore_patterns(".claude")

for ev in EVALS["evals"]:
    name = f"eval-{ev['id']}-{ev['name']}"
    ed = WS / name
    ed.mkdir(parents=True, exist_ok=True)
    meta = {
        "eval_id": ev["id"],
        "eval_name": ev["name"],
        "prompt": ev["prompt"],
        "assertions": ev["expectations"],
    }
    (ed / "eval_metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    for config in ("with_skill", "without_skill"):
        docs = ed / config / "run-1" / "outputs" / "docs"
        if docs.exists():
            shutil.rmtree(docs)
        docs.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(ROOT, docs, ignore=ignore)
    print(name, "ready")
print("done")
