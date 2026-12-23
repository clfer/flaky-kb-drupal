"""7-day anonymous sample of project/drupal: retried jobs + JUnit failures. Read-only, <= 2.5 requests/s."""
import concurrent.futures as cf, gzip, io, json, sys, threading, time, urllib.request, urllib.error
import xml.etree.ElementTree as ET
OUT=sys.argv[1]; SINCE,UNTIL="2026-12-16T00:00:00Z","2026-12-23T00:00:00Z"
API="https://git.drupalcode.org/api/v4/projects/59858"; WEB="https://git.drupalcode.org/project/drupal/-/jobs"
UA="flaky-scan-sample/0.1 (read-only CI test-report reader)"
lock=threading.Lock(); nxt=[0.0]; stats={"requests":0,"errors":[]}
def get(url):
    for a in range(3):
        with lock:
            now=time.time(); t=max(now,nxt[0]); nxt[0]=t+0.4; stats["requests"]+=1
        time.sleep(max(0,t-now))
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":UA}),timeout=40) as r: return r.read(),r.headers
        except urllib.error.HTTPError as e:
            if e.code==429 or e.code>=500: time.sleep(15*(a+1)); continue
            stats["errors"].append([url,e.code]); return None,{}
        except Exception as e: err=repr(e)
    stats["errors"].append([url,"gave up"]); return None,{}
def pages(path):
    n=1; out=[]
    while n:
        b,h=get(f"{API}/{path}&per_page=100&page={n}")
        if b is None: break
        out+=json.loads(b); n=int(h.get("x-next-page") or 0)
    return out
pipes=[]
for src,st in (("merge_request_event","failed"),("merge_request_event","success"),("parent_pipeline","failed"),("schedule","failed"),("push","failed")):
    pipes+=pages(f"pipelines?source={src}&status={st}&updated_after={SINCE}&updated_before={UNTIL}")
print("pipelines",len(pipes),flush=True)
def jobs(p):
    js=pages(f"pipelines/{p['id']}/jobs?include_retried=true")
    return p,[{k:j.get(k) for k in("id","name","status","failure_reason","allow_failure","created_at")}|{"junit":any(a["file_type"]=="junit" for a in j.get("artifacts") or [])} for j in js]
rows=[]
with cf.ThreadPoolExecutor(6) as ex:
    for i,(p,js) in enumerate(ex.map(jobs,pipes)):
        rows.append({"p":{k:p[k] for k in("id","ref","sha","status","source","created_at")},"jobs":js})
        if i%50==0: print("jobs",i,flush=True)
json.dump(rows,open(OUT+"/jobs.json","w"))
fj=[(r["p"],j) for r in rows for j in r["jobs"] if j["status"]=="failed" and ("PHPUnit" in j["name"] or "Nightwatch" in j["name"] or "Unit tests" in j["name"])]
print("failed test jobs",len(fj),"with junit",sum(j["junit"] for _,j in fj),flush=True)
def junit(x):
    p,j=x; res=[]
    if not j["junit"]: return p,j,None,res
    b,_=get(f"{WEB}/{j['id']}/artifacts/download?file_type=junit")
    if b is None: return p,j,None,res
    try: txt=gzip.GzipFile(fileobj=io.BytesIO(b)).read(60_000_000).decode("utf8","replace")
    except Exception as e: return p,j,"bad gzip",res
    n=0
    import re
    for doc in re.split(r"(?=<\?xml )",txt):
        if not doc.strip(): continue
        try: root=ET.fromstring(doc.encode())
        except ET.ParseError: res.append(["?PARSE","",""]); continue
        for tc in root.iter("testcase"):
            n+=1
            for k in ("failure","error"):
                for f in tc.findall(k): res.append([(tc.get("class") or tc.get("classname") or "")+"::"+(tc.get("name") or ""),f.get("type") or "",(f.text or f.get("message") or "")[:1500]])
    return p,j,n,res
with cf.ThreadPoolExecutor(6) as ex, open(OUT+"/failures.jsonl","w") as f:
    for p,j,n,res in ex.map(junit,fj): f.write(json.dumps({"pipe":p["id"],"ref":p["ref"],"sha":p["sha"],"src":p["source"],"pstatus":p["status"],"job":j["id"],"name":j["name"],"cases":n,"fails":res})+"\n")
json.dump(stats,open(OUT+"/stats.json","w")); print("done",stats["requests"],len(stats["errors"]))
