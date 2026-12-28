import numpy as np
from scipy.signal import fftconvolve,butter,sosfilt
from scipy.io import wavfile
sr=48000;D=24;N=sr*D;B=60/72;L=np.zeros((N+sr*4,2));Rv=np.zeros_like(L);rg=np.random.default_rng(3)
f=lambda m:440*2**((m-69)/12)
def add(x,t,g,pan=0,rev=.3):
    i=int(t*sr);x=x[:len(L)-i];s=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*g;L[i:i+len(x)]+=s;Rv[i:i+len(x)]+=s*rev
def pluck(m,d=2.2):
    t=np.arange(int(d*sr))/sr;y=sum(a*np.sin(2*np.pi*f(m)*k*t)*np.exp(-t*(2.2+1.6*k)) for k,a in((1,1),(2,.45),(3,.22),(4.02,.12),(6.1,.05)));return y*np.minimum(t/.004,1)
def pad(ms,d):
    t=np.arange(int((d+1.2)*sr))/sr;y=0
    for m in ms:
        for c in(-.06,.05,.0):
            for k in range(1,7): y=y+np.sin(2*np.pi*f(m+c)*k*t+rg.random()*6)/k**1.7
    e=np.minimum(t/.7,1)*np.clip((d+1.2-t)/1.2,0,1);return y*e/len(ms)/3
def kick():
    t=np.arange(int(.7*sr))/sr;return np.sin(2*np.pi*(46*t+9*(1-np.exp(-t*28))/1.6))*np.exp(-t*6)
def noise(d,lo,hi,up):
    t=np.arange(int(d*sr))/sr;x=sosfilt(butter(2,[lo,hi],'band',fs=sr,output='sos'),rg.standard_normal(len(t)));k=t/d;return x*(k**2.5*np.clip((1-k)/.05,0,1) if up else np.exp(-t*3.2)*np.minimum(t/.01,1))
ch=[[50,57,62,65],[46,53,58,65],[53,57,60,65],[48,55,60,64],[50,57,62,65],[46,53,58,62],[50,57,62,69],[50,57,62]]
ar=[[74,77,81,77,86,81,77,81],[74,77,82,77,86,82,77,74],[72,77,81,77,84,81,77,81],[72,76,79,76,84,79,76,79],[74,77,81,86,89,86,81,77],[74,77,82,86,89,86,82,77],[74,81,86,81,0,0,0,0]]
for b in range(7):
    t=b*4*B;add(pad(ch[b],4*B),t,.20,0,.5);add(pad([ch[b][0]-12],4*B),t,.13,0,.05)
    for i,m in enumerate(ar[b]):
        if m and not(b==0 and i<2): add(pluck(m),t+i*B/2,.17 if i%2 else .22,(-.4,.4)[i%2],.55)
    if 1<=b<6:
        for i in(0,2): add(kick(),t+i*B,.5,0,.04)
        for i in range(8): add(noise(.09,6000,14000,False),t+i*B/2,.018 if i%2 else .03,.3)
for t in(1,2,3,4,5,6):
    T=t*4*B;add(noise(1.1,400,5000,True),T-1.1,.16,0,.4);add(noise(1.6,2000,12000,False),T,.10,0,.6);add(kick(),T,.5,0,.2)
    for j,m in enumerate((86,89,93,98)): add(pluck(m,2.5),T+j*.05,.07,(-.6,.6)[j%2],.8)
for m in(62,69,74,81): add(pluck(m,3),21.75,.16,0,.7)
n=int(2.6*sr);ir=rg.standard_normal((n,2))*np.exp(-np.arange(n)/sr*2.6)[:,None];ir=sosfilt(butter(1,5500,fs=sr,output='sos'),ir,axis=0)
w=np.stack([fftconvolve(Rv[:,c],ir[:,c])[:len(L)] for c in(0,1)],1);w*=.55*np.abs(L).max()/np.abs(w).max()
y=(L+w)[:N];t=np.arange(N)/sr;y*=(np.minimum(t/.05,1)*np.clip((23.9-t)/1.9,0,1)**1.3)[:,None];y=np.tanh(y/np.abs(y).max()*1.6);wavfile.write('mus.wav',sr,(y*.8*32767).astype(np.int16))
