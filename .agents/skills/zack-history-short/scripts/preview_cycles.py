"""Motion check without a GPU (workbench and EEVEE need OpenGL and fail in the cloud).
blender -b renders/shots.blend -P preview_cycles.py -- <out_dir> <step> [first] [last]
180x320, 3 samples, ~2.6 s/frame. Step 6 = 306 frames for a 60 s video (~13 min). Then grid.py."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index("--") + 1:]; out, step = a[0], int(a[1])
sc = bpy.context.scene; r = sc.render
f0 = int(a[2]) if len(a) > 2 else sc.frame_start; f1 = int(a[3]) if len(a) > 3 else sc.frame_end
r.engine = "CYCLES"; sc.cycles.samples = 3; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3
r.resolution_x = 180; r.resolution_y = 320; r.use_persistent_data = True
r.image_settings.file_format = "JPEG"; os.makedirs(out, exist_ok=True); t = time.time()
for f in range(f0, f1 + 1, step):
    sc.frame_set(f); r.filepath = os.path.join(out, f"p_{f:04d}.jpg"); bpy.ops.render.render(write_still=True)
print("PREVIEW_DONE", round(time.time() - t, 1))
