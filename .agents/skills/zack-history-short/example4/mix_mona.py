"""Sound for the Mona Lisa short: synthesised piano score + public-domain SFX on the shot cuts, voice ducking, -14 LUFS.
Run from the project: python mix_mona.py            -> voice/bed.wav (music+SFX only)
                     python mix_mona.py voice/vo.mp3 -> voice/mix.wav (with voice)
Copy it per video and move the put(...) SFX times to the new shot cuts."""
import numpy as np,subprocess,os,sys
SR=48000;D=36.6;N=int(SR*D);K=__import__('json').load(open('zack.json'))['skill']+'/../template/sfx/'
rng=np.random.default_rng(3)
def load(f,ss=0,t=None):
    c=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'];return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
def put(b,a,t,g=1,fi=.005,fo=.05,pan=0):
    i=max(0,int(t*SR));a=a[:max(0,N-i)].copy();n=len(a)
    if n<10:return
    f=min(int(fi*SR),n//2);o=min(int(fo*SR),n//2);a[:f]*=np.linspace(0,1,f)[:,None];a[-o:]*=np.linspace(1,0,o)[:,None];b[i:i+n]+=a*g*np.array([1-max(0,pan),1+min(0,pan)])
def lp(x,fc):
    X=np.fft.rfft(x,axis=0);f=np.fft.rfftfreq(len(x),1/SR);X*=(1/(1+(f/fc)**4))[:,None];return np.fft.irfft(X,len(x),axis=0)
def hp(x,fc): return x-lp(x,fc)
nz=lambda t:rng.standard_normal((int(t*SR),2)).astype(np.float32)
mus=np.zeros((N,2));sfx=np.zeros((N,2))
def note(m,d,v):
    f=440*2**((m-69)/12);t=np.arange(int(d*SR))/SR;y=sum(a*np.sin(2*np.pi*f*h*(1+.0004*h*h)*t+h)*np.exp(-t*(1.1+.75*h)*(f/260)**.4) for h,a in enumerate([1,.5,.22,.12,.06],1));y*=v*np.minimum(1,t/.006);return np.stack([y,np.roll(y,90)],1)
# score: D minor -> brighter F major end
B=60/72;ch=[(50,[62,65,69,74]),(46,[58,62,65,70]),(43,[58,62,67,70]),(45,[57,61,64,69])];last=[(41,[57,60,65,69]),(48,[60,64,67,72]),(41,[60,65,69,77])]
t=0;bar=0
while t<D-.5:
    end=t>=28.2;bs,ns=(last[min(2,int((t-28.2)/(4*B)))] if end else ch[bar%4])
    put(mus,note(bs,4.5,.16),t);put(mus,note(bs-12,4.5,.10),t)
    for k in range(8):
        if t<5 and k%2:continue
        put(mus,note(ns[[0,1,2,3,2,1,2,1][k]],2.4,.085+.03*(k==0)),t+k*B/2+rng.uniform(-.006,.01),pan=.3*np.sin(k))
    tt=np.arange(int(4.6*B*SR))/SR;e=np.sin(np.pi*tt/tt[-1])**.7
    pad=sum(np.sin(2*np.pi*440*2**((m-69)/12)*(1+dt)*tt+m) for m in ns[:3] for dt in(-.003,.003))*e*.011;put(mus,np.stack([pad,np.roll(pad,400)],1),t-.1 if t else 0)
    t+=4*B;bar+=1
ir=nz(2.2)*np.exp(-np.arange(int(2.2*SR))/SR*2.6)[:,None];ir=lp(ir,4200);L=N+len(ir)
def rev(x,g):
    return np.fft.irfft(np.fft.rfft(x,L,axis=0)*np.fft.rfft(ir,L,axis=0),L,axis=0)[:N]*g
mus+=rev(mus,.012)
CUT=[5.32,11.4,13.9,17.44,19.64,24.7,26.5,28.38,33.42]
fire=load(K+'fire.ogg');crowd=load(K+'crowd.ogg');clock=load(K+'clock.ogg')
put(sfx,fire[:int(5.3*SR)],0,.18,.2,.3);put(sfx,fire[int(6*SR):int(9.2*SR)],33.42,.16,.2,.8)
put(sfx,load(K+'kit/whoosh-slow-medium.ogg'),1.5,.30);put(sfx,load(K+'kit/boom-hit-medium.ogg'),5.28,.35)
def step(g,wood=1):
    a=lp(nz(.09),900 if wood else 1600)*np.exp(-np.arange(int(.09*SR))/SR*55)[:,None];return a*g
# footsteps sync: walk cycles (0.92 m/s, 1.2 m cycle -> step every .652 s)
for k in range(10):
    x=5.32+k*.652
    if x<11.3:put(sfx,step(1.1),x,1,pan=.15*(-1)**k)
put(sfx,load(K+'kit/whoosh-fast-soft.ogg'),9.35,.35);c=lp(hp(nz(.5),700),5000)*np.hanning(int(.5*SR))[:,None];put(sfx,c,9.3,.09)
put(sfx,crowd[:int(2.7*SR)],11.35,.32,.15,.3);put(sfx,load(K+'kit/faller-2s-soft.ogg'),11.4,.2)
for x in(13.92,14.1,14.28):put(sfx,lp(nz(.12),500)*np.exp(-np.arange(int(.12*SR))/SR*38)[:,None],x,1.6)
put(sfx,clock[:int(3.6*SR)],15.78,.5,.1,.2);th=lambda:lp(nz(.2),90)*np.exp(-np.arange(int(.2*SR))/SR*16)[:,None]
for k in range(3):put(sfx,th(),15.85+k*.62,5);put(sfx,th(),16.03+k*.62,3.4)
for k in range(7):put(sfx,step(.9-.1*k),17.5+k*.29,1,pan=.2+.04*k)
put(sfx,load(K+'kit/riser-2s-soft.ogg'),18.9,.25);put(sfx,load(K+'kit/boom-drop-soft.ogg'),20.45,.6);put(sfx,load(K+'kit/bass-rumble-long.ogg')[:int(1.6*SR)],20.4,.3,.1,.8)
for k in range(10):put(sfx,clock[int((k%3)*SR*1):int((k%3)*SR+.22*SR)],22.2+k*.25,.5)
for x in(22.95,23.7):put(sfx,load(K+'kit/props-page-turn.ogg'),x,.6)
put(sfx,load(K+'rooster.ogg',0,1.6),22.3,.08,.05,.4)
put(sfx,load(K+'kit/foley-paper-touch.ogg'),25.2,.5);put(sfx,load(K+'kit/boom-hit-medium.ogg'),26.48,.5);put(sfx,load(K+'kit/whoosh-fast-soft.ogg'),26.5,.4)
for k in range(4):put(sfx,step(1.3),26.5+k*.13)
tt=np.arange(int(1.4*SR))/SR;cl=sum(np.sin(2*np.pi*f*tt)*np.exp(-tt*d) for f,d in((310,5),(743,7),(1210,10),(2130,14)));cl=np.stack([cl,cl],1);put(sfx,cl,28.36,.16);put(sfx,lp(nz(.25),300)*np.exp(-np.arange(int(.25*SR))/SR*18)[:,None],28.36,3)
w=lp(nz(5.1),420);put(sfx,w,28.4,.10,.5,.6);put(sfx,load(K+'bell.oga',0,4),33.45,.05,.1,1.5)
sfx+=rev(sfx,.006)
vo='voice/vo.mp3';has=len(sys.argv)>1
if has:
    v=load(sys.argv[1]);v/=np.sqrt((v[np.abs(v).max(1)>.02]**2).mean());voi=np.zeros((N,2));put(voi,v,0,.14,.002,.02)
    e=lp((np.abs(voi).max(1,keepdims=True)>.01).astype(float),3);duck=1-.55*np.clip(e*1.3,0,1);bed=hp(mus*.29*duck+sfx*.42*(1-.55*np.clip(e*1.3,0,1)),70);out=voi+bed
else: out=mus*.8+sfx*.7
fo=int(.6*SR);out[-fo:]*=np.linspace(1,0,fo)[:,None]
o='voice/mix.wav' if has else 'voice/bed.wav'
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af',f'loudnorm=I={-14 if has else -20}:TP=-1.5:LRA=11','-ar','48000',o],stdin=subprocess.PIPE);p.communicate(out.astype(np.float32).tobytes());print(o,p.returncode,[round(float(np.abs(sfx[int(c*SR):int((c+.3)*SR)]).max()),3) for c in CUT],round(float(np.abs(mus).max()),2))
