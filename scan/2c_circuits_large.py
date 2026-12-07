import json,urllib.request,concurrent.futures as cf
RPC="https://rpc.xlayer.tech"
def call(to,data):
    try:
        r=urllib.request.Request(RPC,json.dumps({"jsonrpc":"2.0","id":1,"method":"eth_call","params":[{"to":to,"data":data},"latest"]}).encode(),{"content-type":"application/json"})
        return json.load(urllib.request.urlopen(r,timeout=20)).get("result")
    except Exception: return None
res=json.load(open("circuits.json"))
for r in res:
    if len(r[3])<600: continue
    a=r[1]; lo=601
    while True:
        ids=range(lo,lo+400)
        def f(cid):
            h=call(a,"0x084d60f1"+f"{cid:064x}")
            if not h or len(h)<2+256: return None
            v=[int(h[2+64*k:2+64*(k+1)],16) for k in range(4)]
            return None if (v[3]==0 and v[0]==0) else [cid]+v
        with cf.ThreadPoolExecutor(32) as ex: got=[x for x in ex.map(f,ids) if x]
        r[3]+=got
        if len(got)<400: break
        lo+=400
    print(r[2],len(r[3]))
json.dump(res,open("circuits.json","w")); print("total",sum(len(x[3]) for x in res))
