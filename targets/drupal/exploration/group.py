import json,collections as C,re,sys
F=[json.loads(l) for l in open(sys.argv[1]+"/failures.jsonl")]; R=json.load(open(sys.argv[1]+"/jobs.json"))
last={}
for r in R:
    for j in r["jobs"]:
        k=(r["p"]["id"],j["name"]); last[k]=max(last.get(k,(0,"")),(j["id"],j["status"]))
def norm(s):
    s=re.sub(r"\x1b\[[0-9;]*m","",s); L=[l.strip() for l in s.split("\n") if l.strip()]
    L=[l for l in L if not re.match(r"^[\w\\]+::\w+",l)] or [""]
    return re.sub(r"\d+","N",L[0])[:130]
g=C.defaultdict(lambda:{"refs":set(),"shas":set(),"jobs":set(),"flip":set(),"src":C.Counter()})
for f in F:
    if len(f["fails"])>30: continue
    for t,ty,tx in f["fails"]:
        e=g[(t,norm(tx))]; e["refs"].add(f["ref"]); e["shas"].add(f["sha"]); e["jobs"].add(f["job"]); e["src"][f["src"]]+=1
        if last[(f["pipe"],f["name"])][1]=="success": e["flip"].add(f["job"])
print("jobs",len(F),"no junit",sum(f["cases"] is None for f in F),"junit but no failed case",sum(f["cases"] is not None and not f["fails"] for f in F),"broken >30",sum(len(f["fails"])>30 for f in F),"groups",len(g))
print("groups with 2+ refs or a flip:",sum(len(e["refs"])>1 or bool(e["flip"]) for e in g.values()))
print(C.Counter(re.sub(r"[\d/ ]+$","",f["name"]) for f in F if f["cases"] is not None and not f["fails"]).most_common(6))
for (t,m),e in sorted(g.items(),key=lambda x:(-len(x[1]["refs"]),-len(x[1]["flip"])))[:45]:
    if len(e["refs"])>1 or e["flip"]: print(len(e["refs"]),"refs",len(e["shas"]),"shas",len(e["jobs"]),"jobs",len(e["flip"]),"flip |",t[-110:],"|",m,"|",sorted(e["jobs"])[-2:])
