from common import *
import html, sys
d=read("out/discovery.json",{})
old=read("data/catalog.json",{}).get("projects",[])
prior={x["repo"].lower():x for x in old}
results={}
for f in (ROOT/"out/results").glob("**/*.json"):
    try:
        x=json.loads(f.read_text()); results[x["repo"].lower()]=x
    except Exception: continue
rows=[]
selected=set(s.lower() for s in d.get("selected",[]))
for p in d.get("projects",[]):
    k=p["repo"].lower()
    x=results.get(k)
    if x is None:
        x=prior.get(k,{"status":"queued"})
        if k in selected: x={**x,"status":"runner-missing"}
    rows.append({**p,**x,"type":p["type"],"origins":p["origins"]})
data={"schema":1,"methodology":"1.0","generated_at":now().isoformat(),"projects":rows,"discovery":{"missing":d.get("missing",[]),"errors":d.get("errors",[]),"queries":d.get("queries",[]),"feeds":d.get("feeds",[])},"counts":{k:sum(p.get("status")==k for p in rows) for k in ["complete","needs-review","error","queued","runner-missing"]}}
assert len({p["repo"].lower() for p in rows})==len(rows)
write("data/catalog.json",data)
write("site/data/catalog.json",data)
for p in rows:
    slug=p["repo"].replace("/","--")
    write("site/reports/"+slug+".json",p)
    code=p.get("code",{})
    report=["# "+p["repo"],"","Status: "+p.get("status","unknown"),"","SHA: "+str(p.get("sha","N/D")),"","Average (static): "+str(p.get("average","N/D")),"","## Scores",""]
    for k,s in p.get("scores",{}).items(): report.append(f"- {k}: {s['score']} — {s['reason']}")
    report+=["","## Evidence",""]
    for k,hits in code.get("evidence",{}).items():
        for hit in hits: report.append(f"- {k}: https://github.com/{p['repo']}/blob/{p['sha']}/{urllib.parse.quote(hit['path'])}#L{hit['line']}")
    report+=["","## Full data","","See JSON report for metadata, source leads, semantic status and limitations."]
    (ROOT/"site/reports"/(slug+".md")).write_text("\n".join(report)+"\n",encoding="utf-8")
print(json.dumps(data["counts"]))
if os.getenv("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as f: f.write("Catalog: "+str(len(rows))+" repositories\n\n"+json.dumps(data["counts"])+"\n")
