import json,numpy as np,subprocess,wave
S=json.load(open("tl.json"));T=S[-1]["t"]+S[-1]["d"];sr=48000;n=int(T*sr)
def rd(f):return np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",f,"-ar","48000","-ac","1","-f","s16le","-"]),np.int16)/32768.
v=np.zeros(n)
for s in S:
    a=rd(f"v2/{s['id']}.wav");i=int(s["vo"]*sr);a=a[:n-i];v[i:i+len(a)]+=a
m0=rd("/root/.claude/uploads/b4f14b81-1111-512f-8ad8-4299abcd490f/ff80498b-1000734931.mp4")
# loop on the music's own beat, 1 s crossfades
beat=.832;hop=int(round(44/beat)*beat*sr);x=sr;seg=m0[:hop+x].copy();r=np.linspace(0,1,x);m=np.zeros(n+hop+x)
for k in range(int(n/hop)+1):
    q=seg.copy()
    if k:q[:x]*=np.sqrt(r)
    q[-x:]*=np.sqrt(1-r)[:x];i=k*hop;m[i:i+len(q)]+=q
m=m[:n]
env=np.convolve(np.abs(v),np.ones(4800)/4800,"same");env=np.clip(env/.03,0,1);k=9600;env=np.convolve(env,np.ones(k)/k,"same")
m*=.45*(1-.6*env)
fx=np.zeros(n);rng=np.random.default_rng(1);L=int(.4*sr);w=np.cumsum(rng.normal(size=L));w=np.diff(np.convolve(w-w.mean(),np.ones(30)/30,"same"),prepend=0);w/=np.abs(w).max();w*=np.hanning(L)
for s in S[1:]:
    i=int((s["t"]-.15)*sr);fx[i:i+L]+=w*.16
y=v*1.0+m+fx;f=int(1.2*sr);y[-f:]*=np.linspace(1,0,f);y=np.clip(y/max(1,np.abs(y).max()),-1,1)
w=wave.open("mix.wav","w");w.setparams((1,2,sr,0,"NONE",""));w.writeframes((y*32000).astype("<i2").tobytes())
