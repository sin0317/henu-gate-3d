# 河南大学明伦校区南大门 — Blender 4.2 程序化建模 + Cycles 渲染
# 运行: blender -b --factory-startup -P blender_gate.py
import bpy, bmesh, math, random, traceback
from mathutils import Vector

FONT_PATH = "C:/Windows/Fonts/simkai.ttf"
OUT = "D:/自己项目/henu-gate-3d/blender-render.png"

def srgb(hexv):
    r = ((hexv >> 16) & 255) / 255.0
    g = ((hexv >> 8) & 255) / 255.0
    b = (hexv & 255) / 255.0
    def lin(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b))

def make_mat(name, hexv, rough=0.8, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(hexv), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit > 0:
        b.inputs["Emission Color"].default_value = (*srgb(hexv), 1)
        b.inputs["Emission Strength"].default_value = emit
    return m

TEX_DIR = "D:/自己项目/henu-gate-3d/textures/"

def tex_mat(name, img, rough=0.6, metal=0.0, scale=(1, 1)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(TEX_DIR + img, check_existing=True)
    if scale != (1, 1):
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale[0], scale[1], 1)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    return m

def plane(name, w, h, x, y, z, material, back=False):
    mesh = bpy.data.meshes.new(name); bm = bmesh.new()
    v1 = bm.verts.new((-w / 2, -h / 2, 0)); v2 = bm.verts.new((w / 2, -h / 2, 0))
    v3 = bm.verts.new((w / 2, h / 2, 0)); v4 = bm.verts.new((-w / 2, h / 2, 0))
    f = bm.faces.new((v1, v2, v3, v4))
    uv = bm.loops.layers.uv.new("UVMap")
    for loop, (u, v) in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        loop[uv].uv = (u, v)
    bm.to_mesh(mesh); bm.free()
    ob = bpy.data.objects.new(name, mesh); link(ob)
    ob.location = (x, -z, y)
    ob.rotation_euler = (math.radians(90), 0, math.radians(180) if back else 0)
    ob.data.materials.append(material)
    return ob

def link(ob):
    bpy.context.collection.objects.link(ob)

def box(name, w, h, d, x, y, z, material, bev=0.0):  # three-space: x right, y up, z front
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, -z, y))
    ob = bpy.context.object; ob.name = name
    ob.scale = (w, d, h)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.append(material)
    if bev > 0:
        m = ob.modifiers.new("bev", "BEVEL"); m.width = bev; m.segments = 2; m.limit_method = "ANGLE"
    return ob

def cyl(name, rt, rb, h, x, y, z, material, seg=24, sy=1.0):
    bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=rb, radius2=rt, depth=h, location=(x, -z, y))
    ob = bpy.context.object; ob.name = name
    ob.scale.y = sy
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.append(material)
    return ob

def sphere(name, r, x, y, z, material, scale=(1, 1, 1), subdiv=2, smooth=True):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=r, location=(x, -z, y))
    ob = bpy.context.object; ob.name = name
    ob.scale = (scale[0], scale[2], scale[1])  # three (x,y,z) -> blender (x, z, y)
    ob.data.materials.append(material)
    if smooth:
        for p in ob.data.polygons: p.use_smooth = True
    return ob

def text3d(name, txt, size, x, y, z, material, back=False, extrude=0.035, spacing=1.0, font=FONT_PATH):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = txt; cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size; cu.extrude = extrude; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.space_character = spacing
    ob = bpy.data.objects.new(name, cu)
    link(ob)
    ob.location = (x, -z + (-0.045 if not back else 0.045), y)
    ob.rotation_euler = (math.radians(90), 0, math.radians(180) if back else 0)
    ob.data.materials.append(material)
    return ob

def hip_roof(name, cx, base_z, a, b, h, up, material, thickness=0.12):
    segx, segz = 56, 28
    mesh = bpy.data.meshes.new(name); bm = bmesh.new()
    r0 = max(0.001, a - b)
    def hgt(x, z):
        t = max(abs(z) / b, (abs(x) - r0) / b)
        base = h * max(0.0, min(1.0, 1 - t)) ** 0.84
        return base + up * (abs(x) / a) ** 3.2 * (abs(z) / b) ** 3.2 * 1.15
    grid = []; uvs = {}
    for iz in range(segz + 1):
        row = []
        for ix in range(segx + 1):
            x = -a + 2 * a * ix / segx
            z = -b + 2 * b * iz / segz
            v = bm.verts.new((cx + x, z, base_z + hgt(x, z)))
            uvs[v] = ((x + a) / (2 * a) * 3.2, (z + b) / (2 * b) * 2.2)
            row.append(v)
        grid.append(row)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for iz in range(segz):
        for ix in range(segx):
            f = bm.faces.new((grid[iz][ix], grid[iz + 1][ix], grid[iz + 1][ix + 1], grid[iz][ix + 1]))
            for loop in f.loops:
                loop[uv_layer].uv = uvs[loop.vert]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    ob = bpy.data.objects.new(name, mesh); link(ob)
    ob.data.materials.append(material)
    for p in ob.data.polygons: p.use_smooth = True
    sol = ob.modifiers.new("sol", "SOLIDIFY"); sol.thickness = thickness; sol.offset = -1
    return ob, hgt, r0

def add_roof(name, cx, base_z, a, b, h, up, finial=False, beasts=(0.3, 0.48, 0.66, 0.84)):
    ob, hgt, r0 = hip_roof(name, cx, base_z, a, b, h, up, M["tex_tile"])
    r = max(0.2, a - b)
    box(name + "_ridge", 2 * r + 0.3, 0.26, 0.3, cx, base_z + h + 0.08, 0, M["ridge"], 0.05)
    for s in (1, -1):
        bx = cx + s * (r + 0.08)
        box(name + "_hornbase", 0.34, 0.3, 0.34, bx, base_z + h + 0.3, 0, M["ridge"], 0.04)
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.16, radius2=0.02, depth=0.62, location=(bx - s * 0.16, 0, base_z + h + 0.66))
        horn = bpy.context.object; horn.rotation_euler = (0, s * 0.55, 0); horn.data.materials.append(M["ridge"])
    # 脊兽 along 4 hip ridges
    for szf in (1, -1):
        for sxf in (1, -1):
            for t in beasts:
                bx = r0 + (a - r0) * t; bz = b * t * szf
                by = hgt(bx, bz)
                px = cx + bx * sxf
                bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=0.09, radius2=0.01, depth=0.28, location=(px, -bz, base_z + by + 0.16))
                bpy.context.object.data.materials.append(M["ridge"])
                sphere(name + "_beast", 0.085, px, base_z + by + 0.3, bz, M["ridge"], subdiv=1, smooth=False)
    if finial:
        fy = base_z + h + 0.2
        cyl(name + "_fin1", 0.16, 0.24, 0.26, cx, fy + 0.13, 0, M["ridge"], 12)
        sphere(name + "_fin2", 0.22, cx, fy + 0.42, 0, M["ridge"])
        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.12, radius2=0.01, depth=0.5, location=(cx, 0, fy + 0.82))
        bpy.context.object.data.materials.append(M["ridge"])
    # eave red edges + soffit
    box(name + "_eaveF", 2 * a * 0.96, 0.1, 0.14, cx, base_z + 0.02, b * 0.96, M["eavered"])
    box(name + "_eaveB", 2 * a * 0.96, 0.1, 0.14, cx, base_z + 0.02, -b * 0.96, M["eavered"])
    box(name + "_soffit", 2 * a * 0.9, 0.08, 2 * b * 0.9, cx, base_z - 0.04, 0, M["wooddark"])

try:
    # fresh scene
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(7)

    M = {
        "wood": make_mat("wood", 0x4a2f22, 0.5),
        "wooddark": make_mat("wooddark", 0x2c1c14, 0.6),
        "grass": make_mat("grass", 0x6b8f55, 0.95),
        "bluegrey": make_mat("bluegrey", 0x87929a, 0.82),
        "bluegrey_d": make_mat("bluegrey_d", 0x6d7880, 0.85),
        "bluegrey_l": make_mat("bluegrey_l", 0xa3acb3, 0.8),
        "iron": make_mat("iron", 0x25282c, 0.45, 0.7),
        "gate_gold": make_mat("gate_gold", 0xa9852f, 0.4, 0.75),
        "tile": make_mat("tile", 0x4e545a, 0.55, 0.1),
        "ridge": make_mat("ridge", 0x55514a, 0.6),
        "eavered": make_mat("eavered", 0x6d2a21, 0.65),
        "teal": make_mat("teal", 0x1c5c62, 0.6),
        "paint_blue": make_mat("paint_blue", 0x184a92, 0.6),
        "paint_navy": make_mat("paint_navy", 0x12386f, 0.6),
        "gold": make_mat("gold", 0xd6a842, 0.32, 0.85),
        "gold_dull": make_mat("gold_dull", 0xb08a35, 0.5, 0.6),
        "maroon": make_mat("maroon", 0x5c2a16, 0.6),
        "celadon": make_mat("celadon", 0xdfe8d5, 0.5),
        "celadon_edge": make_mat("celadon_edge", 0x2f6a5d, 0.6),
        "porcelain": make_mat("porcelain", 0xeef2f0, 0.35),
        "cobalt": make_mat("cobalt", 0x274c94, 0.45),
        "brick": make_mat("brick", 0x8e959d, 0.9),
        "window": make_mat("window", 0x2c3138, 0.4, 0.2),
        "brass": make_mat("brass", 0xb88b37, 0.35, 0.85),
        "asphalt": make_mat("asphalt", 0x9c9a94, 0.95),
        "trunk": make_mat("trunk", 0x5a3d2b, 0.9),
        "leaf1": make_mat("leaf1", 0x3f6b3a, 0.92),
        "leaf2": make_mat("leaf2", 0x557f45, 0.92),
        "leaf3": make_mat("leaf3", 0x33583a, 0.92),
        "leaf4": make_mat("leaf4", 0x679350, 0.92),
        "ground_tile": make_mat("ground_tile", 0xb9b5ab, 0.9),
        "tex_tile": tex_mat("tex_tile", "tile.png", 0.55, 0.08),
        "tex_paint": tex_mat("tex_paint", "paint.png", 0.58),
        "tex_blueband": tex_mat("tex_blueband", "blueband.png", 0.58),
        "tex_porcelain": tex_mat("tex_porcelain", "porcelain.png", 0.32),
        "tex_brick": tex_mat("tex_brick", "brick.png", 0.9, 0.0, (3, 2)),
        "tex_column": tex_mat("tex_column", "column.png", 0.82),
        "tex_sign": tex_mat("tex_sign", "sign.png", 0.55),
        "brick_plain": make_mat("brick_plain", 0x8a8a84, 0.9),
        "tex_plaque": tex_mat("tex_plaque", "plaque_bg.png", 0.5, 0.1),
        "tex_plaque_back": tex_mat("tex_plaque_back", "plaque_bg_back.png", 0.5, 0.1),
        "tex_cel_blank": tex_mat("tex_cel_blank", "celadon_blank.png", 0.5),
        "tex_cel_mingde": tex_mat("tex_cel_mingde", "celadon_mingde.png", 0.5),
        "tex_cel_xinmin": tex_mat("tex_cel_xinmin", "celadon_xinmin.png", 0.5),
    }

    # ---------- plinth / ground ----------
    cyl("plinth", 12.6, 12.95, 1.15, 0, -0.575, 0, M["wood"], 96, sy=0.6)
    cyl("plinth_gold", 12.7, 12.7, 0.07, 0, -0.045, 0, M["gold"], 96, sy=0.6)
    cyl("plinth_foot", 13.0, 13.1, 0.12, 0, -1.18, 0, M["wooddark"], 96, sy=0.6)
    box("plate_back", 5.6, 0.78, 0.08, 0, -0.56, 7.8, M["wooddark"])
    box("plate_brass", 5.5, 0.68, 0.05, 0, -0.56, 7.86, M["brass"], 0.02)
    text3d("plate_text", "河南大学 · 明伦校区南大门 · 1936", 0.27, 0, -0.56, 7.89, M["wooddark"], extrude=0.012, spacing=1.02)

    cyl("grass", 12.4, 12.4, 0.24, 0, 0.1, 0, M["grass"], 96, sy=0.6)
    cyl("plaza", 11.0, 11.0, 0.07, 0, 0.235, 0.6, M["ground_tile"], 80, sy=0.52)
    box("road_front", 5.0, 0.05, 4.6, 0, 0.275, 4.9, M["asphalt"])
    box("road_back", 5.0, 0.05, 3.2, 0, 0.275, -4.6, M["asphalt"])
    for x in (-2.75, 2.75):
        box("curb", 0.25, 0.16, 4.4, x, 0.32, 4.9, M["bluegrey_l"])

    # ---------- pillars ----------
    pill = [(-6.1, 5.95), (-3.02, 8.0), (3.02, 8.0), (6.1, 5.95)]
    for px, top in pill:
        box("pbase1", 1.5, 0.32, 2.5, px, 0.16, 0, M["bluegrey_d"], 0.04)
        box("pbase2", 1.36, 0.3, 2.34, px, 0.47, 0, M["bluegrey_d"], 0.04)
        box("pshaft", 1.2, top - 0.62, 2.1, px, 0.62 + (top - 0.62) / 2, 0, M["tex_column"], 0.05)
        for sx in (-1, 1):
            for sz in (-1, 1):
                box("ptrim", 0.09, top - 0.62, 0.09, px + sx * 0.61, 0.62 + (top - 0.62) / 2, sz * 1.07, M["bluegrey_l"], 0.02)
        box("pcap1", 1.34, 0.18, 2.36, px, top - 0.55, 0, M["bluegrey_l"], 0.03)
        box("pcap2", 1.28, 0.16, 2.24, px, top - 0.36, 0, M["bluegrey"], 0.03)
        box("pcap3", 1.42, 0.2, 2.44, px, top - 0.14, 0, M["bluegrey_d"], 0.03)
    for px in (-2.86, 2.86):
        box("white_plaque", 0.34, 0.46, 0.04, px, 3.3, 1.08, make_mat("offwhite", 0xf2f0e8, 0.6))
        plane("sign_f", 0.32, 0.44, px, 3.3, 1.103, M["tex_sign"], back=False)
        plane("sign_b", 0.32, 0.44, px, 3.3, -1.103, M["tex_sign"], back=True)

    # ---------- center arch spandrel (boolean) ----------
    archHalf, springY, archRise, topY = 2.42, 2.4, 1.3, 4.86
    wall = box("spandrel", 4.84, topY - springY, 1.8, 0, (springY + topY) / 2, 0, M["bluegrey"])
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=1.0, depth=3.0, location=(0, 0, springY), rotation=(math.radians(90), 0, 0))
    cutter = bpy.context.object
    cutter.scale = (archHalf, 1.0, archRise)  # after X-rot: local x->x, local y->z(up)? check below
    # cylinder axis was Z, rotated 90 about X -> axis along Y (depth). local Y -> Z(up). scale y should be archRise
    cutter.scale = (archHalf, archRise, 1.0)
    bpy.context.view_layer.objects.active = cutter
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    mod = wall.modifiers.new("cut", "BOOLEAN"); mod.operation = "DIFFERENCE"; mod.object = cutter; mod.solver = "EXACT"
    bpy.context.view_layer.objects.active = wall
    bpy.ops.object.modifier_apply(modifier="cut")
    bpy.data.objects.remove(cutter, do_unlink=True)
    # arch ring (two faces)
    for zs in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.075, major_segments=48, minor_segments=8, location=(0, -zs * 0.94, springY), rotation=(math.radians(90), 0, 0))
        tr = bpy.context.object
        tr.scale = (archHalf - 0.02, archRise - 0.02, 1.0)
        tr.data.materials.append(M["bluegrey_l"])
    box("arch_molding", 4.84, 0.14, 2.0, 0, 4.5, 0, M["bluegrey_l"], 0.03)

    # center iron gate
    for s in (1, -1):
        cx = s * 1.18
        for i in range(6):
            bx = cx + (i - 2.5) * 0.36 + s * 0.02
            hTop = springY + archRise * math.sqrt(max(0.0, 1 - (bx / archHalf) ** 2)) - 0.12
            cyl("bar", 0.035, 0.035, hTop, bx, hTop / 2, 0.25, M["gate_gold"], 8)
        for yy in (0.25, 1.55, 2.36):
            box("rail", 2.3, 0.09, 0.12, s * 1.2, yy, 0.25, M["gate_gold"])
        for yy in (0.9, 1.95):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.03, major_segments=20, minor_segments=6, location=(s * 1.18, -0.3, yy), rotation=(math.radians(90), 0, 0))
            bpy.context.object.data.materials.append(M["gate_gold"])

    # ---------- side bays ----------
    for s in (1, -1):
        cx = s * 4.56
        box("side_wall", 1.88, 1.62, 0.9, cx, 3.76, 0.55, M["bluegrey"], 0.03)
        box("side_lintel", 1.9, 0.42, 1.0, cx, 3.12, 0.6, M["paint_navy"], 0.03)
        plane("side_lintel_f", 1.86, 0.4, cx, 3.12, 1.104, M["tex_blueband"], back=False)
        plane("side_lintel_b", 1.86, 0.4, cx, 3.12, 0.096, M["tex_blueband"], back=True)
        box("porcelain_frame", 1.74, 0.9, 0.08, cx, 3.98, 0.98, M["bluegrey_d"], 0.02)
        box("porcelain_panel", 1.56, 0.78, 0.1, cx, 3.98, 1.02, M["bluegrey_d"])
        plane("porcelain_f", 1.56, 0.78, cx, 3.98, 1.074, M["tex_porcelain"], back=False)
        plane("porcelain_b", 1.56, 0.78, cx, 3.98, 0.966, M["tex_porcelain"], back=True)
        # painted beam + celadon cartouche
        box("side_beam", 1.88, 0.94, 1.05, cx, 5.03, 0.5, M["paint_blue"], 0.02)
        plane("side_beam_f", 1.84, 0.9, cx, 5.03, 1.03, M["tex_paint"], back=False)
        plane("side_beam_b", 1.84, 0.9, cx, 5.03, -0.03, M["tex_paint"], back=True)
        for zs in (1, -1):
            box("cartouche_trim", 1.18, 0.58, 0.05, cx, 5.03, zs * 1.03, M["celadon_edge"], 0.015)
            if zs > 0:
                plane("cartouche_f", 1.08, 0.46, cx, 5.03, 1.062, M["tex_cel_blank"], back=False)
            else:
                cm = M["tex_cel_mingde"] if s > 0 else M["tex_cel_xinmin"]
                plane("cartouche_b", 1.08, 0.46, cx, 5.03, -1.062, cm, back=True)
        # side door
        box("side_door_frame", 1.88, 2.95, 0.2, cx, 1.475, 0.35, M["bluegrey_d"])
        box("side_door_dark", 1.7, 2.8, 0.12, cx, 1.42, 0.48, M["window"])
        for i in range(5):
            box("side_bar", 0.035, 2.75, 0.06, cx - 0.62 + i * 0.31, 1.42, 0.56, M["gate_gold"])
        for yy in (1.9, 0.85):
            box("side_rail", 1.66, 0.06, 0.08, cx, yy, 0.57, M["gate_gold"])
        for dx in (-0.86, 0.86):
            box("side_cai", 0.3, 0.14, 0.22, cx + dx, 2.9, 0.66, M["paint_blue"])

    # ---------- central plaque ----------
    box("plaque_back", 4.84, 1.34, 1.2, 0, 5.53, 0, M["maroon"], 0.03)
    # framed border: gold + blue/teal pattern strip
    for zs in (1, -1):
        box("plaque_frame_g", 4.14, 0.1, 0.16, 0, 5.53 + 0.74, zs * 0.62, M["gold"], 0.03)
        box("plaque_frame_g", 4.14, 0.1, 0.16, 0, 5.53 - 0.74, zs * 0.62, M["gold"], 0.03)
        box("plaque_frame_g", 0.1, 1.58, 0.16, 2.07, 5.53, zs * 0.62, M["gold"], 0.03)
        box("plaque_frame_g", 0.1, 1.58, 0.16, -2.07, 5.53, zs * 0.62, M["gold"], 0.03)
        box("plaque_frame_blue", 4.0, 0.14, 0.12, 0, 5.53 + 0.63, zs * 0.63, M["paint_blue"])
        box("plaque_frame_blue", 4.0, 0.14, 0.12, 0, 5.53 - 0.63, zs * 0.63, M["paint_blue"])
        box("plaque_frame_blue", 0.14, 1.4, 0.12, 1.93, 5.53, zs * 0.63, M["paint_blue"])
        box("plaque_frame_blue", 0.14, 1.4, 0.12, -1.93, 5.53, zs * 0.63, M["paint_blue"])
        plane("plaque_face", 3.86, 1.16, 0, 5.53, zs * 0.606, M["tex_plaque"] if zs > 0 else M["tex_plaque_back"], back=(zs < 0))
        if zs < 0:
            text3d("plaque_main_止于至善", "止于至善", 0.72, 0, 5.53, -0.68, M["gold"], back=True, extrude=0.05, spacing=1.12)

    # ---------- frieze ----------
    box("frieze", 4.84, 0.9, 1.1, 0, 6.65, 0, M["paint_blue"], 0.02)
    plane("frieze_f", 4.8, 0.86, 0, 6.65, 0.556, M["tex_paint"], back=False)
    plane("frieze_b", 4.8, 0.86, 0, 6.65, -0.556, M["tex_paint"], back=True)
    for zs in (1, -1):
        box("frieze_cart_frame", 1.58, 0.64, 0.06, 0, 6.65, zs * 0.56, M["celadon_edge"], 0.02)
        plane("frieze_cart", 1.48, 0.54, 0, 6.65, zs * 0.596, M["tex_cel_blank"], back=(zs < 0))

    # ---------- dougong ----------
    def dougong(cx, width, y, z, rows):
        for i in range(rows):
            x = cx - width / 2 + (i + 0.5) * (width / rows)
            for s in (1, -1):
                box("dg_a", 0.16, 0.2, 0.36, x, y - 0.16, s * z, M["eavered"])
                box("dg_b", 0.42, 0.11, 0.42, x, y, s * z, M["eavered"])
                box("dg_c", 0.24, 0.14, 0.2, x, y - 0.36, s * z, M["teal"])
    box("dg_center_band", 4.84, 0.4, 1.4, 0, 7.3, 0, M["eavered"])
    dougong(0, 4.4, 7.34, 0.72, 9)
    for s in (1, -1):
        box("dg_side_band", 2.0, 0.36, 1.25, s * 4.56, 5.68, 0, M["eavered"])
        dougong(s * 4.56, 1.8, 5.7, 0.62, 5)

    # ---------- roofs ----------
    add_roof("roof_center", 0, 7.56, 3.75, 2.35, 1.95, 0.78, finial=True, beasts=(0.22, 0.36, 0.5, 0.64, 0.78, 0.9))
    add_roof("roof_side_r", 4.62, 5.94, 2.45, 2.1, 1.5, 0.58)
    add_roof("roof_side_l", -4.62, 5.94, 2.45, 2.1, 1.5, 0.58)

    # ---------- wing rooms ----------
    for s in (1, -1):
        wx = s * 9.05
        box("wing_wall", 4.6, 3.25, 3.4, wx, 1.625, -0.2, M["brick_plain"], 0.03)
        plane("wing_wall_f", 4.54, 3.19, wx, 1.625, 1.506, M["tex_brick"], back=False)
        plane("wing_wall_b", 4.54, 3.19, wx, 1.625, -1.906, M["tex_brick"], back=True)
        box("wing_door", 0.9, 2.1, 0.08, wx - s * 0.9, 1.1, 1.51, M["window"])
        box("wing_window", 1.1, 0.9, 0.08, wx + s * 0.8, 1.9, 1.51, M["window"])
        box("wing_sill", 1.2, 0.08, 0.1, wx + s * 0.8, 1.4, 1.53, M["bluegrey_l"])
        ob, _, _ = hip_roof("wing_roof", wx, 3.25, 2.55, 1.95, 1.15, 0.34, M["tex_tile"], thickness=0.1)
        ob.location.y = 0.2  # shift back by 0.2 like three version (z=-0.2)
        box("wing_ridge", 1.6, 0.2, 0.26, wx, 4.42, -0.2, M["ridge"], 0.04)
        for e in (-1, 1):
            bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.1, radius2=0.01, depth=0.36, location=(wx + e * 0.8, 0.2, 4.6))
            bpy.context.object.rotation_euler = (0, -e * 0.5, 0)
            bpy.context.object.data.materials.append(M["ridge"])
        box("wing_eave", 4.9, 0.08, 0.14, wx, 3.27, 1.35, M["eavered"])

    # ---------- trees / bushes ----------
    def tree(x, z, s, seed):
        rnd = random.Random(seed)
        cyl("trunk", 0.14 * s, 0.24 * s, 1.7 * s, x, 0.22 + 0.85 * s, z, M["trunk"], 10)
        mats = [M["leaf1"], M["leaf2"], M["leaf3"], M["leaf4"]]
        for i in range(8):
            r = (0.7 + rnd.random() * 0.45) * s
            sphere("leaf", r, x + (rnd.random() - 0.5) * 1.7 * s, 0.22 + (0.55 + rnd.random() * 1.15) * s, z + (rnd.random() - 0.5) * 1.7 * s, mats[i % 4], scale=(1, 1, 1), subdiv=2, smooth=True)
    tree(-8.4, 3.9, 1.45, 1)
    tree(8.4, 3.9, 1.45, 2)
    tree(-10.2, -3.2, 1.3, 3)
    tree(10.2, -3.2, 1.3, 4)
    tree(-4.4, -4.9, 1.2, 5)
    tree(4.4, -4.9, 1.2, 6)
    for x, z, w, d in ((-3.9, 5.2, 1.6, 2.6), (3.9, 5.2, 1.6, 2.6), (-7.6, 1.9, 2.4, 0.9), (7.6, 1.9, 2.4, 0.9)):
        box("hedge", w, 0.55, d, x, 0.48, z, M["leaf3"], 0.08)
    for x, z, s in ((-5.2, 4.4, 0.5), (5.2, 4.4, 0.5), (-9.6, 1.0, 0.55), (9.6, 1.0, 0.55)):
        sphere("bush", s, x, 0.25 + s * 0.65, z, M["leaf2"], scale=(1.3, 1, 1.2), subdiv=2, smooth=True)

    # ---------- flower beds (front) ----------
    flower_mats = [
        make_mat("fl_yellow", 0xf2c22e, 0.7),
        make_mat("fl_orange", 0xe67a2e, 0.7),
        make_mat("fl_red", 0xc9342a, 0.7),
        make_mat("fl_white", 0xf1ece0, 0.7),
    ]
    rnd_fl = random.Random(42)
    white_f = make_mat("fence_white", 0xeeeeea, 0.6)
    for sx in (-1, 1):
        bx = sx * 8.3
        box("flower_bed", 4.9, 0.42, 1.25, bx, 0.45, 4.95, M["leaf3"], 0.08)
        for i in range(46):
            fx = bx + (rnd_fl.random() - 0.5) * 4.5
            fz = 4.95 + (rnd_fl.random() - 0.5) * 1.0
            fr = 0.09 + rnd_fl.random() * 0.05
            mfl = flower_mats[0] if 4 <= i % 10 <= 7 else flower_mats[1 + (i % 3)]
            sphere("flower", fr, fx, 0.72 + rnd_fl.random() * 0.12, fz, mfl, subdiv=1, smooth=True)
        # low white fence along front of bed
        for i in range(11):
            px = bx - 2.4 + i * 0.48
            box("fence_post", 0.07, 0.42, 0.07, px, 0.43, 5.62, white_f)
        box("fence_rail", 5.0, 0.06, 0.06, bx, 0.58, 5.62, white_f)
        box("fence_rail", 5.0, 0.06, 0.06, bx, 0.34, 5.62, white_f)

    # ---------- lighting ----------
    world = bpy.data.worlds.new("World"); bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree; bg = nt.nodes["Background"]
    bg.inputs["Color"].default_value = (0.035, 0.055, 0.10, 1.0)
    bg.inputs["Strength"].default_value = 0.55

    bpy.ops.object.light_add(type="SUN", location=(16, -18, 22))
    sun = bpy.context.object; sun.data.energy = 5.0; sun.data.angle = math.radians(2.5); sun.data.color = (1.0, 0.86, 0.68)
    d = Vector((0, 0, 4)) - sun.location
    sun.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

    # warm fill from front (bounce feel)
    bpy.ops.object.light_add(type="AREA", location=(-12, -22, 9))
    fill = bpy.context.object; fill.data.energy = 650; fill.data.size = 14; fill.data.color = (1.0, 0.78, 0.55)
    d = Vector((0, 0, 4)) - fill.location; fill.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

    # ---------- camera ----------
    cam_data = bpy.data.cameras.new("Cam"); cam_data.lens = 46; cam_data.sensor_width = 36
    cam = bpy.data.objects.new("Cam", cam_data); link(cam)
    cam.location = (19, -38, 13.5)
    d = Vector((0, 0, 4.3)) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    bpy.context.scene.render.resolution_x = 1440
    bpy.context.scene.render.resolution_y = 900
    bpy.context.scene.render.film_transparent = False

    # ---------- render settings (Cycles CPU + denoise) ----------
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 40
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.use_denoising = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = OUT
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    sc.view_settings.exposure = -0.62

    bpy.ops.wm.save_as_mainfile(filepath="D:/自己项目/henu-gate-3d/gate.blend")
    bpy.ops.render.render(write_still=True)
    print("RENDER_DONE", OUT)
except Exception:
    traceback.print_exc()
    raise SystemExit(1)
