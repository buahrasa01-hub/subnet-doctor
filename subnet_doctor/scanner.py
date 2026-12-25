"""Static scanner: reads files as text, never executes scanned code, no network."""
import os, re
from dataclasses import dataclass, asdict
from .rules import RULES, SEVERITY_WEIGHT, CATEGORIES

SKIP_DIRS={".git","__pycache__","node_modules",".venv","venv","dist","build",".tox"}
TEXT_EXT={".py",".md",".txt",".toml",".yml",".yaml",".json",".cfg",".ini",".sh",".js",".ts",""}
MAX_BYTES=512_000

@dataclass
class Finding:
    rule_id:str; category:str; title:str; severity:str
    file:str; line:int; evidence:str; description:str; fix:str; autofix_diff:str=""

def _iter_files(root):
    for dirpath,dirnames,filenames in os.walk(root):
        dirnames[:]=[d for d in dirnames if d not in SKIP_DIRS]
        for fn in sorted(filenames):
            p=os.path.join(dirpath,fn)
            if os.path.splitext(fn)[1].lower() in TEXT_EXT or fn in ("Dockerfile",".gitignore","LICENSE"):
                yield p

def _read(p):
    try:
        if os.path.getsize(p)>MAX_BYTES: return ""
        with open(p,encoding="utf-8",errors="ignore") as f: return f.read()
    except OSError: return ""

PLACEHOLDER=re.compile(r"(?i)your[-_ ]|example|placeholder|changeme|dummy|xxxx|<[^>]+>|\\$\\{|os\.environ|getenv")
def _redact(rule_id,line):
    if rule_id in ("SEC001","SEC002","SEC003"):
        line=re.sub(r"(['\"])[^'\"]{4,}\1",r"\1<redacted>\1",line)
        line=re.sub(r"0x[0-9a-fA-F]{64}","0x<redacted>",line)
        line=re.sub(r"(?i)(mnemonic|seed[_ ]?phrase)(\s*[:=]\s*).*",r"\1\2<redacted>",line)
    return line.strip()[:200]
def _is_test_path(rp): return bool(re.search(r"(^|/)(tests?|fixtures?|examples?|docs?)/|test_|_test\.py|conftest",rp))
def scan(root):
    root=os.path.abspath(root)
    files=list(_iter_files(root))
    rel=lambda p: os.path.relpath(p,root)
    contents={p:_read(p) for p in files}
    corpus="\n".join(contents.values())
    relpaths=[rel(p).replace(os.sep,"/") for p in files]
    findings=[]
    for rule in RULES:
        # normalize single-string pattern fields to tuples
        if isinstance(rule.patterns,str): object.__setattr__(rule,"patterns",(rule.patterns,))
        if isinstance(rule.absent_patterns,str): object.__setattr__(rule,"absent_patterns",(rule.absent_patterns,))
        if isinstance(rule.absent_files,str): object.__setattr__(rule,"absent_files",(rule.absent_files,))
        # absent-file rules
        if rule.absent_files and not any(any(a in rp for a in rule.absent_files) for rp in relpaths):
            findings.append(Finding(rule.id,rule.category,rule.title,rule.severity,"(repo)",0,
                f"none of {list(rule.absent_files)} found in {len(files)} files",rule.description,rule.fix))
            continue
        # absent-pattern (missing guard) rules
        if rule.absent_patterns and not rule.patterns:
            if not any(re.search(pat,corpus,re.I|re.M) for pat in rule.absent_patterns):
                findings.append(Finding(rule.id,rule.category,rule.title,rule.severity,"(repo)",0,
                    "no evidence found in scanned source",rule.description,rule.fix))
            continue
        # per-line pattern rules (cap 5 evidence rows per rule to keep reports readable)
        hits=0
        for p in files:
            if hits>=5: break
            lines=contents[p].splitlines()
            if rule.id=="QUA010":
                if len(lines)>800:
                    findings.append(Finding(rule.id,rule.category,rule.title,rule.severity,rel(p),801,
                        f"{len(lines)} lines",rule.description,rule.fix)); hits+=1
                continue
            for i,line in enumerate(lines,1):
                if hits>=5: break
                # SEC004 heuristic: skip routes whose following lines mention auth
                for pat in rule.patterns:
                    if re.search(pat,line,re.I if rule.id.startswith("SEC001") else 0):
                        if rule.id=="SEC004" and any(k in l.lower() for l in lines[i-1:i+8] for k in ("auth","btauth","depends(","security(","verify","api_key","x-api-key")):
                            continue
                        if rule.id in ("SEC001","SEC002") and (PLACEHOLDER.search(line) or _is_test_path(rel(p))):
                            continue
                        if rule.id=="SEC003" and "PRIVATE KEY" not in line and not re.search(r"(?i)(private|priv|secret|key)\w*\s*[:=]",line):
                            continue
                        diff=""
                        for rx,repl in rule.autofix:
                            if re.search(rx,line):
                                diff=f"- {line.strip()}\n+ {re.sub(rx,repl,line).strip()}"
                        findings.append(Finding(rule.id,rule.category,rule.title,rule.severity,
                            rel(p),i,_redact(rule.id,line),rule.description,rule.fix,diff))
                        hits+=1; break
    scores={}
    for cat in CATEGORIES:
        seen={}
        for f in findings:
            if f.category==cat: seen[f.rule_id]=f.severity  # deduct once per rule
        scores[cat]=max(0,100-sum(SEVERITY_WEIGHT[s] for s in seen.values()))
    overall=round(sum(scores.values())/len(scores)) if scores else 0
    grade="A" if overall>=90 else "B" if overall>=75 else "C" if overall>=60 else "D" if overall>=40 else "F"
    verdict=("LAUNCH-READY (static preflight only)" if overall>=85 and not any(f.severity=="critical" for f in findings)
             else "NOT READY — fix critical/high findings first" if any(f.severity in("critical","high") for f in findings)
             else "CLOSE — address remaining findings")
    return {"tool":"subnet-doctor","version":"1.0.0","target":root,"files_scanned":len(files),
            "rules_evaluated":len(RULES),"overall_score":overall,"grade":grade,"verdict":verdict,
            "category_scores":scores,
            "severity_counts":{s:sum(1 for f in findings if f.severity==s) for s in SEVERITY_WEIGHT},
            "findings":[asdict(f) for f in sorted(findings,key=lambda x:(-SEVERITY_WEIGHT[x.severity],x.rule_id))]}
