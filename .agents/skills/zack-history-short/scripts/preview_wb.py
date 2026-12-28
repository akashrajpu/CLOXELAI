# Fast motion preview: workbench (material colours + shadows), every frame, small.
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; w = int(a[1]) if len(a) > 1 else 270
sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_shadows = True; sh.show_cavity = True
sc.render.resolution_x = w; sc.render.resolution_y = int(w * 16 / 9) // 2 * 2
sc.render.image_settings.file_format = "JPEG"; sc.render.filepath = os.path.abspath(out) + "/p_"
bpy.ops.render.render(animation=True)
