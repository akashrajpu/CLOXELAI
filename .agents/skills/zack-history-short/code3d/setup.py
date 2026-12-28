"""One-time project setup for the CODE 3D engine (three.js, no Blender). Works on Linux, macOS and Windows.
Usage (the agent runs it, never the user):  python <skill>/code3d/setup.py <project_folder>
Needs: python 3.9+, node 18+, git, ffmpeg, internet to npm + GitHub. Ends with 'RESULT: READY'."""
import os,sys,shutil,subprocess,glob,json,platform
SK=os.path.dirname(os.path.abspath(__file__)); P=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else 'zack_project')
os.makedirs(P,exist_ok=True); os.chdir(P)
WIN=platform.system()=='Windows'; ok=True
def run(c,**k):
    print('$',c if isinstance(c,str) else ' '.join(c),flush=True); return subprocess.run(c,shell=isinstance(c,str),**k)
def need(x):
    global ok
    if not shutil.which(x): print('MISSING:',x,'-> install it (node from nodejs.org, ffmpeg from ffmpeg.org, git from git-scm.com)'); ok=False
for x in ('node','npm','git','ffmpeg','ffprobe'): need(x)
if not ok: sys.exit('RESULT: NOT READY')
run([sys.executable,'-m','pip','install','-q','numpy','pillow','opencv-python-headless']+([] if WIN else ['--break-system-packages']))
for d in ('web/assets','seg','out','voice','vendor'): os.makedirs(d,exist_ok=True)
if not os.path.exists('package.json'): open('package.json','w').write('{"name":"zack-project","private":true,"type":"commonjs"}')
run('npm i -s three@0.187 puppeteer-core@24')
# MakeHuman CC0 data: body mesh, morph targets, skeleton + weights (GitHub) and clothes/hair/skins in three.js format (npm)
if not os.path.exists('vendor/makehuman/makehuman/data/3dobjs/base.obj'):
    run('git clone -q --depth 1 https://github.com/makehumancommunity/makehuman vendor/makehuman',env={**os.environ,'GIT_LFS_SKIP_SMUDGE':'1'})
if not os.path.exists('vendor/mhdata/package/public/data'):
    os.makedirs('vendor/mhdata',exist_ok=True); run('npm pack -s makehuman-data',cwd='vendor/mhdata')
    t=glob.glob('vendor/mhdata/makehuman-data-*.tgz')[0]; run(['tar','xzf',os.path.basename(t)],cwd='vendor/mhdata')
# Chrome for rendering: an installed Chrome/Chromium/Edge, else download chrome-headless-shell
cands=[os.environ.get('CHROME','')]+glob.glob('/opt/pw-browsers/chromium*/chrome-linux*/chrome')+glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium*/chrome-linux*/chrome'))+[
 r'C:\Program Files\Google\Chrome\Application\chrome.exe',r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
 '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/usr/bin/google-chrome','/usr/bin/chromium','/usr/bin/chromium-browser']
ch=next((c for c in cands if c and os.path.exists(c)),None)
if not ch:
    run('npx -y @puppeteer/browsers install chrome-headless-shell@stable --path vendor/chrome')
    ch=next(iter(glob.glob('vendor/chrome/chrome-headless-shell/*/*/chrome-headless-shell*')),None)
for f in ('char.js','tex.js'): shutil.copy(f'{SK}/{f}','web/'+f)
for f in ('shoot.mjs','stills.mjs','animatic.mjs','render.mjs'): shutil.copy(f'{SK}/{f}',f)
open('web/scene.html','w').write('<!doctype html><body style="margin:0;background:#000"><script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script><script type="module" src="scene.js"></script>')
json.dump({'chrome':ch,'skill':SK},open('zack.json','w'),indent=1)
chk={'three':os.path.exists('node_modules/three/build/three.module.js'),'puppeteer':os.path.exists('node_modules/puppeteer-core'),
 'makehuman':os.path.exists('vendor/makehuman/makehuman/data/rigs/default.mhskel'),'clothes':os.path.exists('vendor/mhdata/package/public/data/proxies/clothes'),'chrome':bool(ch)}
print(chk); print('PROJECT',P); print('RESULT: READY' if all(chk.values()) else 'RESULT: NOT READY')
