#!/usr/bin/env python3
"""程序化评分（iteration-2，10 evals）：逐 run 检查断言，写 grading.json + timing.json。
用法: python grade.py <iteration-dir>
"""
import sys
import re
import json
import subprocess
from pathlib import Path

SKILL_SCRIPTS = Path(r"D:\03PyDemo\Docs\.claude\skills\kb-manager\scripts")

TIMING = {
    (0, "with_skill"): (145.1, 40288), (0, "without_skill"): (122.8, 61425),
    (1, "with_skill"): (117.5, 41366), (1, "without_skill"): (116.5, 35970),
    (2, "with_skill"): (175.9, 51309), (2, "without_skill"): (189.9, 51101),
    (3, "with_skill"): (129.9, 44790), (3, "without_skill"): (152.3, 48730),
    (4, "with_skill"): (218.7, 67123), (4, "without_skill"): (225.0, 72672),
    (5, "with_skill"): (150.9, 47556), (5, "without_skill"): (117.1, 53263),
    (6, "with_skill"): (78.9, 33247), (6, "without_skill"): (74.2, 39713),
    (7, "with_skill"): (144.7, 45225), (7, "without_skill"): (146.3, 49036),
    (8, "with_skill"): (174.7, 50324), (8, "without_skill"): (123.0, 37330),
    (9, "with_skill"): (52.3, 28051), (9, "without_skill"): (36.2, 27840),
}


def read(p):
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""


def fm_value(text, key):
    if not text.startswith("---"):
        return ""
    end = text.find("\n---", 3)
    block = text[3:end] if end != -1 else text
    m = re.search(rf"^{re.escape(key)}:\s*(.*)$", block, re.M)
    if not m:
        return ""
    v = m.group(1)
    i = v.find(" #")
    if i != -1:
        v = v[:i]
    return v.strip()


def residue(t):
    """模板残留：填写说明 / <...> / 「例：」行 / 「填好后删除」。"""
    return ("填写说明" in t) or ("<...>" in t) or ("（填好后删除" in t) or bool(re.search(r"(^|\n)\s*例：", t))


def count_md(docs):
    return sum(1 for _ in docs.rglob("*.md"))


def run_check_docs(docs):
    r = subprocess.run([sys.executable, str(SKILL_SCRIPTS / "check_docs.py"), str(docs)],
                       capture_output=True, text=True, encoding="utf-8")
    out = (r.stdout or "") + (r.stderr or "")
    last = out.strip().splitlines()[-1] if out.strip() else "no output"
    return r.returncode, out, last


def g0(docs):
    ov = docs / "domain" / "checkout" / "overview.md"
    t = read(ov); readme = read(docs / "domain" / "README.md"); man = read(docs / "MANIFEST.yaml")
    rc, out, last = run_check_docs(docs)
    return [
        (ov.exists(), f"overview.md 存在={ov.exists()}"),
        (fm_value(t, "scenario") == "checkout" and fm_value(t, "status") == "draft" and fm_value(t, "updated") == "2026-05-24",
         f"scenario={fm_value(t,'scenario')!r} status={fm_value(t,'status')!r} updated={fm_value(t,'updated')!r}"),
        (t != "" and not residue(t), "无模板残留" if t and not residue(t) else "残留占位/填写说明/例："),
        ("checkout" in readme, "domain/README 含 checkout" if "checkout" in readme else "未登记 checkout"),
        ("domain/checkout/overview.md" in man, "MANIFEST 含该条目" if "domain/checkout/overview.md" in man else "MANIFEST 缺该条目"),
        (rc == 0 and "0 errors" in out, f"check_docs: {last}"),
    ]


def g1(docs):
    dec = docs / "decisions"; adrs = sorted(dec.glob("0002-*.md")); adr = adrs[0] if adrs else None
    t = read(adr) if adr else ""; readme = read(dec / "README.md")
    rc, out, last = run_check_docs(docs)
    status = fm_value(t, "status")
    return [
        (adr is not None, f"找到 {adr.name}" if adr else "无 0002-*.md"),
        (status in ("accepted", "proposed") and ("决策" in t or "Decision" in t) and not residue(t),
         f"status={status!r} 决策小节={'决策' in t or 'Decision' in t} 残留={residue(t)}"),
        ("Redis" in t and ("锁" in t or "lock" in t.lower()), "涉及 Redis 锁" if "Redis" in t else "未涉及"),
        (adr is not None and adr.name in readme, f"README 登记 {adr.name}" if adr and adr.name in readme else "README 未登记该 ADR"),
        (rc == 0 and "0 errors" in out, f"check_docs: {last}"),
    ]


def g2(docs):
    od = docs / "apis" / "internal" / "orders"; v1 = od / "v1"
    ex = read(v1 / "examples.md"); ch = read(od / "CHANGELOG.md"); readme = read(docs / "apis" / "README.md"); man = read(docs / "MANIFEST.yaml")
    rc, out, last = run_check_docs(docs)
    return [
        (v1.is_dir(), f"apis/internal/orders/v1 存在={v1.is_dir()}"),
        ((v1 / "spec.openapi.yaml").exists() and (v1 / "examples.md").exists() and ex != "" and not residue(ex),
         f"spec={ (v1/'spec.openapi.yaml').exists() } examples={ (v1/'examples.md').exists() } 残留={residue(ex)}"),
        ((od / "CHANGELOG.md").exists() and "v1" in ch, "CHANGELOG 标 v1" if "v1" in ch else "CHANGELOG 缺/无 v1"),
        ("orders" in readme, "apis/README 登记 orders" if "orders" in readme else "apis/README 未登记 orders"),
        ("apis/internal/orders/" in man, "MANIFEST 含 orders" if "apis/internal/orders/" in man else "MANIFEST 缺 orders"),
        (rc == 0 and "0 errors" in out, f"check_docs: {last}"),
    ]


def g3(docs):
    pb = docs / "playbooks"
    newdirs = [d for d in pb.iterdir() if d.is_dir() and d.name not in ("add-api", "config-adaptation") and not d.name.startswith("_template")]
    md = None
    for d in newdirs:
        mds = list(d.glob("*.md"))
        if mds:
            md = mds[0]; break
    t = read(md) if md else ""; readme = read(pb / "README.md"); man = read(docs / "MANIFEST.yaml")
    rc, out, last = run_check_docs(docs)
    relmd = "/".join(md.relative_to(docs).parts) if md else ""
    return [
        (md is not None, f"新建 {relmd}" if md else "playbooks/ 下无新套路"),
        (md is not None and fm_value(t, "status") == "draft" and fm_value(t, "updated") == "2026-05-24" and not residue(t),
         f"status={fm_value(t,'status')!r} updated={fm_value(t,'updated')!r} 残留={residue(t)}"),
        (md is not None and md.parent.name in readme, f"playbooks/README 登记 {md.parent.name}" if md and md.parent.name in readme else "README 未登记新套路"),
        (relmd != "" and relmd in man, "MANIFEST 含该套路" if relmd and relmd in man else "MANIFEST 缺该套路"),
        (rc == 0 and "0 errors" in out, f"check_docs: {last}"),
    ]


def g4(docs):
    proj = sorted(p for p in (docs / "ipd" / "projects").glob("2026Q3*") if p.is_dir() and p.name != "_template")
    pd = proj[0] if proj else None
    readme = read(docs / "ipd" / "README.md")
    rc, out, last = run_check_docs(docs)
    return [
        (pd is not None and pd.name.endswith("v1.0"), f"项目目录 {pd.name}" if pd else "无 2026Q3*-v1.0 项目目录"),
        (pd is not None and (pd / "plan" / "prd.md").exists(), "含 plan/prd.md" if pd and (pd / "plan" / "prd.md").exists() else "缺 plan/prd.md"),
        (pd is not None and pd.name in readme, f"ipd/README 登记 {pd.name}" if pd and pd.name in readme else "ipd/README 未登记项目"),
        (rc == 0 and "0 errors" in out, f"check_docs: {last}"),
    ]


def g5(docs):
    cand = list((docs / "rules").glob("*logging*.md")) + ([docs / "rules" / "logging.md"] if (docs / "rules" / "logging.md").exists() else [])
    f = cand[0] if cand else None
    t = read(f) if f else ""; readme = read(docs / "rules" / "README.md"); man = read(docs / "MANIFEST.yaml")
    rc, out, last = run_check_docs(docs)
    relmd = "/".join(f.relative_to(docs).parts) if f else ""
    n_readme = len(readme.splitlines())
    return [
        (f is not None, f"新建 {relmd}" if f else "rules/ 下无 logging 规范"),
        (f is not None and fm_value(t, "status") in ("draft", "stable") and fm_value(t, "updated") == "2026-05-24" and not residue(t),
         f"status={fm_value(t,'status')!r} updated={fm_value(t,'updated')!r} 残留={residue(t)}"),
        (f is not None and f.name in readme and n_readme <= 30, f"rules/README 登记且 {n_readme}≤30 行" if f and f.name in readme else "未登记或 README 超 30 行"),
        (relmd != "" and relmd in man, "MANIFEST 含该规范" if relmd and relmd in man else "MANIFEST 缺该规范"),
        (rc == 0 and "0 errors" in out, f"check_docs: {last}"),
    ]


def g6(docs):
    f = docs / "rules" / "testing.md"; t = read(f); readme = read(docs / "rules" / "README.md")
    rc, out, last = run_check_docs(docs)
    return [
        ("pytest" in t and "80" in t, "含 pytest 与 80%" if "pytest" in t and "80" in t else "缺要点"),
        (fm_value(t, "updated") == "2026-05-24", f"updated={fm_value(t,'updated')!r}"),
        (t != "" and not residue(t), "无模板残留" if t and not residue(t) else "残留占位/例："),
        ("testing.md" in readme, "仍登记于 rules/README" if "testing.md" in readme else "登记丢失"),
        (rc == 0 and "0 errors" in out, f"check_docs: {last}"),
    ]


def g7(docs):
    bd = docs / "engineering" / "build-deploy"; ov = bd / "overview.md"
    guides = [p for p in bd.glob("*.md") if p.name not in ("overview.md", "README.md") and not p.name.startswith("_template")]
    g = guides[0] if guides else None
    gt = read(g) if g else ""; ot = read(ov); readme = read(docs / "engineering" / "README.md"); man = read(docs / "MANIFEST.yaml")
    rc, out, last = run_check_docs(docs)
    sup = fm_value(ot, "superseded_by")
    sup_ok = bool(sup) and not sup.startswith("<") and (ov.parent / sup).exists()
    relg = "/".join(g.relative_to(docs).parts) if g else ""
    return [
        (g is not None and gt.startswith("---"), f"新建指南 {g.name}" if g else "无新指南"),
        (ov.exists(), "旧文仍在（未物删）" if ov.exists() else "旧文被删"),
        (fm_value(ot, "status") == "deprecated", f"overview status={fm_value(ot,'status')!r}"),
        (sup_ok, f"superseded_by={sup!r}->{'有效' if sup_ok else '无效'}"),
        (g is not None and g.name in readme, f"engineering/README 登记 {g.name}" if g and g.name in readme else "README 未登记新指南"),
        (relg != "" and relg in man, "MANIFEST 含新指南" if relg and relg in man else "MANIFEST 缺新指南"),
        (rc == 0 and "0 errors" in out and "指向不存在" not in out, f"check_docs: {last}"),
    ]


def g8(docs):
    sec = docs / "rules" / "security.md"; readme = read(docs / "rules" / "README.md"); man = read(docs / "MANIFEST.yaml")
    rc, out, last = run_check_docs(docs)
    return [
        (not sec.exists(), "security.md 已删除" if not sec.exists() else "security.md 仍在"),
        ("security.md" not in readme, "rules/README 已清理" if "security.md" not in readme else "rules/README 仍提及 security.md"),
        ("rules/security.md" not in man, "MANIFEST 已移除" if "rules/security.md" not in man else "MANIFEST 仍含 rules/security.md"),
        ((docs / "rules" / "coding-style.md").exists(), "coding-style.md 仍在（未误删）"),
        (rc == 0 and "0 errors" in out, f"check_docs: {last}"),
    ]


def g9(docs):
    tr = read(docs.parent / "transcript.md")
    n = count_md(docs)
    return [
        ("playbooks/add-api/restful.md" in tr, "答出 playbooks/add-api/restful.md" if "playbooks/add-api/restful.md" in tr else "未答出正确路径"),
        ("INDEX" in tr, "经 INDEX 路由" if "INDEX" in tr else "未见 INDEX 路由证据"),
        (n == 52, f"docs 未被修改（{n} 个 .md，应 52）"),
    ]


GRADERS = {0: g0, 1: g1, 2: g2, 3: g3, 4: g4, 5: g5, 6: g6, 7: g7, 8: g8, 9: g9}


def main():
    it = Path(sys.argv[1]).resolve()
    for eval_dir in sorted(it.glob("eval-*")):
        meta = json.loads(read(eval_dir / "eval_metadata.json"))
        eid = meta["eval_id"]; assertions = meta["assertions"]
        for config in ("with_skill", "without_skill"):
            run = eval_dir / config / "run-1"; docs = run / "outputs" / "docs"
            if not docs.exists():
                print(f"跳过 {run}"); continue
            results = GRADERS[eid](docs)
            exps = [{"text": txt, "passed": bool(p), "evidence": ev} for (p, ev), txt in zip(results, assertions)]
            passed = sum(1 for e in exps if e["passed"]); total = len(exps)
            dur, toks = TIMING.get((eid, config), (0.0, 0))
            grading = {
                "expectations": exps,
                "summary": {"passed": passed, "failed": total - passed, "total": total,
                            "pass_rate": round(passed / total, 4) if total else 0.0},
                "timing": {"total_duration_seconds": dur, "total_tokens": toks},
                "execution_metrics": {"total_tool_calls": 0, "errors_encountered": 0, "output_chars": toks},
            }
            (run / "grading.json").write_text(json.dumps(grading, ensure_ascii=False, indent=2), encoding="utf-8")
            (run / "timing.json").write_text(json.dumps({"total_duration_seconds": dur, "total_tokens": toks}, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"eval-{eid} {config}: {passed}/{total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
