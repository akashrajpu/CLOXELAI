"""Word timings for a voiceover the user uploaded (when ElevenLabs gave none).
python <skill>/code3d/words.py voice/vo.mp3 "<the script text>"  -> voice/words.json [{w,s,e}]
Uses faster-whisper if it can be installed; otherwise spreads the script words over the speech found by silence detection."""
import sys,json,re,subprocess as S
f,script=sys.argv[1],(sys.argv[2] if len(sys.argv)>2 else '')
try:
    S.run([sys.executable,'-m','pip','install','-q','faster-whisper','soundfile'],check=True,capture_output=True)
    from faster_whisper import WhisperModel
    S.run(['ffmpeg','-v','error','-y','-i',f,'-ar','16000','-ac','1','voice/vo16.wav'],check=True)
    m=WhisperModel('base.en',compute_type='int8');seg,_=m.transcribe('voice/vo16.wav',word_timestamps=True,initial_prompt=script[:200] or None)
    W=[{'w':w.word.strip(),'s':round(w.start,3),'e':round(w.end,3)} for s in seg for w in s.words]
except Exception as ex:
    print('whisper unavailable ->',str(ex)[:80],'; using silence-based timing')
    o=S.run(['ffmpeg','-i',f,'-af','silencedetect=-35dB:0.18','-f','null','-'],capture_output=True,text=True).stderr
    d=float(S.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
    ss=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',o)];se=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
    sp=[];t=se.pop(0) if ss and ss[0]<.05 and se else 0
    if ss and ss[0]<.05: ss.pop(0)
    for a,b in zip(ss,se+[d]): sp.append((t,a));t=b
    if t<d-.05: sp.append((t,d))
    # phrases (split at , . ! ? ... ) are matched to speech spans in order by length, then words spread by letters
    ph=[p.split() for p in re.split(r'(?<=[,.!?;:])\s+',script.strip()) if p.split()]
    sl=[b-a for a,b in sp];T=sum(sl);cs=[sum(sl[:j+1])/T for j in range(len(sp))]
    pl=[sum(len(w) for w in p) for p in ph];P=sum(pl);cp=[sum(pl[:i+1])/P for i in range(len(ph))]
    # DP: split phrases and spans into the same number of consecutive groups; a group's share of letters should
    # match its share of speech time; merges cost a little so pauses land on punctuation whenever they can
    import functools
    LP=[0]+[sum(pl[:k+1])/P for k in range(len(ph))];LS=[0]+[sum(sl[:k+1])/T for k in range(len(sp))]
    INF=1e9;nP,nS=len(ph),len(sp);D=[[INF]*(nS+1) for _ in range(nP+1)];B={};D[0][0]=0
    for a in range(1,nP+1):
        for b in range(1,nS+1):
            for a0 in range(max(0,a-6),a):
                for b0 in range(max(0,b-6),b):
                    if D[a0][b0]>=INF: continue
                    c=D[a0][b0]+((LP[a]-LP[a0])-(LS[b]-LS[b0]))**2+.0004*((a-a0-1)+(b-b0-1))
                    if c<D[a][b]: D[a][b]=c;B[a,b]=(a0,b0)
    G=[];a,b=nP,nS
    while a>0: a0,b0=B[a,b];G.append([[w for p in ph[a0:a] for w in p],sp[b0:b]]);a,b=a0,b0
    G.reverse()
    W=[]
    for ws,segs in G:
        dur=sum(b-a for a,b in segs);L=sum(len(w) for w in ws);u=0
        def at(x,segs=segs):
            for a,b in segs:
                if x<=b-a: return a+x
                x-=b-a
            return segs[-1][1]
        for w in ws:
            s0=at(u/L*dur);u+=len(w);W.append({'w':w,'s':round(s0,3),'e':round(at(u/L*dur),3)})
json.dump(W,open('voice/words.json','w'),indent=0);print(len(W),'words ->',' '.join(f"{w['w']}@{w['s']}" for w in W[:12]),'...')
