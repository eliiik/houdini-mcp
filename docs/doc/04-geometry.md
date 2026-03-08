# hou.Geometry — 几何体操作

`hou.Geometry` 是 Houdini Python 中最核心的类之一，包含 Points、Primitives、Vertices 和 Attributes 的完整操作能力。

## 获取 Geometry

```python
# 从 SOP 节点获取（只读，unfrozen — 随节点更新）
geo = hou.node("/obj/geo1/box1").geometry()

# 冻结拷贝（只读快照，不随节点更新）
frozen_geo = geo.freeze()

# 创建新的空几何体（可读写，frozen）
geo = hou.Geometry()

# 在 Python SOP 中获取（可读写）
# 在 Python SOP 的代码编辑器中：
geo = hou.pwd().geometry()
```

## Frozen vs Unfrozen

- **Unfrozen**: 从 `SopNode.geometry()` 获取，引用 SOP 的实时输出，只读
- **Frozen**: 独立拷贝或新创建的几何体，可读写
- 只有 Frozen 几何体才能修改（在 Python SOP 中或 `hou.Geometry()` 新建的）
- 修改 Unfrozen 几何体会抛出 `hou.GeometryPermissionError`

## Point 操作

```python
# 创建点
pt = geo.createPoint()                     # 创建在 (0,0,0)
pt.setPosition(hou.Vector3(1, 2, 3))       # 设置位置

# 批量创建点
points = geo.createPoints(
    ((0,0,0), (1,0,0), (0,1,0), (0,0,1))  # tuple of positions
)

# 获取所有点
all_points = geo.points()                  # tuple of hou.Point
num_pts = len(geo.iterPoints())            # 点数量
num_pts = geo.intrinsicValue("pointcount") # 更快的方式

# 通过索引获取
pt = geo.point(0)                          # 第一个点
pt = geo.point(-1)                         # 最后一个点

# 遍历
for pt in geo.points():
    pos = pt.position()                    # hou.Vector3
    print(pt.number(), pos.x(), pos.y(), pos.z())

# 高效遍历（生成器）
for pt in geo.iterPoints():
    pass

# 模式匹配
pts = geo.globPoints("0-10 20 30-40:2")   # 点 0-10, 20, 30/32/34.../40

# 点的属性值
pt.attribValue("N")                        # 获取属性值
pt.floatAttribValue("pscale")              # 强制 float
pt.intAttribValue("id")                    # 强制 int
pt.stringAttribValue("name")               # 强制 string
pt.setAttribValue("Cd", (1.0, 0.0, 0.0))  # 设置属性值
pt.setAttribValue("pscale", 2.0)

# 点的位置
pt.position()                              # hou.Vector3 (世界空间)
pt.setPosition(hou.Vector3(x, y, z))
pt.setPosition((x, y, z))                 # tuple 也可以

# 点的权重 (NURBS)
pt.weight()
pt.setWeight(w)

# 删除点
geo.deletePoints([pt1, pt2])               # 删除指定点
geo.deletePoints([pt1], keep_prims=True)   # 保留基元
```

## Primitive 操作

```python
# 创建多边形
poly = geo.createPolygon()                 # 创建空多边形（闭合）
poly.setIsClosed(True)                     # 设置闭合/开放

# 添加顶点到多边形
pt1 = geo.createPoint()
pt1.setPosition((0, 0, 0))
pt2 = geo.createPoint()
pt2.setPosition((1, 0, 0))
pt3 = geo.createPoint()
pt3.setPosition((0, 1, 0))

poly.addVertex(pt1)
poly.addVertex(pt2)
poly.addVertex(pt3)

# 创建开放多线段（polyline）
line = geo.createPolygon()
line.setIsClosed(False)
for pos in ((0,0,0), (1,1,0), (2,0,0)):
    pt = geo.createPoint()
    pt.setPosition(pos)
    line.addVertex(pt)

# 获取所有基元
all_prims = geo.prims()                    # tuple of hou.Prim
num_prims = len(geo.iterPrims())

# 通过索引获取
prim = geo.prim(0)

# 遍历
for prim in geo.prims():
    print(prim.number(), prim.type())

# 基元类型检查
prim.type()                                # hou.primType
isinstance(prim, hou.Polygon)              # 是否多边形
isinstance(prim, hou.Volume)               # 是否体积
isinstance(prim, hou.VDB)                  # 是否 VDB
isinstance(prim, hou.PackedPrim)           # 是否打包基元

# 基元属性
prim.attribValue("name")
prim.setAttribValue("name", "piece_0")

# 基元顶点
prim.vertices()                            # 返回顶点 tuple
prim.numVertices()

# 基元边
prim.edges()                               # 多边形的边

# 基元变换 (PackedPrim)
packed = prim                              # 假设是 PackedPrim
packed.transform()                         # hou.Matrix4
packed.setTransform(matrix)
packed.fullTransform()                     # 包含点位置的完整变换

# 模式匹配
prims = geo.globPrims("0-100")

# 删除基元
geo.deletePrims([prim1, prim2])
geo.deletePrims([prim1], keep_points=True) # 保留点
```

## Vertex 操作

```python
# 顶点是连接点和基元的桥梁
# 一个点可以被多个顶点引用
vtx = prim.vertices()[0]

# 顶点信息
vtx.point()                                # 关联的 hou.Point
vtx.prim()                                 # 关联的 hou.Prim
vtx.number()                               # 线性顶点编号
vtx.linearNumber()                         # 全局线性编号

# 顶点属性 (如 UV)
vtx.attribValue("uv")                      # (u, v, w)
vtx.setAttribValue("uv", (0.5, 0.5, 0.0))

# 遍历基元的顶点
for vtx in poly.vertices():
    print(vtx.point().number(), vtx.attribValue("uv"))
```

## Edge 操作

```python
# 获取边
edge = geo.findEdge(pt1, pt2)             # 通过两点查找边
edges = prim.edges()                       # 基元的所有边

# 边的端点
edge.points()                              # (hou.Point, hou.Point)
edge.prims()                               # 共享此边的基元

# 所有边
all_edges = geo.edges()                    # 内部效率考虑，慎用大几何体
```

## Attribute 操作

### 创建属性

```python
# Point 属性
geo.addAttrib(hou.attribType.Point, "Cd", (1.0, 1.0, 1.0))        # Color (vec3)
geo.addAttrib(hou.attribType.Point, "pscale", 1.0)                 # Float
geo.addAttrib(hou.attribType.Point, "id", 0)                       # Int
geo.addAttrib(hou.attribType.Point, "name", "")                    # String
geo.addAttrib(hou.attribType.Point, "orient", (0.0,0.0,0.0,1.0))  # Quaternion (vec4)

# Primitive 属性
geo.addAttrib(hou.attribType.Prim, "name", "")
geo.addAttrib(hou.attribType.Prim, "shop_materialpath", "")

# Vertex 属性
geo.addAttrib(hou.attribType.Vertex, "uv", (0.0, 0.0, 0.0))

# Detail/Global 属性
geo.addAttrib(hou.attribType.Global, "total_area", 0.0)

# 带选项的创建
geo.addAttrib(
    hou.attribType.Point,
    "my_attr",
    (0.0, 0.0, 0.0),
    transform_as_normal=False,      # 变换时作为法线处理
    create_local_variable=True       # 创建局部变量
)

# 数组属性
geo.addArrayAttrib(hou.attribType.Point, "neighbors", hou.attribData.Int, tuple_size=1)
```

### 查找和获取属性

```python
# 查找属性
attrib = geo.findPointAttrib("Cd")         # 返回 hou.Attrib 或 None
attrib = geo.findPrimAttrib("name")
attrib = geo.findVertexAttrib("uv")
attrib = geo.findGlobalAttrib("total_area")

# 列出所有属性
geo.pointAttribs()                         # 所有点属性列表
geo.primAttribs()                          # 所有基元属性列表
geo.vertexAttribs()                        # 所有顶点属性列表
geo.globalAttribs()                        # 所有 Detail 属性列表

# 属性信息
attrib.name()                              # 名称
attrib.dataType()                          # hou.attribData.Float/Int/String
attrib.size()                              # 组件数 (3 for vec3)
attrib.type()                              # hou.attribType.Point/Prim/Vertex/Global
attrib.defaultValue()                      # 默认值
attrib.isTransformedAsNormal()             # 是否作为法线变换
attrib.qualifier()                         # "point", "prim", "vertex", "detail"
```

### 读写 Detail 属性

```python
# Detail (Global) 属性
geo.addAttrib(hou.attribType.Global, "version", 1)
geo.setGlobalAttribValue("version", 2)
val = geo.attribValue("version")           # 读取 detail 属性

# 也可以通过 Detail 属性存储字符串
geo.addAttrib(hou.attribType.Global, "metadata", "")
geo.setGlobalAttribValue("metadata", "exported from houdini")
```

### 批量属性操作

```python
# 批量设置点属性 (高效)
# 使用 setPointFloatAttribValues (比逐点设置快很多)
values = [pt.position().x() for pt in geo.points()]  # 示例数据
geo.setPointFloatAttribValues("height", values)

# 批量读取
values = geo.pointFloatAttribValues("height")         # tuple of floats
int_values = geo.pointIntAttribValues("id")
str_values = geo.pointStringAttribValues("name")

# 批量设置基元属性
geo.setPrimFloatAttribValues("area", prim_values)

# 批量设置顶点属性
geo.setVertexFloatAttribValues("uv", vertex_uv_values)
```

### 删除属性

```python
attrib = geo.findPointAttrib("temp_attr")
if attrib:
    attrib.destroy()

# 或者
geo.findPointAttrib("temp_attr").destroy()
```

## Intrinsic 属性

内置的计算属性，不需要显式创建。

```python
# 几何体级 intrinsic
geo.intrinsicNames()                       # 所有可用 intrinsic 名称
geo.intrinsicValue("pointcount")           # 点数
geo.intrinsicValue("primitivecount")       # 基元数
geo.intrinsicValue("vertexcount")          # 顶点数
geo.intrinsicValue("bounds")              # 边界盒 (xmin,xmax,ymin,ymax,zmin,zmax)

# 基元级 intrinsic
prim.intrinsicNames()
prim.intrinsicValue("measuredarea")        # 面积
prim.intrinsicValue("measuredperimeter")   # 周长
prim.intrinsicValue("measuredvolume")      # 体积 (封闭体)
prim.intrinsicValue("typename")            # 类型名
```

## Group 操作

```python
# 创建组
pt_group = geo.createPointGroup("selected")
prim_group = geo.createPrimGroup("walls")
edge_group = geo.createEdgeGroup("border_edges")
vtx_group = geo.createVertexGroup("uv_seams")

# 添加到组
pt_group.add(point)
pt_group.add([pt1, pt2, pt3])              # 批量添加
prim_group.add(prim)

# 从组移除
pt_group.remove(point)

# 查询组
pt_group.contains(point)                   # 是否包含
pt_group.points()                          # 组中所有点
prim_group.prims()                         # 组中所有基元
len(pt_group)                              # 或 pt_group.size()

# 获取所有组
geo.pointGroups()
geo.primGroups()
geo.edgeGroups()
geo.vertexGroups()

# 按名称获取
geo.findPointGroup("selected")
geo.findPrimGroup("walls")

# 删除组
pt_group.destroy()                         # 删除组（不删除点）

# 组运算
# 使用 glob 语法
pts = geo.globPoints("@selected")          # 使用组名选择
prims = geo.globPrims("@walls")
```

## 几何体变换

```python
# 对整个几何体应用变换
xform = hou.hmath.buildTranslate(1, 0, 0)
geo.transform(xform)

# 构建变换矩阵
translate = hou.hmath.buildTranslate(x, y, z)
rotate = hou.hmath.buildRotate(rx, ry, rz)    # 欧拉角度
scale = hou.hmath.buildScale(sx, sy, sz)
combined = scale * rotate * translate          # 注意顺序

# 仅变换部分点
for pt in pt_group.points():
    pos = pt.position()
    new_pos = pos * xform
    pt.setPosition(new_pos)
```

## 合并几何体

```python
# 将另一个几何体合并进来
geo.merge(other_geo)

# 从 SOP 节点合并
other = hou.node("/obj/geo2/output").geometry()
geo.merge(other)

# 替换几何体内容
geo.copy(other_geo)
```

## 文件 I/O

```python
# 保存几何体到文件
geo.saveToFile("/path/to/output.bgeo.sc")    # 压缩二进制 (推荐)
geo.saveToFile("/path/to/output.obj")         # Wavefront OBJ
geo.saveToFile("/path/to/output.geo")         # Houdini JSON

# 从文件加载
geo = hou.Geometry()
geo.loadFromFile("/path/to/input.bgeo.sc")
```

## 空间查询

```python
# 最近点查询
nearest = geo.nearestPoint(hou.Vector3(1, 2, 3))  # 返回 hou.Point

# 边界盒
bbox = geo.boundingBox()                    # hou.BoundingBox
print(bbox.minvec(), bbox.maxvec())
print(bbox.center(), bbox.sizevec())

# 射线相交
# geo.intersect(origin, direction) — 用于射线测试
```

## NumPy 高性能优化

```python
import numpy as np

# 使用二进制字符串接口（比 tuple 接口快 10-100 倍）
raw = geo.pointFloatAttribValuesAsString("P")
positions = np.frombuffer(raw, dtype=np.float32).reshape(-1, 3).copy()

# 修改 (例: 所有 Y 值翻倍)
positions[:, 1] *= 2.0

# 写回
geo.setPointFloatAttribValuesFromString("P", positions.astype(np.float32).tobytes())

# 类似的方法也适用于其他属性
raw_cd = geo.pointFloatAttribValuesAsString("Cd")
colors = np.frombuffer(raw_cd, dtype=np.float32).reshape(-1, 3).copy()
```

## Data IDs (Houdini 18+)

修改 frozen geometry 后传递给其他 HOM 方法时，必须更新 data IDs：

```python
geo = hou.Geometry()
# ... 修改几何体 ...
geo.incrementAllDataIds()                  # 简单但不够高效

# 更精细的控制
geo.incrementTopologyDataId()              # 拓扑改变
attrib = geo.findPointAttrib("P")
attrib.incrementDataId()                   # 特定属性改变
geo.incrementDataIdsForAddOrRemove()       # 添加/删除元素后
```

## Volume 操作 (hou.Volume)

`hou.Volume` 继承自 `hou.Prim`，表示体素网格（Volume primitive）。

```python
# 获取 Volume
vol_node = hou.node("/obj/geo1/pyro_import1")
geo = vol_node.geometry()
vol = geo.prims()[0]                       # 假设第一个基元是 Volume
isinstance(vol, hou.Volume)                # True

# Volume 基本信息
vol.resolution()                           # (nx, ny, nz) 体素分辨率
vol.voxelSize()                            # (dx, dy, dz) 单个体素尺寸
vol.transform()                            # hou.Matrix3 — 体素空间到物体空间
vol.vertex(0).point().position()           # Volume 的锚点位置

# 采样（在世界空间位置采样体素值）
val = vol.sample(hou.Vector3(1.0, 2.0, 3.0))    # 三线性插值
gradient = vol.gradient(hou.Vector3(1.0, 2.0, 3.0))  # 梯度向量 hou.Vector3

# 单个体素读写
val = vol.voxel((ix, iy, iz))              # 读取体素值 (int 索引)
vol.setVoxel((ix, iy, iz), 1.0)            # 设置体素值

# 批量体素操作（高效）
all_vals = vol.allVoxels()                 # tuple of float (全部体素)
vol.setAllVoxels(new_values)               # 设置全部体素 (tuple/list of float)

# 二进制字符串接口（最快，配合 NumPy）
raw = vol.allVoxelsAsString()              # bytes
import numpy as np
data = np.frombuffer(raw, dtype=np.float32).copy()
data = data.reshape(vol.resolution())      # (nz, ny, nx) — 注意轴序
data *= 2.0                                # 例: 密度加倍
vol.setAllVoxelsFromString(data.astype(np.float32).tobytes())

# 体素索引 ↔ 位置 转换
pos = vol.indexToPos((ix, iy, iz))         # 体素索引 → 世界位置 hou.Vector3
idx = vol.posToIndex(hou.Vector3(x, y, z)) # 世界位置 → 最近体素索引 (ix,iy,iz)

# Volume 范围
vol_min, vol_max = vol.dataRange()         # (最小值, 最大值)
avg = vol.average()                        # 平均值

# SDF (Signed Distance Field) 相关
vol.isSDF()                                # 是否标记为 SDF
```

### 创建 Volume

```python
geo = hou.Geometry()

# 使用 SOP Verb 创建 Volume (推荐)
volume_verb = hou.sopNodeTypeCategory().nodeVerb("volume")
volume_verb.setParms({
    "type": 0,                             # 0=Volume, 1=VDB
    "totalvoxels": 500000,                 # 总体素数
    "uniform_volume": 1,                   # 均匀分辨率
    "size": (10, 10, 10),                  # 边界尺寸
})
volume_verb.execute(geo, [])

# 写入体素值
vol = geo.prims()[0]
nx, ny, nz = vol.resolution()
values = [0.0] * (nx * ny * nz)
# 设置中心体素为 1.0
cx, cy, cz = nx//2, ny//2, nz//2
values[cz * ny * nx + cy * nx + cx] = 1.0
vol.setAllVoxels(values)
```

### VDB 基元

```python
# VDB 是比标准 Volume 更高效的稀疏体积表示
vdb_prim = geo.prims()[0]
isinstance(vdb_prim, hou.VDB)              # True

# VDB 特有属性
vdb_prim.dataType()                        # hou.vdbData.Float/Vec3/Int/Bool
vdb_prim.activeVoxelCount()                # 活跃（非空）体素数
vdb_prim.activeVoxelBoundingBox()          # 活跃体素的边界盒

# VDB 也支持 sample/voxel/setVoxel 等方法
val = vdb_prim.sample(hou.Vector3(1, 2, 3))
```

## Selection 操作 (hou.Selection)

`hou.Selection` 表示几何元素的选择集，用于程序化选择操作。

```python
# 创建选择集
sel = hou.Selection(hou.geometryType.Points)    # 点选择
sel = hou.Selection(hou.geometryType.Primitives) # 基元选择
sel = hou.Selection(hou.geometryType.Vertices)   # 顶点选择
sel = hou.Selection(hou.geometryType.Edges)      # 边选择

# 从 SOP 获取当前选择
sop = hou.node("/obj/geo1/box1")
sel = sop.selection(hou.geometryType.Points)     # 当前点选择 (可能为 None)

# 添加/移除元素
sel.add(geo, 0)                            # 通过索引添加
sel.add(geo, (0, 1, 2, 3))                # 添加多个索引
sel.remove(geo, 0)                         # 移除索引
sel.clear()                                # 清空选择

# 设置选择字符串
sel.setSelectionString("0-10 20 30-40:2")  # 范围/步进语法

# 查询
sel.numSelected()                          # 选择数量
sel.selectionString()                      # 返回选择字符串 (如 "0-10 20")
sel.contains(geo, 5)                       # 是否包含索引 5
sel.freeze(geo)                            # 冻结选择 (展开通配符)

# 选择操作 — 拓扑相关
sel.grow(geo)                              # 扩展选择 (相邻元素)
sel.shrink(geo)                            # 收缩选择 (移除边界元素)
sel.boundary(geo)                          # 仅保留边界元素

# 转换选择类型
pt_sel = sel.convert(geo, hou.geometryType.Points)     # 转为点选择
prim_sel = sel.convert(geo, hou.geometryType.Primitives) # 转为基元选择

# 从组创建选择
sel = hou.Selection(hou.geometryType.Points)
group = geo.findPointGroup("selected")
if group:
    sel.add(geo, tuple(pt.number() for pt in group.points()))

# 设置 SOP 的选择
sop.setSelection(sel)

# 全选/反选
sel.invert(geo)                            # 反选
```

### 在 Viewport 中使用选择

```python
# 获取场景查看器中的当前选择
viewer = hou.ui.curDesktop().paneTabOfType(hou.paneTabType.SceneViewer)
selection = viewer.currentGeometrySelection()  # hou.GeometrySelection

# GeometrySelection 包含节点和选择的关联
if selection:
    for sel_entry in selection.selections():
        node = sel_entry.node()
        sel = sel_entry.selection()
        print(f"Node: {node.path()}, Selected: {sel.numSelected()}")

# 提示用户选择几何元素
geo_sel = viewer.selectGeometry(
    prompt="Select points to process",
    sel_type=hou.geometryType.Points,
    allow_drag=False,                      # 禁止拖拽选择
)
```

## 常用几何体构建模式

### 从头创建一个三角形

```python
geo = hou.Geometry()
geo.addAttrib(hou.attribType.Point, "Cd", (1.0, 1.0, 1.0))

p0 = geo.createPoint(); p0.setPosition((0, 0, 0))
p1 = geo.createPoint(); p1.setPosition((1, 0, 0))
p2 = geo.createPoint(); p2.setPosition((0, 1, 0))

poly = geo.createPolygon()
poly.addVertex(p0)
poly.addVertex(p1)
poly.addVertex(p2)

p0.setAttribValue("Cd", (1, 0, 0))  # 红
p1.setAttribValue("Cd", (0, 1, 0))  # 绿
p2.setAttribValue("Cd", (0, 0, 1))  # 蓝
```

### 创建网格

```python
geo = hou.Geometry()
rows, cols = 10, 10
points = []

for r in range(rows):
    for c in range(cols):
        pt = geo.createPoint()
        pt.setPosition((c, 0, r))
        points.append(pt)

for r in range(rows - 1):
    for c in range(cols - 1):
        poly = geo.createPolygon()
        poly.addVertex(points[r * cols + c])
        poly.addVertex(points[r * cols + c + 1])
        poly.addVertex(points[(r+1) * cols + c + 1])
        poly.addVertex(points[(r+1) * cols + c])
```

### 创建点云

```python
import random
geo = hou.Geometry()
geo.addAttrib(hou.attribType.Point, "pscale", 1.0)
geo.addAttrib(hou.attribType.Point, "Cd", (1.0, 1.0, 1.0))

for i in range(1000):
    pt = geo.createPoint()
    pt.setPosition((
        random.uniform(-5, 5),
        random.uniform(0, 10),
        random.uniform(-5, 5)
    ))
    pt.setAttribValue("pscale", random.uniform(0.1, 0.5))
    pt.setAttribValue("Cd", (random.random(), random.random(), random.random()))
```
