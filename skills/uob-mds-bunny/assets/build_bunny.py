"""Builds the low poly UOB bunny from the T-pose reference: mesh, palette, rig, face shapes, animations, exports.
Run:  python build_bunny.py   (needs `pip install bpy`), or run inside Blender 5.x.
Positions are read off the 1250 px reference image: X(px), Z(px)."""
import bpy, bmesh, math, os, sys, json, struct
import numpy as np
from math import sin, cos, pi, radians as rad
from mathutils import Vector as V, Matrix, Euler
from mathutils.bvhtree import BVHTree
OUT = os.path.dirname(os.path.abspath(__file__))
# python build_bunny.py builds the mascot; python build_bunny.py adult / child builds a citizen: same rig and clips, no dark face, goggles, scarf or UOB marks
WHO = next((a for a in sys.argv[1:] if a in ('adult', 'child')), 'mascot'); CIT = WHO != 'mascot'
NAME = {'mascot': 'UOB_Bunny', 'adult': 'UOB_Citizen_Adult', 'child': 'UOB_Citizen_Child'}[WHO]
# size against the mascot: head, torso height, body width, leg length, arm length, sleeve thickness, hands, feet
SZ = dict(zip(('head', 'torso', 'wide', 'leg', 'arm', 'sleeve', 'hand', 'foot'), {'mascot': (1,)*8, 'adult': (.86, 1.20, .94, 1.75, 1.26, .92, .98, .96), 'child': (.76, .62, .68, .62, .78, .70, .70, .70)}[WHO]))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene; scene.render.fps = 30
U = .0022
def X(px): return (px-625)*U
def Z(py): return (1235-py)*U
# the turnaround sheet: TK metres per sheet pixel, feet at 578, middle at 322 (front view) and 916 (side view, back is +)
TK = .00486
def TZ(py): return (578-py)*TK
def tp(dx, py): return (625+dx*TK/U, 1235-TZ(py)/U)      # sheet pixel -> the face-drawing pixels used below

# ---------------------------------------------------------------- texture: swatches and gradient rows in the bottom quarter, coat artwork above
PAL = dict(W0='F6F6F5', W3='DADADA', W4='CFCFCF',
  B0='4A6CF4', B1='2F52E4', B2='2745CC', B4='1C349E', N0='26326E', N1='1C2658',
  V1='11163F', V2='0C1030', GR='B8B8B8', CY='00F2FF')
SCARF = ['078BEE', '0AA6FA', '1E9CFA', '7C78F8', 'C844F2', 'DC34EA']
LENS = ['12F2FF', '22B8FF', '4C80FF', '7E62FA', 'AE54F6', 'DC50EE']
KEYS = list(PAL); GRID = 8; SIZE = 1024 if CIT else 2048; PART = .25
hx = lambda h: [int(h[j:j+2], 16)/255 for j in (0, 2, 4)]
def ramp(cols, t):
    t = max(0, min(.9999, t))*(len(cols)-1); i = int(t); a, b = hx(cols[i]), hx(cols[i+1]); return [p+(q-p)*(t-i) for p, q in zip(a, b)]
tex = np.ones((SIZE, SIZE, 4)); CW, CH = SIZE//GRID, int(SIZE*PART)//GRID
for i, k in enumerate(KEYS): tex[i//GRID*CH:(i//GRID+1)*CH, i % GRID*CW:(i % GRID+1)*CW, :3] = hx(PAL[k])
# one gradient per part: colours from the low end to the high end of its direction (z: up, x: from the body outwards)
GRAD = dict(HEAD=('z', 'C6D1FB', 'EDF0FE', 'FFFFFF'), EAR=('z', 'FFFFFF', 'ECEFFF', 'B4C3FF'), COLLAR=('z', 'CFD8FC', 'FFFFFF'),
  COAT=('z', '2A35C4', '2F52E4', '3F7CF8'), SLEEVE=('x', '3D78F6', '2F52E4', '2A35C4'), PANTS=('z', '3F7CF8', '2F52E4', '2A35C4'),
  BELT=('z', '181F55', '313F92'), ZIP=('z', '313F92', '181F55'), GLOVE=('x', 'FFFFFF', 'F1F3FF', 'BCC9FD'), SHOE=('z', 'B9C7FC', 'ECEFFE', 'FFFFFF'),
  VISOR=('z', '27318A', '11163F', '0B0F2C'), EYES=('z', '10D2FF', '00F2FF', '7CFCFF'), FRAME=('z', '2533B8', '2F52E4', '5A8BFF'))
if CIT: GRAD.update(HEAD=('z', 'FFFFFF', 'FFFFFF'), EAR=('z', 'FFFFFF', 'FFFFFF'), GLOVE=('x', 'EBF1FF', 'FFFFFF'), EYES=('z', '1B2350', '2A356F'), VISOR=('z', 'F0748C', 'FF9DAF'))
if WHO == 'adult': GRAD.update(COAT=('z', '157F92', '2BB0B4', '62D3C6'), SLEEVE=('x', '4FC6BF', '2BB0B4', '157F92'), COLLAR=('z', '12687C', '1A8496'), BELT=('z', '105A6E', '17788C'), PANTS=('z', '4A5A92', '2C3768'), SHOE=('z', 'C9D3EE', 'FFFFFF'))
if WHO == 'child': GRAD.update(COAT=('z', 'F79A1C', 'FFBE35', 'FFDC6E'), SLEEVE=('x', 'FFD35A', 'FFBE35', 'F79A1C'), COLLAR=('z', 'EF8A14', 'FFAE2B'), BELT=('z', 'E27C10', 'F5981F'), PANTS=('z', '6C95F0', '3F66CC'), SHOE=('z', 'E2503C', 'FF8369'))
# UOB_Bunny_Gradients.json holds the current colours and is read back here: paste the viewer's "Copy settings" into it and rebuild. Delete it to go back to the colours above.
GINFO = dict(HEAD=('Head', 'Chin', 'Top'), EAR=('Ears', 'Base', 'Tip'), VISOR=('Dark face', 'Bottom', 'Top'), EYES=('Eyes and mouth', 'Mouth', 'Top of eyes'), FRAME=('Goggles frame', 'Bottom', 'Top'),
  LENS=('Goggles lenses', 'Start', 'End'), SCARF=('Scarf', 'Neck', 'Tip'), COLLAR=('Collar', 'Bottom', 'Top'), COAT=('Coat', 'Hem', 'Shoulders'), SLEEVE=('Sleeves', 'Shoulder', 'Cuff'),
  ZIP=('Zipper piece', 'Bottom', 'Top'), BELT=('Coat hem band', 'Bottom', 'Top'), PANTS=('Trousers', 'Ankles', 'Top'), GLOVE=('Gloves', 'Cuff', 'Fingertips'), SHOE=('Shoes', 'Sole', 'Top'))
if CIT:
    for g in ('FRAME', 'LENS', 'SCARF', 'ZIP', 'COLLAR', 'BELT'): del GINFO[g]
    GINFO.update(VISOR=('Nose', 'Bottom', 'Top'), COAT=('Shirt', 'Hem', 'Neck'), GLOVE=('Hands', 'Wrist', 'Fingertips'))
GFILE = os.path.join(OUT, NAME+'_Gradients.json'); given = json.load(open(GFILE)) if os.path.exists(GFILE) else {}
LOOK = {'ALL': given.get('ALL', 1)}
for g, (n_, a_, b_) in GINFO.items():
    c_ = SCARF if g == 'SCARF' else LENS if g == 'LENS' else GRAD[g][1:]; w = given.get(g, {})
    LOOK[g] = dict(name=n_, start=a_, end=b_, colors=w.get('colors', ['#'+h for h in c_]), middle=w.get('middle', .5), strength=w.get('strength', 1))
# what is drawn on the front of the coat: (colour, corner points in reference-image pixels)
if WHO == 'mascot':
    ART = [('F6F6F5', [(612, 906), (612, 725), (638, 725), (638, 906)])]
    for m in (0, 1):
        for c, q in (('F6F6F5', [(669, 906), (669, 823), (711, 781), (719, 809), (692, 834), (692, 906)]), ('B8B8B8', [(675, 906), (675, 826), (708, 792), (712, 806), (686, 831), (686, 906)])): ART.append((c, [(1250-x if m else x, y) for x, y in q]))
else:
    ring_ = lambda x, y, r: [(round(x+r*cos(pi*k/10), 2), round(y+r*sin(pi*k/10), 2)) for k in range(20)]
    if WHO == 'adult': ART = [('157F92', [(613, 910), (613, 668), (637, 668), (637, 910)])]+[('F6F6F5', ring_(625, y, 6.5)) for y in (722, 762, 802)]+[('157F92', [(664, 744), (706, 744), (706, 772), (685, 784), (664, 772)]), ('62D3C6', [(664, 744), (706, 744), (706, 750), (664, 750)])]
    else: ART = [('EF8A14', [(573, 866), (573, 834), (597, 794), (653, 794), (677, 834), (677, 866)]), ('FFDC6E', [(597, 794), (653, 794), (655.5, 798), (594.5, 798)])]+[('F6F6F5', q) for x in (607, 643) for q in ([(x-3, 672), (x+3, 672), (x+3, 738), (x-3, 738)], ring_(x, 740, 5))]
LOOK['SPAN'] = (.72, 1.30) if CIT else (.76, 1.243); LOOK['ART'] = [['#'+c, p] for c, p in ART]
# other outfits for the same model, each only a texture: colours for the shirt (hem, middle, neck), sleeves (shoulder, middle, cuff), trousers (ankles, top) and shoes (sole, top);
# art: shapes on the chest; bands: rings around the body, sleeves or legs, as [from, to, colour] along the part's gradient. White sleeves or legs read as bare fur.
FUR, PALE = 'FFFFFF', 'F6F6F5'
def fit(coat, pants, shoe, art=(), sleeve=None, **bands):
    c = coat.split(); mix = lambda a, b, t: ''.join('%02X' % round(255*(p+(q-p)*t)) for p, q in zip(hx(a), hx(b))); h = lambda x: '#'+x
    return dict(COAT=[h(x) for x in c], SLEEVE=[h(x) for x in (sleeve.split() if sleeve else (mix(c[2], c[1], .4), c[1], c[0]))], PANTS=[h(x) for x in pants.split()], SHOE=[h(x) for x in shoe.split()],
                ART=[[h(q), p] for q, p in art], BANDS={k: [[a, b, h(q)] for a, b, q in v] for k, v in bands.items()})
if CIT:
    flip = lambda p: [(1250-x, y) for x, y in p]; both = lambda c, p: [(c, p), (c, flip(p))]; dot = lambda c, x, y, q=7: (c, ring_(x, y, q)); box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    heart = lambda c, x, y, k: (c, [(round(x+k*16*sin(a)**3, 2), round(y-k*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a)), 2)) for a in [2*pi*i/28 for i in range(28)]])
    star = lambda c, x, y, q: (c, [(round(x+q*(1 if i % 2 == 0 else .48)*sin(pi*i/5), 2), round(y-q*(1 if i % 2 == 0 else .48)*cos(pi*i/5), 2)) for i in range(10)])
    carrot = lambda x, y: [('4FA64A', [(x, y-22), (x-17, y-48), (x-6, y-42), (x, y-56), (x+6, y-42), (x+17, y-48)]), ('F5872A', [(x-20, y-22), (x-9, y-29), (x+9, y-29), (x+20, y-22), (x+17, y-4), (x+5, y+36), (x-5, y+36), (x-17, y-4)])]
    rings = lambda c, n, w=.5, a=0, b=1: [[round(a+(b-a)*(k+.5-w/2)/n, 4), round(a+(b-a)*(k+.5+w/2)/n, 4), c] for k in range(n)]
    bib = lambda c, d, b: [(c, [(571, 772), (679, 772), (690, 862), (690, 910), (560, 910), (560, 862)]), *both(c, [(574, 776), (590, 776), (582, 668), (564, 668)]), (d, [(597, 806), (653, 806), (653, 842), (597, 842)]), dot(b, 583, 786), dot(b, 667, 786)]
    jacket = lambda inner, edge: [(inner, [(590, 668), (660, 668), (652, 910), (598, 910)]), *both(edge, [(590, 668), (578, 668), (560, 712), (584, 742), (592, 910), (600, 910)])]
    vest = lambda shirt, tie, b: [(shirt, [(580, 668), (670, 668), (625, 778)]), (tie, [(617, 668), (633, 668), (631, 682), (638, 742), (625, 762), (612, 742), (619, 682)]), *[dot(b, 625, y, 6) for y in (800, 836, 872)]]
    short = [[.50, 1, FUR]]; shorts = [[0, .34, FUR]]; turnup = lambda c: [[0, .17, c]]
OUTFITS = {'mascot': {}, 'adult': dict(
    Coral=lambda: fit('D9533F F07A62 FFA98F', '3F5FA8 2C3E78', 'C9D3EE FFFFFF', SLEEVE=short, PANTS=shorts, COAT=[[.50, .68, PALE]]),
    Plum=lambda: fit('6E4AA8 8E68C8 B394E4', '4A4F63 2E3244', 'C9D3EE FFFFFF', COAT=rings('F1E8FF', 5, .42), SLEEVE=rings('F1E8FF', 5, .42)),
    Leaf=lambda: fit('7FAE52 A9CF78 C6E39C', '4F74B8 36538F', '8A5A34 B98250', bib('41639F', '36538F', 'F2C14E'), COAT=[[0, .19, '41639F']]),
    Rose=lambda: fit('F0D8E0 FBECF1 FFFFFF', '4A5A92 2C3768', 'C9527F F08DB0', [heart('E8507F', 625, 752, 2.5)], sleeve='F08DB0 E87AA0 E87AA0', SLEEVE=short, PANTS=turnup('B9C6EE')),
    Denim=lambda: fit('3259A8 4C7CCB 7FA9EA', 'CDAE80 A5845A', 'E5D8C2 FFF8EA', jacket(PALE, '2C4F97'), SLEEVE=[[.86, 1, '2C4F97']], PANTS=turnup('E8D4AE')),
    Smart=lambda: fit('2F3A5E 414F7A 5D6D9C', '333A52 232941', '6B4226 95623B', vest(PALE, 'E0473F', 'F2C14E'), sleeve='FFFFFF EEF1FA D5DCF0'),
    Sunny=lambda: fit('F2B233 FFCB52 FFE08A', '2F8F8A 1F6B6B', 'C9D3EE FFFFFF', COAT=[[0, .42, '2F6F9F'], [.42, .50, PALE]], SLEEVE=[[.62, .72, PALE], [.72, 1, '2F6F9F']])), 'child': dict(
    Sky=lambda: fit('E6ECFA F6F9FF FFFFFF', '3E6FC4 2D56A3', 'E2503C FF8369', COAT=rings('3E8FE0', 5, .42), SLEEVE=[*rings('3E8FE0', 3, .42, 0, .5), *short], PANTS=shorts),
    Mint=lambda: fit('F5B93F FFD063 FFE59C', '35A888 24866C', 'E5D8C2 FFF8EA', bib('2F9A7D', '24866C', PALE), COAT=[[0, .19, '2F9A7D']], PANTS=turnup('9BE3CC')),
    Pink=lambda: fit('E85C92 FF86B0 FFB8D2', '8FA3C8 64789F', '6C4FC4 9478E4', [heart(PALE, 625, 756, 2.7)], SLEEVE=short, PANTS=shorts),
    Lilac=lambda: fit('8A63D8 AA88F0 CFB8FF', '45A5B5 2C7C8C', 'F0B030 FFD468', [star('FFD84F', 625, 762, 50)], SLEEVE=[[.60, .68, 'FFD84F'], [.76, .84, 'FFD84F']]),
    Tomato=lambda: fit('E2503C FA7560 FFA794', '5B7CC4 3C569A', 'C9D3EE FFFFFF', COAT=rings('FFE9DF', 4, .40), SLEEVE=rings('FFE9DF', 4, .40), PANTS=turnup('B7C9F2')),
    Carrot=lambda: fit('DDE6EE F3F7FB FFFFFF', '6FA84F 4F8638', 'E5D8C2 FFF8EA', carrot(625, 768), sleeve='7DBB5B 6FA84F 5C9642'),
    Ocean=lambda: fit('1C8C9C 32B0BC 7AD6D8', 'F09A30 D27A1C', 'C9D3EE FFFFFF', jacket('FFDC6E', '15707E'), SLEEVE=[[.86, 1, '15707E']], PANTS=shorts))}[WHO]
LOOK['BANDS'] = {}
if CIT: LOOK['OUTFIT'] = {'adult': 'Teal', 'child': 'Yellow'}[WHO]; LOOK['OUTFITS'] = {n_: q() for n_, q in OUTFITS.items()}
json.dump(LOOK, open(GFILE, 'w'), indent=1)
def shade(part, t):             # colour at t (0..1); middle: where the halfway colour sits; strength: 0 is one flat colour, 1 as picked, 2 twice the contrast
    g = LOOK[part]; m = g['middle']; k = g['strength']*LOOK['ALL']; C = [hx(c.lstrip('#')) for c in g['colors']]; mean = [sum(q)/len(C) for q in zip(*C)]
    t = max(0, min(1, t)); t = .5*t/m if t < m else .5+.5*(t-m)/(1-m); t *= len(C)-1; i = min(int(t), len(C)-2)
    C = [[max(0, min(1, a+(v-a)*k)) for v, a in zip(c, mean)] for c in C]; return [p+(q-p)*(t-i) for p, q in zip(C[i], C[i+1])]
for r_ in range(4, GRID) if not CIT else ():
    tex[r_*CH:(r_+1)*CH, :, :3] = [shade('LENS', x/(SIZE-1)) if r_ == 7 else [min(1, v*(1.14, 1, .84)[r_-4]) for v in shade('SCARF', x/(SIZE-1))] for x in range(SIZE)]
SPAN = dict(COAT=(.72, 1.30) if CIT else (.76, 1.243))  # the coat's front is painted, so its range is fixed; the others follow the size of the part
def part_of(k, bone, mesh):     # colour key and strongest bone -> part
    if mesh == NAME+'_Goggles': return 'FRAME' if k == 'B1' else None
    if mesh == NAME+'_Face': return {'V1': 'VISOR', 'CY': 'EYES'}.get(k)
    if mesh != NAME+'_Body': return None
    b = bone.split('_')[0]
    if k == 'W0': return 'HEAD' if b == 'Head' else 'EAR' if b[:3] == 'Ear' else 'COLLAR' if b == 'Chest' else 'SHOE' if b == 'Foot' else 'GLOVE'
    if CIT and k == 'B2': return 'SLEEVE'
    if k == 'B1': return 'SLEEVE' if b in ('UpperArm', 'Forearm', 'Hand') else 'PANTS' if b in ('Thigh', 'Shin') else 'COAT'
    if k == 'N0': return 'BELT' if b == 'Hips' or CIT else 'ZIP'
def grad_at(part, co): return abs(co.x) if GRAD[part][0] == 'x' else co.z
# the front of the coat, drawn in reference-image pixels: AX0..AX1 across, AY1 (bottom) to AY0 (top)
AX0, AX1, AY0, AY1 = 440, 810, 670, 910
def art_uv(co): return (max(.002, min(.498, .5*(co.x/U+625-AX0)/(AX1-AX0))), min(.998, max(PART+.004, PART+(1-PART)*(AY1-(1235-co.z/U))/(AY1-AY0))))
def paint(P, col, side=0, ss=4):        # fill a shape, with smooth edges
    h = SIZE-int(SIZE*PART); n = len(P); w = SIZE//2
    gx = AX0+(np.arange(w*ss)+.5)/(w*ss)*(AX1-AX0); gy = AY1-(np.arange(h*ss)+.5)/(h*ss)*(AY1-AY0); ins = np.zeros((h*ss, w*ss), bool)
    for i in range(n):
        (x0, y0), (x1, y1) = P[i], P[(i+1) % n]
        if y0 == y1: continue
        q = np.nonzero((gy > min(y0, y1)) & (gy <= max(y0, y1)))[0]; ins[q] ^= gx[None, :] < (x0+(gy[q]-y0)*(x1-x0)/(y1-y0))[:, None]
    a = ins.reshape(h, ss, w, ss).mean((1, 3))[..., None]; t = tex[SIZE-h:, side*w:(side+1)*w, :3]; t[:] = t*(1-a)+np.array(hx(col))*a
G0, GH = int(SIZE*PART), (SIZE-int(SIZE*PART))//len(GRAD)        # the coat's front on the left, a row for each gradient on the right
def dress():
    for y in range(G0, SIZE): tex[y, :SIZE//2, :3] = shade('COAT', ((1235-AY1+(y+.5-G0)/(SIZE-G0)*(AY1-AY0))*U-SPAN['COAT'][0])/(SPAN['COAT'][1]-SPAN['COAT'][0]))
    for i, g in enumerate(GRAD):
        tex[G0+i*GH:G0+(i+1)*GH if i < len(GRAD)-1 else SIZE, SIZE//2:, :3] = [shade(g, (x/(SIZE//2-1)-.01)/.98) if g in LOOK else (1, 1, 1) for x in range(SIZE//2)]
    for g, bands in LOOK['BANDS'].items():
        i = list(GRAD).index(g)
        for a, b, c in bands:
            tex[G0+i*GH:G0+(i+1)*GH, round((.505+.49*a)*SIZE) if a else SIZE//2:round((.505+.49*b)*SIZE) if b < 1 else SIZE, :3] = hx(c[1:])
            if g == 'COAT': k0, k1 = (G0+(SIZE-G0)*(((SPAN['COAT'][0]+t*(SPAN['COAT'][1]-SPAN['COAT'][0]))/U-1235+AY1)/(AY1-AY0)) for t in (a, b)); tex[max(G0, round(k0)):max(G0, min(SIZE, round(k1))), :SIZE//2, :3] = hx(c[1:])
    for c, p in LOOK['ART']: paint(p, c.lstrip('#'))
dress()
img = bpy.data.images.new(NAME+'_Palette', SIZE, SIZE); img.pixels = tex.ravel().tolist()
img.filepath_raw = os.path.join(OUT, NAME+'_Palette.png'); img.file_format = 'PNG'; img.save(); img.pack()
for n_, o_ in LOOK.get('OUTFITS', {}).items():
    was = json.dumps(LOOK)
    for k_, c_ in o_.items():
        if k_ in ('ART', 'BANDS'): LOOK[k_] = c_
        else: LOOK[k_]['colors'] = c_
    dress(); LOOK = json.loads(was); im_ = bpy.data.images.new(n_, SIZE, SIZE); im_.pixels = tex.ravel().tolist(); im_.filepath_raw = os.path.join(OUT, f'{NAME}_Palette_{n_}.png'); im_.file_format = 'PNG'; im_.save(); bpy.data.images.remove(im_)
def uv_of(k, co=None):
    if k == 'ART': return art_uv(co)
    if isinstance(k, tuple): return (max(.004, min(.996, k[1](co))), (k[0]+.5)/GRID*PART)     # (gradient row, position fn)
    i = KEYS.index(k); return ((i % GRID+.5)/GRID, (i//GRID+.5)/GRID*PART)
def material(name, glow):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; t.interpolation = 'Linear'
    nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 1
    if glow:
        nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1
    return m
MAT, GLOW = material('Bunny_Palette', 0), material('Bunny_Glow', 1)

# ---------------------------------------------------------------- mesh collector
class Mesh:
    def __init__(s): s.v, s.f, s.c, s.w = [], [], [], []; s.at = None      # at: where each point was before it was resized, for the texture
    def add(s, verts, faces, color, weight, face_dir=None):
        """color: key or fn(centroid, normal); weight: bone name or fn(co)->{bone:w};
        face_dir: centre point for open patches, so they face away from it."""
        bm = bmesh.new(); vs = [bm.verts.new(v) for v in verts]
        for f in faces: bm.faces.new([vs[i] for i in f])
        bm.verts.index_update(); bm.faces.index_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
        if face_dir is not None:
            if sum(f.normal.dot((f.calc_center_median()-V(face_dir)).normalized())*f.calc_area() for f in bm.faces) < 0:
                bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.normal_update()
        o = len(s.v)
        for v in bm.verts:
            s.v.append(v.co.copy()); s.w.append({weight: 1} if isinstance(weight, str) else weight(v.co))
        for f in bm.faces:
            s.f.append([o+v.index for v in f.verts])
            s.c.append(color if isinstance(color, str) else (color[f.index] if not callable(color[f.index]) else color[f.index](f.calc_center_median(), f.normal)) if isinstance(color, list) else color(f.calc_center_median(), f.normal))
        bm.free()
    def build(s, name, mat, crease=58):
        AT = s.at or s.v
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); me.materials.append(mat)
        uv = me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            p.use_smooth = True
            for l in p.loop_indices: uv.data[l].uv = uv_of(s.c[p.index], AT[me.loops[l].vertex_index])
        parts = {}
        for p in me.polygons:
            sums = {}
            for i in p.vertices:
                for b, x in s.w[i].items(): sums[b] = sums.get(b, 0)+x
            g = part_of(s.c[p.index], max(sums, key=sums.get), name)
            if g: parts.setdefault(g, []).append(p)
        for g, ps in parts.items():
            at = [grad_at(g, AT[i]) for p in ps for i in p.vertices]; lo, hi = SPAN.get(g, (min(at), max(at))); row = list(GRAD).index(g)
            for p in ps:
                for l in p.loop_indices:
                    t = max(0, min(1, (grad_at(g, AT[me.loops[l].vertex_index])-lo)/(hi-lo)))
                    uv.data[l].uv = (.5+.5*(.01+.98*t), (G0+(row+.5)*GH)/SIZE)
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); kind = lambda k: 'B1' if k == 'ART' else k if isinstance(k, str) else k[0]
        for e in bm.edges:                                      # crease where the colour changes or the angle is steep
            q = e.link_faces; e.smooth = len(q) == 2 and kind(s.c[q[0].index]) == kind(s.c[q[1].index]) and e.calc_face_angle(0) < rad(crease)
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
        for i, w in enumerate(s.w):
            for b, x in w.items():
                if x > 0: (ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)).add([i], x, 'REPLACE')
        return ob
body = Mesh(); face = Mesh(); scf = Mesh(); gog = Mesh()
WH, BL, NV = 'W0', 'B1', 'N0'         # flat area colours, no baked shading
def loft(rings, stag=True, cap=(1, 1)):
    """Faces between equal rings. stag: neighbouring rings are turned half a step, giving triangles."""
    n = len(rings[0]); f = []
    for r in range(len(rings)-1):
        for i in range(n):
            a, b, c, d = r*n+i, r*n+(i+1) % n, (r+1)*n+i, (r+1)*n+(i+1) % n
            if not stag: f.append((a, b, d, c))
            elif r % 2 == 0: f += [(a, b, c), (b, d, c)]
            else: f += [(a, b, d), (a, d, c)]
    if cap[0]: f.append(tuple(range(n)))
    if cap[1]: f.append(tuple((len(rings)-1)*n+i for i in range(n)))
    return [v for r in rings for v in r], f
def lathe(prof, n, color, weight, c=(0, 0), oval=.86, stag=True, shape=None, cap=(1, 1)):
    R = []
    for q, (r, z) in enumerate(prof):
        o = .5*(q % 2) if stag else (.5 if n % 4 else 0); k = 1/cos(pi/n) if stag and q % 2 and n % 4 == 0 else 1
        R.append([V((c[0]+r*k*sin(2*pi*(i+o)/n), c[1]-r*oval*cos(2*pi*(i+o)/n)*(shape(q, cos(2*pi*(i+o)/n)) if shape else 1), z)) for i in range(n)])
    vs, f = loft(R, stag, cap); body.add(vs, f, color, weight); return vs, f
def tube(rings, n, color, weight, up, stag=False, turn=.5, cap=(1, 1)):
    """rings: [(centre, r across, r along up)]"""
    P = [V(r[0]) for r in rings]; R = []
    for i, (c, rx, ry) in enumerate(rings):
        t = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); x = V(up).cross(t).normalized(); y = t.cross(x); o = turn+(.5*(i % 2) if stag else 0)
        R.append([P[i]+x*cos(2*pi*(k+o)/n)*rx+y*sin(2*pi*(k+o)/n)*ry for k in range(n)])
    vs, f = loft(R, stag, cap); body.add(vs, f, color, weight)

# ---------------------------------------------------------------- head
HP = [(.24, 1.326), (.41, 1.364), (.522, 1.436), (.584, 1.55), (.612, 1.67), (.606, 1.80), (.572, 1.945), (.475, 2.085), (.335, 2.183), (.17, 2.246)]; NH = 16 if CIT else 20; HD, HY = .885, .102      # HD: depth against width, HY: how far back the head sits
def smooth_profile(P, n):       # a rounder outline through the same points, for clean shadow edges
    out = []
    for i in range(n):
        t = i/(n-1)*(len(P)-1); k = min(int(t), len(P)-2); u = t-k; a, b, c, d = (P[max(0, min(len(P)-1, k+j))] for j in (-1, 0, 1, 2))
        out.append(tuple(.5*(2*b[m]+(c[m]-a[m])*u+(2*a[m]-5*b[m]+4*c[m]-d[m])*u*u+(3*b[m]-a[m]-3*c[m]+d[m])*u**3) for m in (0, 1)))
    return out
HP = smooth_profile(HP, 9 if CIT else 11)
FP = 1.65                       # roundness of the front in plan: 2 is an ellipse, lower curves back sooner at the sides
def plan(a):                    # direction round the head, 0 = front: (across, forward)
    x, y = sin(a), cos(a); return (x, y if y <= 0 else (1-min(1, abs(x))**FP)**(1/FP))
HC = V((0, HY, 1.80)); R = []
for q, (r, z) in enumerate(HP):
    o = .5*(q % 2); k = 1/cos(pi/NH) if q % 2 else 1
    R.append([V((r*k*a, HY-r*k*HD*b, z)) for a, b in (plan(2*pi*(i+o)/NH) for i in range(NH))])
hv, hf = loft(R, True, (1, 0)); hv.append(V((0, HY, 2.270))); hf += [(len(hv)-1, len(hv)-1-NH+i, len(hv)-1-NH+(i+1) % NH) for i in range(NH)]
skin = BVHTree.FromPolygons(hv, hf)
def surf(x, z, tree=skin, miss=0.):    # y of the front surface
    h = tree.ray_cast(V((x, -3, z)), V((0, 1, 0))); return h[0].y if h[0] else miss
def sym(half): return half+[(1250-a, b) for a, b in reversed(half) if abs(a-625) > .01]
vis = sym([tp(*q) for q in ((0, 191.8), (7, 190.5), (15.5, 186.2), (39, 165.6), (48, 162.8), (62, 163.5), (78, 172), (88, 186), (94, 205), (95.5, 225), (93.5, 243.5), (85.5, 261), (67.5, 276.5), (36, 286), (0, 289.2))]); VC = tp(0, 232)
DEPTH = .036
def scaled(k): return [(X(VC[0]+(a-VC[0])*k), Z(VC[1]+(b-VC[1])*k)) for a, b in vis]
def carve():                    # cut the face opening out of the head, with a chamfered lip
    n = len(vis); R = [[V((x, surf(x, z)+h if h > -1 else -1.2, z)) for x, z in scaled(k)] for k, h in ((1, .13), (1, .022), (1.045, -.012), (1.045, -9))]
    vs, f = loft(R, False, (0, 0)); m = len(vs); x, z = X(VC[0]), Z(VC[1]); vs += [V((x, surf(x, z)+.13, z)), V((x, -1.2, z))]
    f += [(m, i, (i+1) % n) for i in range(n)]+[(m+1, 3*n+i, 3*n+(i+1) % n) for i in range(n)]
    obs = []
    for nm, v, fc in (('h', hv, hf), ('c', vs, f)):
        me = bpy.data.meshes.new(nm); me.from_pydata(v, [], fc); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(nm, me); scene.collection.objects.link(o); obs.append(o)
    md = obs[0].modifiers.new('b', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = obs[1]
    me = obs[0].evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    floor = BVHTree.FromPolygons(vs, f[3*n:4*n]); P_ = [v.co.copy() for v in me.vertices]
    F_ = [list(p.vertices) for p in me.polygons if floor.find_nearest(p.center)[3] > 1e-3]     # open bottom, the visor covers it
    used = sorted({i for q in F_ for i in q}); mp = {o: i for i, o in enumerate(used)}
    for o in obs: bpy.data.objects.remove(o)
    body.add([P_[i] for i in used], [[mp[i] for i in q] for q in F_], lambda c, nn: ('W4' if nn.z < -.2 else 'W3') if skin.find_nearest(c)[3] > 2e-3 else WH, 'Head')
if CIT: body.add(hv, hf, WH, 'Head')
else: carve()
nv = len(vis); R = [[V((x, surf(x, z)+DEPTH, z)) for x, z in scaled(k)] for k in (1.05, .90, .5)]
vv, vf = loft(R, False, (0, 0)); vv.append(V((0, surf(0, Z(VC[1]))+DEPTH, Z(VC[1])))); vf += [(3*nv, 2*nv+i, 2*nv+(i+1) % nv) for i in range(nv)]
visor = skin if CIT else BVHTree.FromPolygons(vv, vf)      # what the eyes and mouth are laid on

# goggles: a separate, closed object that rests on the hood. Built on a smooth curve just outside the head.
GN = 14; GU = .57                                             # points round each lens; metres per radian of wrap
G_C, G_R, G_TILT = (0.352, 2.103), (0.188, 0.094), rad(-14.0)       # lens centre, radii, tilt (outer end lower)
def on_curve(u, z, h):
    def p(u, z):
        k = math.sqrt(max(.02, 1-((z-1.80)/.505)**2)); a, b = plan(u/GU); return V((.604*k*a, HY-.532*k*b, z))
    e = .02; n = (p(u+e, z)-p(u-e, z)).cross(p(u, z+e)-p(u, z-e)).normalized(); return p(u, z)+n*h
def lt(co): return ((abs(co.x)-.17)*.62+(2.200-co.z)*.90)/.36
def ring(d, h, sd, k=1):      # loop round a lens, d outside its edge, h above the hood
    out = []
    for i in range(GN):
        a = 2*pi*(i+.5)/GN; c, q = cos(a), sin(a); sq = lambda v: math.copysign(abs(v)**.90, v)
        x, y = sq(c)*(G_R[0]*k+d), sq(q)*(G_R[1]*k+d)
        p = on_curve(G_C[0]+x*cos(G_TILT)-y*sin(G_TILT), G_C[1]+x*sin(G_TILT)+y*cos(G_TILT), h); out.append(V((p.x*sd, p.y, p.z)))
    return out
OPENING = list(range(GN//2-3, GN//2+2))                         # the points that face the bridge
LAY = [(0.060, -.058), (0.058, .012), (0.048, .022), (.000, .028), (.000, .015)]     # back, edge, small bevel, flat front, step down to the lens
shell_v, shell_f, shell_c = [], [], []
for sd in (1, -1):
    o = len(shell_v); L = [ring(d, h, sd) for d, h in LAY]; shell_v += [p for q in L for p in q]
    for j in range(len(LAY)-1):
        for i in range(GN):
            if j < 2 and i in OPENING[:-1]: continue            # open towards the bridge
            i2 = (i+1) % GN; shell_f.append((o+j*GN+i, o+j*GN+i2, o+(j+1)*GN+i2, o+(j+1)*GN+i))
            shell_c.append(['B2', 'B0', 'B1', 'N1'][j])
    shell_f.append(tuple(o+i for i in range(GN))); shell_c.append('N1')                        # back
    c = on_curve(*G_C, .015); c.x *= sd; e = o+(len(LAY)-1)*GN; q = len(shell_v); shell_v += ring(0, .015, sd, .5)+[c]       # the lens closes the opening
    for i in range(GN):
        i2 = (i+1) % GN; shell_f += [(e+i, e+i2, q+i2, q+i), (q+i, q+i2, q+GN)]; shell_c += [(7, lt)]*2
# bridge: from one lobe's opening, through a slimmer middle, to the other
a0, a3 = OPENING[0], OPENING[-1]; sect = [(0, a0), (1, a0), (2, a0)]+[(2, i) for i in OPENING[1:-1]]+[(2, a3), (1, a3), (0, a3)]+[(0, i) for i in OPENING[1:-1]][::-1]
def at(x, z, h, to=None):       # the point h above the hood that ends up at this x and z; to: then straight in or out to this height
    u, w = x, z
    for _ in range(14):
        p = on_curve(u, w, h); u += (x-p.x)*.8; w += (z-p.z)*.6
    return on_curve(u, w, h if to is None else to)
zt, zb = 2.243, 2.125; ns = len(sect); NL = len(LAY)*GN+GN+1
zm = (zt+zb)/2; prof = [(zt, .016), (zt, .016), (zt-.010, .028), (zt-.036, .028), (zm, .028), (zb+.036, .028), (zb+.010, .028), (zb, .016), (zb, .016), (zb+.036, .016), (zm, .016), (zt-.036, .016)]
deep = {i: -.058 for i in (0, 8, 9, 10, 11)}          # the back goes straight into the hood
m0 = len(shell_v); shell_v += [at(0, z, h, deep.get(i)) for i, (z, h) in enumerate(prof)]
for sd, o in ((1, 0), (-1, NL)):
    chain = [[o+j*GN+i for j, i in sect]]; ends = [shell_v[i] for i in chain[0]]
    for k, wt, wb in ((.36, .34, .66), (.70, .82, .92)):                      # sections that ease into the middle, for a rounded saddle
        q0 = len(shell_v)
        for i, (z, h) in enumerate(prof):
            e = ends[{0: 1, 8: 7}.get(i, i)]; w = (wt+wb)/2 if z == zm else wt if z > zm else wb; shell_v.append(at(e.x*(1-k), e.z+(z-e.z)*w, h, deep.get(i)))
        chain.append(list(range(q0, q0+ns)))
    chain.append(list(range(m0, m0+ns)))
    for e, g in zip(chain, chain[1:]):
        for k in range(ns):
            k2 = (k+1) % ns; shell_f.append((e[k], e[k2], g[k2], g[k])); shell_c.append(['B2', 'B0', 'B1', 'B1', 'B1', 'B1', 'B0', 'B2', 'N1', 'N1', 'N1', 'N1'][k])
gog.add(shell_v, shell_f, shell_c, 'Goggles')

# ears: six-sided, angular, leaning slightly back
EAR = {}
for sd, s in ((1, 'L'), (-1, 'R')):
    b = V((sd*.255, .123, 2.12)); tip = V((sd*.522, .385, 2.697)); d = (tip-b).normalized(); L = (tip-b).length; EAR[s] = (b, d, L)
    def ew(co, b=b, d=d, L=L, s=s): k = max(0, min(1, ((co-b).dot(d)/L-.3)/.25)); return {f'Ear1_{s}': 1-k, f'Ear2_{s}': k}
    side = V((0, 1, 0)).cross(d).normalized(); fr = d.cross(side); RR = []
    for q, (t, rx, ry) in enumerate(((0, .135, .112), (.32, .166, .130), (.66, .160, .132), (.90, .090, .078))):
        RR.append([b+d*L*t+side*sd*cos(2*pi*(k+.5*(q % 2))/6)*rx+fr*sin(2*pi*(k+.5*(q % 2))/6)*ry for k in range(6)])
    vs, f = loft(RR, True, (1, 0)); vs.append(tip-side*sd*.02 if sd > 0 else tip+side*.02*sd*-1); f += [(24, 18+i, 18+(i+1) % 6) for i in range(6)]
    body.add(vs, f, WH, ew)

# ---------------------------------------------------------------- torso
def spine_w(co): k = max(0, min(1, (co.z-.78)/.18)); return {'Hips': 1-k, 'Chest': k}
# the citizens' clothes are simpler: fewer sides and rings, and left open where another part covers them
if CIT:
    lathe([(.405, .652), (.352, 1.00), (.300, 1.200), (.170, 1.300)], 12, lambda c, n: 'B1' if n.y >= 0 or n.z < -.9 else 'ART', spine_w, oval=.80, stag=False, cap=(1, 0))      # one plain shirt, from the hem up into the head
else:
    jv, jf = lathe([(.405, .76), (.380, .90), (.345, 1.00), (.288, 1.13), (.24, 1.22)], 20, lambda c, n: 'ART' if n.y < 0 else 'B1', spine_w, oval=.80, stag=False)
    jk = BVHTree.FromPolygons(jv, jf); JT = V((0, .1, .95))
    lathe([(.385, .652), (.423, .658), (.423, .818), (.385, .824)], 20, NV, 'Hips', oval=.79, stag=False)
    lathe([(.290, 1.140), (.334, 1.158), (.345, 1.215), (.332, 1.272), (.285, 1.294)], 20, WH, 'Chest', oval=.80, stag=False)
def decal(rows, off, col):      # rows of (left, right) pixel points laid on the jacket
    p = lambda q, o: V((X(q[0]), surf(X(q[0]), Z(q[1]), jk, -.2)-o, Z(q[1])))
    vs = [];
    for a, b in rows:           # side walls lean out a touch, so they are never exactly edge-on
        g = 1.5 if b[0] > a[0] else -1.5; vs += [p((a[0]-g, a[1]), -.02), p(a, off), p(b, off), p((b[0]+g, b[1]), -.02)]
    n = len(rows); f = [(i*4+j, i*4+j+1, i*4+j+5, i*4+j+4) for i in range(n-1) for j in range(3)]+[(0, 1, 2, 3), tuple((n-1)*4+j for j in range(4))]
    body.add(vs, f, col, spine_w, JT)
if not CIT: decal([((598, 762), (652, 762)), ((590, 742), (660, 742)), ((586, 692), (664, 692))], .026, NV)

# ---------------------------------------------------------------- limbs, in a true T-pose
FN4 = ('Index', 'Middle', 'Ring', 'Pinky')
def lerp1(x, xs, ys):
    if x <= xs[0]: return ys[0]
    for i in range(len(xs)-1):
        if x <= xs[i+1]: return ys[i]+(ys[i+1]-ys[i])*(x-xs[i])/(xs[i+1]-xs[i])
    return ys[-1]
def zip_loops(vs, A, B):        # triangles between two loops with different numbers of points, by the shortest total length of edges
    area = lambda L: sum(((vs[L[i]]-vs[L[0]]).cross(vs[L[(i+1) % len(L)]]-vs[L[0]]) for i in range(len(L))), V())
    if area(A).dot(area(B)) < 0: B = B[::-1]
    n, m = len(A), len(B); best = None
    for o in range(m):
        D = [[(vs[A[i % n]]-vs[B[(j+o) % m]]).length for j in range(m+1)] for i in range(n+1)]; C = [[0]*(m+1) for _ in range(n+1)]
        for i in range(n+1):
            for j in range(m+1): C[i][j] = D[i][j]+(min(([C[i-1][j]] if i else [])+([C[i][j-1]] if j else [])) if i or j else 0)
        if best is None or C[n][m] < best[0]: best = (C[n][m], o, C)
    _, o, C = best; i, j, out = n, m, []
    while i or j:
        if j == 0 or (i and C[i-1][j] <= C[i][j-1]): out.append((A[i-1], A[i % n], B[(j+o) % m])); i -= 1
        else: out.append((B[(j-1+o) % m], B[(j+o) % m], A[i % n])); j -= 1
    return out
RISE = .070 if CIT else 0       # the shoulder joints sit this much higher than on the mascot, whose collar hides the slope of its neck
J = {}; AZ = Z(728); AS = -.085; WR = .668; WOFF = .84+AS-WR;      # WR: the wrist joint, where the sleeve ends inside the glove cuff. WOFF: from there to the point the poses aim with
HK = .00120; FAT = 1.24       # FAT: finger thickness against the sheet's outline, to make up for the flat sides and add some chub
for sd, s in ((1, 'L'), (-1, 'R')):
    P3 = lambda x, sd=sd: V((sd*x, 0, AZ)); a, f, n = V((sd, 0, 0)), V((0, 0, 1)), V((0, -1, 0))
    J[s] = dict(sh=P3(.25), el=P3(.48), wr=P3(WR), a=a, f=f, n=n, fing={})
    def aw(co, s=s): k = max(0, min(1, (abs(co.x)-.45)/.10)); return {f'UpperArm_{s}': 1-k, f'Forearm_{s}': k}
    if CIT:                         # the sleeve ends at the wrist, and its end turns halfway with the hand
        def aw(co, s=s):            # its inner end stays put inside the shirt, and the shoulder bends like cloth in between
            x = abs(co.x); k = max(0, min(1, (x-.45)/.10))
            return {'Chest': 1} if x < .2 else {'Chest': .4, f'UpperArm_{s}': .6} if x < .35 else {f'Hand_{s}': .5, f'Forearm_{s}': .5} if x > .68 else {f'UpperArm_{s}': 1-k, f'Forearm_{s}': k}
        lift = lambda x, z: P3(x)+V((0, 0, z))
        tube([(lift(.12, RISE*.70), .070, .070), (lift(.27, RISE*.42), .108, .104), (P3(.42), .117, .117), (P3(.54), .119, .119), (P3(.752), .134, .134)], 8, 'B2', aw, f, cap=(0, 1))
    else: tube([(P3(.14), .096, .096), (P3(.30), .112, .112), (P3(.42), .117, .117), (P3(.54), .116, .116), (P3(.655), .111, .111), (P3(.690), .108, .108), (P3(.720), .098, .098), (P3(.745), .080, .080), (P3(.765), .050, .050)], 12, BL, aw, f)
    # glove, measured from the hand sheet (front view, thumb on the left): HK metres per sheet pixel, 449 = top of the cuff, 302 = middle
    if not CIT: tube([(P3(.650), .112, .114), (P3(.667), .127, .129), (P3(.765), .127, .129), (P3(.783), .110, .110)], 12, WH, f'Hand_{s}', f)       # the cuff belongs to the glove and turns with the hand
    H = lambda x, y, d=0: P3(.868+AS+(449-y)*HK)+f*((302-x)*HK)+n*(d*HK)
    if CIT:                         # a mitten: rings from the cuff to the tip, and a thumb grown out of an opening in its side
        vs, wt, fc = [], [], []; NM = 10; sq = lambda v: math.copysign(abs(v)**.82, v); F1, F2, HD_ = f'Fingers1_{s}', f'Fingers2_{s}', f'Hand_{s}'
        MR = ((475, 302, 84, 72, 72, {HD_: 1}), (440, 302, 104, 76, 74, {HD_: 1}), (385, 306, 134, 88, 78, {HD_: 1}), (300, 314, 142, 92, 78, {HD_: .5, F1: .5}), (215, 317, 130, 86, 72, {F1: .5, F2: .5}), (145, 316, 100, 68, 58, {F2: 1}), (108, 315, 52, 36, 32, {F2: 1}))
        for y, cx, hw, t, tb, w in MR:      # place along the hand, middle, half width, depth on the palm side and on the back
            for k in range(NM): q = 2*pi*(k+.5)/NM; vs.append(H(cx-sq(cos(q))*hw, y, sq(sin(q))*(t if sin(q) > 0 else tb))); wt.append(w)
        fc = [(r_*NM+k, r_*NM+(k+1) % NM, (r_+1)*NM+(k+1) % NM, (r_+1)*NM+k) for r_ in range(len(MR)-1) for k in range(NM) if not (k == NM-1 and r_ in (1, 2))]+[tuple((len(MR)-1)*NM+k for k in range(NM))]
        k1, tc = H(196, 342, 12), H(108, 268, 40); fd = (tc-k1).normalized(); R0, R1 = 52*HK, 49*HK; ln = (tc-k1).length*.95+R1; k2, k3 = k1+fd*ln*.46, k1+fd*ln
        nn = (n-fd*n.dot(fd)).normalized(); ac = nn.cross(fd); last = [NM+9, NM, 2*NM, 3*NM, 3*NM+9, 2*NM+9]
        for d_, r_, w in ((ln*.44, R0, {f'Thumb1_{s}': .5, f'Thumb2_{s}': .5}), (ln-R1*.62, R1*.97, {f'Thumb2_{s}': 1}), (ln-R1*.04, R1*.50, {f'Thumb2_{s}': 1})):
            cur = [len(vs)+k for k in range(6)]; vs += [k1+fd*d_+ac*(cos(pi*k/3)*r_)+nn*(sin(pi*k/3)*r_) for k in range(6)]; wt += [w]*6; fc.extend(zip_loops(vs, last, cur)); last = cur
        fc.append(tuple(last)); J[s]['fing'] = {'Fingers': (H(314, 300), H(317, 215), H(315, 100)), 'Thumb': (k1, k2, k3)}
    else:
        RG = [[P3(x+AS)+f*cos(2*pi*(k+.5)/12)*w+n*sin(2*pi*(k+.5)/12)*t for k in range(12)] for x, w, t in ((.755, .055, .055), (.800, .086, .080), (.850, .098, .086))]
        # one continuous skin: palm, a shared row of knuckles for the four fingers, and an opening in the side for the thumb
        FG = (('Index', (238, 262, -9), (207, 112, -9), 40, 40), ('Middle', (308, 238, -9), (310, 82, -9), 41, 41), ('Ring', (372, 252, -9), (410, 117, -9), 38, 38), ('Pinky', (418, 288, -9), (480, 195, -9), 35, 36), ('Thumb', (196, 342, 12), (112, 273, 42), 37, 45))
        bx, by = [q[1][0] for q in FG[:4]], [q[1][1] for q in FG[:4]]
        for y, lo, hi, t, tb in ((440, 102, 103, 72, 72), (402, 130, 134, 92, 75), (362, 132, 150, 96, 75), (None, 125, 153, 88, 71)):      # t: depth on the palm side, tb: on the back, one smooth arc from the cuff into the fingers
            sq = lambda v: math.copysign(abs(v)**.82, v); r_ = []
            for k in range(12):
                x = 302+(hi-lo)/2-sq(cos(2*pi*(k+.5)/12))*(hi+lo)/2; r_.append(H(x, lerp1(x, bx, by)+50 if y is None else y+max(0, x-302)/150*{440: 0, 402: 14, 362: 26}[y], sq(sin(2*pi*(k+.5)/12))*(t if k < 6 else tb)))
            RG.append(r_)
        vs = [v for r_ in RG for v in r_]; wt = [{f'Hand_{s}': 1} for v in vs]; hole = {(r_, k) for r_ in (4, 5) for k in (10, 11, 0)}
        fc = [(r_*12+k, r_*12+(k+1) % 12, (r_+1)*12+(k+1) % 12, (r_+1)*12+k) for r_ in range(6) for k in range(12) if (r_, k) not in hole]+[tuple(range(12))]
        def put(v, w): vs.append(V(v)); wt.append(w); return len(vs)-1
        OCT = [(cos(rad(q)), sin(rad(q))) for q in (157.5, 112.5, 67.5, 22.5, -22.5, -67.5, -112.5, -157.5)]       # across (index side first), towards the palm
        K = {}
        for nm, b_, t_, rr, r0 in FG:   # base point, middle of the rounded tip, radius; the thumb leans towards the palm
            k1, tc = H(*b_), H(*t_); tc = k1+(tc-k1)*(.80 if nm != 'Thumb' else .90); rr *= FAT; r0 *= FAT; fd = (tc-k1).normalized(); ln = (tc-k1).length+rr*HK; k2 = k1+fd*ln*(.50 if nm != 'Thumb' else .46); k3 = k1+fd*ln; J[s]['fing'][nm] = (k1, k2, k3)
            nn = (n-fd*n.dot(fd)).normalized(); ac = nn.cross(fd); ac = ac if ac.dot(f) < 0 else -ac       # across: from the index side to the pinky side
            K[nm] = (k1, fd, ac, nn, (k2-k1).length, ln, rr*HK, r0*HK)
        def web(p, q):                  # a line halfway between two fingers: (point, direction, unit vector from p to q)
            c = (K[p][0]+K[q][0])/2; d = (K[p][1]+K[q][1]).normalized(); u = K[q][0]-K[p][0]; return c, d, (u-d*u.dot(d)).normalized()
        WB = [web(p, q) for p, q in zip(FN4, FN4[1:])]
        sh = [[put(c+d*.012+n*(e*.037), {f'Hand_{s}': .5, f'{p}1_{s}': .25, f'{q}1_{s}': .25}) for e in (1, -1)] for (c, d, u), p, q in zip(WB, FN4, FN4[1:])]
        front, back = [], []
        def fw(co, s, nm):
            k1, fd, L1 = K[nm][0], K[nm][1], K[nm][4]; q = (co-k1).dot(fd); k = max(0, min(1, (q-L1)/.036+.5)); h = max(0, min(1, q/.036+.5)); return {f'Hand_{s}': 1-h, f'{nm}1_{s}': h*(1-k), f'{nm}2_{s}': h*k}
        def skin_finger(nm, base, stations, fit):
            k1, fd, ac, nn, L1, ln, R1, R0 = K[nm]; last = base
            for q, r_ in stations:
                cur = []
                for x, y in OCT: v = fit(k1+fd*q+ac*(x*r_)+nn*(y*r_)); cur.append(put(v, fw(v, s, nm)))
                fc.extend([(last[k], last[(k+1) % 8], cur[(k+1) % 8], cur[k]) for k in range(8)] if len(last) == 8 else zip_loops(vs, last, cur)); last = cur
            fc.append(tuple(last))
        def tip(L1, ln, R1): return [(L1-.010, R1), (L1+.010, R1), (ln-R1*.92, R1), (ln-R1*.45, R1*.87), (ln-R1*.12, R1*.56), (ln, R1*.22)]
        for i, nm in enumerate(FN4):
            k1, fd, ac, nn, L1, ln, R1, R0 = K[nm]
            def own(j, i=i, nm=nm):     # corner j of the finger's root, where it is not shared with a neighbour
                x, y = OCT[j]; v = k1+ac*(x*R0)+nn*(y*R0); return put(v, fw(v, s, nm))
            m_ = [own(j) for j in (1, 2, 5, 6)]; lf = sh[i-1] if i else [own(0), own(7)]; rt = sh[i] if i < 3 else [own(3), own(4)]
            def fit(v, i=i):            # keep to the finger's own side of the webs
                for j, sg in ((i-1, 1), (i, -1)):
                    if 0 <= j < 3: c, d, u = WB[j]; e = (v-c).dot(u)*sg; v = v+u*(sg*max(0, .0035-e))
                return v
            skin_finger(nm, [lf[0], m_[0], m_[1], rt[0], rt[1], m_[2], m_[3], lf[1]], [(.038, R0)]+tip(L1, ln, R1), fit)
            front += [lf[0], m_[0], m_[1]]; back += [lf[1], m_[3], m_[2]]
            if i == 3: front.append(rt[0]); back.append(rt[1])
        # a row of knuckles just behind the fingers, one point for each point of their roots, so that nothing fans into the valleys
        BK, BW, UP = 61, 57, 22     # depth of the back at a finger and between two, distance behind the finger roots (sheet pixels)
        def knuckle(i, side):       # i counts the points along the row: every third one lies between two fingers
            o_ = front[i] if side > 0 else back[i]; v = vs[o_]; j = i//3; mid = i % 3 == 0; end = i in (0, 12)
            if mid and not end: nm = (FN4[j-1], FN4[j]); w = {f'Hand_{s}': .84, f'{nm[0]}1_{s}': .08, f'{nm[1]}1_{s}': .08}; d = WB[j-1][1]
            else: nm = FN4[min(3, j)]; w = {f'Hand_{s}': .84, f'{nm}1_{s}': .16}; d = K[nm][1]
            v = v-d*((UP+(8 if mid and not end else 0))*HK); dep = {1: (66, 60), -1: (BK, BW)}[side][1 if mid else 0]
            if end: v = v+n*(side*7*HK)+f*((5 if i == 0 else -9)*HK)
            else: v = v+n*(side*dep*HK-(v-P3(0)).dot(n))
            return put(v, w)
        kf = [knuckle(i, 1) for i in range(13)]; kb = [knuckle(i, -1) for i in range(13)]; A_, B_ = kf+kb[::-1], front+back[::-1]
        fc.extend((A_[k], A_[(k+1) % 26], B_[(k+1) % 26], B_[k]) for k in range(26))
        fc.extend(zip_loops(vs, [72+k for k in range(12)], A_))
        k1, fd, ac, nn, L1, ln, R1, R0 = K['Thumb']
        far_q, seen = [-1]*8, [0]
        def clear(v):                   # the thumb's first rings stay outside the palm, and each ring lies further out than the last
            j = seen[0] % 8; seen[0] += 1
            o_ = v-H(180, 272); e = o_.dot(f*.86-a*.51)-(.004+.30*max(0, o_.dot(f*.51+a*.86)))         # a V-shaped web towards the index finger
            v = v+(f*.86-a*.51)*max(0, -e)
            for _ in range(40):
                y = 449-((v-P3(.868+AS)).dot(a))/HK; x = 302-(v-P3(0)).dot(f)/HK
                if x < lerp1(y, (262, 304, 352, 402), (186, 176, 168, 170))-3: break
                v = v+fd*(1*HK)
            q = (v-k1).dot(fd); w_ = max(q, far_q[j]+.013); far_q[j] = w_; return v+fd*(w_-q)
        skin_finger('Thumb', [4*12+10, 4*12+11, 4*12, 4*12+1, 5*12+1, 6*12+1, 6*12, 6*12+11, 6*12+10, 5*12+10], [(.046, R0*.94)]+tip(L1+.006, ln, R1), clear)
    used = sorted({i for q in fc for i in q}); mp = {o: i for i, o in enumerate(used)}; wl = iter([wt[i] for i in used])
    body.add([vs[i] for i in used], [tuple(mp[i] for i in q) for q in fc], WH, lambda co, wl=wl: next(wl))
    J[s]['td'] = (J[s]['fing']['Thumb'][2]-J[s]['fing']['Thumb'][0]).normalized()
    J[s].update(hip=V((sd*.187, 0, .70)), kn=V((sd*.195, -.01, .49)), an=V((sd*.203, 0, .31)), toe=V((sd*.224, -.22, .08)))
    def lw(co, s=s): k = max(0, min(1, (.57-co.z)/.10)); return {f'Thigh_{s}': 1-k, f'Shin_{s}': k}
    LG = [(.165, .225, .74, .184), (.164, .222, .64, .187), (.160, .214, .57, .191), (.156, .207, .52, .194), (.153, .202, .463, .197), (.182, .230, .457, .202), (.182, .230, .312, .202), (.152, .200, .306, .202)]     # one piece, cuff included
    NL_, NB_ = (10, 12) if CIT else (16, 16)
    if CIT: LG = [(.165, .225, .74, .184), (.160, .214, .57, .191), (.157, .208, .47, .195), (.186, .238, .306, .205)]      # straight legs, no turn-up
    vs, fc = loft([[V((sd*(cx+rx*sin(2*pi*i/NL_)), -ry*cos(2*pi*i/NL_), z)) for i in range(NL_)] for rx, ry, z, cx in LG], False, (0, 1) if CIT else (1, 1)); body.add(vs, fc, BL, lw)
    BR = [[V((sd*(cx+rx*sin(2*pi*i/NB_)+.005), cy-ry*cos(2*pi*i/NB_), z)) for i in range(NB_)] for rx, ry, z, cx, cy in ((.140, .182, .330, .205, 0), (.200, .255, .215, .217, -.016), (.220, .280, .110, .224, -.030), (.204, .262, 0, .224, -.030)) if CIT] or [[V((sd*(cx+rx*sin(2*pi*i/16)+.005), cy-ry*cos(2*pi*i/16), z)) for i in range(16)] for rx, ry, z, cx, cy in ((.130, .165, .37, .202, 0), (.158, .205, .300, .204, 0),
        (.182, .238, .257, .211, -.008), (.214, .268, .185, .222, -.024), (.219, .279, .140, .224, -.030), (.219, .279, .065, .224, -.030), (.208, .264, .010, .224, -.030), (.198, .254, 0, .224, -.030))]
    vs, fc = loft(BR, False, (0, 1) if CIT else (1, 1)); body.add(vs, fc, WH, f'Foot_{s}')

# ---------------------------------------------------------------- scarf: flat at the neck, a quarter twist, vertical at the pixel end
SC = [(a*TK, b*TK, TZ(z)-.065, w*TK, q) for a, b, z, w, q in ((46, 37, 312, 9, 30), (80, 70, 306, 12, 45), (112, 104, 291, 18, 65), (142, 134, 284, 25, 80), (170, 162, 285, 31, 90), (198, 190, 292, 33, 90), (217, 210, 299, 31, 90))]
def scarf_c(u):
    t = max(0, min(5.9999, u*6)); i = int(t); return V(SC[i][:3]).lerp(V(SC[i+1][:3]), t-i)
def scarf_p(i, j, side):
    c = V(SC[i][:3]); t = (V(SC[min(6, i+1)][:3])-V(SC[max(0, i-1)][:3])).normalized(); fl = V((0, 0, 1)).cross(t).normalized(); up = t.cross(fl); q = rad(SC[i][4])
    wd = fl*cos(q)+up*sin(q); th = t.cross(wd); w = (j-1.5)/1.5
    return c+wd*w*SC[i][3]+th*side*.020+t*(.045*w*(i/6)**2)
occ = {(i, j) for i in range(6) for j in range(3)}-{(5, 1)}; idx, sv, sf = {}, [], []
def vid(i, j, s):
    if (i, j, s) not in idx: idx[i, j, s] = len(sv); sv.append(scarf_p(i, j, s))
    return idx[i, j, s]
for i, j in sorted(occ):
    q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
    for s in (-1, 1): k = [vid(*p, s) for p in q]; sf += [(k[0], k[1], k[2]), (k[0], k[2], k[3])] if (i+j) % 2 else [(k[0], k[1], k[3]), (k[1], k[2], k[3])]
    for (di, dj), (a_, b_) in {(0, -1): (0, 1), (1, 0): (1, 2), (0, 1): (2, 3), (-1, 0): (3, 0)}.items():
        if (i+di, j+dj) not in occ: sf.append([vid(*q[a_], -1), vid(*q[b_], -1), vid(*q[b_], 1), vid(*q[a_], 1)])
SAMP = [scarf_c(k/200) for k in range(201)]
def su(co): return min(.9999, min(range(201), key=lambda k: (SAMP[k]-co).length)/200)
sg = lambda co: (co.x-.27)/.86
def scarf_col(c, n): return (5, sg)
def sw(co):
    t = su(co)*4-.5; i = int(max(0, min(3, math.floor(t)))); k = max(0, min(1, t-i))
    return {'Scarf1': 1} if t <= 0 else {'Scarf4': 1} if i == 3 else {f'Scarf{i+1}': 1-k, f'Scarf{i+2}': k}
scf.add(sv, sf, scarf_col, sw)
PIX = [V((226*TK, 219*TK, TZ(311)-.065)), V((246*TK, 239*TK, TZ(298)-.065))]
for i, p in enumerate(PIX):
    h = (.040, .040)[i]; R = Matrix.Rotation(rad(44), 3, 'Z') @ Matrix.Rotation(rad(45), 3, 'Y')
    scf.add([p+R @ V((x*h, y*.018, z*h)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)],
        [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)], lambda c, n: (5, lambda co: .97), f'Pixel{i+1}')

# ---------------------------------------------------------------- face (separate mesh with shape keys), in reference pixels
def on_visor(x, y, y2=None):
    return V((X(x), min(surf(X(x), Z(y+((y if y2 is None else y2)-y)*k/6), visor) for k in range(7))-.014, Z(y)))
NP = 16                         # pairs of points along each feature, crowded towards the ends
def stroke(cx, cy, hw, m, r, re, drop=0):
    """A curved band with round ends. hw: half its width, m: height of the centre line, r / re: half thickness in the middle / at the ends,
    drop: how far the lower edge hangs in the middle (open mouth)."""
    out = []; A = [rad(q) for q in (8, 28, 50, 72)]; L = hw-re
    st = [(-L, -cos(q)*re, sin(q)*re) for q in A]+[(L*(2*k/7-1), 0, None) for k in range(8)]+[(L, cos(q)*re, sin(q)*re) for q in reversed(A)]
    for x, t, w in st:
        g = (m(x+.5)-m(x-.5)); q = math.hypot(1, g); u = x/L; w = re+(r-re)*(1-u*u) if w is None else w
        px, py = x+t/q, m(x)+t*g/q; v = min(1, abs(px)/hw); d = drop*(1-v*v)**.5
        lo, hi = (px-g/q*w, py+w/q+d), (px+g/q*w, py-w/q)
        out += [on_visor(cx+lo[0], cy+lo[1], cy+hi[1]), on_visor(cx+hi[0], cy+hi[1], cy+lo[1])]
    return out
def eye(cx, mode):
    if mode == 'wink': return stroke(cx, 437.9, 46, lambda x: -30*(1-(x/46)**2)+12, 13, 5)
    if mode == 'sleep': return stroke(cx, 437.9, 41, lambda x: 9*(1-(x/41)**2)+1, 6, 5.5)
    out = []
    for k in range(NP):
        u = -cos(pi*(k+.35)/(NP-.3)); h = math.sqrt(1-u*u); x, a, b = 33.6*u, 55.6*h, -55.6*h
        out += [on_visor(cx+x, 437.9+a, 437.9+b), on_visor(cx+x, 437.9+b, 437.9+a)]
    return out
def oval(cx, cy, w, h, lid=None):
    """An open eye. lid(u): height of a straight eyelid across it, u from -1 to 1; the corners stay soft."""
    out = []
    for k in range(NP):
        u = -cos(pi*(k+.35)/(NP-.3)); q = math.sqrt(1-u*u); x, a, b = w*u, h*q, -h*q
        if lid: l = lid(u); b = min(a-1, (b+l+math.sqrt((b-l)**2+620))/2-5)
        out += [on_visor(cx+x, cy+a, cy+b), on_visor(cx+x, cy+b, cy+a)]
    return out
EX, EY, MX, MY = (520.5, 729.5), 437.9, 625, 521.2
def smile(dx=0, dy=0, hw=51.2, bow=-22.8, tilt=0, r=8.6, re=7.4): return stroke(MX+dx, MY+dy, hw, lambda x: bow*(x/hw)**2+tilt*x/hw, r, re)
def gaze(dx, dy):               # both eyes slide, the mouth goes along a little; the eye nearest the edge narrows
    return [q for cx in EX for q in oval(cx+dx, EY+dy, 33.6*(.90 if dx*(cx-625) > 0 else 1), 55.6)]+smile(dx*.42, dy*.35)
def eyes(w, h, dy=0): return [q for cx in EX for q in oval(cx, EY+dy, w, h)]
def mouth(mode): return stroke(625, 521.2, 51.2, lambda x: -22.8*(x/51.2)**2, 8.6, 7.4, 25 if mode == 'open' else 0)
F = [(2*k, 2*k+1, 2*k+3, 2*k+2) for k in range(NP-1)]
for part in (eye(520.5, 'open'), eye(729.5, 'open'), mouth('')): face.add(part, F, 'CY', 'Head', HC)
if CIT: face.add(oval(625, 483, 17, 12), F, 'V1', 'Head', HC)        # a nose
else: face.add(vv, vf, ['V2']*nv+['V1']*2*nv, 'Head', HC)          # the dark screen is unlit, like the eyes
SH = {'Wink_R': (0, eye(520.5, 'wink')), 'Wink_L': (2*NP, eye(729.5, 'wink')), 'Sleep_R': (0, eye(520.5, 'sleep')), 'Sleep_L': (2*NP, eye(729.5, 'sleep')), 'Mouth_Open': (4*NP, mouth('open')),
      'Look_L': (0, gaze(27, 0)), 'Look_R': (0, gaze(-27, 0)), 'Look_U': (0, gaze(0, -17)), 'Look_D': (0, gaze(0, 15)),      # L: the character's own left
      'Eyes_Wide': (0, eyes(39.5, 46, 3)), 'Eyes_Tall': (0, eyes(30.5, 62, -2)),       # squash and stretch
      'Surprised': (0, [q for cx in EX for q in oval(cx, EY-5, 42, 61)]+oval(MX, MY+4, 17, 21)),
      'Determined': (0, [q for cx in EX for q in oval(cx, EY+2, 36.5, 54, lambda u, g=(1 if cx < 625 else -1): -27+9*u*g)]+smile(0, 0, 40, -13, 0, 8.6, 7.4)),
      'Curious': (0, oval(EX[0], EY-7, 37.5, 63)+oval(EX[1], EY+3, 31, 44)+smile(6, 0, 30, -7, -5, 8.4, 7.4)),
      'Determined_Wink': (0, eye(EX[0], 'wink')+oval(EX[1], EY+2, 36.5, 54, lambda u: -27-9*u)+smile(0, 0, 40, -13, 0, 8.6, 7.4)),     # the right eye winks, the left one stays pointed
      'Sad': (0, [q for cx in EX for q in oval(cx, EY+6, 33, 51, lambda u, g=(1 if cx < 625 else -1): -34-10*u*g)]+smile(0, 10, 30, 11, 0, 8.2, 7.2)),     # lids drooping at the outer corners, a small frown
      'Mouth_O': (4*NP, oval(MX, MY+3, 20, 22)),                                       # a round mouth, for talking
      'Mouth_Wide': (4*NP, stroke(625, 521.2, 44, lambda x: -14*(x/44)**2, 8.6, 7.4, 30))}  # a wider, flatter open mouth, for talking

DROP = .065                     # everything on the head sits this much lower than drawn above, down into the collar
LONG = .065                      # the coat is this much longer than drawn above; all that sits on it moves up
def coat(z): return z+LONG*max(0, min(1, (z-.794)/(1.13-.794)))
for i_, w_ in enumerate(body.w):
    v_ = body.v[i_]; k_ = next(iter(w_))
    if k_ in ('Hips', 'Chest'): v_.z = coat(v_.z)
    elif not k_.startswith(('Thigh', 'Shin', 'Foot')): v_.z += LONG-(DROP if k_.startswith(('Head', 'Ear')) else 0)
for p_ in scf.v: p_.z += LONG
for p_ in gog.v+face.v+[q for _, pts in SH.values() for q in pts]: p_.z += LONG-DROP
for s_ in 'LR':
    EAR[s_][0].z += LONG-DROP; j_ = J[s_]
    for q in [j_['sh'], j_['el'], j_['wr']]+[q for t_ in j_['fing'].values() for q in t_]: q.z += LONG
SC = [(a, b, c+LONG, *q) for a, b, c, *q in SC]
for q in PIX: q.z += LONG
# resize: every bone's part is scaled along its own direction and moved to stay joined; points between two bones follow both
SH0 = {s_: J[s_]['sh'].copy() for s_ in 'LR'}; NECK = 1.22+LONG
zA = .31*SZ['foot']; zK = zA+.18*SZ['leg']; zH = zK+.21*SZ['leg']; up = lambda z: zH+(z-.70)*SZ['torso']
def sized(bone, p):
    b, _, s_ = bone.partition('_'); w = SZ['wide']; sd = 1 if s_ == 'L' else -1
    if b in ('Hips', 'Chest'): return V((p.x*w, p.y*w, up(p.z)))
    if b == 'Head' or b[:3] == 'Ear': k = SZ['head']; return V((p.x*k, p.y*k, up(NECK)+(p.z-NECK)*k))
    if b == 'Foot': k = SZ['foot']; return V((sd*.203*w+(p.x-sd*.203)*k, p.y*k, p.z*k))
    if b == 'Shin': return V((p.x*w, p.y*w, zA+(p.z-.31)*SZ['leg']))
    if b == 'Thigh': return V((p.x*w, p.y*w, zK+(p.z-.49)*SZ['leg']))
    a = SH0[s_]; k = SZ['sleeve']; arm_ = lambda q: V((a.x*w+(q.x-a.x)*SZ['arm'], q.y*k, up(a.z)+RISE*SZ['torso']+(q.z-a.z)*k))
    if b in ('UpperArm', 'Forearm'): return arm_(p)
    o = V((sd*WR, 0, a.z)); return arm_(o)+(p-o)*SZ['hand']
if CIT:
    body.at = [v.copy() for v in body.v]; face.at = [v.copy() for v in face.v]
    for i_, w_ in enumerate(body.w): body.v[i_] = sum((sized(b, body.at[i_])*x for b, x in w_.items()), V())/sum(w_.values())
    for q in face.v+[q for _, pts in SH.values() for q in pts]: q[:] = sized('Head', q)
    for s_ in 'LR':
        b, d, L = EAR[s_]; EAR[s_] = (sized('Head', b), d, L*SZ['head']); j_ = J[s_]
        for n_, b in (('sh', 'UpperArm'), ('el', 'UpperArm'), ('wr', 'Forearm'), ('hip', 'Thigh'), ('kn', 'Shin'), ('an', 'Foot'), ('toe', 'Foot')): j_[n_] = sized(f'{b}_{s_}', j_[n_])
        j_['fing'] = {n_: tuple(sized(f'Hand_{s_}', q) for q in t_) for n_, t_ in j_['fing'].items()}
def soften_gloves(o, rounds=4):    # let the light run smoothly from the palm into the fingers: average the glove's shading normals with their neighbours
    me = o.data; names = {g.index: g.name for g in o.vertex_groups}; hand = ('Hand', 'Fingers', 'Index', 'Middle', 'Ring', 'Pinky', 'Thumb')
    near = [set() for _ in me.vertices]
    for e in me.edges: a, b = e.vertices; near[a].add(b); near[b].add(a)
    todo, glove = [i for i, v in enumerate(me.vertices) if any(names[g.group].startswith('Thumb1') for g in v.groups)], set()
    while todo:
        i = todo.pop()
        if i not in glove: glove.add(i); todo += near[i]
    amount = {}
    for i in glove:             # full strength around the knuckles, fading out along the fingers
        w = {names[g.group][:-2]: g.weight for g in me.vertices[i].groups}; amount[i] = 1-.75*sum(x for q, x in w.items() if q.endswith('2'))
    for e in me.edges:
        if e.vertices[0] in glove: e.use_edge_sharp = False
    N = {i: me.vertices[i].normal.copy() for i in glove}; N0 = dict(N)
    for _ in range(rounds): N = {i: (N[i]+sum((N[j] for j in near[i]), V())/len(near[i])*1.0).normalized() for i in glove}
    loops = [c.vector.copy() for c in me.corner_normals]
    for l in me.loops:
        i = l.vertex_index
        if i in glove: loops[l.index] = N0[i].lerp(N[i], amount[i]).normalized()
    me.normals_split_custom_set(loops)
ob = body.build(NAME+'_Body', MAT); soften_gloves(ob); fo = face.build(NAME+'_Face', GLOW); OBS = [ob, fo]
if not CIT: so = scf.build(NAME+'_Scarf', MAT); go = gog.build(NAME+'_Goggles', MAT, 40); OBS = [ob, so, fo, go]
fo.shape_key_add(name='Basis')
for n, (o, pts) in SH.items():
    k = fo.shape_key_add(name=n); k.value = 0; k.slider_max = 1.5
    for i, p in enumerate(pts): k.data[o+i].co = p

# ---------------------------------------------------------------- rig
ad = bpy.data.armatures.new(NAME+'_Rig'); arm = bpy.data.objects.new(NAME+'_Rig', ad)
scene.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; arm.show_in_front = True
bpy.ops.object.mode_set(mode='EDIT')
def bone(n, h, t, p=None, deform=True):
    b = ad.edit_bones.new(n); b.head, b.tail = h, t; b.use_deform = deform
    if p: b.parent = ad.edit_bones[p]
bone('Root', (0, 0, 0), (0, .25, 0), deform=False)
bone('Hips', (0, 0, up(.68)), (0, 0, up(coat(.86))), 'Root'); bone('Chest', (0, 0, up(coat(.86))), (0, 0, up(coat(1.16))), 'Hips')
bone('Head', (0, 0, up(NECK)), (0, 0, up(NECK)+.81*SZ['head']), 'Chest')
for s in 'LR':
    b, d, L = EAR[s]; j = J[s]
    bone(f'Ear1_{s}', b, b+d*L*.45, 'Head'); bone(f'Ear2_{s}', b+d*L*.45, b+d*L, f'Ear1_{s}')
    bone(f'UpperArm_{s}', j['sh'], j['el'], 'Chest'); bone(f'Forearm_{s}', j['el'], j['wr'], f'UpperArm_{s}')
    bone(f'Hand_{s}', j['wr'], j['wr']+j['a']*.18*SZ['hand'], f'Forearm_{s}')
    for nm, (k1, k2, k3) in j['fing'].items():
        bone(f'{nm}1_{s}', k1, k2, f'Hand_{s}'); bone(f'{nm}2_{s}', k2, k3, f'{nm}1_{s}')
    bone(f'Thigh_{s}', j['hip'], j['kn'], 'Hips'); bone(f'Shin_{s}', j['kn'], j['an'], f'Thigh_{s}')
    bone(f'Foot_{s}', j['an'], j['toe'], f'Shin_{s}')
for i in range(4) if not CIT else (): bone(f'Scarf{i+1}', scarf_c(i/4), scarf_c((i+1)/4), f'Scarf{i}' if i else 'Chest')
if not CIT: bone('Goggles', (0, -.20, 2.125+LONG-DROP), (0, -.50, 2.125+LONG-DROP), 'Head')
for i, p in enumerate(PIX) if not CIT else (): bone(f'Pixel{i+1}', p, p+V((.06, .03, 0)), 'Scarf4')
bpy.ops.object.mode_set(mode='OBJECT')
for o in OBS:
    o.parent = arm; m = o.modifiers.new('Armature', 'ARMATURE'); m.object = arm
for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'

# ---------------------------------------------------------------- animation
# Rotations are degrees about the character's own axes: X = pitch, Y = roll, Z = yaw. Faces -Y.
S = lambda t, k=1, p=0: sin(2*pi*(k*t+p))
def smooth(a, b, t): t = max(0, min(1, (t-a)/(b-a))); return t*t*(3-2*t)
def scarf(P, t, amp=1, k=1):
    for i in range(4): P[f'Scarf{i+1}'] = (0, S(t, k, -.13*i)*(4+3*i)*amp, S(t, k, -.13*i+.2)*4*amp)
    for i in range(2): P[f'Pixel{i+1}'] = ((0, S(t, k, .3*i)*20, 0), (.012*S(t, k, .4*i), 0, .02*S(t, k, .25+.3*i)))
def rot_of(r):
    if isinstance(r, Matrix): return r
    return Euler([rad(a) for a in r]).to_matrix()
MOVE = {'Root': SZ['leg'], 'Hips': SZ['leg'], **{f'{x}{i}_{y}': SZ['hand'] for x in ('Fingers', 'Index', 'Middle', 'Ring', 'Pinky', 'Thumb') for i in (1, 2) for y in 'LR'}}      # shifts written for the mascot, against this body
def split(v): return v if isinstance(v[0], (tuple, Matrix)) else (v, (0, 0, 0))
def deform(P, name):            # armature-space transform of a posed bone
    b = ad.bones[name]; r, l = split(P.get(name, (0, 0, 0))); l = V(l)*MOVE.get(name, 1); h = b.head_local
    D = Matrix.Translation(h+V(l)) @ rot_of(r).to_4x4() @ Matrix.Translation(-h)
    return deform(P, b.parent.name) @ D if b.parent else D
BEND = []
def reach(P, s, wrist, along, palm, pole=None, local=False, limit=48, most=.985):
    """Two-bone IK: put the wrist at a point, fingers pointing `along`, palm facing `palm`. most: how far the arm may straighten, as a share of its length;
    a target out of reach is brought closer rather than the arm stretched."""
    j = J[s]; sd = 1 if s == 'L' else -1; C = deform(P, 'Chest'); W = V(wrist) if local else C.inverted() @ V(wrist); Cr = Matrix.Identity(3) if local else C.to_3x3()
    sh, u, w = j['sh'].copy(), j['el']-j['sh'], j['wr']-j['el']; l1, l2 = u.length, w.length
    want = V(along).normalized(); want = want if local else (Cr.transposed() @ want); a = want; W0, s0 = W, sh
    for _ in range(4):              # aim the forearm at the base of the cuff, so that the hand itself ends up where it was asked to be
        W = W0-a*(WOFF*SZ['hand']); sh = s0.copy(); d = W-sh; over = d.length-(l1+l2)*most
        if over > 0: sh = sh+d.normalized()*min(over, .02*SZ['arm']); W = sh+d.normalized()*(l1+l2)*most       # a small shrug, then the hand stops short
        d = W-sh; D = d.length; e = d.normalized(); pl = V(pole or (sd*.6, .3, -1)); pl = (pl-e*pl.dot(e)).normalized()
        x = (l1*l1-l2*l2+D*D)/(2*D); E = sh+e*x+pl*math.sqrt(max(0, l1*l1-x*x)); fa = (W-E).normalized(); a = want
        if fa.angle(a) > rad(limit): a = Matrix.Rotation(rad(limit), 3, fa.cross(a)) @ fa          # a natural wrist
    Ru = u.rotation_difference(E-sh).to_matrix(); Rf = (Ru @ w).rotation_difference(W-E).to_matrix() @ Ru
    BEND.append(math.degrees(fa.angle(a))); a = a if local else (Cr @ a)
    n = V(palm); n = (n-a*n.dot(a)).normalized()
    cols_ = lambda a, n: Matrix((a, n, a.cross(n))).transposed()
    Rh = Cr.transposed() @ cols_(a, n) @ cols_(j['a'], j['n']).transposed()
    P[f'UpperArm_{s}'] = (Ru, tuple(sh-j['sh'])); P[f'Forearm_{s}'] = (Ru.transposed() @ Rf, (0, 0, 0)); P[f'Hand_{s}'] = (Rf.transposed() @ Rh, (0, 0, 0))
# grips: (first joint, second joint) in degrees for index, middle, ring, pinky; then how far the thumb folds over the fist, and how far it meets the index finger, then how far the fingers close up
FN = ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb')
OPEN = (-3, -3)*4+(0, 0, 0); REST = (14, 24, 18, 28, 22, 32, 26, 34, .2, 0, .45); FIST = (86, 98)*4+(1, 0, 1); HOLD = (20, 66)*4+(0, 0, 1); OKAY = (52, 74, 4, 8, 0, 4, -3, 0, 0, 1, 0)
T1, T2 = V((.45, -.10, .80)), V((.20, -.96, .10))        # directions of the two thumb joints in a fist, along (arm, thumb side, palm)
if CIT: T1, T2 = V((.55, .26, .79)).normalized(), V((.50, -.22, .84)).normalized()        # beside the closed mitten, not under it
MIT = (.74, .80)                # how far a mitten bends at its two joints, against a finger
def hand_pose(P, s, g):
    j = J[s]; ax = j['a'].cross(j['n']); B = Matrix((j['a'], j['f'], j['n'])).transposed()
    RR = {}
    if CIT:                     # a mitten bends as one, and less far, being thicker
        a, b = sum(g[0:8:2])/4*MIT[0], sum(g[1:8:2])/4*MIT[1]; P[f'Fingers1_{s}'] = (Matrix.Rotation(rad(a), 3, ax), (0, 0, 0)); P[f'Fingers2_{s}'] = (Matrix.Rotation(rad(b), 3, ax), (0, 0, 0))
    for i, nm in enumerate(FN[:4] if not CIT else ()):
        a, b, c = j['fing'][nm]; fd = (c-a).normalized(); w = math.atan2(fd.dot(j['f']), fd.dot(j['a'])); k = 1-.9*max(g[10], smooth(30, 80, g[2*i]))
        In = fd.rotation_difference(j['a']*cos(w*k)+j['f']*sin(w*k)).to_matrix()                # curled fingers swing in beside each other
        r1, r2 = Matrix.Rotation(rad(g[2*i]), 3, ax) @ In, Matrix.Rotation(rad(g[2*i]+g[2*i+1]), 3, ax) @ In; RR[nm] = r1, r2
        P[f'{nm}1_{s}'] = (r1, tuple(B @ V((-.012, 0, -.035))*smooth(45, 85, g[2*i]))); P[f'{nm}2_{s}'] = (r1.transposed() @ r2, (0, 0, 0))
    t, o = g[8], g[9]; k1, k2, k3 = j['fing']['Thumb']; td = j['td']; d1, d2 = td.lerp((B @ T1).normalized(), t).normalized(), td.lerp((B @ T2).normalized(), t).normalized()
    if t: d2 = (d1.lerp(d2, t)).normalized()
    if o:                       # aim the thumb at the tip of the index finger
        a, b, c = j['fing']['Index']; r1, r2 = RR['Index']; tip = a+r1 @ (b-a)+r2 @ (c-b)*.86-j['a']*.063*SZ['hand']
        e1 = (B @ V((.62, .42, .62))).normalized(); e2 = (tip-(k1+e1*(k2-k1).length)).normalized(); d1, d2 = d1.lerp(e1, o).normalized(), d2.lerp(e2, o).normalized()
    R1, R2 = td.rotation_difference(d1).to_matrix(), td.rotation_difference(d2).to_matrix()
    P[f'Thumb1_{s}'] = (R1, tuple(B @ V((.0, -.014, .048))*(0 if CIT else t))); P[f'Thumb2_{s}'] = (R1.transposed() @ R2, (0, 0, 0))
def base(s, swing=0, bend=0, out=0):
    """Relaxed arm hanging from the T-pose: wrist, hand direction, palm. swing: degrees, forward is negative."""
    sd = 1 if s == 'L' else -1; a = rad(37+out); Rx = Matrix.Rotation(rad(swing), 3, 'X')
    return (J[s]['sh']+Rx @ V((sd*sin(a), -.10*bend, -cos(a)))*(.515-.06*bend)*SZ['arm'], Rx @ V((sd*.30, -.10-.5*bend, -1)), V((-sd, -.15, -.25)))
def hang(P, s, **k): w, a, p = base(s, **k); reach(P, s, w, a, p, ((.4 if s == 'L' else -.4), 1, 0), local=True)
OUTER = .055 if WHO == 'child' else 0                       # raised hands this much further out, clear of the head
def lift(P, s, e, wrist, along, palm, grip=OPEN, **k):
    """Blend an arm from hanging (e=0) to a raised pose (e=1), in the chest's own space, swinging out around the head."""
    sd = 1 if s == 'L' else -1; m = lambda v, z=0: V((v[0]*sd, v[1], v[2]+z)); arc = 4*e*(1-e); w, a, p = base(s, **k); lo = V((sd*.4, 1, 0)).lerp(V((sd*.5, .3, -1)), e)
    reach(P, s, w.lerp(J[s]['sh']+(m(wrist, LONG)-SH0[s])*SZ['arm']+V((sd*OUTER, 0, -OUTER*1.4)), e)+V((sd*.08, -.05, 0))*arc*SZ['arm'], a.lerp(m(along), e)+V((sd*.6, -.3, 0))*arc, p.lerp(m(palm), e)+V((0, -.4, 0))*arc, lo, local=True, most=.985-.03*e)
    P.setdefault('grip', {})[s] = mix(REST, grip, e)
def mix(a, b, k): return tuple(x+(y-x)*k for x, y in zip(a, b))
FACE_BLEND = 12                 # frames (of 30 a second) to go from one expression to the next
def expo(t): return 0 if t <= 0 else 1 if t >= 1 else 2**(20*t-10)/2 if t < .5 else 1-2**(10-20*t)/2      # exponential ease-in-out: soft start, fast middle, soft end
def eased(target):              # follow a list of on/off values with that curve
    out = []; a = b = cur = target[0]; c = -99
    for f, v in enumerate(target):
        if v != b: a, b, c = cur, v, f-1
        cur = a+(b-a)*expo((f-c)/FACE_BLEND); out.append(cur)
    return out
LOOKS = {}                      # clip -> frame -> expression
def animate(name, n, fn):
    A = bpy.data.actions.new(name); B = bpy.data.actions.new(name+'_Face'); sk = fo.data.shape_keys
    arm.animation_data_create().action = A; sk.animation_data_create().action = B
    last = {}; BEND.clear()
    looks = {f: fn(f/n)[1] for f in range(0, n+1, 2)}; top = {k: max(l.get(k, 0) for l in looks.values()) for k in SH}      # each expression is fully on or off, with a quick blend between
    for f in range(0, n+1, 2):
        P, face = fn(f/n)
        for s in 'LR':
            if f'UpperArm_{s}' not in P and not P.get('tpose'): hang(P, s)
            hand_pose(P, s, (0,)*11 if P.get('tpose') else P.get('grip', {}).get(s, REST))
        for pb in arm.pose.bones:
            r, l = split(P.get(pb.name, (0, 0, 0))); l = V(l)*MOVE.get(pb.name, 1)
            M = pb.bone.matrix_local.to_3x3(); R = rot_of(r) @ Matrix.Rotation(rad(P.get('twist', {}).get(pb.name, 0)), 3, pb.bone.vector)
            q = (M.inverted() @ R @ M).to_quaternion()
            if pb.name in last and last[pb.name].dot(q) < 0: q.negate()
            last[pb.name] = q; pb.rotation_quaternion = q; pb.location = M.inverted() @ V(l)
            pb.scale = P.get('scale', {}).get(pb.name, (1, 1, 1))
            pb.keyframe_insert('rotation_quaternion', frame=f)
            if pb.name in ('Root', 'Hips', 'Pixel1', 'Pixel2', 'UpperArm_L', 'UpperArm_R', *(f'{x}1_{y}' for x in (*FN, 'Fingers') for y in 'LR')): pb.keyframe_insert('location', frame=f)
            if pb.name == 'Hips': pb.keyframe_insert('scale', frame=f)
    on = lambda k, f: top[k] if looks[max(0, f)//2*2].get(k, 0) > top[k]*.5 else 0
    curve = {k: eased([on(k, min(n, f+FACE_BLEND//2)) for f in range(n+1)]) for k in SH}; LOOKS[name] = {f: {k: curve[k][f] for k in SH} for f in range(n+1)}
    for f in range(n+1): LOOKS[name][f].update(fn(f/n)[1].get('direct', {}))        # channels an animation shapes itself
    for f, look in LOOKS[name].items():
        for k, v in look.items(): sk.key_blocks[k].value = v; sk.key_blocks[k].keyframe_insert('value', frame=f)
    for bag in (b_ for la in B.layers for st_ in la.strips for b_ in st_.channelbags):
        for fc_ in bag.fcurves:
            for kp in fc_.keyframe_points: kp.interpolation = 'LINEAR'
    print('BEND', name, round(max(BEND, default=0)))
    for idb, act in ((arm, A), (sk, B)):
        ad_ = idb.animation_data; ad_.action = None
        tr = ad_.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, 0, act); st.name = name
        act.use_fake_user = True
def ears(P, l, r, t=None, flop=0):
    P['Ear1_L'], P['Ear1_R'] = (flop, l, 0), (flop, -r, 0)
    P['Ear2_L'], P['Ear2_R'] = (flop*1.3, l*.8, 0), (flop*1.3, -r*.8, 0)
def blink(t, at, w=.035): return max(0, 1-abs(t-at)/w)
def tpose(t): return {'tpose': 1}, {}
def turn_on(f, a, d=12): return expo((f-a)/d)        # 0 to 1 from frame a, on the same curve as the expressions
def bump(f, a, d): return sin(pi*(f-a)/d)**2 if a < f < a+d else 0
def blinks(f, L):
    """L: (first frame, frames to close or open, frames shut). Squash on the way down, a stretch past open on the way back."""
    e = w = h = 0
    for a, d, hold in L:
        b = a+d+hold; e = max(e, turn_on(f, a, d)*(1-turn_on(f, b, d))); w += bump(f, a-3, d*.5+4); h += bump(f, b+d*.5, d*.5+7)
    return {'Sleep_L': e, 'Sleep_R': e, 'Eyes_Wide': .4*w*(1-e), 'Eyes_Tall': .25*h*(1-e)}
def path(f, K, d, late=0):      # through (frame, x, y) stops, an easy glide to each and a rest there
    x, y = K[0][1:]
    for (_, x0, y0), (a, x1, y1) in zip(K, K[1:]):
        k = smooth(a+late, a+late+d, f); x += (x1-x0)*k; y += (y1-y0)*k
    return x, y
def look(x, y): return {'Look_L': max(0, x), 'Look_R': max(0, -x), 'Look_U': max(0, y), 'Look_D': max(0, -y)}
def lively(P, f, n, K=((0, 0, 0),), B=(), d=14, D=22, late=4, turn=6):
    """Glances K with the head following the eyes, and blinks B, on top of an animation n frames long."""
    x, y = path(f, K, d); hx, hy = path(f, K, D, late); h = P.get('Head', (0, 0, 0)); P['Head'] = (h[0]-4*hy, h[1], h[2]+turn*hx)
    E = blinks(f, B); fade = min(1, (n-f)/4); E['Eyes_Wide'] *= fade; E['Eyes_Tall'] *= fade; E.update(look(x, y)); return E
IDLE = 240; GAZE = ((0, 0, 0), (52, .95, .25), (70, .70, -.15), (92, 0, 0), (134, -.75, .5), (152, -1, .3), (186, 0, 0))
def idle(t):                    # breathing, looking around with the eyes ahead of the head, uneven blinks
    P = {}; f = t*IDLE; b = S(t, 4); scarf(P, t, 1, 4); x, y = path(f, GAZE, 20); hx, hy = path(f, GAZE, 32, 5)
    P['Hips'] = ((0, 0, 1.5*hx), (0, 0, .008*b-.004)); P['Chest'] = (1.5*b, 0, 2*hx); P['Head'] = (-1.5*b-5*hy, 2*S(t, 2)+3*hx, 11*hx+1.5*S(t, 2, .1))
    tw = bump(f, 54, 24)+bump(f, 200, 18); ears(P, 3+3*S(t, 4, -.1)+6*max(0, hx)+8*tw, 2*S(t, 4, -.15)+6*max(0, -hx)+9*bump(f, 136, 24), flop=-3*hy)
    for s in 'LR': hang(P, s, out=-1.5*b)
    E = blinks(f, ((18, 6, 1), (94, 6, 1), (186, 5, 1), (199, 5, 1)))       # the last two make a quick double blink
    E.update(look(x+.03*S(t, 6)*(1-abs(x)), y+.04*S(t, 5, .2)*(1-abs(y)))); return P, {'direct': E}
def surprised(t):               # a little gather, then everything pops up
    P = {}; f = t*78; scarf(P, t, 1.2, 2); c = bump(f, 2, 14); k = turn_on(f, 6)*(1-turn_on(f, 62)); o = bump(f, 13, 12); w = S(t, 13)*k*(1 if 24 < f < 60 else 0)
    P['Root'] = ((0, 0, 0), (0, 0, .11*bump(f, 11, 13))); P['Hips'] = ((3*c-3*k, 0, 0), (0, 0, -.05*c)); P['Chest'] = (4*c-3*k, 0, 0); P['Head'] = (6*c-5*k, .5*w, 0)
    for s, g in (('L', 1), ('R', -1)):
        P[f'Thigh_{s}'] = (-24*c, 0, 0); P[f'Shin_{s}'] = (46*c, 0, 0); P[f'Foot_{s}'] = (-22*c+14*bump(f, 11, 13), 0, 0)
        hang(P, s, out=10*k+4*o, swing=-8*k); P.setdefault('grip', {})[s] = mix(REST, OPEN, k)
    ears(P, 3+7*c-9*k-3*o+.7*w, 3+7*c-9*k-3*o-.7*w, flop=8*c-7*o)
    q = blinks(f, ((38, 5, 1), (49, 5, 1))); return P, {'direct': {'Sleep_L': q['Sleep_L'], 'Sleep_R': q['Sleep_R'], 'Surprised': k, 'Eyes_Tall': .75*o, 'Eyes_Wide': .8*bump(f, 0, 13)*(1-k)}}
def determined(t):              # the fist goes up with the chin, then hits down in front ("gambatte"), head to the fist and a wink
    P = {}; f = t*90; scarf(P, t, 1.2, 2); k = turn_on(f, 2)*(1-turn_on(f, 72)); e = smooth(2, 18, f)*(1-smooth(70, 88, f)); b = S(t, 3)*e
    hit = max(0, min(1, (f-26)/7))**2; dip = bump(f, 30, 12); up = e*(1-hit); dn = e*hit; w = turn_on(f, 25)*(1-turn_on(f, 68))
    P['Hips'] = ((-2*up+4*dn, 0, -3*up+4*dn), (0, 0, .015*up-.03*dn-.035*dip+.003*b)); P['Chest'] = (-4*up+4*dn+4*dip+b, 0, -2*up+3*dn)
    P['Head'] = (-13*up-2*dn+5*dip, -3*up-13*dn-3*dip, 2*up-5*dn)
    for s, g in (('L', 1), ('R', -1)):
        q = dn+1.2*dip; P[f'Thigh_{s}'] = (-14*q, -g*3*e, 0); P[f'Shin_{s}'] = (24*q, 0, 0); P[f'Foot_{s}'] = (-10*q, 0, 0)
    lift(P, 'R', e, mix((.74, -.14, 1.39), (.51, -.37, 1.115-.05*dip), hit), mix((.34, -.10, 1), (-.05, -.35, 1), hit), mix((-1, -.25, 0), (-1, -.10, 0), hit), FIST)
    hang(P, 'L', swing=-10*e, bend=.65*e, out=9*e); P.setdefault('grip', {})['L'] = mix(REST, FIST, e)
    ears(P, 3+4*e, 3+4*e, flop=-14*e+20*dip); return P, {'direct': {'Determined': k*(1-w), 'Determined_Wink': k*w, 'Eyes_Wide': .5*bump(f, 0, 10)*(1-k)}}
def curious(t):                 # head to one side, one ear over, a look one way and then the other
    P = {}; f = t*120; scarf(P, t, 1, 2); k = turn_on(f, 6)*(1-turn_on(f, 100)); e = smooth(6, 26, f)*(1-smooth(98, 118, f)); b = S(t, 3)*e
    K = ((0, 0, 0), (38, .8, .2), (62, -.55, .35), (88, 0, 0)); x, y = path(f, K, 18); hx, hy = path(f, K, 26, 4)
    P['Hips'] = ((2*e, 2*e, 0), (0, 0, -.008*e)); P['Chest'] = (4*e+b, 2*e, 2*hx); P['Head'] = (2*e-4*hy, 13*e+b, 8*hx)
    for s in 'LR': hang(P, s, out=3*e)
    ears(P, 3+17*e+2*b, 3-7*e, flop=0); return P, {'direct': {'Curious': k, 'Eyes_Wide': .6*bump(f, 0, 13)*(1-k), **look(x, y)}}
def wave(t):                    # the pose in the original artwork
    P = {}; scarf(P, t, 1, 2); e = smooth(0, .15, t)*(1-smooth(.87, 1, t)); w = S((t-.15)/.72, 4) if .15 < t < .87 else 0
    P['Hips'] = ((0, 3*e, -6*e), (.02*e, 0, 0)); P['Chest'] = (0, 3*e, -4*e); P['Head'] = (0, 7*e+2*w*e, 4*e)
    P['Thigh_L'] = (0, -7*e, 0); P['Thigh_R'] = (0, -3*e, 0); P['Foot_L'] = (0, 4*e, 0)
    lift(P, 'R', e, (.76+.03*w, -.06, 1.27), (.52+.30*w, -.08, 1), (.05, -1, .05))
    hang(P, 'L', out=8*e); ears(P, 10*e+4*w*e, -6*e-3*w*e)
    return P, {'Wink_L': smooth(.12, .2, t)*(1-smooth(.82, .9, t)), 'direct': lively(P, t*90, 90, ((0, 0, 0), (0, -.65, .35), (15, 0, 0)), d=12)}
CYCLES = 4                      # walk and run repeat their step this often, so that one blink does not come round every second
def gait(st, arm_s, bob, lean, k_arm, run, n, K, B):
    def fn(t):
        f = t*n; t = t*CYCLES % 1
        P = {}; scarf(P, t, 1.3 if run else .9, 1); h = abs(S(t, 1)) if run else abs(S(t, 1))
        P['Hips'] = ((lean, 3*S(t), 3*S(t)), (0, 0, bob*(h-.35))); P['Chest'] = (lean*.6, 0, -1*S(t)); P['Head'] = (-lean*1.3, -2.5*S(t), -2*S(t))
        for s, g in (('L', 1), ('R', -1)):
            a = g*S(t); lift = max(0, g*S(t, 1, .25))
            P[f'Thigh_{s}'] = (-st*a-lean*.5, 0, 0); P[f'Shin_{s}'] = (st*1.25*lift+4, 0, 0)
            P[f'Foot_{s}'] = (-6*a+8*lift, 0, 0)
            if run: reach(P, s, J[s]['sh']+V((g*.27, -.14+.22*a, -.22-.04*a))*SZ['arm'], (g*.05, -.8+.2*a, .55-.5*a), (-g, 0, -.2), (g*.5, 1, -.3), local=True, most=.86)
            else: hang(P, s, swing=arm_s*a*.85, bend=.35, out=2)
        if run: P['grip'] = {'L': FIST, 'R': FIST}
        ears(P, 3+3*S(t, 2), 3+3*S(t, 2), flop=(-22 if run else -5)+6*S(t, 2, -.15)); return P, {'Mouth_Open': .8 if run else 0, 'direct': lively(P, f, n, K, B, 18, 24)}
    return fn
def jump(t):
    P = {}; scarf(P, t, 1.4, 2)
    c = smooth(0, .22, t)*(1-smooth(.22, .32, t))+smooth(.7, .78, t)*(1-smooth(.80, .98, t))*.8
    u = max(0, min(1, (t-.28)/.44)); air = 4*u*(1-u); z = .46*air
    P['Root'] = ((0, 0, 0), (0, 0, z)); P['Hips'] = ((10*c, 0, 0), (0, 0, -.12*c))
    P['Head'] = (-8*c-6*air, 0, 0); P['Chest'] = (8*c, 0, 0)
    vel = (1-2*u) if 0 < u < 1 else 0
    for s, g in (('L', 1), ('R', -1)):
        P[f'Thigh_{s}'] = (-46*c-14*air, -g*8*air, 0); P[f'Shin_{s}'] = (88*c+34*air, 0, 0); P[f'Foot_{s}'] = (-52*c+10*air, 0, 0)
        lift(P, s, smooth(0, .8, air), (.70, -.08, 1.37), (.62, -.10, 1), (0, -1, .05), swing=30*c)
    ears(P, 5*air, 5*air, flop=-10*c-22*vel); P['scale'] = {'Hips': (1+.05*c, 1-.09*c+.04*air, 1+.05*c)}
    return P, {'Mouth_Open': smooth(.25, .35, t)*(1-smooth(.75, .95, t)), 'direct': lively(P, t*42, 42, ((0, 0, 0), (2, 0, .8), (17, 0, -.6), (29, 0, 0)), ((27, 4, 1),), 8, 10, 2)}
def cheer(t):
    P = {}; scarf(P, t, 1.3, 2); h = abs(S(t, 1)); q = 1-h; z = .15*h; s2 = S(t, 1)
    P['Root'] = ((0, 0, 0), (0, 0, z)); P['Hips'] = ((0, 6*s2, 0), (0, 0, -.05*q)); P['Head'] = (-5, -6*s2, 0); P['Chest'] = (0, 3*s2, 0)
    for s, g in (('L', 1), ('R', -1)):
        P[f'Thigh_{s}'] = (-26*q, -g*9*h, 0); P[f'Shin_{s}'] = (50*q+16*h, 0, 0); P[f'Foot_{s}'] = (-26*q, 0, 0)
        lift(P, s, 1, (.74, -.08, 1.34+.04*h), (.80+.15*h, -.10, 1), (0, -1, .05))
    ears(P, 6+7*q, 6+7*q, flop=-6*S(t, 2, .1)); return P, {'Mouth_Open': 1, 'Wink_L': 1, 'Wink_R': 1, 'direct': look(-.3*S(t, 1, .08), .25*h)}
def count(t):                   # one to five, a finger at a time
    P = {}; scarf(P, t, 1, 2); e = smooth(0, .10, t)*(1-smooth(.90, 1, t)); g = list(FIST); beat = 0
    for i in range(5):
        a = .12+i*.145; k = smooth(a, a+.035, t)*(1-smooth(.89, .95, t)); g[2*i:2*i+2] = mix(FIST[2*i:2*i+2], OPEN[2*i:2*i+2], k); g[10] = -.7*(1-smooth(.38, .45, t)); beat += max(0, 1-abs(t-a-.03)/.04)
    P['Hips'] = ((0, 1.5*e, 3*e), (0, 0, 0)); P['Head'] = (2*beat, 3*e+1.5*beat, -5*e)
    lift(P, 'R', e, (.53, -.29, 1.27+.02*beat), (.20, -.08, 1), (0, -1, .05)); P.setdefault('grip', {})['R'] = mix(REST, g, e)
    ears(P, 3+3*beat, 3+3*beat); return P, {'Mouth_Open': .7*smooth(.72, .76, t)*(1-smooth(.88, .94, t)), 'direct': lively(P, t*150, 150, ((0, 0, 0), (6, -.65, .4), (52, 0, 0), (72, -.65, .4), (100, 0, 0)), ((53, 6, 1), (130, 6, 1)), 16, 24)}
def okay(t):                    # OK sign with a wink
    P = {}; scarf(P, t, 1, 2); e = smooth(0, .18, t)*(1-smooth(.84, 1, t)); b = S(t, 3)*e
    P['Hips'] = ((0, 2*e, 4*e), (0, 0, 0)); P['Chest'] = (0, 1*e, 3*e); P['Head'] = (2*b, 6*e+b, -5*e)
    lift(P, 'R', e, (.53, -.30, 1.27+.012*b), (.10, -.08, 1), (0, -1, .05), OKAY); ears(P, 8*e+2*b, 2*e+2*b)
    return P, {'Wink_L': smooth(.16, .24, t)*(1-smooth(.80, .88, t)), 'Mouth_Open': .5*e, 'direct': lively(P, t*90, 90, ((0, 0, 0), (1, -.65, .35), (18, 0, 0)), d=12)}
def talk(t):                    # explaining: the mouth moves in syllables, small beats of the head and one hand
    P = {}; n = 120; f = t*n; scarf(P, t, 1, 4); b = S(t, 4); e = smooth(2, 14, f)*(1-smooth(106, 118, f))
    beat = sum(bump(f, a, 12) for a in (16, 38, 52, 78, 92))*e
    P['Hips'] = ((0, 0, 2*e), (0, 0, .006*b-.003)); P['Chest'] = (1.5*b+2*beat, 0, 3*e); P['Head'] = (-1.5*b+3*beat, 2*S(t, 2)+2*e, -2*e)
    hang(P, 'R', swing=-30*e-8*beat, bend=.75*e, out=6*e+4*beat); P.setdefault('grip', {})['R'] = mix(REST, OPEN, .55*e)
    hang(P, 'L', out=-1.5*b); ears(P, 3+3*S(t, 4, -.1)+3*beat, 3+3*S(t, 4, -.15)+2*beat)
    E = lively(P, f, n, ((0, 0, 0), (60, -.35, .15), (72, 0, 0)), ((30, 5, 1), (96, 5, 1)), 12, 20)
    # syllables: (start, length, shape, how open); pauses between phrases
    sy = ((4, 7, 'Mouth_Open', .8), (11, 6, 'Mouth_O', .9), (17, 8, 'Mouth_Wide', .8), (25, 6, 'Mouth_Open', .6), (31, 9, 'Mouth_O', 1),
          (46, 6, 'Mouth_Wide', .7), (52, 7, 'Mouth_Open', .9), (59, 6, 'Mouth_O', .7), (65, 8, 'Mouth_Open', .7),
          (80, 7, 'Mouth_O', .8), (87, 6, 'Mouth_Wide', .9), (93, 7, 'Mouth_Open', .8), (100, 8, 'Mouth_O', .6))
    for k in ('Mouth_Open', 'Mouth_O', 'Mouth_Wide'): E[k] = 0
    for a, d, k, v in sy: E[k] += v*bump(f, a, d)
    return P, {'direct': E}
def sad(t):                     # a sigh, the head drops, ears flop down, a glance away
    P = {}; n = 120; f = t*n; scarf(P, t, .7, 2); k = turn_on(f, 8, 16)*(1-turn_on(f, 98, 16)); e = smooth(4, 30, f)*(1-smooth(94, 118, f))
    sigh = bump(f, 4, 30); b = S(t, 2)*e
    P['Hips'] = ((-3*sigh+3*e, 0, 0), (0, 0, .01*sigh-.02*e)); P['Chest'] = (-4*sigh+5*e+b, 0, 0); P['Head'] = (-3*sigh+3*e+.6*b, -4*e, 0)
    for s in 'LR': hang(P, s, swing=-4*e, out=-5*e-1.5*b, bend=.15*e)
    x, y = path(f, ((0, 0, 0), (16, 0, -.35), (44, .45, -.4), (78, 0, -.35)), 24); y *= 1-smooth(94, 118, f) if f > 90 else 1; h = P['Head']; P['Head'] = (h[0], h[1], h[2]+6*x)
    ears(P, 3-9*e, 3-9*e, flop=24*e+3*b)
    return P, {'direct': {'Sad': k, 'Eyes_Wide': .4*sigh*(1-k), **look(x, y)}}
animate('Idle', IDLE, idle); animate('Talk', 120, talk); animate('Sad', 120, sad); animate('TPose', 30, tpose); animate('Wave', 90, wave)
animate('Walk', 120, gait(34, 30, .03, 3, 18, False, 120, ((0, 0, 0), (12, .65, .15), (44, 0, 0), (62, -.55, .1), (90, 0, 0)), ((47, 6, 1),)))
animate('Run', 72, gait(56, 52, .075, 11, 62, True, 72, ((0, 0, 0),), ((34, 5, 1),)))
animate('Jump', 42, jump); animate('Cheer', 36, cheer)
CIT or (animate('Count', 150, count), animate('OK', 90, okay))       # both need separate fingers
animate('Surprised', 78, surprised); animate('Determined', 90, determined); animate('Curious', 120, curious)
for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
for k in SH: fo.data.shape_keys.key_blocks[k].value = 0
scene.frame_start, scene.frame_end = 0, IDLE

# ---------------------------------------------------------------- export
tris = sum(len(p.vertices)-2 for o in OBS for p in o.data.polygons)
print('ARM', J['L']['sh'].z, 'arm half', .10*SZ['sleeve'], 'neck', up(NECK), 'head bottom', min(v.z for v, w in zip(body.v, body.w) if 'Head' in w)) if CIT else 0; print('TRIS', tris, 'VERTS', sum(len(o.data.vertices) for o in OBS), 'BONES', len(ad.bones))
p = os.path.join(OUT, NAME)
bpy.ops.export_scene.gltf(filepath=p+'.glb', export_format='GLB', export_animation_mode='NLA_TRACKS', export_morph=True,
                          export_yup=True, export_force_sampling=True, export_def_bones=False)
# the FBX exporter plays the armature's clips one by one but not the face's, so set the matching expression on every frame
kb = fo.data.shape_keys; was = [t.mute for t in kb.animation_data.nla_tracks]
for t in kb.animation_data.nla_tracks: t.mute = True
def show_look(sc, *_):
    on = [q.name for t in arm.animation_data.nla_tracks for q in t.strips if not q.mute]
    if len(on) == 1:
        look = LOOKS[on[0]]; f = max((x for x in look if x <= sc.frame_current), default=0)
        for k, v in look[f].items(): kb.key_blocks[k].value = v
bpy.app.handlers.frame_change_post.append(show_look)
bpy.ops.export_scene.fbx(filepath=p+'.fbx', object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, path_mode='COPY', embed_textures=True,
                         mesh_smooth_type='OFF', bake_anim_use_nla_strips=True, bake_anim_use_all_actions=False, bake_anim_simplify_factor=0)
bpy.app.handlers.frame_change_post.remove(show_look)
for t, m_ in zip(kb.animation_data.nla_tracks, was): t.mute = m_
for k in SH: kb.key_blocks[k].value = 0
# the goggles again as a stand-alone asset, centred on the origin and without the rig
if not CIT:
    solo = bpy.data.objects.new('Goggles', go.data.copy()); scene.collection.objects.link(solo)
    mid_ = sum((v.co for v in solo.data.vertices), V())/len(solo.data.vertices); mid_.x = 0; solo.data.transform(Matrix.Translation(-mid_))
    bpy.ops.object.select_all(action='DESELECT'); solo.select_set(True)
    bpy.ops.export_scene.gltf(filepath=p+'_Goggles.glb', export_format='GLB', use_selection=True, export_yup=True, export_animations=False)
    bpy.data.objects.remove(solo)
    bm = bmesh.new(); bm.from_mesh(go.data); print('GOGGLES tris', sum(len(q.verts)-2 for q in bm.faces), 'open edges', sum(1 for e in bm.edges if len(e.link_faces) == 1)); bm.free()
for idb in (arm, fo.data.shape_keys):
    for tr in idb.animation_data.nla_tracks: tr.mute = tr.name != 'Idle'
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=p+'.blend')
