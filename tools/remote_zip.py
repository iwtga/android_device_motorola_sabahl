"""List or extract members of a remote zip using HTTP range requests."""
import http.client, io, sys, time, urllib.request, zipfile, concurrent.futures as cf, os
URL=sys.argv[1]
def fetch(req,tries=7):
    """Return (status, headers, body), retrying when the connection drops."""
    for n in range(tries):
        try:
            with urllib.request.urlopen(req,timeout=60) as f: return f.status,f.headers,f.read()
        except (OSError,http.client.HTTPException) as e:
            code=getattr(e,"code",None)
            if n==tries-1 or (code and code<500 and code!=429): raise
            wait=min(60,2**(n+1)); print(f"retry in {wait}s: {e}",file=sys.stderr); time.sleep(wait)
def rng(a,b):
    st,_,d=fetch(urllib.request.Request(URL,headers={"Range":f"bytes={a}-{b}","User-Agent":"curl/8"}))
    if st!=206 or len(d)!=b-a+1: raise SystemExit("server sent the wrong range")
    return d
class R(io.RawIOBase):
    def __init__(s):
        s.n=int(fetch(urllib.request.Request(URL,method="HEAD",headers={"User-Agent":"curl/8"}))[1]["Content-Length"])
        s.p=0
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p=o if w==0 else (s.p if w==1 else s.n)+o; return s.p
    def readinto(s,b):
        if s.p>=s.n: return 0
        d=rng(s.p,min(s.p+len(b),s.n)-1); b[:len(d)]=d; s.p+=len(d); return len(d)
z=lambda: zipfile.ZipFile(io.BufferedReader(R(),16<<20))
if len(sys.argv)==2:
    for i in z().infolist(): print(i.file_size,i.compress_size,i.filename)
else:
    out=sys.argv[2]
    def get(n):
        with z() as a, a.open(n) as s, open(os.path.join(out,os.path.basename(n)),"wb") as d:  # zipfile checks CRC
            while c:=s.read(4<<20): d.write(c)
        return n
    with cf.ThreadPoolExecutor(2) as ex:
        for n in ex.map(get,sys.argv[3:]): print("ok",n)
