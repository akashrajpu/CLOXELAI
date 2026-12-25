"""Initialize a Cartoon Blender New 3D Story project cleanly on macOS or Linux Cloud (Docker/Render).
Usage: python3 init_project.py <project_dir>
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_DIR / "scripts"
REPO_ROOT = SKILL_DIR.parent.parent.parent  # /app or /Users/mrakash/Desktop/CATELL
CB3D_ASSETS = REPO_ROOT / "cb3d_assets"
CACHE_STUDIO = REPO_ROOT / "horror_3d_studio"
RUNTIME_MODULES = REPO_ROOT / "cb3d_runtime/node_modules"
ZACK_CODE3D = REPO_ROOT / ".agents/skills/zack-history-short/code3d"


def find_chrome() -> str:
    for c in (
        os.getenv("CHROME"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        shutil.which("google-chrome"),
        "/usr/bin/chromium",
        "/usr/bin/google-chrome",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ):
        if c and os.path.exists(c):
            return c
    return "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


STILLS_MJS = """// Full-quality stills: node stills.mjs <width> <t1,t2,...> [tag] [aspect=16:9]
import {serve,launch,grab} from './shoot.mjs';
const w=+process.argv[2],ts=process.argv[3].split(',').map(Number),tag=process.argv[4]||'s',asp=process.argv[5]||'16:9';
const h=asp==='9:16'?Math.round(w*16/9):Math.round(w*9/16);
const port=8300+Math.floor(Math.random()*500),s=serve(port);
const[b,p]=await launch(`http://localhost:${port}/scene.html?w=${w}&h=${h}`,w,h);
let i=0;
for(const t of ts){const a=Date.now();await p.evaluate(t=>frame(t),t);await grab(p,`out/${tag}_${String(i++).padStart(2,'0')}.jpg`);console.log(t,Date.now()-a,'ms')}
await b.close();s.close();
"""

ANIMATIC_MJS = """// Rough motion check: node animatic.mjs [step=0.25] [aspect=16:9]
import {serve,launch,grab} from './shoot.mjs';
const st=+(process.argv[2]||.25),asp=process.argv[3]||'16:9';
const W=asp==='9:16'?270:480,H=asp==='9:16'?480:270;
const port=8800+Math.floor(Math.random()*500),s=serve(port);
const[b,p]=await launch(`http://localhost:${port}/scene.html?w=${W}&h=${H}&ao=0`,W,H);
const D=await p.evaluate('window.DUR');let i=0;
for(let t=0;t<D;t+=st){await p.evaluate(t=>frame(t),t);await grab(p,`out/an_${String(i++).padStart(3,'0')}.jpg`,.85)}
await b.close();s.close();console.log('frames',i);
"""

RENDER_MJS = """// Final render, one mp4 per shot: node render.mjs <port> <shot_list e.g. 0,2,4> [width=1280] [fps=24] [aspect=16:9] [ao=1]
import {serve,launch} from './shoot.mjs';import {spawn} from 'child_process';import fs from 'fs';
const port=+process.argv[2],list=process.argv[3].split(',').map(Number),W=+(process.argv[4]||1280),FPS=+(process.argv[5]||24),asp=process.argv[6]||'16:9',AO=process.argv[7]??'1';
const H=asp==='9:16'?Math.round(W*16/9):Math.round(W*9/16);
const s=serve(port);
const[b,p]=await launch(`http://localhost:${port}/scene.html?w=${W}&h=${H}&ao=${AO}`,W,H);
const CUT=await p.evaluate('CUT');fs.mkdirSync('seg',{recursive:true});
for(const k of list){
 const o=`seg/s${String(k).padStart(2,'0')}.mp4`;if(fs.existsSync(o))continue;
 const f0=Math.round(CUT[k]*FPS),f1=Math.round(CUT[k+1]*FPS);
 const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','medium','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-video_track_timescale','15360',o+'.tmp.mp4']);
 for(let f=f0;f<f1;f++){
  const d=await p.evaluate(t=>{frame(t);return document.querySelector('canvas').toDataURL('image/jpeg',.95)},Math.max(f/FPS,CUT[k]));
  if(!ff.stdin.write(Buffer.from(d.split(',')[1],'base64')))await new Promise(r=>ff.stdin.once('drain',r));
  if((f-f0)%30==0)console.log('shot',k,f-f0,'/',f1-f0,new Date().toISOString().slice(11,19));
 }
 ff.stdin.end();const c=await new Promise(r=>ff.on('close',r));
 if(c===0)fs.renameSync(o+'.tmp.mp4',o);console.log('done',k,c);
}
await b.close();s.close();console.log('ALL');
"""


def link_or_setup(proj: Path):
    proj.mkdir(parents=True, exist_ok=True)
    for d in ("web", "web/assets", "voice", "out", "out/ov", "seg"):
        (proj / d).mkdir(parents=True, exist_ok=True)

    # 1. Link node_modules (Docker cb3d_runtime or local horror_3d_studio)
    nm_src = RUNTIME_MODULES if RUNTIME_MODULES.exists() else (CACHE_STUDIO / "node_modules")
    if nm_src.exists() and not (proj / "node_modules").exists():
        os.symlink(nm_src, proj / "node_modules")

    # 2. Copy web runtime files (char.js, tex.js, scene.html, shoot.mjs)
    web_src = (CB3D_ASSETS / "web") if (CB3D_ASSETS / "web/char.js").exists() else (CACHE_STUDIO / "web")
    if web_src.exists():
        for wf in ("char.js", "tex.js", "scene.html"):
            if (web_src / wf).exists() and not (proj / "web" / wf).exists():
                shutil.copy2(web_src / wf, proj / "web" / wf)

    shoot_src = (CB3D_ASSETS / "shoot.mjs") if (CB3D_ASSETS / "shoot.mjs").exists() else (CACHE_STUDIO / "shoot.mjs")
    if shoot_src.exists() and not (proj / "shoot.mjs").exists():
        shutil.copy2(shoot_src, proj / "shoot.mjs")

    # 3. Link vendor if present locally
    if (CACHE_STUDIO / "vendor").exists() and not (proj / "vendor").exists():
        os.symlink(CACHE_STUDIO / "vendor", proj / "vendor")

    # 4. Write portable package.json & zack.json pointing to active Chrome/Chromium binary
    (proj / "package.json").write_text('{"name":"zack-project","private":true,"type":"commonjs"}\n', encoding="utf-8")
    (proj / "zack.json").write_text(
        json.dumps({"chrome": find_chrome(), "skill": str(ZACK_CODE3D)}, indent=1),
        encoding="utf-8",
    )

    # 5. Fallback to full setup.py only if node_modules wasn't available anywhere
    if not (proj / "node_modules").exists() and ZACK_CODE3D.exists():
        subprocess.run([sys.executable, str(ZACK_CODE3D / "setup.py"), str(proj)], check=True)

    (proj / "stills.mjs").write_text(STILLS_MJS, encoding="utf-8")
    (proj / "animatic.mjs").write_text(ANIMATIC_MJS, encoding="utf-8")
    (proj / "render.mjs").write_text(RENDER_MJS, encoding="utf-8")
    for helper in ("tts_director.py", "mix_audio.py", "render_overlays.mjs", "compose_video.py"):
        shutil.copy2(SCRIPTS_DIR / helper, proj / helper)

    print(f"RESULT: READY -> {proj}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    args = ap.parse_args()
    link_or_setup(Path(args.project_dir).resolve())
