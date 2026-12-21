# Aura.exe mockup: a slim monitor on a glossy dark floor with a red glow, matching the client mockups in /mockups.
# blender -b --factory-startup --python aura_mock.py -- <screenshot> <out.png>
import bpy, sys, math
scr, out = sys.argv[sys.argv.index('--') + 1:][:2]
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)   # factory scene's cube, lamp, camera
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 1600, 1066
sc.eevee.taa_render_samples = 64
sc.eevee.use_raytracing = True
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.004, 0.003, 0.003, 1)

def mat(name, col, rough, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    return m

# floor
bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(mat('floor', (0.02, 0.018, 0.018), 0.07))

# monitor: 16:9 panel 1.6 x 0.9, thin bezel, on a stand
W, H, D, Y0 = 1.6, 0.9, 0.025, 0.62
body = mat('body', (0.05, 0.05, 0.055), 0.25, 1.0)
bpy.ops.mesh.primitive_cube_add(location=(0, 0.02, Y0 + H / 2)); o = bpy.context.object
o.scale = (W / 2 + 0.012, D, H / 2 + 0.012); o.data.materials.append(body)
bpy.ops.mesh.primitive_cube_add(location=(0, 0.12, Y0 / 2 + 0.05)); o = bpy.context.object
o.scale = (0.035, 0.02, Y0 / 2 + 0.05); o.rotation_euler = (math.radians(-8), 0, 0); o.data.materials.append(body)
bpy.ops.mesh.primitive_cube_add(location=(0, 0.1, 0.008)); o = bpy.context.object
o.scale = (0.28, 0.18, 0.008); o.data.materials.append(body)

# screen: the screenshot as light, under a faint glossy glass
bpy.ops.mesh.primitive_plane_add(location=(0, -D - 0.001, Y0 + H / 2), rotation=(math.pi / 2, 0, 0)); s = bpy.context.object
s.scale = (W / 2, H / 2, 1)
m = bpy.data.materials.new('screen'); m.use_nodes = True; nt = m.node_tree
b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(scr)
t.extension = 'EXTEND'
# shortcut: cover-crop the screenshot to 16:9 via the mapping scale, fine for ~1.9:1 shots
mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
iw, ih = t.image.size; a = (iw / ih) / (16 / 9)
mp.inputs['Scale'].default_value = (1 / a, 1, 1); mp.inputs['Location'].default_value = ((1 - 1 / a) / 2, 0, 0)
nt.links.new(tc.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
b.inputs['Emission Strength'].default_value = 1.6; b.inputs['Roughness'].default_value = 0.08
s.data.materials.append(m)

# lights: red wash on the floor behind and right, soft key from front left, cool rim on the frame edge
def light(kind, loc, rot, energy, col, size=1.0, shadow=True):
    d = bpy.data.lights.new(kind, kind); d.energy = energy; d.color = col; d.use_shadow = shadow
    if kind == 'AREA': d.size = size
    if kind == 'SPOT': d.spot_size = math.radians(60); d.spot_blend = 1
    o = bpy.data.objects.new(kind, d); o.location = loc; o.rotation_euler = [math.radians(r) for r in rot]
    sc.collection.objects.link(o)
light('SPOT', (2.2, 2.2, 3.0), (40, 0, 135), 6000, (0.9, 0.06, 0.03), shadow=False)   # a wash, its monitor shadow made a dark wedge up front
light('SPOT', (-2.2, -0.2, 2.6), (40, 0, -95), 900, (0.95, 0.08, 0.04))
light('AREA', (-2.0, -3.0, 2.2), (60, 0, -35), 60, (1, 0.92, 0.85), 3)
light('AREA', (1.4, 0.9, 1.4), (-90, 0, 120), 120, (1, 0.55, 0.45), 1.2)   # catches the bezel edge

cam = bpy.data.cameras.new('c'); cam.lens = 55; cam.dof.use_dof = True; cam.dof.aperture_fstop = 4
c = bpy.data.objects.new('c', cam); sc.collection.objects.link(c); sc.camera = c
c.location = (-2.6, -4.9, 1.15)
tgt = bpy.data.objects.new('t', None); tgt.location = (0.05, 0, 0.9); sc.collection.objects.link(tgt)
k = c.constraints.new('TRACK_TO'); k.target = tgt
cam.dof.focus_object = tgt

sc.render.filepath = out; sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
