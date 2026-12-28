"""Blender 4.5 LTS. Run at repository root after packing."""
import bpy
import numpy as np
import json,math
from pathlib import Path
from mathutils import Vector
root=Path.cwd()
def read(file):
    return json.loads((root/file).read_text())
def convert(x,y,z):
    return (x,-z,y)
def point_at(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.render.engine='CYCLES'
scene.cycles.samples=32
scene.cycles.use_denoising=True
scene.cycles.max_bounces=6
scene.cycles.transparent_max_bounces=14
scene.render.resolution_x=1600
scene.render.resolution_y=1000
scene.view_settings.view_transform='AgX'
scene.world=bpy.data.worlds.new('Afternoon')
scene.world.use_nodes=True
world=scene.world.node_tree
sky=world.nodes.new('ShaderNodeTexSky')
sky.sky_type='NISHITA'
sky.sun_elevation=.41
sky.sun_rotation=3.7
sky.sun_disc=False
world.links.new(sky.outputs[0],world.nodes['Background'].inputs[0])
world.nodes['Background'].inputs['Strength'].default_value=.34
palette=read('art/palette.json')
scales=read('src/scales.json')
materials={}
textures={}
for name,spec in palette.items():
    hexcode,rough=spec[:2]
    metal=spec[2] if len(spec)>2 else 0
    tex=spec[3] if len(spec)>3 else ''
    opacity=spec[4] if len(spec)>4 else 1
    color=tuple((int(hexcode[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.diffuse_color=(*color[:3],opacity)
    nt=mat.node_tree
    bs=nt.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=color
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if name in ['bulb','strip','screen','roseLight']:
        bs.inputs['Emission Color'].default_value=color
        bs.inputs['Emission Strength'].default_value=3.4 if name!='bulb' else 8.2
    if tex in ('cloth','rug','lace'):
        bs.inputs['Sheen Weight'].default_value=.36
    if opacity<1:
        bs.inputs['Alpha'].default_value=opacity
        mat.surface_render_method='DITHERED'
    if tex:
        if tex not in textures:
            im=bpy.data.images.load(str(root/'public'/'estate'/(tex+'.webp')))
            im.pack()
            im.filepath='//../public/estate/'+tex+'.webp'
            textures[tex]=im
        src=nt.nodes.new('ShaderNodeTexImage')
        src.location=(-740,230)
        src.image=textures[tex]
        mix=nt.nodes.new('ShaderNodeMixRGB')
        mix.location=(-360,250)
        mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=1.
        mix.inputs[1].default_value=color
        nt.links.new(src.outputs[0],mix.inputs[2])
        nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
        bump=nt.nodes.new('ShaderNodeBump')
        bump.location=(-350,-90)
        bump.inputs['Distance'].default_value=.004
        bump.inputs['Strength'].default_value=.38
        nt.links.new(src.outputs[0],bump.inputs['Height'])
        nt.links.new(bump.outputs[0],bs.inputs['Normal'])
        if tex=='lace':nt.links.new(src.outputs['Alpha'],bs.inputs['Alpha'])
    materials[name]=mat
v=np.fromfile('work/v.bin',dtype='f').reshape(-1,8)
f=np.fromfile('work/f.bin',dtype='i').reshape(-1,3)
collections={};assemblies={}
names={'master':'00 • Water studies','shell':'01 • Envelope & stair','coast':'02 • Terrace','botany':'03 • Planting','salon':'04 • Living','bedroom':'05 • Suite','wardrobe':'06 • Dressing room','kitchen':'07 • Pâtisserie','tea':'08 • Tea salon','bath':'09 • Bath','studio':'10 • Work and play','west':'11 • West rooms','light':'12 • Lighting and lenses'}
def collection(key):
    if key not in collections:
        coll=bpy.data.collections.new(names[key])
        scene.collection.children.link(coll)
        collections[key]=coll
    return collections[key]
for part in read('work/scene.json'):
    title=part['title']
    key=part['zone'],title,part['anim']
    col=collection(key[0])
    if key not in assemblies:
        group=bpy.data.objects.new(title+(' | '+key[2] if key[2] else ''),None)
        group.empty_display_size=.15
        col.objects.link(group)
        assemblies[key]=group
    vertices=v[part['v']:part['v']+part['n']]
    faces=f[part['t']:part['t']+part['f']]
    mesh=bpy.data.meshes.new(title)
    coords=vertices[:,[0,2,1]]*[1,-1,1]
    center=(coords.max(axis=0)+coords.min(axis=0))/2
    mesh.from_pydata((coords-center).tolist(),[],faces.tolist())
    mesh.update()
    mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    uv=mesh.uv_layers.new()
    material=part['mat']
    tex=palette[material][3] if len(palette[material])>3 else ''
    uvs=vertices[faces.ravel(),6:8]/scales.get(tex,1)
    uv.data.foreach_set('uv',np.ascontiguousarray(uvs,dtype='f').ravel())
    mesh.normals_split_custom_set_from_vertices((vertices[:,[3,5,4]]*[1,-1,1]).tolist())
    mesh.materials.append(materials[material])
    obj=bpy.data.objects.new(title+' • '+material,mesh)
    obj.location=center
    obj.parent=assemblies[key]
    col.objects.link(obj)
    if material in ('window','crystal','lace'):obj.visible_shadow=False
for group in assemblies.values():
    coords=[obj.location.copy() for obj in group.children]
    group.location=sum(coords,Vector())/len(coords)
    for child in group.children:child.location-=group.location
def light(name,kind,xyz,power,color=(1,.794,.613)):
    data=bpy.data.lights.new(name,kind)
    data.energy=power
    data.color=color
    obj=bpy.data.objects.new(name,data)
    obj.location=convert(*xyz)
    collection('light').objects.link(obj)
    return obj
sun=light('Through the bay','SUN',(18,12,28),4.4)
sun.data.angle=.085
point_at(sun,(0,0,0))
for i,(x,y,z) in enumerate([(9.3,7.24,4.3),(10,7.13,-1.75),(8.91,2.85,-1.3),(9,2.93,4.84),(1.32,5.091,4.3),(-9,2.85,4.14)]):
    lamp=light('Softbox %d'%i,'POINT',(x,y,z),164)
    lamp.data.shadow_soft_size=.83
for name,pos,target,lens in [
    ('01 Bay',(8.1,1.8,26.94),(.52,3.54,5.1),21),
    ('02 Salon',(4.31,1.64,7.23),(-1.45,2.14,2.46),18),
    ('03 Bedroom',(6.67,5.82,2.69),(11.82,5.89,4.51),19),
    ('04 Wardrobe',(5.73,5.83,-1.64),(11.43,5.63,-1.87),19),
    ('05 Patisserie',(5.68,1.59,1.06),(9.19,1.39,-2.36),19)]:
    data=bpy.data.cameras.new(name)
    data.lens=lens
    data.clip_start=.035
    data.clip_end=1000
    obj=bpy.data.objects.new(name,data)
    collection('light').objects.link(obj)
    obj.location=convert(*pos)
    point_at(obj,convert(*target))
    if name.startswith('01'):scene.camera=obj
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.region_3d.view_perspective='CAMERA'
            a.spaces.active.overlay.show_overlays=False
scene['project']='Sakura Bay Residence • R01'
scene['units']='Metres; Web (x,y,z) = Blender (x,-z,y) inverse conversion'
out=root/'art'/'Sakura-Bay-Residence-R01.blend'
print('Master',len(assemblies),'assemblies,',len(bpy.data.meshes),'meshes,',len(textures),'textures',flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
