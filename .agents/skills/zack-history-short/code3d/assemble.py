"""Join shot files + sound into the final video, then QA it.
python <skill>/code3d/assemble.py <name> [voice/mix.wav]   -> out/<name>.mp4 (1080x1920, ~30 MB) + flicker report"""
import sys,os,glob,subprocess as S
n=sys.argv[1];a=sys.argv[2] if len(sys.argv)>2 else 'voice/mix.wav';segs=sorted(glob.glob('seg/s[0-9][0-9].mp4'))
open('seg/list.txt','w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in segs))
S.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','seg/list.txt','-c','copy','out/pic.mp4'],check=True)
S.run(['ffmpeg','-v','error','-y','-i','out/pic.mp4','-i',a,'-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','21','-maxrate','18M','-bufsize','30M','-pix_fmt','yuv420p',
 '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',f'out/{n}.mp4'],check=True)
import cv2;c=cv2.VideoCapture(f'out/{n}.mp4');p=None;i=0;J=[]
while 1:
    o,f=c.read()
    if not o:break
    m=float(cv2.resize(f,(64,112),interpolation=cv2.INTER_AREA).mean())
    if p is not None and abs(m-p)>6:J.append(round(i/30,2))
    p=m;i+=1
print('frames',i,'shots',len(segs),'brightness jumps (should only be at cuts):',J)
S.run(['ffmpeg','-v','error','-y','-i',f'out/{n}.mp4','-vf','fps=1/1.2,scale=230:-1,tile=11x3','-frames:v','1',f'out/{n}_sheet.jpg'])
print('OUT',f'out/{n}.mp4',os.path.getsize(f'out/{n}.mp4')//1048576,'MB')
