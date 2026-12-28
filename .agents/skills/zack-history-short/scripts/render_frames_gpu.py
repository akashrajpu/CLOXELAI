# Cloud render of the baked, packed shots blend with Cycles on the GPU.
# blender -b /srv/shots1582.blend -P render_frames_gpu.py -- <out_prefix> <first> <last> <width> <samples>
import bpy, sys, time
a = sys.argv[sys.argv.index("--") + 1:]
out, f0, f1, w, smp = a[0], int(a[1]), int(a[2]), int(a[3]), int(a[4])
sc = bpy.context.scene; r = sc.render
pr = bpy.context.preferences.addons["cycles"].preferences
for t in ("OPTIX", "CUDA"):
    try:
        pr.compute_device_type = t; pr.get_devices()
        if any(d.type == t for d in pr.devices): break
    except Exception: pass
for d in pr.devices: d.use = d.type != "CPU"
try: sc.cycles.denoising_use_gpu = True
except Exception: pass
sc.cycles.device = "GPU"; sc.cycles.samples = smp; sc.cycles.use_denoising = True
try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception: pass
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
r.resolution_x = w; r.resolution_y = int(w * 16 / 9) // 2 * 2; r.resolution_percentage = 100
r.use_persistent_data = True
r.image_settings.file_format = "PNG"
print("DEVICE", pr.compute_device_type, [d.name for d in pr.devices if d.use])
for f in range(f0, f1 + 1):
    t = time.time(); sc.frame_set(f); r.filepath = f"{out}_{f:04d}.png"
    bpy.ops.render.render(write_still=True); print("FRAME", f, round(time.time() - t, 1), flush=True)
