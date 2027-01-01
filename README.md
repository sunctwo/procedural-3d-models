# 程序化 3D 建模作品集

用 **Blender Python 脚本**从零生成的三维模型，**零外部素材**——所有几何体、材质、灯光、相机都由代码算出，没有导入任何模型文件或贴图。

| 项目 | 规模 | 说明 |
|---|---|---|
| [摩托车（cafe racer）](motorcycle/) | 255 对象 · 23,858 顶点 · 46,436 三角面 · 13 材质 | V 型双缸风冷街车，含完整传动、悬挂、制动细节 |
| [圆明园 · 方壶胜境](fanghu_shengjing/) | 8,312 对象 · 502,311 顶点 · 960,480 三角面 · 33 材质 | 四十景第二十九景，三亭九楼临水建筑群 |

![摩托车](motorcycle/renders/01_front_three_quarter.png)

![方壶胜境](fanghu_shengjing/renders/01_aerial_overview.png)

## 这是什么

两个模型都是**参数化程序建模**的产物：把设计意图写成 Python，交给 Blender 的 `bpy` API 生成网格，再用 Cycles 渲染。

这条路线和"AI 直接生成网格"不同——**代码本身就是精确的几何表示**，透视、遮挡、光照、网格求交全部由 Blender 的数学保证。脚本可读、可改、可复现，改一个参数就能得到另一个比例的模型。

## 目录结构

```
.
├── motorcycle/                  摩托车
│   ├── README.md
│   ├── scripts/                 建模与渲染脚本（prims / moto / stage / render / check）
│   ├── renders/                 6 张 1600×900 透视渲染图
│   ├── ortho/                   3 张正交工程图（侧 / 顶 / 前）
│   ├── models/                  motorcycle.blend · motorcycle.glb
│   └── geometry_check.json      几何自检报告
└── fanghu_shengjing/            圆明园方壶胜境
    ├── README.md
    ├── scripts/                 建模与渲染脚本（prims / arch / fanghu / stage / render / check / export）
    ├── renders/                 7 张 1600×900 渲染图（含顶视总图）
    ├── models/                  fanghu.blend · fanghu.glb
    └── fanghu_check.json        规模自检报告
```

模型文件（`.blend` / `.glb`）通过 **Git LFS** 存储，克隆后需执行 `git lfs pull` 拉取实际内容。

## 复现

环境：Blender 4.5 LTS（无需 GPU，Cycles CPU 渲染即可）。

```bash
# 摩托车
cd motorcycle/scripts
blender -b --python render.py -- --views front,side,rear --res 1600 900 --samples 96 \
        --out ./out --blend ./out/motorcycle.blend --glb ./out/motorcycle.glb
blender -b --python check.py          # 输出几何自检 JSON

# 方壶胜境
cd fanghu_shengjing/scripts
blender -b --python render_fanghu.py -- --views aerial,front,pavilion --res 1600 900 \
        --samples 96 --out ./out --blend ./out/fanghu.blend
blender -b --python check_fanghu.py    # 输出规模自检 JSON
blender -b --python export_glb.py      # 导出 GLB
```

渲染耗时参考（5 核 CPU、无 GPU）：摩托车单张 1600×900 / 96 采样约 1 分钟；方壶胜境单张约 2–3 分钟。

## 制作方法

两个模型都走**"写代码 → 渲染 → 看图 → 改代码"**的多轮迭代，而不是一次成型。摩托车迭代 4 轮、方壶胜境迭代 4 轮，每轮修正曝光、比例、穿模、细节密度等问题。尺寸不靠肉眼判断，而是由自检脚本直接量取网格数据后与真实参数对照。

## 局限

- **不是测绘级复原。** 方壶胜境按清代官式建筑形制与公开文献（样式雷图档、唐岱沈源四十景图、《日下旧闻考》）推算，属艺术推演，不等同考古学术复原。
- **细部有简化。** 斗拱、彩画、瓦当、匾额文字均未做；门窗为棂条格栅。
- **材质是程序化的**，未做 UV 贴图，因此没有皮革缝线、漆面拉花等贴图细节。
- **无骨骼绑定与动画。** 车轮、转向等均为独立对象，可直接做关键帧。

## 许可

代码与模型文件以 [MIT 许可](LICENSE) 发布。
