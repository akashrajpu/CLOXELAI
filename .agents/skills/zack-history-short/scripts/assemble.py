"""frames (renders/final/f_####.png) -> camera look -> + mix.wav -> captions -> out/final.mp4
python assemble.py [frames_dir]"""
import subprocess, json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
FR = sys.argv[1] if len(sys.argv) > 1 else H + "/renders/final"
os.makedirs(H + "/out", exist_ok=True)
base = H + "/out/base.mp4"
# real-camera look, same recipe as post.py: soft lens, glow, vignette, moving film grain
look = ("format=gbrp,split=3[a][b][c];[b]gblur=sigma=0.7[soft];[a][soft]blend=all_expr='A*0.65+B*0.35'[s1];"
        "[c]curves=all='0/0 0.72/0 1/1',gblur=sigma=18[gl];[s1][gl]blend=all_mode=screen:all_opacity=0.45[s2];"
        "[s2]vignette=angle=0.5:mode=forward,noise=c0s=5:c0f=t,format=yuv420p")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", FR + "/f_%04d.png", "-i", H + "/voice/mix.wav",
                "-filter_complex", f"[0:v]{look}[v]", "-map", "[v]", "-map", "1:a",
                "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-c:a", "aac", "-b:a", "192k", "-shortest", base], check=True)
w = json.load(open(H + "/voice/words.json")); w = w["words"] if isinstance(w, dict) else w
tj = H + "/voice/captions_in.json"
json.dump({"segments": [{"words": w}]}, open(tj, "w"))
CAP = H + "/captions.py"
subprocess.run([sys.executable, CAP, base, tj, H + "/out/final.mp4", "--words", "3", "--upper"], check=True)
print("final ->", H + "/out/final.mp4")
