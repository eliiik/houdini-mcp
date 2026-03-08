# OBJ / VOP / COP 节点索引

## OBJ 节点类型

详细文档: doc/06-obj-nodes.md

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| Geometry | `geo` | 几何体容器 (含 SOP 网络) | t, r, s, shop_materialpath |
| Subnet | `subnet` | 对象子网络 | |
| Camera | `cam` | 摄像机 | focal, aperture, near, far, resx, resy |
| Light | `hlight::2.0` | 灯光 | light_type, intensity, color, shadow_type |
| Environment Light | `envlight` | 环境光/HDRI | env_map, light_intensity |
| Null | `null` | 空对象 (变换控制器) | t, r, s |
| Bone | `bone` | 骨骼 | length |
| Blend | `blend` | 混合/约束 | weight0, weight1 |
| Fetch | `fetch` | 引用另一个对象 | fetchobj |
| DOP Network | `dopnet` | 动力学模拟网络 | startframe, timestep |
| Alembic Archive | `alembicarchive` | Alembic 场景导入 | fileName, buildHierarchy |
| Muscle | `muscle` | 肌肉系统 | length, radius |
| Agent | `agent` | 群集代理 | |

### OBJ 灯光类型 (light_type)

| 值 | 类型 | 用途 |
|----|------|------|
| 0 | Point | 点光源 (全方向) |
| 1 | Directional | 平行光 (太阳) |
| 2 | Spot | 聚光灯 (锥体) |
| 3 | Area | 面光源 (柔光) |
| 4 | Environment | 环境光 |

## VOP 节点类型

详细文档: doc/07-vop-nodes.md

### 材质节点

| 节点 | 类型名 | 网络 | 用途 |
|------|--------|------|------|
| Principled Shader | `principledshader::2.0` | /mat | PBR 标准材质 |
| Material Builder | `materialbuilder` | /mat | 自定义着色器网络 |
| Classic Shader | `classicshader` | /mat | 经典着色器 |

### Principled Shader 参数速查

| 参数组 | 参数名 | 范围 | 用途 |
|--------|--------|------|------|
| Base | `basecolor` | RGB | 基础颜色 |
| | `rough` | 0-1 | 粗糙度 |
| | `metallic` | 0-1 | 金属度 |
| | `ior` | 1.0-2.5 | 折射率 |
| Specular | `reflect` | 0-1 | 反射强度 |
| | `reflecttint` | 0-1 | 反射着色 |
| SSS | `sss` | 0-1 | 次表面散射 |
| | `sssdist` | float | 散射距离 |
| Transparency | `transparency` | 0-1 | 透明度 |
| Coat | `coat` | 0-1 | 涂层强度 |
| | `coatrough` | 0-1 | 涂层粗糙 |
| Emission | `emitcolor` | RGB | 发光颜色 |
| | `emitint` | float | 发光强度 |
| Displacement | `dispTex_texture` | path | 位移贴图 |
| Normal | `baseNormal_texture` | path | 法线贴图 |
| Texture | `basecolor_texture` | path | 颜色贴图 |
| | `rough_texture` | path | 粗糙度贴图 |

### VOP 数学/工具节点

| 分类 | 节点类型名 |
|------|-----------|
| 算术 | `add`, `multiply`, `subtract`, `divide`, `negate`, `abs`, `pow`, `sqrt` |
| 三角函数 | `sin`, `cos`, `tan`, `asin`, `acos`, `atan` |
| 向量 | `dot`, `cross`, `normalize`, `length`, `distance`, `reflect`, `refract` |
| 转换 | `vectofloat`, `floattovec`, `hsvtorgb`, `rgbtohsv` |
| 限制/映射 | `clamp`, `fit`, `smooth`, `floor`, `ceil`, `frac`, `sign` |
| 噪声 | `unifiednoise`, `aanoise`, `curlnoise`, `turbnoise` |
| 纹理 | `texture`, `envmap` |
| 图案 | `checker`, `rings`, `stripes`, `bricks` |
| 颜色 | `rampparm`, `colormix`, `luminance`, `gamma`, `complement` |
| 逻辑 | `twoway`, `compare`, `and`, `or`, `not` |
| 绑定 | `bind`, `bindexport`, `constant`, `parameter` |
| 代码 | `snippet` (VEX 代码片段) |
| **MaterialX** | |
| 材质 | `mtlxstandard_surface`, `mtlxgltf_pbr`, `mtlxunlit_surface` |
| 纹理 | `mtlximage`, `mtlxtiledimage`, `mtlxnormalmap` |
| 噪声 | `mtlxnoise2d`, `mtlxnoise3d`, `mtlxfractal3d`, `mtlxcellnoise3d` |
| 数学 | `mtlxadd`, `mtlxmultiply`, `mtlxsubtract`, `mtlxpower`, `mtlxabs` |
| 颜色 | `mtlxmix`, `mtlxremap`, `mtlxcontrast`, `mtlxluminance` |
| UV | `mtlxtexcoord`, `mtlxplace2d`, `mtlxrotate2d` |
| 转换 | `mtlxconvert`, `mtlxseparate3`, `mtlxcombine3` |
| **工具/绑定** | |
| 全局变量 | `geometryvopglobal` (SOP), `volumevopglobal` (Volume), `global` (Surface) |
| 输出 | `geometryvopoutput` (SOP), `surface_output` (Material), `output` (通用) |
| 绑定 | `bind` (读属性), `bindexport` (写属性) |
| 合并 | `collect` (多着色器 → 单材质) |
| **USD/Karma** | |
| USD 预览 | `usdpreviewsurface`, `usduvtexture`, `usdprimvarreader` |
| Karma 材质 | `karmamaterialbuilder` (过滤 Tab 菜单) |
| Karma 毛发 | `kma_hair`, `kma_fur` |
| Karma 体积 | `kma_volume`, `kma_pyro_shader`, `kma_cloud_material` |
| Karma 工具 | `kma_aov`, `kma_material_properties`, `kma_hex_tiling` |
| **MaterialX BSDF** | |
| 低级 BSDF | `mtlxburley_diffuse_bsdf`, `mtlxconductor`, `mtlxdielectric` |
| 表面 | `mtlxsurface`, `mtlxsurfacematerial`, `mtlxdisplacement` |
| OpenPBR | `mtlxopen_pbr_surface` |
| 图案 | `mtlxcheckerboard`, `mtlxgrid`, `mtlxhexagon`, `mtlxcrosshatch` |
| 坐标 | `mtlxtexcoord`, `mtlxgeompropvalue`, `mtlxgeomcolor`, `mtlxposition` |
| Ramp | `mtlxcolorramp`, `mtlxfloatramp` |
| **专用着色器** | |
| 毛发 | `hairshader`, `hairmodel`, `kma_hair`, `kma_fur` |
| 体积 | `materialbuilder` (volume_output), `kma_volume`, `kma_pyro_shader` |

## COP2 节点类型

详细文档: doc/08-cop-nodes.md

### 生成类

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| Color | `color` | 纯色图像 | colorr/g/b, size |
| Ramp | `ramp` | 渐变 | type |
| Noise | `noise` | 噪声 | roughness, turb, freq |
| Checker | `checker` | 棋盘格 | |
| File | `file` | 读取图片 | filename |

### 合成类

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| Composite | `composite` | 通用合成 | compop (0=Over...13=Xor) |
| Over | `over` | Over 合成 | |
| Layer | `layer` | 多层合成 | |
| Merge | `merge` | 序列合并 | |

### 滤镜类

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| Blur | `blur` | 模糊 | size, type |
| Sharpen | `sharpen` | 锐化 | amount |
| Defocus | `defocus` | 散焦 | |
| Edge Detect | `edgedetect` | 边缘检测 | type |
| Median | `median` | 中值滤波 | |
| Dilate/Erode | `dilate` | 膨胀侵蚀 | size, type |
| Glow | `glow` | 辉光 | size, gain |
| Radial Blur | `radialblur` | 径向/角度模糊 | size, cx, cy |
| Velocity Blur | `velocityblur` | 运动矢量模糊 | |
| Grain | `grain` | 噪点 | |
| Emboss | `emboss` | 浮雕 | |
| DoF | `dof` | 景深遮罩 | |

### 抠像/Keying 类

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| Chroma Key | `chromakey` | 色度抠像 | hue, huerange, sat |
| Luma Key | `lumakey` | 亮度抠像 | |
| Luma Matte | `lumamatte` | 亮度→Alpha | |
| Geo Key | `geokey` | 几何信息抠像 | |

### VEX/VOP 处理

| 节点 | 类型名 | 用途 |
|------|--------|------|
| VOP COP2 Filter | `vopcop2filter` | VOP 网络处理像素 |
| VOP COP2 Generator | `vopcop2gen` | VOP 网络生成图像 |
| VEX COP2 Filter | `vexcop2filter` | VEX 代码处理像素 |

### 颜色调整类

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| Color Correct | `colorcorrect` | 颜色校正 | gamma/gain/sat per region |
| HSV | `hsv` | 色相/饱和度 | hue, sat, val |
| Gamma | `gamma` | Gamma | gamma |
| Level | `level` | 色阶 | white, black, align |
| Bright | `bright` | 亮度 | bright, gain |
| LUT | `lut` | 查找表 | file |

### 变换类

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| Transform | `xform` | 2D 变换 | tx/ty, sx/sy, rot |
| Crop | `crop` | 裁剪 | lx, rx, by, ty |
| Scale | `scale` | 缩放分辨率 | scale |
| Flip | `flip` | 翻转 | flipx, flipy |
| Tile | `tile` | 平铺 | tiles |

### 通道类

| 节点 | 类型名 | 用途 |
|------|--------|------|
| Channel Copy | `channelcopy` | 通道复制 |
| Premultiply | `premultiply` | 预乘 Alpha |
| Unpremultiply | `unpremultiply` | 反预乘 |
| Shuffle | `shuffle` | 通道重排 |
| Switch Alpha | `switchalpha` | Alpha 切换 |

### Composite 操作类型 (compop)

| 值 | 操作 | 公式 |
|----|------|------|
| 0 | Over | Fg + Bg(1-FgA) |
| 1 | Under | Fg(1-BgA) + Bg |
| 2 | Atop | Fg·BgA + Bg(1-FgA) |
| 3 | Inside | Fg·BgA |
| 4 | Outside | Fg(1-BgA) |
| 5 | Screen | Fg + Bg - Fg·Bg |
| 6 | Add | Fg + Bg |
| 7 | Subtract | Bg - Fg |
| 8 | Diff | |Fg - Bg| |
| 9 | Multiply | Fg · Bg |
| 10 | Min | min(Fg, Bg) |
| 11 | Max | max(Fg, Bg) |
| 12 | Average | (Fg + Bg) / 2 |
| 13 | Xor | Fg(1-BgA) + Bg(1-FgA) |
