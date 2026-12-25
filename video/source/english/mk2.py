import asyncio,subprocess,json,re,os,certifi
certifi.where=lambda:"/root/.ccr/ca-bundle.crt"
import edge_tts
from script2 import T,R
def sp(w):
    m=re.match(r"^(.*?)([.,?]*)$",w);return R.get(m[1],m[1])+m[2]
sem=asyncio.Semaphore(4);out={}
async def one(id,t):
    ws=t.split()
    async with sem:
        for k in range(4):
            try:
                b=[];f=open(f"v2/{id}.mp3","wb")
                async for c in edge_tts.Communicate(" ".join(map(sp,ws)),"en-US-AndrewMultilingualNeural",rate="+6%",boundary="WordBoundary",proxy=os.environ.get("HTTPS_PROXY")).stream():
                    if c["type"]=="audio":f.write(c["data"])
                    elif c["type"]=="WordBoundary":b.append((c["offset"]/1e7,c["duration"]/1e7,c["text"]))
                f.close();break
            except Exception as e:print("retry",id,str(e)[:80]);await asyncio.sleep(2)
    # align
    if len(b)!=len(ws):print("MISMATCH",id,len(b),len(ws),[x[2] for x in b])
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"v2/{id}.mp3","-ar","48000","-ac","1",f"v2/{id}.wav"],check=True)
    out[id]=[[w,b[min(i,len(b)-1)][0],b[min(i,len(b)-1)][0]+b[min(i,len(b)-1)][1]] for i,w in enumerate(ws)]
async def main():
    await asyncio.gather(*(one(i,t) for i,t in T.items()))
    json.dump({k:out[k] for k in T},open("words.json","w"),ensure_ascii=False)
    print({k:round(v[-1][2],1) for k,v in out.items()},sum(v[-1][2] for v in out.values()))
asyncio.run(main())
