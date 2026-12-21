# Builds the Uma walk scene: lamp-lit gilt bronze in a dark hazy space; an orbiting camera moves between seven poses
# (intro, five project stops, outro). Each move is its own clip on the site: it plays through once a scroll zone is crossed.
# Run: blender -b --factory-startup --python build_walk.py -- <out_dir> [stills|seq] [res_x] [first last]
import bpy, sys, math
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
OUT, MODE = args[0], args[1]
RES = int(args[2]) if len(args) > 2 else 1280
HERE = 'D:/real_agency_website/sources/3d/uma/'

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=HERE + 'uma.glb')
S = 5  # life size (~1.9 m) so lenses, focus and haze behave like a film set
for o in sc.objects:
    if o.parent is None: o.scale = (S, S, S)
bpy.context.view_layer.update()
deps = bpy.context.evaluated_depsgraph_get()

def surf(x, z, frm=-1 * 5):
    # first point on her surface seen from the front (-y) at (x, z)
    hit, loc, *_ = sc.ray_cast(deps, Vector((x * S, frm, z * S)), Vector((0, 1, 0)))
    return loc if hit else Vector((x, -0.02, z)) * S

FLOOR = -0.144 * S
# focus points on her, measured from an orthographic front render (her front faces -y; viewer's right is +x)
EYES = surf(-0.0275, 0.129)
HAND = surf(0.035, 0.049)       # the raised hand, the mudra
REST = surf(-0.1075, -0.0985)   # the resting hand, the bangle
SIDE = Vector((-0.04, 0.0, 0.07)) * S   # her profile: the line of neck, shoulder, back and waist
NAPE = Vector((-0.02, 0.0, 0.11)) * S
BODY = Vector((-0.02, -0.01, 0.03)) * S

# ---------- render ----------
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = RES, RES * 9 // 16
sc.render.film_transparent = False
sc.render.fps = 60
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
ee = sc.eevee
for k, v in dict(taa_render_samples=48, use_raytracing=True, volumetric_end=30.0, volumetric_tile_size='2',
                 volumetric_samples=128, use_volumetric_shadows=True, use_shadows=True).items():
    try: setattr(ee, k, v)
    except Exception as e: print('skip', k, e)
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print('skip look', e)
sc.view_settings.exposure = 0.0

# ---------- world: black with a thin haze so the lamp has a beam ----------
w = bpy.data.worlds.new('dark'); sc.world = w
nt = w.node_tree; nt.nodes.clear()
bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Color'].default_value = (0.004, 0.003, 0.0025, 1); bg.inputs['Strength'].default_value = 1
vol = nt.nodes.new('ShaderNodeVolumePrincipled'); vol.inputs['Density'].default_value = 0.012
vol.inputs['Color'].default_value = (1, 0.85, 0.7, 1); vol.inputs['Anisotropy'].default_value = 0.55
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(bg.outputs[0], out.inputs['Surface']); nt.links.new(vol.outputs[0], out.inputs['Volume'])

# ---------- floor: dark stone, soft reflection ----------
bpy.ops.mesh.primitive_plane_add(size=14,   # ends inside the haze; past it the floor read as a grey slab
    location=(0, 0, FLOOR))
floor = bpy.context.active_object
fm = bpy.data.materials.new('floor'); fm.use_nodes = True
b = fm.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (0.006, 0.005, 0.004, 1); b.inputs['Roughness'].default_value = 0.32
floor.data.materials.append(fm)

# ---------- light ----------
def spot(name, loc, aim, color, watts, size_deg, blend, radius):
    l = bpy.data.lights.new(name, 'SPOT'); l.color = color; l.energy = watts
    l.spot_size = math.radians(size_deg); l.spot_blend = blend; l.shadow_soft_size = radius
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
lamp = spot('lamp', (-1.4, -2.1, 3.75), (0, 0, 0.2), (1, 0.8, 0.58), 6000, 24, 0.6, 0.2)
rim = spot('rim', (1.6, 2.6, 1.9), (-0.1, 0, 0.5), (0.776, 0.016, 0.009), 420, 22, 0.4, 0.3)   # the site's red, #e42217
fill = bpy.data.lights.new('fill', 'AREA'); fill.energy = 40; fill.size = 6; fill.color = (1, 0.85, 0.7)
fo = bpy.data.objects.new('fill', fill); sc.collection.objects.link(fo); fo.location = (3, -4.5, 1)
fo.rotation_euler = (Vector(BODY) - fo.location).to_track_quat('-Z', 'Y').to_euler()
fo.visible_camera = False
fill.volume_factor = 0   # an area light lights haze on one side only: a hard-edged slab

# ---------- camera rig: a pivot at the focus point turns (azimuth, elevation); the camera rides a boom on it ----------
# so every move is an orbit, an arc around her, never a straight cut through space.
piv = bpy.data.objects.new('pivot', None); sc.collection.objects.link(piv)
camd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', camd); sc.collection.objects.link(cam); sc.camera = cam
cam.parent = piv; cam.rotation_euler = (math.pi / 2, 0, 0)   # looks down the boom at the pivot; rotation y is roll
camd.sensor_width = 36; camd.clip_start = 0.005
camd.dof.use_dof = True
camd.shift_x = -0.17                      # she sits right of frame; the left is for the words

# poses: focus, azimuth (0 = her front, + = viewer's right; kept continuous so moves take the short way round),
# elevation, distance, lens, f-stop, haze tint, background (both lean towards that project's card colour)
WARM, HAZE_BG = (1, 0.85, 0.7), (0.004, 0.003, 0.0025)
POSES = [
    (BODY,  12, 8, 0.95, 50, 4.0, WARM, HAZE_BG),                         # intro: the whole of her
    (EYES, -25, -2, 0.5, 85, 2.8, (0.78, 0.92, 1.0), (0.003, 0.007, 0.009)),   # 01 face        · Envisys #0a1418
    (HAND,  70, 8, 0.42, 85, 2.8, (1, 0.84, 0.62), (0.004, 0.003, 0.002)),    # 02 raised hand · Madhwa #0d0a06
    (REST, -42, 22, 0.36, 85, 2.8, (1, 0.6, 0.55), (0.018, 0.003, 0.003)),    # 03 bangle      · Matha #24090a
    (SIDE, -95, 6, 0.8, 70, 2.8, (0.72, 1, 0.8), (0.001, 0.006, 0.004)),      # 04 profile     · Aura #04130e
    (NAPE, -195, 8, 0.7, 60, 2.8, (0.72, 0.8, 1), (0.003, 0.005, 0.014)),     # 05 behind her  · Cogniwire #0b1020
    (BODY, -160, 62, 1.6, 50, 5.6, (0.78, 0.92, 1.0), (0.003, 0.007, 0.009)), # outro: the pool of light, into the first card's colour
]
FPS, INTRO, MOVE = 60, 120, 132        # the lamp wakes over 2 s; each move is 2.2 s
POSE_AT = [INTRO + MOVE * i for i in range(len(POSES))]   # frame where each pose is reached

def setpose(p, dist_mul=1.0, roll=0.0, rise=0.0):
    f, az, el, d, lens, fs, haze, bgc = p
    el += rise
    piv.location = f; piv.rotation_euler = (-math.radians(el), 0, math.radians(az))
    cam.location = (0, -d * S * dist_mul, 0); cam.rotation_euler[1] = math.radians(roll)
    camd.lens = lens; camd.dof.aperture_fstop = fs; camd.dof.focus_distance = d * S
    vol.inputs['Color'].default_value = (*haze, 1); bg.inputs['Color'].default_value = (*bgc, 1)
def mix(a, b, t):
    out = []
    for x, y in zip(a, b):
        out.append(tuple(u + (v - u) * t for u, v in zip(x, y)) if isinstance(x, tuple) else
                   Vector(x).lerp(Vector(y), t) if isinstance(x, Vector) else x + (y - x) * t)
    return out
def key(fr, focus_mul=1.0):
    camd.dof.focus_distance *= focus_mul
    piv.keyframe_insert('location', frame=fr); piv.keyframe_insert('rotation_euler', frame=fr)
    cam.keyframe_insert('location', frame=fr); cam.keyframe_insert('rotation_euler', frame=fr)
    camd.keyframe_insert('lens', frame=fr); camd.dof.keyframe_insert('aperture_fstop', frame=fr); camd.dof.keyframe_insert('focus_distance', frame=fr)
    vol.inputs['Color'].keyframe_insert('default_value', frame=fr); bg.inputs['Color'].keyframe_insert('default_value', frame=fr)

# intro: from far and dark to the first pose as the lamp comes up
setpose((BODY, 18, 14, 1.25, 50, 5.6, WARM, HAZE_BG)); key(1)
setpose(POSES[0]); key(INTRO)
# each move: a breath back as it leaves, an arc with a little roll into the turn, a long soft landing,
# focus a touch soft in flight and sharp as it lands
for i in range(len(POSES) - 1):
    A, B, a = POSES[i], POSES[i + 1], POSE_AT[i]
    turn = 1 if B[1] > A[1] else -1
    setpose(mix(A, B, .02), dist_mul=1.06); key(a + round(MOVE * .14))
    # mid-flight it swings wider and higher, so the camera never lingers on her body between poses
    setpose(mix(A, B, .5), dist_mul=1.25, roll=2.5 * turn, rise=14); key(a + round(MOVE * .5), focus_mul=1.12)
    setpose(mix(A, B, .94), roll=.4 * turn); key(a + round(MOVE * .8), focus_mul=1.03)
    setpose(B); key(a + MOVE)

# the lamp: wakes over the intro, dips a little in flight and warms again as each pose lands
lamp.data.energy = 0; lamp.data.keyframe_insert('energy', frame=1)
for fr in POSE_AT:
    lamp.data.energy = 6000; lamp.data.keyframe_insert('energy', frame=fr)
for fr in POSE_AT[:-1]:
    lamp.data.energy = 5000; lamp.data.keyframe_insert('energy', frame=fr + MOVE // 2)
# keys ease with Blender's default bezier / auto-clamped handles
sc.frame_start, sc.frame_end = 1, POSE_AT[-1]
bpy.ops.wm.save_as_mainfile(filepath=HERE + 'uma_walk.blend')

sc.render.image_settings.file_format = 'PNG'
if MODE == 'stills':
    for fr in POSE_AT:
        sc.frame_set(fr); sc.render.filepath = f'{OUT}/still_{fr:03d}.png'
        bpy.ops.render.render(write_still=True)
else:
    # one still per frame: in this build it renders far faster than render(animation=True)
    first, last = (int(args[3]), int(args[4])) if len(args) > 4 else (1, POSE_AT[-1])
    for fr in range(first, last + 1):
        sc.frame_set(fr); sc.render.filepath = f'{OUT}/f_{fr:04d}.png'
        bpy.ops.render.render(write_still=True)
