import base64, json, os, re, sys, collections
from common import *
SEEDS=read("catalog/seeds.json",[])
FEEDS=read("catalog/feeds.json",[])
QUERIES=[
'"llm gateway" in:name,description,topics', '"ai gateway" in:name,description,topics',
'"llm proxy" in:name,description,topics', '"ai proxy" in:name,description,topics',
'"openai proxy" in:name,description,topics','"model router" in:name,description,topics',
'"api gateway" "LLM" in:description','"chat2api" in:name','"web2api" in:name',
'"cli proxy" in:name,description','"sub2api" in:name','"gpt web gateway" in:name,description',
'"claude code router" in:name,description','"gemini proxy" in:name,description',
'"copilot proxy" in:name,description','"chatgpt proxy" in:name,description',
'"gpt-load" in:name','"clewdr" in:name','"antigravity proxy" in:name,description',
'"openai compatible" "gateway" in:description','"AI" "中转" in:description',
'"LLM" "反代" in:description','"AIClient-2-API" in:name','"gpt-web" in:name'
]
REPO=re.compile(r"https?://github\.com/([\w.-]+)/([\w.-]+)",re.I)
KEEP_FORK={"cheaper-inference/omniroute","decolua/9router"}
def classify(s):
    s=s.lower()
    if re.search(r"chat2api|web2api|web.to.api|chatgpt.proxy|clewdr|browser|web session|cookie",s): return "web-to-api"
    if re.search(r"cli|sub2api|subscription|copilot|antigravity|codex|kiro",s): return "cli-subscription"
    if re.search(r"router|routing|load.balanc",s): return "router-proxy"
    return "gateway"
def plausible(name,desc):
    s=(name+" "+(desc or "")).lower()
    return bool(re.search(r"gateway|proxy|router|relay|2api|to.api|load.balanc|中转|反代",s)) and not re.search(r"awesome|tutorial|example|template|course|roadmap|cheat.sheet",s)
old=read("data/catalog.json",{}).get("projects",[])
prev={x["repo"].lower():x for x in old}
candidates={}; errors=[]
def add(name,kind=None,origin="",meta=None):
    if not re.fullmatch(r"[\w.-]+/[\w.-]+",name): return
    k=name.lower()
    if k not in candidates: candidates[k]={"repo":name,"type":kind or classify(name),"origins":[]}
    if origin not in candidates[k]["origins"]: candidates[k]["origins"].append(origin)
    if meta: candidates[k]["meta"]=meta
for s in SEEDS: add(s["repo"],s["type"],s["origin"])
for p in old: add(p["repo"],p.get("type"),"previous snapshot")
for q in QUERIES:
    try:
        # Page rotation expands coverage without a permanently fixed first-page cutoff.
        page=1+(now().toordinal()%3)
        for n in {1,page}:
            result=api("search/repositories",{"q":q,"sort":"stars","per_page":50,"page":n})
            for m in result.get("items",[]):
                if plausible(m["full_name"],m.get("description")): add(m["full_name"],classify(m["full_name"]+" "+(m.get("description") or "")),"GitHub search: "+q,m)
    except Exception as e: errors.append({"source":q,"error":str(e)})
for feed in FEEDS:
    try:
        d=api("repos/"+feed+"/readme")
        t=base64.b64decode(d["content"]).decode("utf-8","replace")
        for a,b in REPO.findall(t):
            name=a+"/"+b.removesuffix(".git")
            if plausible(name,""): add(name,None,"https://github.com/"+feed)
    except Exception as e: errors.append({"source":feed,"error":str(e)})
# Resolve all seed names and search candidates, but prioritize known public seed projects.
resolved={}; missing=[]
for key,c in candidates.items():
    try:
        m=c.get("meta")
        if not m or m.get("fork") or any(s.startswith("seed") for s in c["origins"]): m=api("repos/"+c["repo"])
        if m.get("private"): continue
        if m.get("fork") and m.get("parent") and key not in KEEP_FORK:
            parent=m["parent"]
            c={**c,"repo":parent["full_name"],"origins":c["origins"]+["fork: "+m["full_name"]]}
            m=parent
        name=m["full_name"]; k=name.lower()
        if k in resolved:
            resolved[k]["origins"]=sorted(set(resolved[k]["origins"]+c["origins"])); continue
        resolved[k]={**{k:v for k,v in c.items() if k!="meta"},"repo":name,"stars":m.get("stargazers_count"),"forks":m.get("forks_count"),"archived":m.get("archived"),"updated":m.get("pushed_at"),"default_branch":m.get("default_branch"),"description":m.get("description"),"license":(m.get("license") or {}).get("spdx_id"),"id":m.get("id"),"size":m.get("size")}
    except Exception as e: missing.append({"repo":c["repo"],"error":str(e)})
# Sort first-time audits before refreshes; seed projects first; 256 is GitHub matrix hard limit.
def priority(p):
    prior=prev.get(p["repo"].lower(),{})
    return (0 if any(s.startswith("seed") for s in p["origins"]) and not prior.get("sha") else 1, 0 if not prior.get("sha") else 1, prior.get("checked_at",""),-(p.get("stars") or 0))
allrows=sorted(resolved.values(),key=priority)
limit=min(240,max(1,int(os.environ.get("BATCH_SIZE","100"))))
plan=allrows[:limit]
write("out/discovery.json",{"checked_at":now().isoformat(),"projects":allrows,"selected":[x["repo"] for x in plan],"missing":missing,"errors":errors,"queries":QUERIES,"feeds":FEEDS})
matrix={"include":[{"repo":p["repo"],"slug":p["repo"].replace("/","--")} for p in plan]}
if not plan: matrix={"include":[{"repo":"none","slug":"none"}]}
with open(os.environ["GITHUB_OUTPUT"],"a") as f: f.write("matrix="+json.dumps(matrix,separators=(",",":"))+"\n")
print(f"Discovered {len(allrows)}, selected {len(plan)}, unresolved {len(missing)}, search errors {len(errors)}")
