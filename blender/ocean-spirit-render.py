import bpy, json, sys, math, os
from mathutils import Vector

# usage: blender -b -P ocean-spirit-render.py -- W H SAMPLES out.png   (or: python ocean-spirit-render.py W H SAMPLES out.png with pip bpy)
# env: CAM=[x,y,z] TGT=[x,y,z] LENS=mm WATER=0 (hard-stand)
W, H, SAMPLES, OUT = int(sys.argv[-4]), int(sys.argv[-3]), int(sys.argv[-2]), sys.argv[-1]
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, 'ocean-spirit-scene.json')))
import base64, tempfile
TEX = tempfile.mkdtemp()
for t in d['texs']:
    open(os.path.join(TEX, t['id'] + '.png'), 'wb').write(base64.b64decode(t['data'].split(',')[1]))
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene

# ---------- materials ----------
def principled(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    return m, nt, b
def inp(b, *names):
    for n in names:
        if n in b.inputs: return b.inputs[n]
def hexrgb(h):
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return [(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c] + [1]

special = {  # material tuning by colour key
    'eeebe3': dict(rough=0.25, coat=0.3),          # gelcoat
    'f4f4f2': dict(rough=0.3),
    'd3d8dd': dict(rough=0.12, metal=1.0),         # stainless
    'c9cdd1': dict(rough=0.3, metal=1.0),          # aluminium
    'a0a8b0': dict(rough=0.25, metal=1.0),         # wire
    '9c7a3c': dict(rough=0.3, metal=1.0),          # bronze
    '16212b': dict(rough=0.02, metal=0.0, spec=1.0),  # glass
    '2f6b62': dict(rough=0.02, spec=1.0),
    '8e2b1f': dict(rough=0.75),                    # antifouling
    '1b2440': dict(rough=0.85, sheen=0.5),         # navy canvas
    '9a6a3c': dict(rough=0.55, coat=0.4),          # varnished teak trim
    '6e4524': dict(rough=0.5, coat=0.4),
    '5a2e1a': dict(rough=0.35, coat=0.6),          # wooden wheel
    '1a2a4a': dict(rough=0.05, metal=0.3),         # solar
}
mats = {}
for md in d['mats']:
    m, nt, b = principled(md['id'])
    sp = special.get(md['color'], {})
    inp(b, 'Base Color').default_value = hexrgb(md['color'])
    inp(b, 'Roughness').default_value = sp.get('rough', min(1, md['rough']))
    inp(b, 'Metallic').default_value = sp.get('metal', md['metal'])
    if 'coat' in sp and inp(b, 'Coat Weight'): inp(b, 'Coat Weight').default_value = sp['coat']
    if 'sheen' in sp and inp(b, 'Sheen Weight'): inp(b, 'Sheen Weight').default_value = sp['sheen']
    if md['map']:
        img = bpy.data.images.load(os.path.join(TEX, md['map'] + '.png'))
        tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img; tex.interpolation = 'Cubic'
        nt.links.new(tex.outputs['Color'], inp(b, 'Base Color'))
        if md['alpha']:
            nt.links.new(tex.outputs['Alpha'], inp(b, 'Alpha'))
            m.blend_method = 'HASHED' if hasattr(m, 'blend_method') else None
        if md['map'] in ('t0', 't1', 't2'):                 # hull sides / transom: glossy gelcoat
            inp(b, 'Roughness').default_value = 0.22
            if inp(b, 'Coat Weight'): inp(b, 'Coat Weight').default_value = 0.4
        if md['map'] == 't4':                               # teak deck: add grain bump
            inp(b, 'Roughness').default_value = 0.7
            bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.15
            nt.links.new(tex.outputs['Color'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], inp(b, 'Normal'))
    mats[md['id']] = m

# ---------- meshes (three.js Y-up → Blender Z-up) ----------
for k, mm in enumerate(d['meshes']):
    if mm['grp'] == 'other': continue
    P = mm['P']; verts = [(P[i], -P[i+2], P[i+1]) for i in range(0, len(P), 3)]
    I = mm['I']; faces = [(I[i], I[i+1], I[i+2]) for i in range(0, len(I), 3)]
    me = bpy.data.meshes.new(f"m{k}"); me.from_pydata(verts, [], faces); me.update()
    if mm['U']:
        uvl = me.uv_layers.new(); U = mm['U']
        for li, loop in enumerate(me.loops):
            vi = loop.vertex_index; uvl.data[li].uv = (U[2*vi], U[2*vi+1])
    slot = {}
    for g in mm['groups']:
        if g['m'] not in slot: slot[g['m']] = len(slot); me.materials.append(mats[g['m']])
    for g in mm['groups']:
        for f in range(g['s']//3, (g['s']+g['c'])//3):
            if f < len(me.polygons): me.polygons[f].material_index = slot[g['m']]
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(f"{mm['grp']}_{k}", me); scn.collection.objects.link(ob)

# ---------- water ----------
bpy.ops.mesh.primitive_plane_add(size=20000, location=(0, 0, 0))
water = bpy.context.object
wm, nt, b = principled('water')
inp(b, 'Base Color').default_value = (0.012, 0.045, 0.06, 1)
inp(b, 'Roughness').default_value = 0.04
inp(b, 'IOR').default_value = 1.333
if inp(b, 'Specular IOR Level'): inp(b, 'Specular IOR Level').default_value = 0.7
tc = nt.nodes.new('ShaderNodeTexCoord')
mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.25, 0.7, 1)
nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 2.2; n1.inputs['Detail'].default_value = 8
n2 = nt.nodes.new('ShaderNodeTexWave'); n2.inputs['Scale'].default_value = 0.6; n2.inputs['Distortion'].default_value = 6; n2.inputs['Detail'].default_value = 4
nt.links.new(mp.outputs['Vector'], n1.inputs['Vector']); nt.links.new(mp.outputs['Vector'], n2.inputs['Vector'])
mix = nt.nodes.new('ShaderNodeMath'); mix.operation = 'ADD'
nt.links.new(n1.outputs['Fac'], mix.inputs[0]); nt.links.new(n2.outputs['Fac'], mix.inputs[1])
bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6; bump.inputs['Distance'].default_value = 0.08
nt.links.new(mix.outputs['Value'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], inp(b, 'Normal'))
water.data.materials.append(wm)

# ---------- hard-stand variant ----------
if os.environ.get('WATER','1')=='0':
    bpy.data.objects.remove(water)
    bpy.ops.mesh.primitive_plane_add(size=20000, location=(0,0,-2.05)); gnd=bpy.context.object
    gm,gt,gb=principled('concrete'); gb.inputs['Base Color'].default_value=(0.42,0.41,0.39,1); gb.inputs['Roughness'].default_value=0.9
    nz=gt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.5; nz.inputs['Detail'].default_value=12
    ramp=gt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color=(0.13,0.125,0.115,1); ramp.color_ramp.elements[1].color=(0.24,0.23,0.21,1)
    gt.links.new(nz.outputs['Fac'],ramp.inputs['Fac']); gt.links.new(ramp.outputs['Color'],gb.inputs['Base Color'])
    bp=gt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.2; gt.links.new(nz.outputs['Fac'],bp.inputs['Height']); gt.links.new(bp.outputs['Normal'],gb.inputs['Normal'])
    gnd.data.materials.append(gm)
    wood,_,wb=principled('blocks'); wb.inputs['Base Color'].default_value=(0.22,0.14,0.08,1); wb.inputs['Roughness'].default_value=0.85
    steel,_,sb=principled('stand'); sb.inputs['Base Color'].default_value=(0.12,0.12,0.13,1); sb.inputs['Metallic'].default_value=0.7; sb.inputs['Roughness'].default_value=0.6
    for x in (5.9,7.6):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,0,-1.925)); o=bpy.context.object; o.scale=(0.6,0.5,0.25); o.data.materials.append(wood)
    dg=bpy.context.evaluated_depsgraph_get()
    for x in (2.6,5.0,8.6):
        for side in (1,-1):
            y0=side*1.05
            hit,loc,*_=scn.ray_cast(dg,Vector((x,y0,-2.0)),Vector((0,0,1)))
            if not hit: continue
            top=loc.z-0.03
            bpy.ops.mesh.primitive_cylinder_add(radius=0.04,depth=top+2.05,location=(x,y0,(top-2.05)/2)); bpy.context.object.data.materials.append(steel)
            bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y0,top)); o=bpy.context.object; o.scale=(0.25,0.18,0.04); o.rotation_euler=(side*0.5,0,0); o.data.materials.append(wood)
            for a in range(3):
                ang=a*2.094; bpy.ops.mesh.primitive_cylinder_add(radius=0.025,depth=1.0,location=(x+0.3*math.cos(ang),y0+0.3*math.sin(ang),-1.65))
                o=bpy.context.object; o.rotation_euler=(0.55*math.sin(ang)*-1,0.55*math.cos(ang),0); o.data.materials.append(steel)

# ---------- sky ----------
world = bpy.data.worlds.new('sky'); scn.world = world; world.use_nodes = True
wn = world.node_tree; bg = wn.nodes['Background']
sky = wn.nodes.new('ShaderNodeTexSky')
for t in ('MULTIPLE_SCATTERING', 'SINGLE_SCATTERING', 'NISHITA'):
    try: sky.sky_type = t; break
    except Exception: pass
try:
    sky.sun_elevation = math.radians(28); sky.sun_rotation = math.radians(215)
    sky.altitude = 10; sky.air_density = 1.0; sky.dust_density = 1.5
except Exception as e: print('sky params', e)
wn.links.new(sky.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.12
# sun lamp aligned with sky sun for crisp shadows
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 2.2; sun.angle = math.radians(0.6)
so = bpy.data.objects.new('sun', sun); scn.collection.objects.link(so)
so.rotation_euler = (math.radians(90 - 28), 0, math.radians(215 + 90))

# ---------- camera (matches the browser view) ----------
cam = bpy.data.cameras.new('cam'); cam.lens = 40
co = bpy.data.objects.new('cam', cam); scn.collection.objects.link(co); scn.camera = co
co.location = Vector(json.loads(os.environ.get('CAM','[-8.5,-19.5,5.2]')))
tgt = Vector(json.loads(os.environ.get('TGT','[5.8,0.0,4.6]')))
cam.lens = float(os.environ.get('LENS','40'))
co.rotation_euler = (tgt - co.location).to_track_quat('-Z', 'Y').to_euler()

# ---------- render ----------
scn.render.engine = 'CYCLES'
scn.cycles.device = 'CPU'
scn.cycles.samples = SAMPLES
scn.cycles.use_denoising = True
try: scn.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
scn.cycles.max_bounces = 6
scn.render.resolution_x, scn.render.resolution_y = W, H
scn.render.film_transparent = False
try: scn.view_settings.view_transform = 'AgX'; scn.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    try: scn.view_settings.view_transform = 'Filmic'
    except Exception: pass
scn.view_settings.exposure = -0.6
scn.render.threads_mode = 'AUTO'
scn.render.filepath = OUT
scn.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
print('DONE', OUT)
