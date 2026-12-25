import argparse, sys, os
from .scanner import scan
from .report import to_json, to_sarif, to_markdown, to_html
from .rules import RULES

def main(argv=None):
    p=argparse.ArgumentParser(prog="subnet-doctor",
        description="Bittensor v11 migration & launch preflight (static, offline, zero-dependency).")
    p.add_argument("path",nargs="?",default=".",help="subnet repo folder to scan")
    p.add_argument("--format",choices=["text","json","sarif","markdown","html"],default="text")
    p.add_argument("--out",help="write report to this file instead of stdout")
    p.add_argument("--min-score",type=int,default=0,help="exit 1 if overall score below this (CI gate)")
    p.add_argument("--list-rules",action="store_true")
    p.add_argument("--btauth-conformance",action="store_true",help="verify btauth/1 golden vector from the official guide and exit")
    a=p.parse_args(argv)
    if a.btauth_conformance:
        from .btauth import conformance_report
        ok=True
        for name,passed,detail in conformance_report():
            print(f"{'PASS' if passed else 'FAIL'}  {name}  ({detail})"); ok=ok and passed
        print("btauth/1 conformance:", "PASS" if ok else "FAIL",
              "- ed25519 golden vector; sr25519 signature check needs SDK (honest limit)")
        return 0 if ok else 1
    if a.list_rules:
        for r in RULES: print(f"{r.id} [{r.category}/{r.severity}] {r.title}")
        print(f"\n{len(RULES)} rules"); return 0
    if not os.path.isdir(a.path):
        print(f"error: not a directory: {a.path}",file=sys.stderr); return 2
    r=scan(a.path)
    if a.format=="text":
        lines=[f"🩺 Subnet Doctor — {r['overall_score']}/100 (grade {r['grade']})",
               r["verdict"],f"{r['files_scanned']} files · {r['rules_evaluated']} rules · {r['severity_counts']}",""]
        lines+=[f"  {c:<10} {s:>3}/100 {'█'*(s//5)}{'░'*(20-s//5)}" for c,s in r["category_scores"].items()]
        lines.append("")
        for f in r["findings"]:
            lines.append(f"[{f['severity'].upper():8}] {f['rule_id']} {f['title']}  ({f['file']}:{f['line']})")
            lines.append(f"           {f['evidence']}")
            lines.append(f"           fix: {f['fix']}")
            if f["autofix_diff"]: lines.append("           auto-fix:\n"+ "\n".join("             "+l for l in f["autofix_diff"].splitlines()))
        out="\n".join(lines)
    else:
        out={"json":to_json,"sarif":to_sarif,"markdown":to_markdown,"html":to_html}[a.format](r)
    if a.out:
        with open(a.out,"w",encoding="utf-8") as fh: fh.write(out)
        print(f"wrote {a.out} — score {r['overall_score']}/100 ({r['grade']})")
    else: print(out)
    return 1 if r["overall_score"]<a.min_score else 0

if __name__=="__main__": raise SystemExit(main())
