# SOP Nodes — 几何节点完整参考

SOP (Surface OPerators) 是 Houdini 中处理几何体的核心节点系统。所有建模、变形、属性操作都在 SOP 层级完成。

## hou.SopNode 类

```python
sop = hou.node("/obj/geo1/box1")   # 返回 hou.SopNode

# SOP 特有方法
sop.geometry()                      # 获取输出几何体 (hou.Geometry, unfrozen)
sop.geometryAtFrame(frame)          # 获取指定帧的几何体
sop.inputGeometry(index)            # 获取第 N 个输入的几何体
sop.selection()                     # 获取当前选择 (hou.Selection)
sop.setSelection(selection)         # 设置选择
sop.curPoint()                      # 当前点 (在表达式中)
sop.curPrim()                       # 当前基元 (在表达式中)
sop.curVertex()                     # 当前顶点 (在表达式中)
sop.verb()                          # 获取 SopVerb (可无节点执行)
```

## 创建节点 (Python SOP)

在 Python SOP 中操作几何体：

```python
# Python SOP 代码
node = hou.pwd()
geo = node.geometry()

# 输入几何体已自动复制到 geo
# 可以直接修改
for pt in geo.points():
    pos = pt.position()
    pt.setPosition(pos + hou.Vector3(0, 1, 0))
```

## 一、创建类 SOP

### Box
创建长方体几何体。

```python
box = geo_node.createNode("box", "my_box")
box.setParms({
    "sizex": 2.0, "sizey": 3.0, "sizez": 1.0,  # 尺寸
    "tx": 0, "ty": 0, "tz": 0,                   # 中心位置
    "divsx": 3, "divsy": 3, "divsz": 3,          # 细分数
    "type": 0,                                     # 0=多边形, 1=网格多边形
    "dodivs": 1,                                   # 启用细分
})
```

### Sphere
创建球体。

```python
sphere = geo_node.createNode("sphere")
sphere.setParms({
    "type": 0,               # 0=Primitive, 1=Polygon, 2=Polygon Mesh, 3=NURBS, 4=Bezier, 5=Mesh
    "radx": 1.0, "rady": 1.0, "radz": 1.0,  # 半径
    "rows": 12, "cols": 24,  # 行/列细分
    "orderu": 4, "orderv": 4,# NURBS 阶数
    "imperfect": 1,          # 非完美球 (多边形近似)
})
```

### Grid
创建平面网格。

```python
grid = geo_node.createNode("grid")
grid.setParms({
    "type": 0,               # 0=多边形, 1=网格多边形, 2=NURBS, 3=Bezier
    "sizex": 10.0, "sizey": 10.0,
    "rows": 10, "cols": 10,
    "orderu": 4, "orderv": 4,
    "orient": 0,             # 0=XY, 1=YZ, 2=ZX
})
```

### Tube / Cylinder
创建管/圆柱。

```python
tube = geo_node.createNode("tube")
tube.setParms({
    "type": 0,               # 0=多边形, 1=NURBS, 2=Bezier, 3=Mesh
    "radx": 0.5, "rady": 0.5,
    "height": 2.0,
    "cols": 16,              # 圆周细分
    "rows": 4,               # 高度细分
    "cap": 1,                # 封顶
    "radscale": 1.0,         # 顶部半径缩放 (0 = 圆锥)
})
```

### Torus
创建环面。

```python
torus = geo_node.createNode("torus")
torus.setParms({
    "type": 0,
    "radx": 1.0, "rady": 0.3,   # 主/次半径
    "rows": 20, "cols": 40,
    "orient": 0,
})
```

### Circle / Curve
创建圆/曲线。

```python
circle = geo_node.createNode("circle")
circle.setParms({
    "type": 0,               # 0=多边形, 1=NURBS, 2=Bezier
    "radx": 1.0, "rady": 1.0,
    "divs": 20,
    "arc": 0,                # 0=闭合, 1=开放弧, 2=切片
})
```

### Line
创建直线。

```python
line = geo_node.createNode("line")
line.setParms({
    "origin": (0, 0, 0),
    "dir": (0, 1, 0),       # 方向
    "dist": 5.0,             # 长度
    "points": 10,            # 点数
})
```

### Platonic Solids
创建柏拉图正多面体。

```python
platonic = geo_node.createNode("platonic")
platonic.setParms({
    "type": 0,    # 0=四面体, 1=立方体, 2=八面体, 3=十二面体, 4=二十面体, 5=足球
})
```

### Font
创建文字几何体。

```python
font = geo_node.createNode("font")
font.setParms({
    "text": "Hello Houdini",
    "fontsize": 1.0,
    "lod": 1.0,              # 曲线精度
    "hole": 1,               # 有孔文字
})
```

## 二、变形类 SOP

### Transform
平移/旋转/缩放变换。

```python
xform = geo_node.createNode("xform")
xform.setParms({
    "tx": 1, "ty": 2, "tz": 0,
    "rx": 0, "ry": 45, "rz": 0,   # 度数
    "sx": 1, "sy": 1, "sz": 1,
    "scale": 1.0,                   # 均匀缩放
    "px": 0, "py": 0, "pz": 0,    # 枢轴点
    "group": "",                    # 可选：仅变换指定组
    "grouptype": 0,                 # 0=猜测, 1=点, 2=基元, 3=边
    "xOrd": 0,                      # 变换顺序: 0=SRT, 1=STR, 2=RST, 3=RTS, 4=TSR, 5=TRS
    "rOrd": 0,                      # 旋转顺序: 0=XYZ, 1=XZY, 2=YXZ, 3=YZX, 4=ZXY, 5=ZYX
    "invertxform": 0,               # 反向变换
    "updatenmls": 1,                # 重新计算边界法线
    "outputattrib": "",             # 可选：输出 4x4 矩阵属性
})
```

### Mountain
基于分形噪声的变形。

```python
mountain = geo_node.createNode("mountain::2.0")  # 2.0 版本
mountain.setParms({
    "height": 1.0,           # 位移高度
    "elementsize": 1.0,      # 噪声缩放
    "offset": (0, 0, 0),     # 噪声偏移
    "roughness": 0.5,        # 粗糙度
    "maxoctaves": 8,         # 八度层数
})
```

### Bend / Twist / Taper
弯曲/扭曲/锥化。

```python
bend = geo_node.createNode("bend")
bend.setParms({
    "angle": 90,             # 弯曲角度
    "upvector": (0, 1, 0),
    "originx": 0, "originy": 0, "originz": 0,
})
```

### Lattice
晶格变形。

```python
lattice = geo_node.createNode("lattice")
# 输入 0: 原始几何体
# 输入 1: 原始晶格
# 输入 2: 变形后晶格
```

### Smooth
平滑几何体。

```python
smooth = geo_node.createNode("smooth")
smooth.setParms({
    "strength": 0.5,
    "iterations": 10,
    "group": "",             # 可选组
})
```

### Peak / Normal Extrude
沿法线移动点。

```python
peak = geo_node.createNode("peak")
peak.setParms({
    "dist": 0.1,             # 沿法线的距离
    "group": "",
    "updatenmls": 1,         # 更新法线
})
```

### Point Deform
点变形 (基于控制点)。

```python
ptdeform = geo_node.createNode("pointdeform")
# 输入 0: 高精度几何体
# 输入 1: 原始低精度控制几何体
# 输入 2: 变形后低精度控制几何体
ptdeform.setParms({
    "radius": 1.0,
    "numneighbors": 10,
})
```

## 三、拓扑操作类 SOP

### PolyExtrude
多边形挤出。

```python
extrude = geo_node.createNode("polyextrude::2.0")
extrude.setParms({
    "group": "",              # 要挤出的面组 (支持 @N.y>0.5 表达式)
    "splittype": 0,           # 0=Connected Components, 1=Individual Elements
    "extrusionmode": 0,       # 0=沿面法线, 1=沿点法线
    "dist": 0.5,              # 挤出距离
    "inset": 0.1,             # 内收距离
    "twist": 0,               # 扭曲角度
    "divisions": 1,           # 挤出段数
    "outputfront": 1,         # 输出前面
    "outputback": 0,          # 输出后面
    "outputside": 1,          # 输出侧面
    "sidegroup": "",          # 侧面组名
    "limitinset": 1,          # 限制内收防止退化
})
```

### Boolean
布尔运算。

```python
boolean = geo_node.createNode("boolean::2.0")
# 输入 0: 几何体 A
# 输入 1: 几何体 B
boolean.setParms({
    "booleanop": 0,           # 0=相交, 1=并集, 2=差集 (A-B), 3=差集 (B-A)
    "windingop": 0,           # 卷绕数操作
    "detriangle": 0,          # 是否三角化
})
```

### Subdivide
细分曲面。

```python
subdiv = geo_node.createNode("subdivide")
subdiv.setParms({
    "iterations": 2,          # 细分迭代次数
    "algorithm": 0,           # 0=Mantra Catmull-Clark, 1=OpenSubdiv, 2=Loop
    "creaseattrib": "",       # 折痕属性名
})
```

### Remesh
重新网格化。

```python
remesh = geo_node.createNode("remesh::2.0")
remesh.setParms({
    "targetsize": 0.1,        # 目标三角形大小
    "iterations": 5,
    "smoothing": 1.0,
})
```

### PolyReduce
减面。

```python
reduce = geo_node.createNode("polyreduce::2.0")
reduce.setParms({
    "percentage": 50,          # 目标百分比
    "quality": 1,              # 质量优先
    "keepboundary": 1,         # 保持边界
})
```

### Fuse
合并重叠点。

```python
fuse = geo_node.createNode("fuse")
fuse.setParms({
    "dist": 0.001,             # 合并距离阈值
    "consolidatepoints": 1,    # 合并点
    "removedegen": 1,          # 删除退化基元
})
```

### Divide
分割 (三角化/四边形化)。

```python
divide = geo_node.createNode("divide")
divide.setParms({
    "usemaxsides": 1,
    "maxsides": 3,             # 3 = 三角化
    "convex": 1,               # 凸面化
    "bricker": 0,              # 砖块化 (四边形化)
})
```

### Clip
切割几何体。

```python
clip = geo_node.createNode("clip")
clip.setParms({
    "origin": (0, 0, 0),
    "dir": (0, 1, 0),         # 切割平面法线
    "dist": 0,                 # 偏移
    "clipop": 0,               # 0=保留上方, 1=保留下方
})
```

### Mirror
镜像。

```python
mirror = geo_node.createNode("mirror")
mirror.setParms({
    "origin": (0, 0, 0),
    "dir": (1, 0, 0),         # 镜像平面法线
    "dist": 0,
    "consolidate": 1,          # 合并边界点
})
```

## 四、复制与分发类 SOP

### Copy to Points
复制到点。

```python
copy = geo_node.createNode("copytopoints")
# 输入 0: 要复制的源几何体
# 输入 1: 目标点
copy.setParms({
    "pack": 0,                 # 打包复制 (更高效)
    "transform": 1,            # 使用点属性变换 (N, up, orient, pscale)
    "targetgroup": "",         # 目标点组
    "sourcegroup": "",         # 源基元组
})
```

**目标点常用属性**:
- `N` (vec3): 朝向法线
- `up` (vec3): 上方向
- `orient` (vec4): 四元数方向（优先于 N/up）
- `pscale` (float): 均匀缩放
- `scale` (vec3): 非均匀缩放
- `rot` (vec4): 额外旋转

### Scatter
在几何体表面散布点。

```python
scatter = geo_node.createNode("scatter::2.0")
scatter.setParms({
    "npts": 1000,              # 散布点数
    "usedensityattrib": 0,     # 使用密度属性
    "densityattrib": "density",
    "relaxpoints": 1,          # 放松点位 (更均匀)
    "relaxiterations": 10,
    "seed": 0,                 # 随机种子
    "group": "",               # 源面组
})
```

### Copy Stamp (已弃用，用 For-Each 替代)

### For-Each Loop
循环处理每个元素。

```python
# For-Each 由多个节点组成
begin = geo_node.createNode("block_begin")
begin.setParms({
    "method": 1,               # 0=Fetch Metadata, 1=Fetch Piece, 2=Fetch Feedback
    "blockpath": "../block_end1",
})

# 在 begin 和 end 之间放置处理节点
process = begin.createOutputNode("xform")
process.parm("ry").setExpression("detail('../block_begin1/', 'iteration', 0) * 36")

end = process.createOutputNode("block_end")
end.setParms({
    "itermethod": 1,           # 0=By Count, 1=By Pieces, 2=By Metadata
    "method": 1,               # 0=Merge, 1=Fetch Piece
    "class": 0,                # 0=基元, 1=点
    "attrib": "name",          # 分片属性
    "blockpath": "../block_begin1",
})
```

## 五、属性操作类 SOP

### Attribute Create
创建/修改属性。

```python
attribcreate = geo_node.createNode("attribcreate::2.0")
attribcreate.setParms({
    "name1": "my_attr",        # 属性名
    "class1": 0,               # 0=Point, 1=Vertex, 2=Prim, 3=Detail
    "type1": 0,                # 0=Float, 1=Int, 2=Vector, 3=String, 4=Float Array
    "size1": 1,                # 组件数
    "default1v1": 0.0,         # 默认值（各组件）
    "string1": "",             # 字符串默认值
    "writevalues1": 1,         # 写入值到现有元素
    "value1v1": 1.0,           # 写入值
})
```

### Attribute Wrangle
用 VEX 代码操作属性（最强大的属性操作节点）。

```python
wrangle = geo_node.createNode("attribwrangle")
wrangle.setParms({
    "class": 0,                # 0=Detail, 1=Point, 2=Prim, 3=Vertex
    "group": "",               # 可选组
    "snippet": '''
        // VEX 代码
        @Cd = set(1, 0, 0);           // 设置颜色为红色
        @P.y += sin(@P.x * 5) * 0.5;  // 正弦波变形
        @pscale = rand(@ptnum);        // 随机缩放
        @N = normalize(@N);            // 归一化法线
    ''',
})
```

#### VEX Snippet 约定 (重要)

```c
// 属性读写 — 用 @ 前缀
@P              // 位置 (vec3, 内建)
@N              // 法线 (vec3)
@Cd             // 颜色 (vec3)
@pscale         // 点缩放 (float)
@id             // 粒子ID (int)

// 类型前缀 — 未知属性需要声明类型
f@myFloat       // float (默认，可省略)
i@myInt         // int
v@myVec         // vector (vec3)
u@myVec2        // vector2
p@myQuat        // vector4 (quaternion)
s@myStr         // string
2@myMat2        // matrix2
3@myMat3        // matrix3
4@myMat4        // matrix4

// 自动识别的属性 (无需类型前缀)
@P, @Cd, @N, @v, @up, @orient, @scale   // vector
@pscale, @Alpha, @width, @age, @life    // float
@id, @ptnum, @primnum, @numpt, @numprim // int
@name, @instance                         // string

// 全局变量
@Frame          // 当前帧 (float)
@Time           // 当前时间 (float, 秒)
@TimeInc        // 时间步长
@elemnum        // 当前元素索引
@numelem        // 总元素数

// 多输入访问
v@opinput1_P    // 第二个输入的 P
point(1, "Cd", @ptnum)  // 更灵活的多输入读取

// 创建 vs 读取
// 写入不存在的 @attr 会自动创建该属性
// 注: 新建属性默认为 float，需要 v@/i@/s@ 前缀指定类型
```

### Attribute VOP
可视化 VEX 编程（VOP 网络操作属性）。

```python
attribvop = geo_node.createNode("attribvop")
attribvop.setParms({
    "bindclass": 0,            # 运行类别
})
# 内部创建 VOP 网络
```

### Attribute Transfer
属性传递（从一个几何体到另一个）。

```python
transfer = geo_node.createNode("attribtransfer")
# 输入 0: 目标几何体
# 输入 1: 源几何体
transfer.setParms({
    "pointattribs": "Cd pscale",    # 要传递的点属性
    "primattribs": "",
    "vertexattribs": "",
    "detailattribs": "",
    "kernel": 0,                     # 0=线性, 1=Elendt
    "maxsamplecount": 1,
})
```

### Attribute Promote
属性类别转换。

```python
promote = geo_node.createNode("attribpromote")
promote.setParms({
    "inname": "area",
    "inclass": 2,              # 2=Prim
    "outclass": 0,             # 0=Point
    "method": 0,               # 0=Max, 1=Min, 2=Average, 3=Sum, 4=Median
})
```

### Attribute Rename
重命名属性。

```python
rename = geo_node.createNode("attribrename")
rename.setParms({
    "numparms": 1,
    "from1": "Cd",
    "to1": "rest_color",
    "typeinfo1": -1,           # -1=保持不变
})
```

### Attribute Delete
删除属性。

```python
delete_attr = geo_node.createNode("attribdelete")
delete_attr.setParms({
    "ptdel": "temp_*",        # 删除匹配模式的点属性
    "primdel": "",
    "vtxdel": "",
    "dtldel": "",
})
```

### Normal
计算/设置法线。

```python
normal = geo_node.createNode("normal")
normal.setParms({
    "type": 0,                 # 0=Vertices, 1=Primitives, 2=Detail (单个平均法线)
    "cuspangle": 60,           # 尖角阈值（度，顶点间超过此角度则不平滑）
    "method": 0,               # 0=By Vertex Angle, 1=Each Vertex Equally, 2=By Face Area
    "group": "",               # 可选子集
})
```

## 六、选择与筛选类 SOP

### Blast
删除基元/点/边。

```python
blast = geo_node.createNode("blast")
blast.setParms({
    "group": "0-10",           # 要删除的组/编号
    "grouptype": 4,            # 0=猜测, 1=点, 2=边, 3=断点, 4=基元
    "negate": 0,               # 0=删除匹配的, 1=保留匹配的
    "removegrp": 0,            # 删除后移除组
})
```

### Delete
更强大的删除操作。

```python
delete = geo_node.createNode("delete")
delete.setParms({
    "group": "",
    "entity": 0,               # 0=点, 1=基元, 2=边
    "negate": 0,               # 0=删除选中的, 1=保留选中的
    "removegrp": 1,
})
```

### Group Create
创建组。

```python
group_create = geo_node.createNode("groupcreate")
group_create.setParms({
    "groupname": "top_faces",
    "grouptype": 0,            # 0=Point, 1=Prim, 2=Edge, 3=Vertex
    "mergeop": 0,              # 0=替换, 1=并集, 2=交集, 3=差集
    # 边界盒过滤
    "groupbounding": 1,
    "boundtype": 0,            # 0=Box, 1=Sphere, 2=Object
    "size": (10, 10, 10),
    "t": (0, 5, 0),
    # 法线过滤
    "groupnormal": 1,
    "dir": (0, 1, 0),
    "angle": 30,
})
```

### Group by Range
按范围创建组。

```python
group_range = geo_node.createNode("grouprange")
group_range.setParms({
    "groupname": "every_other",
    "grouptype": 0,            # 0=Point, 1=Prim
    "start": 0,
    "end": 0,                  # 0 = 到末尾
    "selecttotal": 2,
    "selectof": 1,             # 每 2 个选 1 个
})
```

### Sort
排序点/基元。

```python
sort = geo_node.createNode("sort")
sort.setParms({
    "ptsort": 3,               # 0=无, 1=随机, 2=偏移, 3=沿轴, 4=沿向量
    "primsort": 0,
    "pointsortdir": 1,        # 排序轴方向
    "pointseed": 0,           # 随机种子
})
```

## 七、实用工具类 SOP

### Merge
合并多个几何体。

```python
merge = geo_node.createNode("merge")
# 连接多个输入
box = geo_node.createNode("box")
sphere = geo_node.createNode("sphere")
merge.setInput(0, box)
merge.setInput(1, sphere)
# merge 可以有任意多输入
```

### Switch
条件切换输入。

```python
switch = geo_node.createNode("switch")
switch.setParms({
    "input": 0,                # 选择第几个输入 (0-based)
})
# 常用于条件输出
switch.parm("input").setExpression("if($F < 24, 0, 1)")
```

### Null
空节点（命名标记/输出点）。

```python
null = geo_node.createNode("null", "OUT")
null.setDisplayFlag(True)
null.setRenderFlag(True)
```

### Object Merge
从其他对象引入几何体。

```python
objmerge = geo_node.createNode("object_merge")
objmerge.setParms({
    "objpath1": "/obj/other_geo/OUT",
    "xformtype": 1,            # 0=None, 1=Into This Object, 2=Into Specified Object
})
```

### File / File Cache
读取/缓存文件。

```python
file_node = geo_node.createNode("file")
file_node.setParms({
    "file": "$HIP/geo/terrain.bgeo.sc",
    "reload": 0,
})

filecache = geo_node.createNode("filecache::2.0")
filecache.setParms({
    "basename": "sim_cache",
    "basedir": "$HIP/geo/",
    "trange": 1,               # 帧范围模式
    "f1": 1, "f2": 240, "f3": 1,  # 起始/结束/步长
    "filemode": 2,             # 0=自动, 1=读取, 2=写入
    "execute": 1,              # 触发缓存写入
})
```

### Measure
测量几何属性。

```python
measure = geo_node.createNode("measure::2.0")
measure.setParms({
    "type": 0,                 # 0=周长, 1=面积, 2=体积, 3=曲率
    "attribname": "area",
})
```

### UVUnwrap / UVFlatten
UV 展开。

```python
uvflatten = geo_node.createNode("uvflatten")
uvflatten.setParms({
    "method": 0,               # 0=角度空间, 1=SCP
    "seamgroup": "uv_seams",   # 可选缝线组
})

uvunwrap = geo_node.createNode("uvunwrap")
uvunwrap.setParms({
    "projtype": 0,             # 0=Orthographic, 1=Polar, 2=Cylindrical
})
```

### Labs 节点
SideFX Labs 提供的社区节点（需安装 SideFX Labs）。

```python
# 常用 Labs 节点
quick_mat = geo_node.createNode("labs::quickmaterial::2.0")
auto_uv = geo_node.createNode("labs::autouv::2.0")
mapbox = geo_node.createNode("labs::mapbox::2.0")
mesh_sharpen = geo_node.createNode("labs::mesh_sharpen")
```

## 常用 SOP 工作流模式

### 建模基本流程

```python
geo = hou.node("/obj").createNode("geo", "my_model")

# 创建基础形状
box = geo.createNode("box")
box.setParms({"sizex": 2, "sizey": 1, "sizez": 2, "divsx": 4, "divsy": 2, "divsz": 4})

# 挤出选定面
extrude = box.createOutputNode("polyextrude::2.0")
extrude.setParms({"group": "@N.y>0.5", "dist": 0.5, "inset": 0.1})

# 细分
subdiv = extrude.createOutputNode("subdivide")
subdiv.setParms({"iterations": 2})

# 添加法线
normal = subdiv.createOutputNode("normal")

# 输出
out = normal.createOutputNode("null", "OUT")
out.setDisplayFlag(True)
out.setRenderFlag(True)

geo.layoutChildren()
```

### 散点实例化流程

```python
geo = hou.node("/obj").createNode("geo", "instances")

# 地面
grid = geo.createNode("grid")
grid.setParms({"sizex": 20, "sizey": 20, "rows": 50, "cols": 50})

# 散布点
scatter = grid.createOutputNode("scatter::2.0")
scatter.setParms({"npts": 500})

# 添加随机属性
wrangle = scatter.createOutputNode("attribwrangle")
wrangle.setParms({
    "class": 1,  # Point
    "snippet": '''
        @pscale = fit01(rand(@ptnum), 0.5, 2.0);
        @orient = quaternion(rand(@ptnum+1) * 360, {0,1,0});
    '''
})

# 要复制的对象
tree = geo.createNode("box")
tree.setParms({"sizex": 0.3, "sizey": 2, "sizez": 0.3})

# 复制到点
copy = geo.createNode("copytopoints")
copy.setInput(0, tree)
copy.setInput(1, wrangle)
copy.setParms({"pack": 1})

out = copy.createOutputNode("null", "OUT")
out.setDisplayFlag(True)
geo.layoutChildren()
```
