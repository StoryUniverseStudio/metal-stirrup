"""Builds the Metal stirrup node group from two Metal bars and a Metal sheet. Imported by the other scripts."""
import bpy, math

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi = g, 0, None; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = v
        else: self.L(v, s)
    def m(self, op, *a):
        n = self.N('ShaderNodeMath', operation=op)
        for i, v in enumerate(a): self.put(v, n.inputs[i])
        return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        n = self.N('ShaderNodeCombineXYZ'); [self.put(v, n.inputs[i]) for i, v in enumerate((a, b, c))]; return n.outputs[0]
    def sep(self, v): n = self.N('ShaderNodeSeparateXYZ'); self.L(v, n.inputs[0]); return n.outputs[:3]
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])


def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]


def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


LEVELS = 'Hero', 'Standard', 'Background'
CONDITION = ('Unevenness', .5, 'Slightly wavy, from being forged by hand'), ('Hammer marks', .4, 'Shallow, overlapping dents'), ('Edge wear', .5, 'Rubbed, softened edges'), ('Pitting', .3, 'Small rust pits. Hero only')


def condition(I, S):   # the settings every metal part shares
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different one for each number')
    for n, d, tip in CONDITION: S(p, n, 'Float', d, 0, 1, 'FACTOR', tip)
    p = I.new_panel('Materials'); S(p, 'Metal', 'Material'); return S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')


def level(q, which, target):   # every part has its own Detail menu, so pass the choice on by name
    n = q.N('GeometryNodeIndexSwitch', data_type='MENU'); n.index_switch_items.new(); q.L(which, n.inputs[0]); q.L(n.outputs[0], target)
    for i, name in enumerate(LEVELS): n.inputs[i + 1].default_value = name


def part(q, group_, which, menus, **k):   # one of our other models, used inside this one
    n = q.N('GeometryNodeGroup', node_tree=group_); [q.L(q.gi[c[0]], n.inputs[c[0]]) for c in CONDITION]; q.L(q.gi['Metal'], n.inputs['Metal']); [q.put(v, n.inputs[name.replace('_', ' ')]) for name, v in k.items()]; level(q, which, n.inputs['Detail'])
    for name, v in menus.items(): n.inputs[name.replace('_', ' ')].default_value = v
    return n.outputs[0]


def turn(q, geo, move=(0., 0., 0.), rot=(0., 0., 0.)):
    n = q.N('GeometryNodeTransform'); q.L(geo, n.inputs[0]); q.put(move, n.inputs['Translation']); q.put(rot, n.inputs['Rotation']); return n.outputs[0]


def build(bar, sheet):
    g, I, S = group('Metal stirrup')
    p = I.new_panel('Size'); S(p, 'Width', 'Float', .118, .03, 1, 'DISTANCE', 'Inside, between the arms'); S(p, 'Height', 'Float', .125, .03, 1, 'DISTANCE', 'From the footplate to the top of the arch'); S(p, 'Bar width', 'Float', .0085, .002, .1, 'DISTANCE', 'Thickness of the arms'); S(p, 'Shoulder', 'Float', .85, .2, 1, 'FACTOR', '1 is a round arch, less gives straighter sides and a squarer top'); S(p, 'Arm spread', 'Float', 1.1, 0, 3, 'FACTOR', 'How much wider the arms get towards the footplate')
    p = I.new_panel('Footplate'); S(p, 'Plate width', 'Float', .052, .01, .5, 'DISTANCE', 'Front to back'); S(p, 'Plate thickness', 'Float', .0045, .001, .03, 'DISTANCE'); S(p, 'Plate opening', 'Float', .014, 0, .3, 'DISTANCE', 'Width of the slot in the middle')
    p = I.new_panel('Eye'); S(p, 'Strap width', 'Float', .03, .005, .3, 'DISTANCE', 'The widest strap that fits'); S(p, 'Eye height', 'Float', .012, .003, .1, 'DISTANCE'); detail = condition(I, S)
    q = Nodes(g); gi, add, mul, sub, div = q.gi, q.add, q.mul, q.sub, q.div; lvl = q.choose('Detail', LEVELS); pos = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); B = gi['Bar width']; W = add(gi['Width'], B); T = gi['Plate thickness']; H = add(gi['Height'], mul(B, .5)); seed = lambda k: add(mul(gi['Seed'], 3.), k); E = mul(B, .74)
    arch = part(q, bar, lvl, dict(Shape='Bow', Section='Round', End_1='Cut', End_2='Cut'), Length=W, Height=H, Corner_radius=mul(W, .5, gi['Shoulder']), Bar_width=B, Flatness=.25, Seed=seed(1.)); arch = turn(q, arch, (0., 0., 0.), (3.14159265, 0., 0.))   # a Metal bar's bow hangs down, so turn it over
    low = sub(1., q.ease(pos[2], 0., mul(H, .75))); arch = q.move(arch, q.xyz(pos[0], mul(pos[1], add(1., mul(low, gi['Arm spread']))), pos[2]))
    eye = part(q, bar, lvl, dict(Shape='Ring', Section='Round'), Length=add(gi['Eye height'], E), Height=add(gi['Strap width'], .004, E), Bar_width=E, Seed=seed(2.)); eye = turn(q, eye, q.xyz(0., 0., add(H, mul(add(gi['Eye height'], E), .5))), (0., 1.5707963, 0.)); L_ = add(W, B, .008)
    plate = part(q, sheet, lvl, dict(End_1='Oval', End_2='Oval'), Length=L_, Width=gi['Plate width'], Thickness=T, Edge_radius=mul(T, .4), Opening=q.gt(gi['Plate opening'], .002), Opening_length=mul(L_, .56), Opening_width=q.mx(gi['Plate opening'], .002), Seed=seed(3.)); plate = turn(q, plate, q.xyz(0., 0., mul(T, -.6)))
    q.L(turn(q, join(q, arch, eye, plate), q.xyz(0., 0., mul(T, .6))), q.N('NodeGroupOutput').inputs[0]); detail.default_value = 'Hero'; return g
