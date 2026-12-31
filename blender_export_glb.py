# 把 gate.blend 里的文字曲线转网格后导出为 gate.glb（Y-up，应用修改器）
import bpy

bpy.ops.wm.open_mainfile(filepath="D:/自己项目/henu-gate-3d/gate.blend")

# FONT 曲线转网格，确保 glTF 导出器能处理
bpy.ops.object.select_all(action="DESELECT")
fonts = [o for o in bpy.data.objects if o.type == "FONT"]
for o in fonts:
    o.select_set(True)
if fonts:
    bpy.context.view_layer.objects.active = fonts[0]
    bpy.ops.object.convert(target="MESH")
    print("converted fonts:", len(fonts))

# 只导出模型相关对象（网格），不带相机/灯/世界
bpy.ops.object.select_all(action="DESELECT")
for o in bpy.data.objects:
    if o.type == "MESH":
        o.select_set(True)

out = "D:/自己项目/henu-gate-3d/gate.glb"
bpy.ops.export_scene.gltf(
    filepath=out,
    export_format="GLB",
    use_selection=True,
    export_apply=True,
    export_yup=True,
    export_texcoords=True,
    export_normals=True,
    export_materials="EXPORT",
    export_cameras=False,
    export_lights=False,
    export_animations=False,
)
print("GLB_EXPORTED", out)
