"""Rendered frames -> 1080x1920 (lanczos + sharpen) -> real-camera look -> + voice/mix.wav -> out/final.mp4
python finalize.py <frames_dir> [name] [--captions]
NO captions by default (the user's rule). --captions adds 3-word UPPERCASE captions from voice/words.json."""
import subprocess, json, os, sys, shutil
H = os.path.dirname(os.path.abspath(__file__)); src = os.path.abspath(sys.argv[1])
name = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else "final"
os.makedirs(H + "/out", exist_ok=True); base = H + "/out/base.mp4"
look = ("scale=1080:1920:flags=lanczos,unsharp=5:5:0.55,format=gbrp,split=3[a][b][c];[b]gblur=sigma=0.7[soft];"
        "[a][soft]blend=all_expr='A*0.75+B*0.25'[s1];[c]curves=all='0/0 0.72/0 1/1',gblur=sigma=18[gl];"
        "[s1][gl]blend=all_mode=screen:all_opacity=0.4[s2];[s2]vignette=angle=0.5:mode=forward,noise=c0s=2:c0f=t,format=yuv420p")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", src + "/f_%04d.png", "-i", H + "/voice/mix.wav",
                "-filter_complex", f"[0:v]{look}[v]", "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", base], check=True)
if "--captions" in sys.argv:
    w = json.load(open(H + "/voice/words.json")); out = []
    for x in w:                     # glue whisper's split tokens: "36" ",000" / "mother" "-in" "-law"
        if out and x["w"][:1] in "-,.": out[-1] = {"w": out[-1]["w"] + x["w"], "s": out[-1]["s"], "e": x["e"]}
        else: out.append(dict(x))
    tj = H + "/voice/captions_in.json"; json.dump({"segments": [{"words": out}]}, open(tj, "w"))
    subprocess.run([sys.executable, H + "/captions.py", base, tj, H + f"/out/{name}.mp4", "--words", "3", "--upper"], check=True)
else:
    shutil.copy(base, H + f"/out/{name}.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", H + f"/out/{name}.mp4", "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264",
                "-crf", "23", "-preset", "medium", "-c:a", "copy", "-movflags", "+faststart", H + f"/out/{name}_share.mp4"], check=True)
print("final ->", H + f"/out/{name}.mp4", "| share copy ->", H + f"/out/{name}_share.mp4")
