# 河南大学明伦校区南大门 · 3D 微缩

线上看：<https://sin0317.github.io/henu-gate-3d/>

按公开资料与实拍照片复原的 1936 年明伦校区南大门。整条链路：Blender 程序化建模 → 导出 GLB → 内联进单文件 Three.js 页面，网页和渲染图用同一个模型。

## 在线交互（index.html）

- 单文件离线可用（three.js 0.160 + GLTFLoader + gate.glb 全部内联）
- 拖动旋转、滚轮缩放、自动旋转
- 镜头预设：全景 / 正面 / 背面 / 门匾特写
- 点击构件看说明（匾额、券拱、屋顶、方柱、斗拱、耳房等）
- 视图模式：贴图 / 白膜 / 线框
- 昼夜切换（夜间泛光灯）

## 文件

- `index.html` — 交互页（由 `app3.html` + `build3.mjs` 生成）
- `gate.blend` / `gate.glb` — Blender 工程与导出的模型
- `blender_gate2.py` — Blender 建模 + Cycles 渲染脚本（`blender -b --factory-startup -P blender_gate2.py`）
- `blender_export_glb.py` — 文字转网格并导出 gate.glb
- `texgen.html` / `gentex.mjs` — 用 Canvas 生成贴图到 `textures/`（瓦面、青砖、彩画、青花窗格、匾底纹、花板、柱面）
- `blender-render.png` — Cycles 渲染成图（1440×900）
- `henu-gate-rotate-10s.mp4` — 朋友圈竖屏旋转视频（1080×1920、30fps、10s：线稿 → 白模 → 成品，一边转一边变）；用 `capture_video.mjs` 逐帧渲染 + ffmpeg 合成
- `page-day.png` `page-night.png` `page-back.png` `page-plaque.png` `page-white.png` — 网页截图
- `app2.html` — 早期纯 Three.js 程序化版本（已被 GLB 版取代，留档）

## 建筑依据

- 1936 年建成，四柱三开间牌楼式，砖木及混凝土结构，中西合璧
- 通高 10.39 m、东西宽 13.4 m、进深 7.8 m；中门高 3.7 m、宽 4.84 m；两侧耳房
- 正面匾额「河南大學」集米芾书法：从官方正面实拍照片中提取笔画（保留繁体「學」）合成到匾额贴图；北面匾额为 3D 楷体「止于至善」，左「明德」右「新民」（按北面视角；背面底纹用无字回纹贴图）
- 青瓦歇山三重屋檐，脊兽、吻兽、宝顶、斗拱、雀替、蓝绿彩画、青花窗格
- 资料：河南大学官网、河南大学基建处、河南大学新闻网、历史文化学院「黉宫圣殿」系列

## 精度边界

贴图以程序化绘制为主（青瓦瓦垄、青砖、深蓝描金菱形彩画、青花菱形网格窗格、回纹底匾、菱心青花板、灰石柱面）；正面「河南大學」四字为官方实拍照片抠出的米芾集字笔画贴图（原图 22px 高，放大后边缘略软），其余文字为楷体 3D 字；耳房进深与屋顶细部为目测估算。属艺术化复原，非测绘级模型。

## 许可

模型与代码仅作展示用途；内置 three.js 为 MIT 许可。
