import fs from 'fs';
const F = 'D:/自己项目/henu-gate-3d/blender_gate2.py';
let s = fs.readFileSync(F, 'utf8');
function rep(a, b) { if (!s.includes(a)) throw new Error('MISS: ' + a.slice(0, 90)); s = s.replace(a, b); }

// 1. texture helpers + plane helper before link()
rep(`def link(ob):`, `TEX_DIR = "D:/自己项目/henu-gate-3d/textures/"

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

def link(ob):`);

// 2. text3d font param
rep(`def text3d(name, txt, size, x, y, z, material, back=False, extrude=0.035, spacing=1.0):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = txt; cu.font = bpy.data.fonts.load(FONT_PATH, check_existing=True)`,
`def text3d(name, txt, size, x, y, z, material, back=False, extrude=0.035, spacing=1.0, font=FONT_PATH):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = txt; cu.font = bpy.data.fonts.load(font, check_existing=True)`);

// 3. hip_roof with UV
rep(`    grid = []
    for iz in range(segz + 1):
        row = []
        for ix in range(segx + 1):
            x = -a + 2 * a * ix / segx
            z = -b + 2 * b * iz / segz   # blender y = -three z ; symmetric so fine
            row.append(bm.verts.new((cx + x, z, base_z + hgt(x, z))))
        grid.append(row)
    for iz in range(segz):
        for ix in range(segx):
            bm.faces.new((grid[iz][ix], grid[iz + 1][ix], grid[iz + 1][ix + 1], grid[iz][ix + 1]))`,
`    grid = []; uvs = {}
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
                loop[uv_layer].uv = uvs[loop.vert]`);

// 4. add_roof beasts param + textured tiles
rep(`def add_roof(name, cx, base_z, a, b, h, up, finial=False):
    ob, hgt, r0 = hip_roof(name, cx, base_z, a, b, h, up, M["tile"])`,
`def add_roof(name, cx, base_z, a, b, h, up, finial=False, beasts=(0.3, 0.48, 0.66, 0.84)):
    ob, hgt, r0 = hip_roof(name, cx, base_z, a, b, h, up, M["tex_tile"])`);
rep(`            for t in (0.3, 0.48, 0.66, 0.84):`, `            for t in beasts:`);

// 5. materials
rep(`        "ground_tile": make_mat("ground_tile", 0xb9b5ab, 0.9),
    }`,
`        "ground_tile": make_mat("ground_tile", 0xb9b5ab, 0.9),
        "tex_tile": tex_mat("tex_tile", "tile.png", 0.55, 0.08),
        "tex_paint": tex_mat("tex_paint", "paint.png", 0.58),
        "tex_blueband": tex_mat("tex_blueband", "blueband.png", 0.58),
        "tex_porcelain": tex_mat("tex_porcelain", "porcelain.png", 0.32),
        "tex_brick": tex_mat("tex_brick", "brick.png", 0.9, 0.0, (3, 2)),
        "tex_column": tex_mat("tex_column", "column.png", 0.82),
        "tex_plaque": tex_mat("tex_plaque", "plaque_bg.png", 0.5, 0.1),
        "tex_cel_blank": tex_mat("tex_cel_blank", "celadon_blank.png", 0.5),
        "tex_cel_mingde": tex_mat("tex_cel_mingde", "celadon_mingde.png", 0.5),
        "tex_cel_xinmin": tex_mat("tex_cel_xinmin", "celadon_xinmin.png", 0.5),
    }`);

// 6. pillar shaft
rep(`box("pshaft", 1.2, top - 0.62, 2.1, px, 0.62 + (top - 0.62) / 2, 0, M["bluegrey"], 0.05)`,
    `box("pshaft", 1.2, top - 0.62, 2.1, px, 0.62 + (top - 0.62) / 2, 0, M["tex_column"], 0.05)`);

// 7. side bays materials + porcelain + cartouches
rep(`        box("side_lintel", 1.9, 0.42, 1.0, cx, 3.12, 0.6, M["paint_blue"], 0.03)`,
    `        box("side_lintel", 1.9, 0.42, 1.0, cx, 3.12, 0.6, M["tex_blueband"], 0.03)`);
rep(`        box("porcelain_panel", 1.56, 0.78, 0.1, cx, 3.98, 1.02, M["porcelain"])
        # cobalt diamonds on porcelain
        for i in range(5):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(cx - 0.56 + i * 0.28, -1.075, 3.98), rotation=(0, math.radians(45), 0))
            d = bpy.context.object; d.scale = (0.13, 0.02, 0.13); d.data.materials.append(M["cobalt"])`,
`        box("porcelain_panel", 1.56, 0.78, 0.1, cx, 3.98, 1.02, M["tex_porcelain"])`);
rep(`        box("side_beam", 1.88, 0.94, 1.05, cx, 5.03, 0.5, M["paint_blue"], 0.02)
        for zs in (1, -1):
            box("cartouche", 1.1, 0.5, 0.05, cx, 5.03, zs * 1.04, M["celadon"], 0.02)
            box("cartouche_trim", 1.18, 0.58, 0.03, cx, 5.03, zs * 1.0, M["celadon_edge"])
            if zs < 0:
                lab = "新民" if s > 0 else "明德"
                # back-facing label only
                text3d("side_label", lab, 0.34, cx, 5.03, -1.085, M["celadon_edge"], back=True, extrude=0.012, spacing=1.05)`,
`        box("side_beam", 1.88, 0.94, 1.05, cx, 5.03, 0.5, M["tex_paint"], 0.02)
        for zs in (1, -1):
            box("cartouche_trim", 1.18, 0.58, 0.05, cx, 5.03, zs * 1.03, M["celadon_edge"], 0.015)
            if zs > 0:
                plane("cartouche_f", 1.08, 0.46, cx, 5.03, 1.062, M["tex_cel_blank"], back=False)
            else:
                cm = M["tex_cel_xinmin"] if s > 0 else M["tex_cel_mingde"]
                plane("cartouche_b", 1.08, 0.46, cx, 5.03, -1.062, cm, back=True)`);

// 8. plaque: textured face + remove lattice boxes + calligraphy font
rep(`        # gold lattice squares behind text
        for gx in range(-3, 4):
            box("latt_v", 0.025, 1.0, 0.03, gx * 0.5, 5.53, zs * 0.615, M["gold_dull"])
        for gy in range(-1, 2):
            box("latt_h", 3.6, 0.025, 0.03, 0, 5.53 + gy * 0.34, zs * 0.615, M["gold_dull"])
        word = "河南大学" if zs > 0 else "止于至善"
        text3d("plaque_main_" + word, word, 0.72, 0, 5.53, zs * 0.68, M["gold"], back=(zs < 0), extrude=0.05, spacing=1.12)`,
`        plane("plaque_face", 3.86, 1.16, 0, 5.53, zs * 0.606, M["tex_plaque"], back=(zs < 0))
        if zs > 0:
            text3d("plaque_main_河南大学", "河南大学", 0.82, 0, 5.53, 0.68, M["gold"], back=False, extrude=0.055, spacing=1.02, font="C:/Windows/Fonts/STXINGKA.TTF")
        else:
            text3d("plaque_main_止于至善", "止于至善", 0.72, 0, 5.53, -0.68, M["gold"], back=True, extrude=0.05, spacing=1.12)`);

// 9. frieze textured, remove overlay diamonds
rep(`    box("frieze", 4.84, 0.9, 1.1, 0, 6.65, 0, M["paint_blue"], 0.02)
    for i in range(9):
        bx = -2.0 + i * 0.5
        for zs in (1, -1):
            box("frieze_dia", 0.22, 0.22, 0.05, bx, 6.65, zs * 0.57, M["teal"] if i % 2 else M["paint_navy"])
            box("frieze_dot", 0.08, 0.08, 0.06, bx, 6.65, zs * 0.585, M["gold"])
    for zs in (1, -1):
        box("frieze_cart", 1.5, 0.56, 0.05, 0, 6.65, zs * 0.58, M["celadon"], 0.02)`,
`    box("frieze", 4.84, 0.9, 1.1, 0, 6.65, 0, M["tex_paint"], 0.02)
    for zs in (1, -1):
        box("frieze_cart_frame", 1.58, 0.64, 0.06, 0, 6.65, zs * 0.56, M["celadon_edge"], 0.02)
        plane("frieze_cart", 1.48, 0.54, 0, 6.65, zs * 0.596, M["tex_cel_blank"], back=(zs < 0))`);

// 10. roofs: center beasts denser
rep(`    add_roof("roof_center", 0, 7.56, 3.75, 2.35, 1.95, 0.78, finial=True)`,
    `    add_roof("roof_center", 0, 7.56, 3.75, 2.35, 1.95, 0.78, finial=True, beasts=(0.22, 0.36, 0.5, 0.64, 0.78, 0.9))`);

// 11. wing brick texture
rep(`box("wing_wall", 4.6, 3.25, 3.4, wx, 1.625, -0.2, M["brick"], 0.03)`,
    `box("wing_wall", 4.6, 3.25, 3.4, wx, 1.625, -0.2, M["tex_brick"], 0.03)`);

// 12. trees smoother
rep(`        for i in range(7):
            r = (0.7 + rnd.random() * 0.45) * s
            sphere("leaf", r, x + (rnd.random() - 0.5) * 1.7 * s, 0.22 + (0.55 + rnd.random() * 1.15) * s, z + (rnd.random() - 0.5) * 1.7 * s, mats[i % 4], scale=(1, 1, 1), subdiv=1, smooth=False)`,
`        for i in range(8):
            r = (0.7 + rnd.random() * 0.45) * s
            sphere("leaf", r, x + (rnd.random() - 0.5) * 1.7 * s, 0.22 + (0.55 + rnd.random() * 1.15) * s, z + (rnd.random() - 0.5) * 1.7 * s, mats[i % 4], scale=(1, 1, 1), subdiv=2, smooth=True)`);
rep(`sphere("bush", s, x, 0.25 + s * 0.65, z, M["leaf2"], scale=(1.3, 1, 1.2), subdiv=1, smooth=False)`,
    `sphere("bush", s, x, 0.25 + s * 0.65, z, M["leaf2"], scale=(1.3, 1, 1.2), subdiv=2, smooth=True)`);

// 13. iron gate rings
rep(`        for yy in (0.25, 1.55, 2.36):
            box("rail", 2.3, 0.09, 0.12, s * 1.2, yy, 0.25, M["gate_gold"])`,
`        for yy in (0.25, 1.55, 2.36):
            box("rail", 2.3, 0.09, 0.12, s * 1.2, yy, 0.25, M["gate_gold"])
        for yy in (0.9, 1.95):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.03, major_segments=20, minor_segments=6, location=(s * 1.18, -0.3, yy), rotation=(math.radians(90), 0, 0))
            bpy.context.object.data.materials.append(M["gate_gold"])`);

fs.writeFileSync(F, s);
console.log('patched blender_gate2.py');
