import html, json

def to_json(r): return json.dumps(r,indent=2)

def to_sarif(r):
    rules={}; results=[]
    lvl={"critical":"error","high":"error","medium":"warning","low":"note","info":"note"}
    for f in r["findings"]:
        rules[f["rule_id"]]={"id":f["rule_id"],"name":f["title"].replace(" ",""),
            "shortDescription":{"text":f["title"]},"fullDescription":{"text":f["description"]},
            "help":{"text":f["fix"]},"properties":{"category":f["category"],"severity":f["severity"]}}
        results.append({"ruleId":f["rule_id"],"level":lvl[f["severity"]],
            "message":{"text":f"{f['title']}: {f['evidence']}"},
            "locations":[{"physicalLocation":{"artifactLocation":{"uri":f["file"]},
                "region":{"startLine":max(1,f["line"])}}}]})
    return json.dumps({"version":"2.1.0","$schema":"https://json.schemastore.org/sarif-2.1.0.json",
        "runs":[{"tool":{"driver":{"name":"subnet-doctor","version":r["version"],
        "informationUri":"https://example.invalid/subnet-doctor","rules":list(rules.values())}},
        "results":results}]},indent=2)

def to_markdown(r):
    out=[f"# Subnet Doctor report — {r['overall_score']}/100 (grade {r['grade']})","",
         f"**Verdict:** {r['verdict']}  ",f"Files scanned: {r['files_scanned']} · Rules: {r['rules_evaluated']}","",
         "| Category | Score |","|---|---|"]
    out+=[f"| {c} | {s}/100 |" for c,s in r["category_scores"].items()]
    out+=["","## Findings",""]
    for f in r["findings"]:
        out+=[f"### [{f['severity'].upper()}] {f['rule_id']} {f['title']}",
              f"`{f['file']}:{f['line']}` — `{f['evidence']}`","",f["description"],"",f"**Fix:** {f['fix']}",""]
        if f["autofix_diff"]: out+=["```diff",f["autofix_diff"],"```",""]
    if not r["findings"]: out.append("No findings. 🎉")
    return "\n".join(out)

def to_html(r):
    bars="".join(f'<div class="row"><span>{c}</span><div class="bar"><i style="width:{s}%"></i></div><b>{s}</b></div>'
                 for c,s in r["category_scores"].items())
    rows="".join(f'<tr class="{f["severity"]}"><td>{f["severity"].upper()}</td><td>{f["rule_id"]}</td>'
                 f'<td><b>{html.escape(f["title"])}</b><br><code>{html.escape(f["file"])}:{f["line"]}</code> '
                 f'<code>{html.escape(f["evidence"])}</code><br>{html.escape(f["description"])}<br>'
                 f'<em>Fix:</em> {html.escape(f["fix"])}'
                 + (f'<pre>{html.escape(f["autofix_diff"])}</pre>' if f["autofix_diff"] else "")+"</td></tr>"
                 for f in r["findings"]) or '<tr><td colspan="3">No findings 🎉</td></tr>'
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>Subnet Doctor — {r['overall_score']}/100</title><style>
body{{font-family:system-ui,sans-serif;max-width:960px;margin:2rem auto;padding:0 1rem;background:#0b1020;color:#e8ecf8}}
.card{{background:#151b33;border-radius:16px;padding:1.5rem;margin:1rem 0}}
.score{{font-size:4rem;font-weight:800}} .bar{{flex:1;background:#2a3358;border-radius:99px;height:12px}}
.bar i{{display:block;height:100%;background:linear-gradient(90deg,#6ee7b7,#38bdf8);border-radius:99px}}
.row{{display:flex;gap:1rem;align-items:center;margin:.4rem 0}} .row span{{width:110px;text-transform:capitalize}}
table{{width:100%;border-collapse:collapse}} td{{padding:.6rem;border-bottom:1px solid #2a3358;vertical-align:top}}
tr.critical td:first-child{{color:#f87171;font-weight:800}} tr.high td:first-child{{color:#fb923c;font-weight:700}}
tr.medium td:first-child{{color:#facc15}} code{{background:#0b1020;padding:.1rem .3rem;border-radius:6px}}
input{{width:100%;padding:.6rem;border-radius:8px;border:1px solid #2a3358;background:#0b1020;color:#fff}}
</style></head><body><div class="card"><h1>🩺 Subnet Doctor</h1>
<div class="score">{r['overall_score']}<small>/100 · {r['grade']}</small></div>
<p>{html.escape(r['verdict'])} · {r['files_scanned']} files · {r['rules_evaluated']} rules</p>{bars}</div>
<div class="card"><input id="q" placeholder="Filter findings… (e.g. critical, MIG, auth)" oninput="flt()">
<table id="t">{rows}</table></div>
<script>function flt(){{const q=document.getElementById('q').value.toLowerCase();
document.querySelectorAll('#t tr').forEach(tr=>tr.style.display=tr.textContent.toLowerCase().includes(q)?'':'none')}}</script>
</body></html>"""
