"""Render the 1582 short on Modal L40S GPUs (Cycles), frames in chunks over up to 10 GPUs.
  modal run modal_render.py --out test --frames 25,335,944
  modal run modal_render.py --out final
Frames land in Volume VOL_NAME under /<out>/f_<frame>.png ; download: modal volume get zack-history-vol <out> <dir>
"""
import os, modal
# change these per project (or set env ZH_PROJECT)
APP_NAME = os.environ.get("ZH_PROJECT", "zack-history") + "-render"
VOL_NAME = os.environ.get("ZH_PROJECT", "zack-history") + "-vol"
HERE = os.path.dirname(os.path.abspath(__file__))
image = (modal.Image.debian_slim(python_version="3.11")
         .apt_install("wget", "xz-utils", "libxi6", "libxrender1", "libxkbcommon0", "libsm6", "libgl1", "libegl1",
                      "libxxf86vm1", "libxfixes3", "libx11-6", "libglib2.0-0")
         .run_commands("wget -q https://download.blender.org/release/Blender5.2/blender-5.2.2-linux-x64.tar.xz -O /tmp/b.tar.xz",
                       "mkdir -p /opt/blender && tar -xf /tmp/b.tar.xz -C /opt/blender --strip-components=1 && rm /tmp/b.tar.xz")
         .env({"NVIDIA_DRIVER_CAPABILITIES": "all"})
         .add_local_dir(os.path.join(HERE, "modal_src"), "/srv"))
vol = modal.Volume.from_name(VOL_NAME, create_if_missing=True)
app = modal.App(APP_NAME, image=image)

@app.function(gpu="L40S", timeout=3600, volumes={"/vol": vol}, max_containers=10)
def render(f0: int, f1: int, out: str, width: int, samples: int):
    import subprocess, time
    t0 = time.time(); os.makedirs(f"/vol/{out}", exist_ok=True)
    r = subprocess.run(["/opt/blender/blender", "-b", "/srv/shots1582.blend", "-P", "/srv/render_frames_gpu.py", "--",
                        f"/vol/{out}/f", str(f0), str(f1), str(width), str(samples)], capture_output=True, text=True)
    vol.commit()
    log = (r.stdout + r.stderr).splitlines()
    bad = [l for l in log if "Traceback" in l or "Error" in l][:6]
    fr = [l for l in log if l.startswith("FRAME") or l.startswith("DEVICE")]
    return f0, f1, fr[:1] + fr[-1:], round(time.time() - t0, 1), bad

@app.local_entrypoint()
def main(out: str = "final", frames: str = "", width: int = 1080, samples: int = 96, first: int = 1, last: int = 968, chunks: int = 10):
    if frames: jobs = [(int(f), int(f), out, width, samples) for f in frames.split(",")]
    else:
        n = last - first + 1; per = -(-n // chunks)
        jobs = [(first + i * per, min(last, first + (i + 1) * per - 1), out, width, samples) for i in range(chunks)]
    print(len(jobs), "jobs")
    for r in render.starmap(jobs): print("chunk", r, flush=True)
