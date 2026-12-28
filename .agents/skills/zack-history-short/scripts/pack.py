import bpy, sys
out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.file.make_paths_absolute(); bpy.ops.file.pack_all()
missing = [i.filepath for i in bpy.data.images if i.source == "FILE" and not i.packed_file]
print("UNPACKED", missing)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
