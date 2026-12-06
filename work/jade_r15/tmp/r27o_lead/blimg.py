import bpy, sys
for im in bpy.data.images: print('IMG', im.name, im.filepath, im.packed_file is not None, tuple(im.size))
