import json, os, time, urllib.request, urllib.parse, urllib.error, datetime, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
def read(path, default=None):
    try: return json.loads((ROOT/path).read_text(encoding="utf-8"))
    except FileNotFoundError: return default
def write(path, data):
    p=ROOT/path; p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def now(): return datetime.datetime.now(datetime.timezone.utc)
def date(s): return datetime.datetime.fromisoformat(s.replace("Z","+00:00"))
def age(s): return max(0,(now()-date(s)).days) if s else None
def api(path, params=None, method="GET", body=None, attempts=3):
    url="https://api.github.com/"+path.lstrip("/")
    if params: url+="?"+urllib.parse.urlencode(params)
    return request(url,method,body,{"Authorization":"Bearer "+os.environ.get("GITHUB_TOKEN",""),"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"},attempts)
def request(url,method="GET",body=None,headers=None,attempts=3):
    h={"User-Agent":"llm-gateway-ranking/1.0","Accept":"application/json"}; h.update(headers or {})
    for i in range(attempts):
        try:
            req=urllib.request.Request(url,data=json.dumps(body).encode() if body is not None else None,headers={**h,**({"Content-Type":"application/json"} if body is not None else {})},method=method)
            with urllib.request.urlopen(req,timeout=45) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code not in (429,500,502,503,504) or i==attempts-1: raise RuntimeError(f"HTTP {e.code} at {urllib.parse.urlsplit(url).netloc}") from None
            delay=min(30,int(e.headers.get("Retry-After","5")) if e.headers.get("Retry-After","5").isdigit() else 5); time.sleep(delay)
        except (TimeoutError,urllib.error.URLError):
            if i==attempts-1: raise RuntimeError("network timeout") from None
            time.sleep(2**i)
def safe(f,default=None):
    try: return f()
    except Exception: return default
