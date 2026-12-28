import json,os,re,struct,sys,shutil
# MakeHuman (CC0 assets) -> one .json + .bin per character for three.js: skinned mesh, 4 bone weights,
# face morphs (expression units), clothes, hair, eyes, an optional long smock built from the helper mesh.
import numpy as np
# Run from the PROJECT folder made by setup.py:  python <skill>/code3d/bake.py cast_<name>.py
PROJ=os.getcwd()+'/'
R=PROJ+'vendor/makehuman/makehuman/data/'; P=PROJ+'vendor/mhdata/package/public/data/proxies/'; SK=PROJ+'vendor/mhdata/package/public/data/skins/'
OUT=PROJ+'web/assets/'; os.makedirs(OUT,exist_ok=True)
for _e in ('brown_eye','brownlight_eye','blue_eye','green_eye','lightblue_eye'):
    _f=P+'eyes/HighPolyEyes/textures/'+_e+'.png'
    if os.path.exists(_f): shutil.copy(_f,OUT)
V=[];VT=[];F={};cur=None
for l in open(R+'3dobjs/base.obj'):
    s=l.split()
    if not s: continue
    if s[0]=='v':V.append([float(x) for x in s[1:4]])
    elif s[0]=='vt':VT.append([float(x) for x in s[1:3]])
    elif s[0]=='g':cur=s[1]
    elif s[0]=='f':F.setdefault(cur,[]).append([[int(y)-1 for y in (x.split('/')[:2])] for x in s[1:]])
V=np.array(V);VT=np.array(VT);NV=len(V)
TC={}
def tgt(n):
    if n not in TC:
        d=np.zeros((NV,3))
        for l in open(R+'targets/'+n+'.target'):
            if l.startswith('#') or not l.strip(): continue
            a=l.split(); d[int(a[0])]=[float(x) for x in a[1:4]]
        TC[n]=d
    return TC[n]
skel=json.load(open(R+'rigs/default.mhskel')); W=json.load(open(R+'rigs/default_weights.mhw'))['weights']
order=[];
def add(b):
    if b in order:return
    p=skel['bones'][b]['parent']
    if p: add(p)
    order.append(b)
for b in skel['bones']: add(b)
BI={b:i for i,b in enumerate(order)}
WM=np.zeros((NV,len(order)),np.float32)
for b,l in W.items():
    for v,w in l: WM[v,BI[b]]=w
def top4(M):
    idx=np.argsort(-M,1)[:,:4]; w=np.take_along_axis(M,idx,1); s=w.sum(1,keepdims=True); s[s==0]=1
    return idx.astype(np.uint16),(w/s).astype(np.float32)
EXP=[f[:-7] for f in sorted(os.listdir(R+'targets/expression/units/caucasian')) if not f.startswith('neck')]
def vnorm(v,tris):
    n=np.zeros_like(v); a=np.cross(v[tris[:,1]]-v[tris[:,0]],v[tris[:,2]]-v[tris[:,0]])
    for k in range(3): np.add.at(n,tris[:,k],a)
    l=np.linalg.norm(n,axis=1,keepdims=True);l[l==0]=1
    return n/l
class Pack:
    def __init__(s): s.buf=bytearray(); s.meta={'parts':[]}
    def arr(s,a):
        while len(s.buf)%4: s.buf.append(0)
        o=len(s.buf); s.buf+=a.tobytes(); return [o,a.size]
def emit(pk,name,v,uv,polys,M,morphs):
    """polys: list of [[vi,ti],...]"""
    tris=[];key={};vi=[];ti=[]
    def k(c):
        c=tuple(c)
        if c not in key: key[c]=len(vi); vi.append(c[0]); ti.append(c[1])
        return key[c]
    bt=[]
    for p in polys:
        ids=[k(c) for c in p]
        for j in range(1,len(p)-1):
            if p[0][0]==p[j][0] or p[j][0]==p[j+1][0] or p[0][0]==p[j+1][0]: continue
            tris.append([ids[0],ids[j],ids[j+1]]); bt.append([p[0][0],p[j][0],p[j+1][0]])
    bt=np.array(bt); vi=np.array(vi); ti=np.array(ti)
    n=vnorm(v,bt); idx,w=top4(M[vi])
    e={'name':name,'pos':pk.arr((v[vi]).astype(np.float32)),'nrm':pk.arr(n[vi].astype(np.float32)),'uv':pk.arr(uv[ti].astype(np.float32)),
       'idx':pk.arr(np.array(tris).astype(np.uint32)),'si':pk.arr(idx),'sw':pk.arr(w),'morphs':{}}
    for mn,d in morphs.items():
        if np.abs(d[vi]).max()<0.0005: continue
        dn=vnorm(v+d,bt)-n
        e['morphs'][mn]=[pk.arr(d[vi].astype(np.float32)),pk.arr(dn[vi].astype(np.float32))]
    pk.meta['parts'].append(e)
def bake(name,macro,face,proxies,smock=None,skin='young_caucasian_male/textures/young_lightskinned_male_diffuse2.png'):
    v=V.copy()
    for t,w in {**macro,**face}.items(): v=v+tgt(t)*w
    miny=v[[c[0] for f in F['body'] for c in f]][:,1].min()
    v=(v-[0,miny,0])*0.1
    ex={e:tgt('expression/units/caucasian/'+e)*0.1 for e in EXP}
    pk=Pack(); dele=np.zeros(NV,bool); items=[]
    for kind,pn in proxies:
        d=json.load(open(f'{P}{kind}/{pn}/{pn}.json')); md=d['metadata']
        ref=np.array(d['ref_vIdxs']);wt=np.array(d['weights']);of=np.array(d['offsets'])*0.1
        pv=(v[ref]*wt[...,None]).sum(1)+of
        Mx=np.clip((WM[ref]*wt[...,None]).sum(1),0,None)
        mo={e:(x[ref]*wt[...,None]).sum(1) for e,x in ex.items()}
        dv=md.get('deleteVerts'); 
        if dv and len(dv)>=NV and kind=='clothes': dele|=np.array(dv[:NV]).astype(bool)
        # three.js json v3 faces
        f=d['faces'];i=0;polys=[];uv=np.array(d['uvs'][0]).reshape(-1,2)
        while i<len(f):
            t=f[i];i+=1;nq=4 if t&1 else 3; vs=f[i:i+nq];i+=nq
            if t&2:i+=1
            ts=[0]*nq
            if t&4:i+=1
            if t&8: ts=f[i:i+nq];i+=nq
            if t&16:i+=1
            if t&32:i+=nq
            if t&64:i+=1
            if t&128:i+=nq
            polys.append([[a,b] for a,b in zip(vs,ts)])
        m=d['materials'][0]; tex={}
        for a in ('mapDiffuse','mapNormal','mapAO'):
            if m.get(a):
                fn=f'{P}{kind}/{pn}/{m[a]}'
                if os.path.exists(fn): shutil.copy(fn,OUT+os.path.basename(fn)); tex[a]=os.path.basename(fn)
        if pn.startswith('shoes'): polys=[p for p in polys if pv[[c[0] for c in p]][:,1].mean()<.135]
        if pn=='male_casualsuit01' and smock:
            yc=lambda p: pv[[c[0] for c in p]][:,1].mean()
            hy=v[skel['joints']['upperleg01.L____head']].mean(0)[1]+.03
            ax=lambda p: abs(pv[[c[0] for c in p]][:,0]).mean()
            bot=[p for p in polys if yc(p)<hy and ax(p)<.32]; ids=set(map(id,bot))
            emit(pk,'shirt',pv,uv,[p for p in polys if id(p) not in ids],Mx,mo); pk.meta['parts'][-1].update(tex=tex,kind=kind)
            polys=bot
        emit(pk,pn,pv,uv,polys,Mx,mo); pk.meta['parts'][-1].update(tex=tex,kind=kind)
    # body
    bp=[p for p in F['body'] if not all(dele[c[0]] for c in p)]
    hh=v[skel['joints']['upperleg01.L____head']].mean(0)[1]; an=v[skel['joints']['foot.L____head']].mean(0)[1]
    bp=[p for p in bp if not (an-.03<v[[c[0] for c in p]][:,1].mean()<hh and abs(v[[c[0] for c in p]][:,0]).mean()<.4)]
    ny=v[skel['joints']['neck01____head']].mean(0)[1]; bt=np.array([[p[0][0],p[1][0],p[2][0]] for p in F['body']]); bn=vnorm(v,bt)
    kk=np.clip((ny+.035-v[:,1])/.03,0,1)*np.clip((v[:,1]-1.1)/.05,0,1)*(np.abs(v[:,0])<.3); vb=v-bn*(kk*.009)[:,None]
    emit(pk,'body',vb,VT,bp,WM,ex); pk.meta['parts'][-1].update(tex={'mapDiffuse':name+'_skin.png'},kind='skin')
    shutil.copy(SK+skin,OUT+name+'_skin.png')
    if smock:
        off,yl,yh,sleeve=smock['off'],smock['lo'],smock['hi'],smock.get('sleeve',.0)
        tri=[];
        T=F['helper-tights']+F['helper-skirt']
        allp=np.array([[p[0][0],p[1][0],p[2][0]] for p in F['helper-tights']])
        n=vnorm(v,np.vstack([allp,np.array([[p[0][0],p[2][0],p[3][0]] for p in F['helper-tights'] if len(p)>3])]))
        sn=vnorm(v,np.array([[p[0][0],p[1][0],p[2][0]] for p in F['helper-skirt']]))
        isS=np.zeros(NV,bool); isS[[c[0] for p in F['helper-skirt'] for c in p]]=1
        wristx=abs(v[skel['joints']['wrist.L____head']].mean(0)[0]); hip=v[skel['joints']['upperleg01.L____head']].mean(0)[1]; neck=v[skel['joints']['neck01____head']].mean(0)[1]
        sv=v+np.where(isS[:,None],sn,n)*off*np.where(v[:,1]>neck-.03,smock.get('col',1),1)[:,None]
        polys=[]
        for p in F['helper-tights']:
            c=v[[q[0] for q in p]].mean(0)
            sd='L' if c[0]>0 else 'R'; W0=v[skel['joints'][f'wrist.{sd}____head']].mean(0); E0=v[skel['joints'][f'lowerarm01.{sd}____head']].mean(0); ad=(W0-E0)/np.linalg.norm(W0-E0)
            if c[1]<neck+yh and np.dot(c-W0,ad)<-.012 and (c[1]>hip+.02 or abs(c[0])>.28): polys.append(p)
        for p in F['helper-skirt']:
            c=v[[q[0] for q in p]].mean(0)
            if c[1]>hip-yl: polys.append(p)
        emit(pk,'smock',sv,np.c_[sv[:,0]+.5,sv[:,1]*.5],[[[q[0],q[0]] for q in p] for p in polys],WM,{}); pk.meta['parts'][-1].update(tex={},kind='smock')
    J={j:v[ix].mean(0) for j,ix in skel['joints'].items()}
    pk.meta['bones']=[{'name':b,'parent':BI.get(skel['bones'][b]['parent'],-1),'head':J[skel['bones'][b]['head']].tolist(),'tail':J[skel['bones'][b]['tail']].tolist()} for b in order]
    pk.meta['height']=float(v[[c[0] for f in F['body'] for c in f]][:,1].max())
    open(OUT+name+'.bin','wb').write(pk.buf); json.dump(pk.meta,open(OUT+name+'.json','w'))
    print(name,pk.meta['height'],len(pk.buf)//1024,'KB',[ (p['name'],p['idx'][1]//3,len(p['morphs'])) for p in pk.meta['parts']])
def mac(young,old,musc=.5,wt=.5,hv=0):
    m={}
    for a,k in(('young',young),('old',old)):
        if k: m['macrodetails/caucasian-male-'+a]=k; 
        for mu,kw in (('averagemuscle',1-abs(musc-.5)*2),('maxmuscle',max(0,musc*2-1)),('minmuscle',max(0,1-musc*2))):
            for w,kk in (('averageweight',1-abs(wt-.5)*2),('maxweight',max(0,wt*2-1)),('minweight',max(0,1-wt*2))):
                if k*kw*kk: m[f'macrodetails/universal-male-{a}-{mu}-{w}']=k*kw*kk
    return m
def two(s,w): return {f'{s.split("/")[0]}/l-{s.split("/")[1]}':w,f'{s.split("/")[0]}/r-{s.split("/")[1]}':w}
base=[('eyes','HighPolyEyes'),('eyelashes','Eyelashes01'),('teeth','Teeth_Base')]
if __name__=='__main__':
    if len(sys.argv)<2: sys.exit('usage: python bake.py cast_<name>.py   (see example4/cast_mona.py)')
    exec(open(sys.argv[1]).read())
