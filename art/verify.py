import bpy
from pathlib import Path
import sys
objects=bpy.data.objects
cameras=[o for o in objects if o.type=='CAMERA']
assert len(cameras)==5
assert len(bpy.data.meshes)>300
assert all(image.packed_file for image in bpy.data.images if image.source=='FILE')
scene=bpy.context.scene
print('BLEND_VALID',len(bpy.data.meshes),sum(len(m.polygons) for m in bpy.data.meshes),len(cameras),flush=True)
if '--' in sys.argv:
    for key in sys.argv[sys.argv.index('--')+1:]:
        camera=next(c for c in cameras if c.name.startswith(key))
        scene.camera=camera
        scene.render.resolution_percentage=80
        scene.cycles.samples=20
        scene.render.image_settings.file_format='JPEG'
        scene.render.image_settings.quality=95
        scene.render.filepath=str(Path.cwd()/'docs'/'gallery'/('cycles-'+key+'.jpg'))
        bpy.ops.render.render(write_still=True)
