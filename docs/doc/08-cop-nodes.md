# COP2 Nodes — 合成与图像处理

COP (Compositing OPerator) 是 Houdini 的 2D 图像处理系统。默认网络路径为 `/img/`。

> **注意**: Houdini 20.5+ 推出了 Copernicus (新一代 COP)。旧 COP2 节点仍可用但将来会被替代。本文档主要覆盖 COP2 系统。

## hou.Cop2Node 类

```python
cop = hou.node("/img/img1/color1")

# 读取像素数据
pixels = cop.allPixels("C")                    # 返回 float tuple (R,G,B,R,G,B,...)
pixel_str = cop.allPixelsAsString("C")         # 返回二进制字符串 (更快)
pixels_a = cop.allPixels("A")                  # Alpha 通道

# 使用 numpy 高效处理
import numpy as np
import array
str_data = cop.allPixelsAsString("C")
float_data = array.array("f", str_data)
arr = np.array(float_data).reshape(-1, 3)      # (height*width, 3)

# 分辨率
res = cop.xRes(), cop.yRes()
depth = cop.depth()                             # 位深度

# 指定帧
pixels_at_frame = cop.allPixelsAsString("C", frame=24)

# 序列信息
cop.sequenceStartFrame()
cop.sequenceEndFrame()
cop.sequenceFrameLength()

# 平面 (Planes)
cop.planes()                                    # 所有平面名称
# 常见: "C" (Color), "A" (Alpha), "P" (Position), "N" (Normal), "Z" (Depth)
```

## Python COP

可以用 Python 定义自定义 COP 节点。

```python
# 在 Python COP 的代码中:
node = hou.pwd()
cop = node.inputs()[0]              # 获取第一个输入 COP

# 读取输入像素
input_pixels = cop.allPixelsAsString("C")

# 处理像素 (使用 numpy)
import numpy as np
import array
width, height = node.xRes(), node.yRes()

data = np.frombuffer(input_pixels, dtype=np.float32).reshape(height, width, 3)
# 例: 反转颜色
processed = 1.0 - data
output = processed.astype(np.float32).tobytes()

# 写入输出
node.setPixelsOfCookingPlaneFromString(output)
```

### Python COP 分辨率控制

```python
# 如果需要改变分辨率，实现 resolution 函数
def resolution():
    return (1920, 1080)  # 固定分辨率

# 默认使用第一个输入的分辨率
```

## COP2 节点类型

### 一、生成类 (Generators)

```python
img = hou.node("/img").createNode("img", "my_comp")

# Color — 生成纯色图像
color = img.createNode("color")
color.setParms({
    "colorr": 0.18, "colorg": 0.18, "colorb": 0.18,  # 中灰
    "alpha": 1.0,
    "size1": 1920, "size2": 1080,                      # 分辨率
    "depth": 3,  # 0=8bit, 1=16bit int, 2=32bit int, 3=16bit float, 4=32bit float
})

# Ramp — 渐变
ramp = img.createNode("ramp")
ramp.setParms({
    "type": 0,           # 0=Horizontal, 1=Vertical, 2=Circular, 3=Angular
    "ramp": None,        # 通过 UI 设置渐变控制点
})

# Noise — 噪声
noise = img.createNode("noise")
noise.setParms({
    "size1": 1920, "size2": 1080,
    "roughness": 0.5,
    "turb": 4,           # 湍流层数
    "amp": 1.0,
    "freq1": 5, "freq2": 5,
})

# Checker — 棋盘格
checker = img.createNode("checker")

# File — 读取图片
file_cop = img.createNode("file")
file_cop.setParms({
    "filename1": "$HIP/tex/albedo.exr",
    "missingfile": 0,    # 0=错误, 1=黑色, 2=棋盘格
})
```

### 二、合成类 (Compositing)

```python
# Composite — 通用合成
comp = img.createNode("composite")
# 输入 0: 前景 (Foreground)
# 输入 1: 背景 (Background)
comp.setParms({
    "compop": 0,         # 0=Over, 1=Under, 2=Atop, 3=Inside, 4=Outside,
                          # 5=Screen, 6=Add, 7=Subtract, 8=Diff, 9=Multiply,
                          # 10=Min, 11=Max, 12=Average, 13=Xor
    "imagescale": 1.0,   # 前景不透明度
    "usemask": 0,        # 使用遮罩
})

# Over — 简化的 Over 合成
over = img.createNode("over")

# Layer — 多层合成 (多输入)
layer = img.createNode("layer")
# 可以有多个输入，逐层 Over 合成

# Merge — 合并多个 COP 序列
merge = img.createNode("merge")
```

### 三、滤镜类 (Filters)

```python
# Blur — 模糊
blur = img.createNode("blur")
blur.setParms({
    "size1": 5, "size2": 5,     # 模糊半径
    "type": 0,                   # 0=Gaussian, 1=Box, 2=Bartlett
    "effect": 1.0,               # 效果强度
})

# Sharpen — 锐化
sharpen = img.createNode("sharpen")
sharpen.setParms({
    "size1": 3, "size2": 3,
    "amount": 0.5,
})

# Defocus — 散焦/景深
defocus = img.createNode("defocus")

# Edge Detect — 边缘检测
edge = img.createNode("edgedetect")
edge.setParms({
    "type": 0,                   # 0=Prewitt, 1=Sobel, 2=Robinson, 3=Kirsch
})

# Median — 中值滤波
median = img.createNode("median")

# Dilate/Erode — 膨胀/侵蚀
dilate = img.createNode("dilate")
dilate.setParms({
    "size1": 3, "size2": 3,
    "type": 0,                   # 0=Dilate, 1=Erode
})
```

### 四、颜色调整类

```python
# Color Correct — 颜色校正
cc = img.createNode("colorcorrect")
cc.setParms({
    # Master 控制
    "master_hueshift": 0,       # 色相偏移
    "master_sat": 1.0,          # 饱和度
    "master_gamma": 1.0,        # Gamma
    "master_gain": 1.0,         # 增益
    "master_offset": 0.0,       # 偏移
    "master_contrast": 1.0,     # 对比度
    # Shadow/Midtone/Highlight 分区控制
    "shadow_gamma": 1.0,
    "midtone_gamma": 1.0,
    "highlight_gamma": 1.0,
})

# HSV — 色相/饱和度/明度
hsv = img.createNode("hsv")
hsv.setParms({
    "hue": 0,                   # 色相旋转（度）
    "sat": 1.0,                 # 饱和度乘数
    "val": 1.0,                 # 明度乘数
})

# Gamma
gamma = img.createNode("gamma")
gamma.setParms({
    "gamma1": 2.2, "gamma2": 2.2, "gamma3": 2.2, "gamma4": 1.0,
})

# Levels — 色阶
levels = img.createNode("level")
levels.setParms({
    "white1": 1.0,              # 白点
    "black1": 0.0,              # 黑点
    "align1": 0.5,              # 中间点
})

# Bright — 亮度/对比度
bright = img.createNode("bright")
bright.setParms({
    "bright": 0.0,              # 亮度偏移
    "gain": 1.0,                # 增益
    "gamma": 1.0,               # Gamma
})

# LUT — 查找表
lut = img.createNode("lut")
lut.setParms({
    "file": "$HIP/lut/film_look.cube",
})

# Color Map — 颜色映射
colormap = img.createNode("colormap")
```

### 五、变换类

```python
# Transform — 2D 变换
xform = img.createNode("xform")
xform.setParms({
    "tx": 100, "ty": 50,       # 像素位移
    "sx": 1.0, "sy": 1.0,     # 缩放
    "rot": 0,                   # 旋转 (度)
    "px": 0, "py": 0,         # 枢轴
    "filter": 0,                # 0=Box, 1=Bartlett, 2=Gaussian, 3=Catmull-Rom
})

# Crop — 裁剪
crop = img.createNode("crop")
crop.setParms({
    "lx": 0, "rx": 1920,
    "by": 0, "ty": 1080,
    "cropop": 0,                # 0=Crop, 1=Extend
})

# Scale — 缩放分辨率
scale = img.createNode("scale")
scale.setParms({
    "scale1": 0.5, "scale2": 0.5,  # 缩放因子
    "res1": 960, "res2": 540,      # 或直接指定分辨率
})

# Flip — 翻转
flip = img.createNode("flip")
flip.setParms({
    "flipx": 1,                # 水平翻转
    "flipy": 0,                # 垂直翻转
})

# Tile — 平铺
tile = img.createNode("tile")
tile.setParms({
    "tiles1": 3, "tiles2": 3,
})
```

### 六、通道操作类

```python
# Channel Copy — 通道复制
chcopy = img.createNode("channelcopy")
# 可以在输入间复制/交换通道

# Premultiply — 预乘 Alpha
premul = img.createNode("premultiply")

# Unpremultiply — 反预乘
unpremul = img.createNode("unpremultiply")

# Shuffle — 通道重排
shuffle = img.createNode("shuffle")

# Switch Alpha — Alpha 切换
switchalpha = img.createNode("switchalpha")

# Rename — 重命名平面
rename_plane = img.createNode("rename")
```

### 七、遮罩类

```python
# Matte — 创建遮罩
matte = img.createNode("colorreplace")
matte.setParms({
    "hue": 120,                 # 目标色相 (绿幕=120)
    "huerange": 30,             # 色相范围
    "sat": 0.5,                 # 饱和度阈值
    "softedge": 5,              # 边缘柔化
})

# Limit — 限制值范围
limit = img.createNode("limit")
limit.setParms({
    "min1": 0, "max1": 1,
})
```

## COP 工作流模式

### 渲染通道合成

```python
img = hou.node("/img").createNode("img", "render_comp")

# 加载渲染层
beauty = img.createNode("file", "beauty")
beauty.parm("filename1").set("$HIP/render/beauty.$F4.exr")

diffuse = img.createNode("file", "diffuse")
diffuse.parm("filename1").set("$HIP/render/diffuse.$F4.exr")

specular = img.createNode("file", "specular")
specular.parm("filename1").set("$HIP/render/specular.$F4.exr")

# 合成
add = img.createNode("composite", "combine")
add.setParms({"compop": 6})  # Add
add.setInput(0, diffuse)
add.setInput(1, specular)

# 颜色校正
cc = add.createOutputNode("colorcorrect", "grade")
cc.setParms({"master_gamma": 1.1, "master_sat": 1.2})

# 输出
out = cc.createOutputNode("null", "OUT")
out.setDisplayFlag(True)

img.layoutChildren()
```

### 纹理处理

```python
img = hou.node("/img").createNode("img", "tex_process")

# 读取纹理
tex = img.createNode("file", "input_tex")
tex.parm("filename1").set("$HIP/tex/raw_albedo.png")

# 调整色阶
levels = tex.createOutputNode("level", "adjust_levels")
levels.setParms({"black1": 0.05, "white1": 0.95})

# 模糊（做平滑法线贴图等）
blur_node = levels.createOutputNode("blur", "smooth")
blur_node.setParms({"size1": 2, "size2": 2})

# 输出到文件
rop = blur_node.createOutputNode("rop_comp", "save")
rop.setParms({
    "coppath": "../smooth",
    "copoutput": "$HIP/tex/processed_albedo.exr",
})
```

### 使用 COP 做 SOP 纹理

```python
# 在 SOP 中引用 COP 生成的纹理
# COP 路径可以作为纹理路径使用: "op:/img/img1/OUT"
material = hou.node("/mat/my_shader")
material.parm("basecolor_texture").set("op:/img/tex_process/OUT")
```

## 八、ROP (渲染输出) COP 节点

```python
# ROP Composite Output — 将 COP 渲染到文件
rop = img.createNode("rop_comp", "render_output")
rop.setParms({
    "coppath": "../OUT",                  # COP 节点路径
    "copoutput": "$HIP/render/output.$F4.exr",
    "trange": 0,                          # 0=当前帧, 1=帧范围
    "f1": 1, "f2": 240, "f3": 1,        # 起始帧、结束帧、步长
    "res": (1920, 1080),
})
# 渲染
rop.parm("execute").pressButton()
```

## 九、更多 COP2 节点

### 附加滤镜

```python
# Glow — 辉光
glow = img.createNode("glow")
glow.setParms({"size1": 20, "size2": 20, "gain": 0.5})

# Emboss — 浮雕
emboss = img.createNode("emboss")

# Fog — 雾化/大气效果
fog = img.createNode("fog")

# Radial Blur — 径向/角度模糊
radblur = img.createNode("radialblur")
radblur.setParms({"size": 10, "cx": 0.5, "cy": 0.5})

# Velocity Blur — 运动矢量模糊
velblur = img.createNode("velocityblur")

# Grain / Degrain — 噪点添加/去除
grain = img.createNode("grain")
degrain = img.createNode("degrain")

# Depth of Field — 景深遮罩
dof = img.createNode("dof")

# Lookup — LUT 映射
lookup = img.createNode("lookup")

# Function — 数学函数 (sin/cos/pow 等)
func = img.createNode("function")

# Light — 图像光照效果
light = img.createNode("light")
```

### 抠像/Keying

```python
# Chroma Key — 色度抠像 (绿幕/蓝幕)
chroma = img.createNode("chromakey")
chroma.setParms({
    "hue": 120,          # 绿色色相
    "huerange": 40,      # 色相范围
    "sat": 0.3,          # 最低饱和度阈值
})

# Luma Key — 亮度抠像
lumakey = img.createNode("lumakey")

# Luma Matte — 亮度转 Alpha
lumamatte = img.createNode("lumamatte")

# Geo Key — 几何信息抠像 (位置/法线)
geokey = img.createNode("geokey")
```

### VEX/VOP 处理

```python
# VOP COP2 Filter — 用 VOP 网络处理图像
vopcop_filter = img.createNode("vopcop2filter")
# 内部创建 VOP 节点操控像素

# VOP COP2 Generator — 用 VOP 网络生成图像
vopcop_gen = img.createNode("vopcop2gen")

# VEX COP2 Filter — 直接用 VEX 代码处理像素
vexcop_filter = img.createNode("vexcop2filter")
```

### 生成器补充

```python
# Font — 文字叠加
cop_font = img.createNode("font")
cop_font.setParms({"text": "RENDER OUTPUT", "fontsize": 48})

# Null — 空节点/输出标记
cop_null = img.createNode("null", "OUT")

# Constant — 常量图像
constant = img.createNode("constant")

# Color Wheel — HSV 色轮
colorwheel = img.createNode("colorwheel")

# Shape — 绘制形状/曲线
shape = img.createNode("shape")

# UV Map — UV 映射生成器
uvmap = img.createNode("uvmap")

# SOP Import — 从 SOP 导入 2D 体积
sopimport = img.createNode("sopimport")
```

### 网络工具

```python
# Switch — 多路切换
cop_switch = img.createNode("switch")

# Subnet — COP 子网络
cop_subnet = img.createNode("subnet")

# Delete — 删除平面/通道
delete = img.createNode("delete")

# Metadata — 应用元数据
metadata = img.createNode("metadata")
```

### 序列/动画

```python
# Shift — 时间偏移
shift = img.createNode("shift")
shift.setParms({"offset": 10})          # 帧偏移

# Trim — 裁剪序列
trim = img.createNode("trim")
trim.setParms({"first": 10, "last": 100})

# Extend — 扩展序列
extend = img.createNode("extend")

# Sequence — 序列连接
sequence = img.createNode("sequence")

# Blend — 两个序列之间线性混合
blend = img.createNode("blend")

# Reverse — 反转帧序
reverse = img.createNode("reverse")

# Time Warp — 时间变速
timewarp = img.createNode("timewarp")

# Time Scale — 时间缩放
timescale = img.createNode("timescale")

# Deinterlace — 去隔行
deinterlace = img.createNode("deinterlace")
```

## Copernicus (新一代 COP, Houdini 20.5+)

Copernicus 是 Houdini 20.5 引入的全新图像处理系统，替代 COP2。

```python
# Copernicus 使用 hou.CopNode 类 (注意不是 hou.Cop2Node)
# 网络路径: /cop (而不是 /img)
cop_net = hou.node("/cop")

# 新 COP 节点使用不同的类型名体系
# 例: cop::load (加载图像), cop::blur (模糊), cop::grade (调色)

# Copernicus 关键特性:
# 1. GPU 加速 — 大部分操作在 GPU 上执行
# 2. 几何体数据模型 — 图像作为 2D 体积/SOP-like 处理
# 3. OCIO 集成 — 内建 OpenColorIO 色彩管理
# 4. USD 集成 — 与 Solaris 管线无缝衔接
# 5. 网络方向 — 左→右 (不是 COP2 的上→下)

# hou.CopNode (新) vs hou.Cop2Node (旧) 对比:
# CopNode:  geometry() → hou.Geometry (几何体数据模型)
# Cop2Node: allPixels("C") → float tuple, allPixelsAsString("C") → bytes

# CopNode 关键方法 (H20.5+)
cop_node = hou.node("/cop/my_cop")
geo = cop_node.geometry()                   # 返回 hou.Geometry (frozen)
geo_at_frame = cop_node.geometryAtFrame(24) # 指定帧

# 节点类别
# hou.copNodeTypeCategory()  — Copernicus
# hou.cop2NodeTypeCategory() — COP2 (旧)

# 注意: COP2 仍可用 (标记为 "COP Network - Old")
# 新项目应使用 Copernicus
```

### Copernicus 节点速查

| COP2 (旧) | Copernicus (新) | 用途 |
|-----------|----------------|------|
| `file` | `cop::load` | 加载图像 |
| `color` | `cop::generate` | 生成图像 |
| `blur` | `cop::blur` | 模糊 |
| `composite` | `cop::composite` | 合成 |
| `colorcorrect` | `cop::grade` | 调色 |
| `xform` | `cop::transform2d` | 2D 变换 |
| `channelcopy` | `cop::channelcopy` | 通道复制 |
| `rop_comp` | `cop::render` | 渲染输出 |
| - | `cop::vopcop` | VOP COP (自定义) |
| - | `cop::openclcop` | OpenCL COP |
