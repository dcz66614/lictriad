"""Verify: numbers single-source, figures exist, no mojibake, snapshot
count matches summary, headline numbers verbatim in docs, tex % all
escaped, paper PDF pages>=5, R3 handoff attachments present."""
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
S = json.load(open(os.path.join(ROOT, "results", "summary.json")))
errors = []


def check(cond, msg):
    print(("OK  " if cond else "FAIL"), msg)
    if not cond:
        errors.append(msg)


snap = [l for l in open(os.path.join(ROOT, "data", "snapshot.jsonl"))
        if l.strip()]
check(len(snap) == S["n_records"],
      f"snapshot {len(snap)} == summary n {S['n_records']}")
for fig in ["paper/figures/fig1_tiers.pdf", "paper/figures/fig2_findings.pdf",
            "figures/fig1_tiers.png", "figures/fig2_findings.png"]:
    check(os.path.getsize(os.path.join(ROOT, fig)) > 1000, f"figure {fig}")
tu = S["tiers"]["ALL"]["truly_unresolved"]
bw = S["bandwidth"]
keys = [f"{tu['k']}/{tu['n']}", f"{tu['k']/tu['n']*100:.1f}%", "161/550",
        "20/40", "32/40", f"{bw['total_ratio']*100:.2f}%"]
for doc in ["RESULTS_SUMMARY.md", "README.md", "paper/paper.tex"]:
    text = open(os.path.join(ROOT, doc)).read()
    if doc.endswith(".tex"):
        text = text.replace(r"\%", "%")
    for k in keys:
        check(k in text, f"{doc} contains {k}")
    check("\ufffd" not in text, f"{doc} no mojibake")
    check("25.4%" not in text, f"{doc} no double-rounded 25.4%")
tex = open(os.path.join(ROOT, "paper", "paper.tex")).read()
unescaped = [l for l in tex.splitlines()
             if "%" in l.replace(r"\%", "")]
check(not unescaped, f"paper.tex all % escaped ({unescaped[:2]})")
import subprocess
try:
    out = subprocess.check_output(
        ["pdfinfo", os.path.join(ROOT, "paper", "paper.pdf")], text=True)
    pages = int(re.search(r"Pages:\s+(\d+)", out).group(1))
except Exception:
    pdf = open(os.path.join(ROOT, "paper", "paper.pdf"), "rb").read()
    pages = len(re.findall(rb"/Type\s*/Page[^s]", pdf))
check(pages >= 5, f"paper.pdf pages={pages} >=5")
check(os.path.getsize(os.path.join(
    ROOT, "paper", "paper_reportlab.pdf")) > 1000, "paper_reportlab.pdf")
for att in ["BRIEF.md", "paper.pdf", "paper.tex", "RESULTS_SUMMARY.md",
            "summary.json", "SPEC_FREEZE.md", "NOVELTY_REVIEW.md",
            "METHOD_NOTE.md", "RESEARCH_REVIEW.md"]:
    p = os.path.join(ROOT, "handoff", "final-review-r3", att)
    check(os.path.exists(p) and os.path.getsize(p) > 0, f"handoff-r3 {att}")
brief = open(os.path.join(ROOT, "handoff", "final-review-r3",
                          "BRIEF.md")).read()
check(brief.rstrip().endswith(
    "请使用谷歌云盘以及任何需要的插件，如果有了的话就算了。"),
    "BRIEF closing sentence")
check("FINAL_VERDICT: PASS" in brief and "独立思考" in brief
      and "覆盖声明" in brief and "未核实清单" in brief,
      "BRIEF verdict+independence+coverage+unverified")
check(f"{tu['k']}/{tu['n']}" in brief, "BRIEF headline number")
print("ERRORS:", errors)
sys.exit(1 if errors else 0)
