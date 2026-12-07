import json,urllib.request,concurrent.futures as cf
MAXID=600
RPC="https://rpc.xlayer.tech"
def call(to,data):
    r=urllib.request.Request(RPC,json.dumps({"jsonrpc":"2.0","id":1,"method":"eth_call","params":[{"to":to,"data":data},"latest"]}).encode(),{"content-type":"application/json"})
    j=json.load(urllib.request.urlopen(r,timeout=20)); return j.get("result")
rows=json.load(open("cpus.json"))
cap={0,1,80,167,222,250,265,272,287,323,365,426,432}
old=json.load(open("circuits.json"))
def scan(r):
    i,a,nm,_=r; out=[]
    for cid in range(1,MAXID+1):
        try: h=call(a,"0x084d60f1"+f"{cid:064x}")
        except Exception: h=None
        if not h or len(h)<2+64*4: break
        v=[int(h[2+64*k:2+64*(k+1)],16) for k in range(4)]
        if v[3]==0 and v[0]==0: break
        out.append([cid]+v)
    return [i,a,nm,out]
with cf.ThreadPoolExecutor(24) as ex: newr=list(ex.map(scan,[r for r in rows if r[0] in cap]))
nm={r[0]:r for r in newr}
res=[nm.get(o[0],o) for o in old]
json.dump(res,open("circuits.json","w"))
nc=sum(len(r[3]) for r in res); print("procs with circuits",sum(1 for r in res if r[3]),"circuits",nc)
import collections
print("n_in dist",collections.Counter(min(c[1],20) for r in res for c in r[3]).most_common(12))
print("stateful",sum(1 for r in res for c in r[3] if c[3]>0))
