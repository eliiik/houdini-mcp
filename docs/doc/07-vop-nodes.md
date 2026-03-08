# VOP Nodes — VEX 操作与材质系统

VOP (VEX OPerator) 节点提供可视化 VEX 编程和材质/着色器构建能力。

## hou.VopNode 类

```python
vop = hou.node("/mat/principledshader1")

# === 着色器/代码生成 ===
vop.shaderName()                           # 着色器名称
vop.shaderString(render_type="BSDF")       # 着色器名+参数值 (用于渲染器指定)
vop.shaderType()                           # hou.shaderType 枚举
vop.shaderCode(shader_type=hou.shaderType.Surface)  # 生成的 VEX 代码
vop.shaderLanguageName()                   # 着色语言名称
vop.setShaderLanguageName(language)        # 设置着色语言 → bool
vop.isCompiled()                           # 是否已编译

# === 输入/输出数据类型 ===
vop.inputDataTypes()                       # 所有输入连接器数据类型 tuple
vop.outputDataTypes()                      # 所有输出连接器数据类型 tuple

# === 输入组与可见性 ===
vop.inputIndexOrder()                      # 输入端口排列顺序
vop.inputGroupNames()                      # 输入组名 tuple
vop.inputsInGroup("Specular")              # 指定组内的输入索引 tuple
vop.isInputGroupExpanded("Specular")       # 输入组是否展开
vop.setInputGroupExpanded("Specular", True)
vop.isInputVisible("specular_color")       # 输入是否可见
vop.setInputVisible("specular_color", True)
vop.outputIndexOrder()                     # 输出端口排列顺序

# === 参数生成器 ===
# 为未连接的输入自动创建 Parameter/Constant VOP
new_vop = vop.insertParmGenerator("basecolor", hou.vopParmGenType.Parameter, True)
all_new = vop.insertParmGeneratorsForAllInputs(hou.vopParmGenType.Parameter, True)
# all_new → dict[input_name, created VopNode]
vop.deleteIndependentInputNodes(0)         # 删除仅连接到此输入的节点链
vop.parmDefinerNode()                      # Parameter VOP 的定义节点

# === Bypass ===
vop.isBypassable()                         # 是否可 bypass
vop.isBypassed()                           # 当前是否 bypass
vop.bypass(True)                           # 开启 bypass
vop.bypassOutputName()                     # bypass 时通过的输入名
```

### VOP 着色器类型 (hou.shaderType)

| 值 | 类型 | 用途 |
|----|------|------|
| `hou.shaderType.Surface` | 表面着色器 | 最常用 |
| `hou.shaderType.SurfaceShadow` | 表面阴影 | |
| `hou.shaderType.Displacement` | 位移 | |
| `hou.shaderType.Geometry` | 几何 | |
| `hou.shaderType.Interior` | 内部 | |
| `hou.shaderType.Light` | 灯光 | |
| `hou.shaderType.LightShadow` | 灯光阴影 | |
| `hou.shaderType.Atmosphere` | 大气 | |
| `hou.shaderType.BSDF` | BSDF | 物理渲染 |
| `hou.shaderType.CVEXShader` | CVEX | 通用 VEX |

## 材质网络 (/mat)

Houdini 的材质系统位于 `/mat` 网络中。

```python
mat = hou.node("/mat")

# 创建 Principled Shader (最常用的 PBR 材质)
shader = mat.createNode("principledshader::2.0", "my_material")
shader.setParms({
    # 基础属性
    "basecolor": (0.8, 0.2, 0.1),      # 基础颜色
    "basecolorr": 0.8,                  # 或单独设置 RGB
    "basecolorg": 0.2,
    "basecolorb": 0.1,
    "ior": 1.5,                          # 折射率

    # 粗糙度和金属度
    "rough": 0.3,                        # 粗糙度 (0=镜面, 1=漫射)
    "metallic": 0.0,                     # 金属度 (0=电介质, 1=金属)

    # 高光
    "reflect": 1.0,                      # 反射强度
    "reflecttint": 0.0,                  # 反射颜色偏向基础色

    # 次表面散射
    "sss": 0.0,                          # SSS 强度
    "sssdist": 0.1,                      # 散射距离
    "ssscolor": (1.0, 0.5, 0.3),        # SSS 颜色

    # 透明度/折射
    "transparency": 0.0,                 # 透明度
    "transcolor": (1, 1, 1),            # 透射颜色
    "transdist": 0.1,                    # 透射距离

    # 涂层
    "coat": 0.0,                         # 涂层强度
    "coatrough": 0.1,                    # 涂层粗糙度

    # 发光
    "emitcolor": (0, 0, 0),             # 发光颜色
    "emitint": 0.0,                      # 发光强度

    # 法线贴图
    "baseBumpAndNormal_enable": 1,
    "baseBumpAndNormal_type": "normal",  # "bump" 或 "normal"
    "baseNormal_texture": "/path/normal.exr",
    "baseNormal_scale": 1.0,

    # 位移
    "dispTex_enable": 1,
    "dispTex_texture": "/path/disp.exr",
    "dispTex_offset": 0.5,
    "dispTex_scale": 0.05,

    # 纹理
    "basecolor_useTexture": 1,
    "basecolor_texture": "/path/albedo.exr",
    "rough_useTexture": 1,
    "rough_texture": "/path/roughness.exr",
})
```

### Material Builder
用于构建自定义着色器网络。

```python
mat = hou.node("/mat")

# 创建 Material Builder
builder = mat.createNode("materialbuilder", "custom_shader")

# 内部节点
# 自动创建的节点: surface_output, properties
# Global VOP 提供着色上下文变量

# 添加纹理查找
tex = builder.createNode("texture", "base_tex")
tex.setParms({
    "map": "/path/to/texture.exr",
    "srccolorspace": "srgb",
})

# 添加噪声
noise = builder.createNode("unifiednoise", "detail_noise")
noise.setParms({
    "type": 0,                  # 0=Perlin, 1=Simplex, 2=Value
    "freq": (5, 5, 5),
    "offset": (0, 0, 0),
    "amp": 1.0,
    "rough": 0.5,
    "oct": 8,
})

# 连接到输出
output = builder.node("surface_output")
# 通过 VOP 连线定义着色逻辑
```

## VOP 上下文类型

VOP 节点可以在不同上下文中工作：

| 上下文 | 用途 | Global 变量 |
|-------|------|------------|
| Surface | 表面着色器 | P, N, Cf, Of, uv, I, dPds, dPdt |
| Displacement | 位移着色器 | P, N, uv |
| Light | 灯光着色器 | P, Cl |
| Shadow | 阴影着色器 | P, Cl |
| Fog | 雾效着色器 | P |
| CVEX | 通用 VEX | 取决于绑定 |
| SOP | SOP 上下文 | P, N, Cd, uv, ptnum, numpt, primnum, numprim |

## 常用 VOP 节点类型

### 数学运算

```python
# 创建 VOP 节点 (在 materialbuilder 或 attribvop 内)
parent = builder  # 或 attribvop 节点

add = parent.createNode("add")           # 加法
multiply = parent.createNode("multiply") # 乘法
subtract = parent.createNode("subtract") # 减法
divide = parent.createNode("divide")     # 除法
negate = parent.createNode("negate")     # 取反
abs_node = parent.createNode("abs")      # 绝对值
pow_node = parent.createNode("pow")      # 幂
sqrt_node = parent.createNode("sqrt")    # 平方根
sin_node = parent.createNode("sin")      # 正弦
cos_node = parent.createNode("cos")      # 余弦
floor_node = parent.createNode("floor")  # 取整
ceil_node = parent.createNode("ceil")    # 上取整
clamp = parent.createNode("clamp")       # 限制范围
fit = parent.createNode("fit")           # 线性映射
smooth_node = parent.createNode("smooth") # 平滑阶梯
```

### 向量操作

```python
dot = parent.createNode("dot")           # 点积
cross = parent.createNode("cross")       # 叉积
normalize = parent.createNode("normalize") # 归一化
length = parent.createNode("length")     # 长度
distance = parent.createNode("distance") # 距离
reflect = parent.createNode("reflect")   # 反射
refract = parent.createNode("refract")   # 折射
vectofloat = parent.createNode("vectofloat") # 向量分解为分量
floattovec = parent.createNode("floattovec") # 分量合成向量
```

### 噪声

```python
# Unified Noise (推荐)
noise = parent.createNode("unifiednoise")
noise.setParms({
    "type": 0,        # 0=Perlin, 1=Original Perlin, 2=Simplex, 3=Sparse Convolution,
                       # 4=Flow, 5=Alligator, 6=Worley(Cellular), 7=VoronoiF1
    "freq": (5, 5, 5),
    "offset": (0, 0, 0),
    "amp": 1.0,
    "rough": 0.5,
    "oct": 8,
    "lacunarity": 2.0,
    "clamp_output": 0,  # 是否限制输出
})

# 其他噪声
aanoise = parent.createNode("aanoise")           # 抗锯齿噪声
curlnoise = parent.createNode("curlnoise")       # 旋度噪声 (流体模拟)
turbnoise = parent.createNode("turbnoise")        # 湍流噪声
```

### 纹理

```python
texture = parent.createNode("texture")
texture.setParms({
    "map": "/path/to/texture.exr",
    "srccolorspace": "srgb",           # sRGB 输入
    "wrap": "repeat",                   # repeat, clamp, decal, streak, mirror
})

# 环境贴图
envmap = parent.createNode("envmap")
envmap.setParms({
    "map": "/path/hdri.exr",
})
```

### 颜色

```python
ramp = parent.createNode("rampparm")        # Ramp 参数
colormix = parent.createNode("colormix")    # 颜色混合
hsvtorgb = parent.createNode("hsvtorgb")    # HSV→RGB
rgbtohsv = parent.createNode("rgbtohsv")    # RGB→HSV
luminance = parent.createNode("luminance")  # 亮度
gamma = parent.createNode("gamma")          # Gamma 校正
complement = parent.createNode("complement") # 互补色
```

### 模式/图案

```python
checker = parent.createNode("checker")       # 棋盘格
rings = parent.createNode("rings")           # 环形图案
stripes = parent.createNode("stripes")       # 条纹
brick = parent.createNode("bricks")          # 砖块图案
```

### 条件/逻辑

```python
twoway = parent.createNode("twoway")         # if-else 开关
compare = parent.createNode("compare")       # 比较
and_node = parent.createNode("and")          # 逻辑与
or_node = parent.createNode("or")            # 逻辑或
not_node = parent.createNode("not")          # 逻辑非
```

### 工具节点

```python
bind = parent.createNode("bind")              # 绑定属性输入
bind_export = parent.createNode("bindexport") # 绑定属性输出
constant = parent.createNode("constant")      # 常量
parameter = parent.createNode("parameter")    # 参数 (可提升到界面)
subnet = parent.createNode("subnet")          # 子网络
snippet = parent.createNode("snippet")        # VEX 代码片段

# Snippet VOP - 直接写 VEX 代码
snippet = parent.createNode("snippet")
snippet.setParms({
    "snippet": '''
        vector noise_pos = P * freq;
        float n = noise(noise_pos);
        Cd = set(n, n*0.8, n*0.5);
    '''
})
```

## Attribute VOP 工作流

在 SOP 层级用 VOP 网络操作几何属性：

```python
geo_node = hou.node("/obj/geo1")

# 创建 Attribute VOP
attribvop = geo_node.createNode("attribvop")
attribvop.setParms({"bindclass": 0})  # 0=Detail, 1=Point, 2=Prim, 3=Vertex

# 内部会有 global1 (输入) 和 geometryvopoutput1 (输出)
# 在内部创建 VOP 节点进行处理

# 例: 添加噪声位移
noise = attribvop.createNode("unifiednoise")
add = attribvop.createNode("add")

global_node = attribvop.node("geometryvopglobal1")
output_node = attribvop.node("geometryvopoutput1")

# 连接: global.P → noise.pos, global.P + noise → output.P
noise.setInput(0, global_node, 0)   # pos ← P
add.setInput(0, global_node, 0)     # input1 ← P
add.setInput(1, noise, 0)           # input2 ← noise
output_node.setInput(0, add, 0)     # P ← add

attribvop.layoutChildren()
```

## VOP 工具节点详解

### Global / Output VOPs

每个 VOP 网络自动包含 Global（输入）和 Output（输出）节点：

```python
# SOP Attribute VOP 内部
attribvop = geo_node.createNode("attribvop")
global_vop = attribvop.node("geometryvopglobal1")  # 提供 P, N, Cd, ptnum, etc.
output_vop = attribvop.node("geometryvopoutput1")   # 写回 P, N, Cd, v, etc.

# Material Builder 内部
builder = mat.createNode("materialbuilder", "my_mat")
# global_vop 提供 P, N, I, uv, Time 等上下文变量
# surface_output 定义着色器输出 (Cf, Of, F, etc.)
```

### Bind / Bind Export

```python
# bind — 读取几何属性到 VEX
bind = parent.createNode("bind", "read_force")
bind.setParms({
    "parmname": "force",          # 属性名
    "parmtype": 2,                # 0=float, 1=int, 2=vector, 3=vector4, 4=matrix3, 5=matrix, 6=string
    "usedefault": 1,              # 属性不存在时使用默认值
    "default": (0, 0, 0),         # 默认值
})

# bindexport — 写回属性
bind_export = parent.createNode("bindexport", "write_Cd")
bind_export.setParms({
    "parmname": "Cd",
    "parmtype": 2,                # vector
})

# 读取组成员: group_<name> 绑定返回 0/1
bind_group = parent.createNode("bind", "read_group")
bind_group.setParms({"parmname": "group_selected", "parmtype": 1})  # int
```

### Parameter VOP

```python
# parameter — 定义暴露到 UI 的着色器参数
param = parent.createNode("parameter", "roughness_param")
param.setParms({
    "parmname": "roughness",
    "parmlabel": "Roughness",
    "parmtype": 0,                # float
    "floatdef": 0.5,              # 默认值
    "rangeflt": (0, 1),           # 范围
})
# 参数可提升到 HDA 界面
```

### Collect VOP

```python
# collect — 合并多个着色器输出为一个材质
# 用法: 将 surface_output 和 displace_output 连接到 collect
collect = builder.createNode("collect")
# 类似 MaterialX 的 mtlxsurfacematerial
```

## VEX 数据类型与连线颜色

| 类型 | VOP 连线颜色 | 描述 |
|------|-------------|------|
| `float` | 绿色 | 标量 |
| `int` | 红色 | 整数 |
| `vector` | 蓝色 | 3 分量 (位置/颜色/法线) |
| `vector2` | — | 2 分量 |
| `vector4` | 青色 | 4 分量 (四元数) |
| `matrix3` | — | 3×3 矩阵 |
| `matrix` | 紫色 | 4×4 矩阵 |
| `string` | 黄色 | 字符串 (路径/名称) |
| `bsdf` | 白/灰 | BSDF 函数 |
| `dict` | — | 字典 |
| `struct` | 自定义 | 用户定义结构体 |

## VOP 网络节点 (VopNet)

```python
# 获取 VOP 网络类型信息
vopnet = hou.node("/mat/principledshader1")
if hasattr(vopnet, 'shaderName'):
    print(vopnet.shaderName())

# VOP 节点输入/输出端口
for i, name in enumerate(vop.inputNames()):
    print(f"Input {i}: {name}")
for i, name in enumerate(vop.outputNames()):
    print(f"Output {i}: {name}")

# VOP 连线
vop.setInput(input_index, source_vop, source_output_index)
```

## 材质指定

```python
# 通过对象参数
obj = hou.node("/obj/geo1")
obj.parm("shop_materialpath").set("/mat/my_material")

# 通过基元属性 (逐面材质)
# 在 SOP 层级设置 shop_materialpath 基元属性
wrangle = geo_node.createNode("attribwrangle")
wrangle.setParms({
    "class": 2,  # Prim
    "snippet": '''
        if (@primnum % 2 == 0)
            s@shop_materialpath = "/mat/material_a";
        else
            s@shop_materialpath = "/mat/material_b";
    '''
})

# 或用 Material SOP
material = geo_node.createNode("material")
material.setParms({
    "shop_materialpath1": "/mat/my_material",
    "group1": "top_faces",   # 可选：仅应用到组
})
```

## MaterialX 材质 (Houdini 19.5+/Solaris)

MaterialX 是 USD/Solaris 管线的标准材质格式。

```python
mat = hou.node("/mat")

# MaterialX Standard Surface (USD 标准材质)
mtlx = mat.createNode("mtlxstandard_surface", "mtlx_material")
mtlx.setParms({
    "base": 1.0,                        # 基础权重
    "base_color": (0.8, 0.2, 0.1),     # 基础颜色
    "specular": 1.0,                     # 高光权重
    "specular_roughness": 0.3,           # 高光粗糙度
    "specular_color": (1, 1, 1),        # 高光颜色
    "specular_ior": 1.5,                 # 折射率
    "metalness": 0.0,                    # 金属度
    "coat": 0.0,                         # 涂层
    "coat_roughness": 0.1,              # 涂层粗糙度
    "emission": 0.0,                     # 发光权重
    "emission_color": (1, 1, 1),        # 发光颜色
    "subsurface": 0.0,                   # SSS 权重
    "thin_walled": False,                # 薄壁模式
    "opacity": (1, 1, 1),              # 不透明度
})

# MaterialX 纹理节点
mtlx_image = mat.createNode("mtlximage", "albedo_tex")
mtlx_image.setParms({
    "file": "/path/to/texture.exr",
    "uaddressmode": "periodic",          # periodic, clamp, mirror
    "vaddressmode": "periodic",
})

# MaterialX 法线贴图
mtlx_normalmap = mat.createNode("mtlxnormalmap", "normal_map")

# MaterialX 噪声
mtlx_noise = mat.createNode("mtlxfractal3d", "noise")

# MaterialX 颜色操作
mtlx_mix = mat.createNode("mtlxmix", "color_mix")
mtlx_remap = mat.createNode("mtlxremap", "remap")
mtlx_contrast = mat.createNode("mtlxcontrast", "contrast")
```

### 常用 MaterialX VOP 节点

| 分类 | 节点类型名 | 用途 |
|------|-----------|------|
| 材质 | `mtlxstandard_surface` | USD 标准表面 |
| | `mtlxgltf_pbr` | glTF PBR 材质 |
| | `mtlxunlit_surface` | 无光照表面 |
| 纹理 | `mtlximage` | 纹理图像 |
| | `mtlxtiledimage` | 平铺纹理 |
| | `mtlxnormalmap` | 法线贴图 |
| 噪声 | `mtlxnoise2d` / `mtlxnoise3d` | 2D/3D 噪声 |
| | `mtlxfractal3d` | 分形噪声 |
| | `mtlxcellnoise2d` / `mtlxcellnoise3d` | 细胞噪声 |
| 数学 | `mtlxadd`, `mtlxmultiply`, `mtlxsubtract` | 算术 |
| | `mtlxdotproduct`, `mtlxcrossproduct` | 向量运算 |
| | `mtlxnormalize`, `mtlxmagnitude` | 向量工具 |
| | `mtlxpower`, `mtlxabs`, `mtlxfloor`, `mtlxceil` | 数学函数 |
| 颜色 | `mtlxmix` | 颜色混合 |
| | `mtlxremap` | 值重映射 |
| | `mtlxcontrast` | 对比度 |
| | `mtlxhsvtorgb`, `mtlxrgbtohsv` | 颜色空间 |
| | `mtlxluminance` | 亮度 |
| 转换 | `mtlxconvert` | 类型转换 |
| | `mtlxseparate2` / `mtlxseparate3` / `mtlxseparate4` | 分解分量 |
| | `mtlxcombine2` / `mtlxcombine3` / `mtlxcombine4` | 组合分量 |
| UV | `mtlxtexcoord` | UV 坐标 |
| | `mtlxplace2d` | UV 放置 |
| | `mtlxrotate2d` | UV 旋转 |
| 逻辑 | `mtlxifgreater`, `mtlxifequal` | 条件判断 |
| | `mtlxswitch` | 多路切换 |

### MaterialX BSDF / 表面构造节点

```python
# 低级 BSDF 节点 (用于自定义着色器)
burley = parent.createNode("mtlxburley_diffuse_bsdf")    # Burley 漫射
conductor = parent.createNode("mtlxconductor")            # 金属 Fresnel 反射
dielectric = parent.createNode("mtlxdielectric")          # 电介质 Fresnel
schlick = parent.createNode("mtlxgeneralized_schlick_bsdf")  # 通用 Schlick

# 表面构造器 (连接 BSDF → surface → surfacematerial)
surface = parent.createNode("mtlxsurface")                # 表面构造器
thin_surface = parent.createNode("mtlxthin_surface")      # 薄壁表面
surf_mat = parent.createNode("mtlxsurfacematerial")       # 顶层材质节点

# 位移
disp = parent.createNode("mtlxdisplacement")              # 位移着色器
# 连接: displacement → surfacematerial.displacementshader

# OpenPBR Surface (Standard Surface 的演进版本)
openpbr = parent.createNode("mtlxopen_pbr_surface")
```

### MaterialX 图案/纹理节点

```python
# 程序化图案
checker = parent.createNode("mtlxcheckerboard")           # 棋盘格
grid = parent.createNode("mtlxgrid")                      # 网格
hexagon = parent.createNode("mtlxhexagon")                # 六边形
circles = parent.createNode("mtlxcircles2d")              # 圆形图案
crosshatch = parent.createNode("mtlxcrosshatch")          # 交叉线

# Ramp
color_ramp = parent.createNode("mtlxcolorramp")           # 颜色渐变
float_ramp = parent.createNode("mtlxfloatramp")           # 浮点渐变

# 颜色调整
color_correct = parent.createNode("mtlxcolorcorrect")     # 颜色校正
hsv_adjust = parent.createNode("mtlxhsvadjust")           # HSV 调整

# Unified Noise
unified = parent.createNode("mtlxunifiednoise2d")         # 统一噪声
```

### MaterialX 几何/坐标节点

```python
texcoord = parent.createNode("mtlxtexcoord")              # UV 坐标
geomprop = parent.createNode("mtlxgeompropvalue")          # 读取几何属性
geomcolor = parent.createNode("mtlxgeomcolor")             # 顶点颜色
normal = parent.createNode("mtlxnormal")                   # 法线
position = parent.createNode("mtlxposition")               # 位置
facing = parent.createNode("mtlxfacingratio")              # 面向比率 (dot(N,V))
tangent = parent.createNode("mtlxtangent")                 # 切线
```

## USD Preview Surface

USD 交换格式的标准着色器：

```python
mat = hou.node("/mat")

# USD Preview Surface (USD 通用着色器)
usd_preview = mat.createNode("usdpreviewsurface", "usd_mat")
usd_preview.setParms({
    "diffuseColor": (0.8, 0.2, 0.1),
    "metallic": 0.0,
    "roughness": 0.5,
    "ior": 1.5,
    "opacity": 1.0,
    "emissiveColor": (0, 0, 0),
})

# USD 纹理
usd_tex = mat.createNode("usduvtexture", "albedo")
usd_tex.setParms({"file": "/path/to/texture.exr"})

# USD Primvar Reader (读取几何属性)
usd_primvar = mat.createNode("usdprimvarreader", "read_uv")
usd_primvar.setParms({"varname": "st"})  # UV 坐标
```

## Karma 专用 VOPs

```python
mat = hou.node("/mat")

# Karma Material Builder (过滤 Tab 菜单，仅显示兼容节点)
karma_builder = mat.createNode("karmamaterialbuilder", "karma_mat")

# Karma 毛发
karma_hair = karma_builder.createNode("kma_hair")
karma_fur = karma_builder.createNode("kma_fur")      # 含 medulla 支持

# Karma 体积
karma_vol = karma_builder.createNode("kma_volume")    # 含二级散射
karma_pyro = karma_builder.createNode("kma_pyro_shader")  # Pyro 专用

# Karma 预设体积材质
smoke_mat = karma_builder.createNode("kma_pyro_smoke_material")
fire_mat = karma_builder.createNode("kma_pyro_fire_material")
cloud_mat = karma_builder.createNode("kma_cloud_material")  # 多次散射云

# Karma 工具
karma_aov = karma_builder.createNode("kma_aov")       # 自动 RenderVar AOV
karma_props = karma_builder.createNode("kma_material_properties")  # 渲染属性
karma_hex = karma_builder.createNode("kma_hex_tiling")  # 无缝六边形平铺
```

## 体积着色器

```python
mat = hou.node("/mat")

# Volume 着色器 (用于体积渲染，如云/雾/烟)
vol_shader = mat.createNode("materialbuilder", "volume_shader")
# 内部需要 volume_output 节点而非 surface_output

# Cloud/Fog VOP 网络
# 使用 bind VOP 绑定 density, temperature 等体积属性
bind_density = vol_shader.createNode("bind", "density_bind")
bind_density.setParms({"parmname": "density", "parmtype": 0})  # float

# 或使用 Principled Volume
princ_vol = mat.createNode("principledshader::2.0", "volume_mat")
# Principled Shader 有体积模式参数 (需要在网络内部切换)
```

## 毛发着色器

```python
mat = hou.node("/mat")

# Hair Shader
hair = mat.createNode("hairshader", "hair_mat")
hair.setParms({
    "rootcolor": (0.1, 0.05, 0.02),     # 根部颜色
    "tipcolor": (0.3, 0.2, 0.1),        # 尖端颜色
    "diffuseintensity": 0.8,
    "randomhuerange": 10,                # 随机色相范围
    "randomsatrange": 0.2,
    "randomintrange": 0.3,
    "specintensity1": 0.6,               # 主高光
    "specshift1": 5,
    "specintensity2": 0.3,               # 次高光
    "specshift2": -5,
})
```

## VOP 网络上下文完整参考

| 网络位置 | VOP 上下文 | Global VOP 提供 | Output VOP |
|----------|-----------|-----------------|------------|
| `/mat/` Material Builder | Surface/Displace | P, N, I, Cf, Of, uv, Time | `surface_output` |
| SOP Attribute VOP | SOP | P, N, Cd, ptnum, numpt, Time | `geometryvopoutput` |
| DOP POP VOP | DOP Particle | P, v, life, age, id, Time | `geometryvopoutput` |
| COP2 VOP Generator | COP | IX, IY, RESX, RESY | `output_color` |
| CVEX Shader | CVEX | 取决于绑定 | `output` |

## SHOP vs /mat

- **SHOP** (Shader OPerator): 旧版着色器系统，路径 `/shop/`
- **/mat**: 新版材质网络（推荐），路径 `/mat/`
- 两者可以互通，但新项目应使用 `/mat`
- Solaris/USD 工作流使用 `/mat` + MaterialLibrary LOP
- 第三方渲染器 (如 Redshift) 可能仍使用 `redshift_vopnet` 在 `/shop` 中

```python
# 创建 /mat 网络
mat_net = hou.node("/mat")
if mat_net is None:
    mat_net = hou.node("/").createNode("matnet", "mat")
```

### SHOP 时代仍常用的节点

```python
# materialbuilder — SHOP 的 VOP 替代品，仍为 VEX 渲染器主力
builder = mat.createNode("materialbuilder", "custom_mat")

# principledshader::2.0 — VEX uber-shader，覆盖 99% 需求 (SSS/折射/位移/多层反射)
shader = mat.createNode("principledshader::2.0", "pbr_mat")

# collect VOP — 合并 surface + displacement 输出为单一材质
# layer VOPs — layercomposite, layermix, layerpack, layerunpack 用于着色器分层
```

### 现代材质路径选择

| 渲染器 | 材质系统 | 位置 |
|--------|---------|------|
| Mantra | Principled Shader / Material Builder | `/mat` |
| Karma XPU | MaterialX (mtlxstandard_surface) | `/mat` → Material Library LOP |
| Karma CPU | MaterialX 或 VEX | `/mat` → Material Library LOP |
| Redshift | RS Material Builder | `/shop` (redshift_vopnet) |
| USD 交换 | USD Preview Surface | `/mat` |
