"""Final render on Claude's cloud CPU (no GPU): Cycles, small frame, denoised, resumable.
blender -b renders/shots.blend -P render_cloud.py -- <out_dir> [first] [last] [width] [samples]
Skips frames that exist; a .lock file marks the frame in progress. ~15-25 s/frame at 432x768 on 2 cores."""
import bpy, os, sys, time
a = sys.argv[sys.argv.index("--") + 1:]
D = os.path.abspath(a[0]); sc = bpy.context.scene; r = sc.render; c = sc.cycles
f0 = int(a[1]) if len(a) > 1 else sc.frame_start; f1 = int(a[2]) if len(a) > 2 else sc.frame_end
W = int(a[3]) if len(a) > 3 else 432; SPP = int(a[4]) if len(a) > 4 else 12
os.makedirs(D, exist_ok=True)
r.engine = "CYCLES"; r.use_persistent_data = True; r.resolution_x = W; r.resolution_y = int(W * 16 / 9) // 2 * 2; r.resolution_percentage = 100
c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.05; c.use_denoising = True
c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 4; c.transparent_max_bounces = 8
c.caustics_reflective = False; c.caustics_refractive = False; c.blur_glossy = 1.0
try: c.denoiser = "OPENIMAGEDENOISE"
except Exception: pass
r.image_settings.file_format = "PNG"
for f in range(f0, f1 + 1):
    p = f"{D}/f_{f:04d}.png"; lock = p + ".lock"
    if os.path.exists(p) or os.path.exists(lock): continue
    open(lock, "w").close(); t = time.time()
    sc.frame_set(f); r.filepath = p; bpy.ops.render.render(write_still=True); os.remove(lock)
    print("FRAME", f, round(time.time() - t, 1), flush=True)
print("ALL_DONE", flush=True)
