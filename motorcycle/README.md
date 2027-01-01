# 摩托车 · cafe racer 风格 V 型双缸街车

程序化建模的摩托车，**255 个对象、23,858 顶点、46,436 三角面、13 种材质**，全部由 Python 脚本生成，零外部素材。

![主视图](renders/01_front_three_quarter.png)

## 渲染图

| | |
|---|---|
| ![侧视](renders/02_side.png) | ![后视](renders/03_rear_three_quarter.png) |
| ![俯视](renders/04_top.png) | ![发动机细节](renders/05_detail_engine.png) |
| ![尾部细节](renders/06_detail_rear.png) | ![正交侧视](ortho/ortho_side.png) |

正交工程图：[侧视](ortho/ortho_side.png) · [顶视](ortho/ortho_top.png) · [前视](ortho/ortho_front.png)

## 建模内容

- **车架**：主梁、摇架、副车架、转向头
- **发动机**：V 型双缸、缸体散热片、缸盖、化油器、曲轴箱、变速箱
- **车轮**：前后轮各 24 根交叉辐条、轮辋、轮胎、双刹车盘
- **悬挂**：前叉、后双减震（螺旋弹簧）
- **排气**：绕到右侧的镀铬排气 + 扩口消音器
- **车身**：水滴形油箱、棕色皮座垫、驼峰尾罩
- **附件**：大灯、仪表、后视镜、链条链轮、脚踏、换挡杆、扶手、油管线缆

## 几何自检

由 `scripts/check.py` 直接量取网格数据，不依赖肉眼判断：

| 项目 | 模型 | 真实街车典型 |
|---|---|---|
| 轴距 | 1.400 m | 1.35–1.48 |
| 全长 | 2.047 m | 2.05–2.25 |
| 全宽 | 0.833 m | 0.70–0.85 |
| 全高（含后视镜） | 1.260 m | 1.05–1.20 |
| 座高 | 0.894 m | 0.78–0.85 |
| 前 / 后轮胎最低点 | 0.000 / 0.000 | 正好落地 |

穿地对象 0 个，缺材质对象 0 个。座高略高于典型区间，是 cafe racer 的直立坐姿取向。完整数据见 [geometry_check.json](geometry_check.json)。

## 复现

```bash
cd scripts
blender -b --python render.py -- --views front,side,rear,top,detail,detail_r \
        --res 1600 900 --samples 96 --out ./out \
        --blend ./out/motorcycle.blend --glb ./out/motorcycle.glb
blender -b --python check.py
```

可用机位：`front` `side` `rear` `top` `detail` `detail_r`；正交机位：`o_side` `o_top` `o_front` `o_rear`。

## 脚本说明

| 文件 | 作用 |
|---|---|
| `prims.py` | 基础体库：长方体、圆柱、圆环、旋转体、管道、样条管、材质 |
| `moto.py` | 摩托车本体：车架、发动机、车轮、悬挂、车身、附件 |
| `stage.py` | 舞台：灯光、天空、地面、相机 |
| `render.py` | 渲染入口，解析命令行参数 |
| `check.py` | 几何自检，输出 JSON |

## 说明

这是按 cafe racer 形制做的**自由设计**，不是对某张参考图的复刻。纯程序化材质、未做 UV 贴图，因此没有皮革缝线、漆面拉花、铭牌文字等贴图细节；无骨骼绑定与动画。
