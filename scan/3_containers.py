import json,urllib.request,concurrent.futures as cf,time
RPCS=["https://rpc.xlayer.tech","https://xlayerrpc.okx.com"]
OP="0x536adD8F30f03b69f6fbF29d425A816A0dC50106"
def batch(reqs,k):
    body=[{"jsonrpc":"2.0","id":i,"method":m,"params":p} for i,(m,p) in enumerate(reqs)]
    for t in range(4):
        try:
            r=urllib.request.Request(RPCS[(k+t)%2],json.dumps(body).encode(),{"content-type":"application/json"})
            j=json.load(urllib.request.urlopen(r,timeout=40)); d={x["id"]:x.get("result") for x in j}
            if all(d.get(i) is not None for i in range(len(reqs))): return [d[i] for i in range(len(reqs))]
        except Exception as e: time.sleep(1)
    raise RuntimeError("batch failed")
blk=hex(int(batch([("eth_blockNumber",[])],0)[0],16)-5)
res=json.load(open("circuits.json"))
jobs=[(i,a,nm,c[0]) for i,a,nm,cs in res for c in cs]
chunks=[jobs[i:i+5] for i in range(0,len(jobs),5)]
def run(ci):
    ch=chunks[ci]; k=ci%2
    reqs=[]
    for i,a,nm,cid in ch:
        arg=a[2:].lower().rjust(64,"0")+f"{cid:064x}"
        reqs+= [("eth_call",[{"to":OP,"data":"0x0c1905e5"+arg},blk]),("eth_call",[{"to":OP,"data":"0x8b508494"+arg},blk])]
    r=batch(reqs,k)
    accs=["0x"+r[2*j][-40:] for j in range(len(ch))]
    r2=batch([("eth_getBalance",[a,blk]) for a in accs]+[("eth_getCode",[a,blk]) for a in accs],k)
    n=len(ch); out=[]
    for j,(i,a,nm,cid) in enumerate(ch):
        out.append(dict(cpu=i,proc=a,name=nm,id=cid,container=accs[j],opened=int(r[2*j+1],16)==1,bal=int(r2[j],16),deployed=len(r2[n+j])>2))
    return out
with cf.ThreadPoolExecutor(16) as ex: out=[x for o in ex.map(run,range(len(chunks))) for x in o]
json.dump({"block":int(blk,16),"rows":out},open("containers2.json","w"))
un=[x for x in out if not x["opened"]]; tr=[x for x in un if x["bal"]>0]
print("block",int(blk,16),"checked",len(out),"opened",len(out)-len(un),"unopened",len(un),"deployed-unopened",sum(x["deployed"] for x in un),"trapped",len(tr),sum(x["bal"] for x in tr)/1e18)
