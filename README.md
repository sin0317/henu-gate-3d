# 河南大学明伦校区南大门 · 3D 微缩

在线看：<https://sin0317.github.io/henu-gate-3d/>  
朋友圈旋转视频：<https://sin0317.github.io/henu-gate-3d/henu-gate-rotate-10s.mp4>（1080×1920，10s，线稿 → 白模 → 成品）

按公开资料与实拍照片复原的 1936 年明伦校区南大门。整条链路：**Blender 程序化建模 → 导出 GLB → 内联进单文件 Three.js 页面**，网页和渲染图用同一个模型。

![白天全景](page-day.png)

## 在线交互（index.html）

- 单文件离线可用：three.js 0.160 + GLTFLoader + gate.glb 全部内联
- 拖动旋转、滚轮缩放、自动旋转
- 镜头预设：全景 / 正面 / 背面 / 门匾特写
- 点击构件看说明（匾额、券拱、屋顶、方柱、斗拱、耳房、次间、彩画、底座、绿化）
- 视图模式：贴图 / 白膜 / 线框
- 昼夜切换（夜间泛光灯）
- `#video`：1080×1920 竖屏旋转模式（供逐帧导出视频）

## 文件

| 路径 | 说明 |
|---|---|
| `index.html` | 交互页（由 `app3.html` + `build3.mjs` 生成） |
| `gate.blend` / `gate.glb` | Blender 工程与导出的模型 |
| `blender_gate2.py` | Blender 建模 + Cycles 渲染脚本 |
| `blender_export_glb.py` | 文字转网格并导出 gate.glb |
| `texgen.html` / `gentex.mjs` | Canvas 程序化生成贴图到 `textures/` |
| `extract.html` / `extract.mjs` | 从正面实拍照片提取匾额笔画（需自备照片见下） |
| `capture_video.mjs` | 逐帧调用 `__renderVideoFrame` 导出 300 帧 |
| `henu-gate-rotate-10s.mp4` | 成片：1080×1920、30fps、10s、H.264 |
| `blender-render.png` | Cycles 渲染成图（1440×900） |
| `page-*.png` | 网页各视角截图 |

### 重新生成

```bash
# 1. 贴图（可选：先用 extract.mjs 从正面照提取匾额笔画）
node gentex.mjs
# 2. Blender 建模渲染 + 导出 GLB（Blender 4.2）
blender -b --factory-startup -P blender_gate2.py
blender -b --factory-startup -P blender_export_glb.py
# 3. 打包单文件网页
node build3.mjs
# 4. 视频：逐帧导出后用 ffmpeg 合成
node capture_video.mjs
ffmpeg -framerate 30 -i video-frames/f_%04d.jpg -c:v libx264 -crf 19 -pix_fmt yuv420p henu-gate-rotate-10s.mp4
```

## 建筑依据

- 1936 年建成，四柱三开间牌楼式，砖木及混凝土结构，中西合璧
- 通高 10.39 m、东西宽 13.4 m、进深 7.8 m；中门高 3.7 m、宽 4.84 m；两侧耳房
- 正面匾额「河南大學」集米芾书法（保留繁体「學」）；北面「止于至善」，左「明德」右「新民」
- 青瓦歇山三重屋檐，脊兽、吻兽、宝顶、斗拱、雀替、彩画、青花窗格
- 资料：河南大学官网、河南大学基建处、河南大学新闻网、历史文化学院「黉宫圣殿」系列

## 精度边界

- 贴图为程序化绘制（青瓦瓦垄、青砖、深蓝描金菱形彩画、青花菱形网窗格、回纹底匾、菱心青花板、灰石柱面）
- 正面「河南大學」四字为从公开照片抠出的米芾集字笔画贴图（原图约 22px 高，放大后边缘略软）；背面文字为楷体 3D 字
- 耳房进深与屋顶细部为目测估算；属艺术化复原，非测绘级模型
- 仓库不包含参考照片（`extract.mjs` 默认读取 `photos/p01.jpg`，需自行提供正面照）

## 致谢与许可

- 代码与模型：[MIT](LICENSE) © 2027 sin (sin0317)
- 内置 three.js（MIT）及其 GLTFLoader、BufferGeometryUtils
- 建筑原型：河南大学明伦校区南大门（1936）
