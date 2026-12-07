import json,urllib.request,concurrent.futures as cf
RPC="https://rpc.xlayer.tech"; F="0x1f09DAeFA827f02CBb40967cc91b259763760761"
def call(to,data):
    r=urllib.request.Request(RPC,json.dumps({"jsonrpc":"2.0","id":1,"method":"eth_call","params":[{"to":to,"data":data},"latest"]}).encode(),{"content-type":"application/json"})
    return json.load(urllib.request.urlopen(r,timeout=20)).get("result")
def u(i): return f"{i:064x}"
def s(h):
    b=bytes.fromhex(h[2:]); 
    if len(b)<64: return ""
    o=int.from_bytes(b[:32],'big'); l=int.from_bytes(b[o:o+32],'big'); return b[o+32:o+32+l].decode('utf8','replace')
n=int(call(F,"0xa94da8a7"),16); print("cpus",n)
def info(i):
    a="0x"+call(F,"0x4bc7cbbd"+u(i))[-40:]
    try: nm=s(call(a,"0x06fdde03"))
    except Exception as e: nm="?"
    try: ts=call(a,"0x18160ddd"); ts=int(ts,16) if ts and ts!="0x" else None
    except Exception: ts=None
    return i,a,nm,ts
with cf.ThreadPoolExecutor(16) as ex: rows=list(ex.map(info,range(n)))
json.dump(rows,open("cpus.json","w"))
print(sum(1 for r in rows if r[3]), sum(r[3] or 0 for r in rows))
for r in rows[:8]+rows[-8:]: print(r)
