import json,collections as C,sys
R=json.load(open(sys.argv[1]))
print(C.Counter((r["p"]["source"],r["p"]["status"]) for r in R))
def isT(n): return "PHPUnit" in n or "Nightwatch" in n or "Unit tests" in n
hid=C.Counter(); ex=[]; fp=C.Counter(); names=C.Counter()
for r in R:
    by=C.defaultdict(list)
    for j in r["jobs"]: by[j["name"]].append(j)
    k=(r["p"]["source"],r["p"]["status"])
    for n,js in by.items():
        if not isT(n): continue
        js.sort(key=lambda j:j["id"])
        f=[j for j in js if j["status"]=="failed"]
        if f: names[(k,n.split(":")[0].rstrip("0123456789/ "))]+=1
        if f and js[-1]["status"]=="success":
            fp[k]+=1; ex.append((r["p"]["id"],r["p"]["ref"][:28],n,[j["id"] for j in f],js[-1]["id"],f[0]["junit"]))
            hid[k]+= (len({r["p"]["id"]}))
print("failed then passed, same pipeline (jobs):",dict(fp))
print("pipelines:",len({e[0] for e in ex}))
for e in ex[:14]: print(e)
for x,c in names.most_common(16): print(c,x)
