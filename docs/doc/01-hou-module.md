# hou Module — Houdini Object Model 核心

`hou` 是 Houdini Python API (HOM) 的顶级包，提供访问和控制 Houdini 所有功能的入口。

## 模块层级结构

```
hou
├── node("/path")              # 通过路径获取节点
├── pwd()                      # 获取当前正在 cook 的节点
├── parent()                   # 获取当前节点的父节点
├── root()                     # 获取根节点 "/"
├── hipFile                    # .hip 文件操作模块
├── hda                        # HDA 管理模块
├── ui                         # UI 交互模块
├── shelves                    # Shelf 工具管理
├── takes                      # Takes 系统
├── playbar                    # 时间线/播放控制
├── qt                         # Qt 集成
├── sopNodeTypeCategory()      # SOP 节点类型类别
├── objNodeTypeCategory()      # OBJ 节点类型类别
├── vopNodeTypeCategory()      # VOP 节点类型类别
├── cop2NodeTypeCategory()     # COP2 节点类型类别
├── lopNodeTypeCategory()      # LOP 节点类型类别
├── dopNodeTypeCategory()      # DOP 节点类型类别
├── ropNodeTypeCategory()      # ROP 节点类型类别
└── topNodeTypeCategory()      # TOP 节点类型类别
```

## 全局函数

### 节点访问

```python
hou.node("/obj/geo1")              # 通过绝对路径获取节点
hou.node("/obj/geo1/box1")         # 获取 SOP 节点
hou.pwd()                          # 获取当前 cooking 节点（在 Python SOP/表达式中使用）
hou.parent()                       # 等价于 hou.pwd().parent()
hou.root()                         # 获取根节点 "/"
hou.selectedNodes()                # 获取当前网络编辑器中选中的节点列表
hou.selectedItems()                # 获取选中的节点和网线
```

### 场景文件操作 (hou.hipFile)

```python
hou.hipFile.save()                         # 保存当前 .hip 文件
hou.hipFile.save("/path/to/file.hip")      # 另存为
hou.hipFile.load("/path/to/file.hip")      # 加载场景
hou.hipFile.clear()                        # 新建空场景
hou.hipFile.name()                         # 当前文件名
hou.hipFile.path()                         # 当前文件完整路径
hou.hipFile.hasUnsavedChanges()            # 是否有未保存的更改
hou.hipFile.setName("/new/path.hip")       # 设置文件名（不保存）
hou.hipFile.importFBX("/path/to.fbx")      # 导入 FBX
hou.hipFile.merge("/path/to/other.hip")    # 合并另一个 hip 文件
```

### 时间与帧

```python
hou.frame()                        # 当前帧号 (float)
hou.intFrame()                     # 当前帧号 (int)
hou.time()                         # 当前时间（秒）
hou.setFrame(frame)                # 设置帧号
hou.setTime(seconds)               # 设置时间
hou.fps()                          # 帧率
hou.setFps(fps)                    # 设置帧率
hou.playbar.play()                 # 开始播放
hou.playbar.stop()                 # 停止播放
hou.playbar.isPlaying()            # 是否正在播放
hou.playbar.frameRange()           # 返回 (start, end) 帧范围
hou.playbar.setFrameRange(s, e)    # 设置帧范围
hou.playbar.playbackRange()        # 播放范围
hou.playbar.setPlaybackRange(s, e) # 设置播放范围
```

### UI 交互 (hou.ui)

```python
hou.ui.displayMessage("Hello")                          # 弹出消息对话框
hou.ui.displayMessage("Sure?", buttons=("Yes","No"))    # 带按钮的对话框，返回按钮索引
hou.ui.displayConfirmation("Delete?")                   # 确认对话框
hou.ui.readInput("Enter name:")                         # 输入对话框，返回 (button, text)
hou.ui.selectFile(pattern="*.bgeo")                     # 文件选择对话框
hou.ui.selectNode()                                     # 节点选择对话框
hou.ui.selectColor()                                    # 颜色选择器
hou.ui.setStatusMessage("Working...")                   # 设置状态栏消息
hou.ui.curDesktop()                                     # 当前桌面布局
hou.ui.paneTabOfType(hou.paneTabType.NetworkEditor)     # 获取指定类型的面板
```

### 环境与全局变量

```python
hou.getenv("HIP")                  # 获取环境变量
hou.putenv("MYVAR", "value")       # 设置环境变量
hou.expandString("$HIP/geo")       # 展开 Houdini 变量
hou.hscriptExpression("$F")        # 执行 HScript 表达式
hou.text.encode("name with spaces")# 编码字符串（处理特殊字符）
hou.text.decode("name_with_spaces")# 解码字符串
```

### 向量与矩阵类型

```python
# 向量
hou.Vector2(x, y)
hou.Vector3(x, y, z)
hou.Vector4(x, y, z, w)

# 矩阵
hou.Matrix2(values)        # 2x2
hou.Matrix3(values)        # 3x3 (旋转/缩放)
hou.Matrix4(values)        # 4x4 (完整变换)

# 四元数
hou.Quaternion(x, y, z, w)
hou.Quaternion(hou.Vector3(0,1,0), angle_deg)  # 轴-角构造

# 边界盒
hou.BoundingBox()
hou.BoundingBox(xmin, ymin, zmin, xmax, ymax, zmax)

# 颜色
hou.Color(r, g, b)

# 常用操作
v = hou.Vector3(1, 2, 3)
v.length()                 # 向量长度
v.normalized()             # 归一化
v.dot(other)               # 点积
v.cross(other)             # 叉积 (仅 Vector3)

m = hou.Matrix4(1)         # 单位矩阵
m.inverted()               # 逆矩阵
m.transposed()             # 转置
m.extractTranslates()      # 提取位移
m.extractRotates()         # 提取旋转（欧拉角）
m.extractScales()          # 提取缩放
```

### 枚举类型

```python
# 属性类型
hou.attribType.Point
hou.attribType.Prim
hou.attribType.Vertex
hou.attribType.Global       # Detail 属性

# 属性数据类型
hou.attribData.Float
hou.attribData.Int
hou.attribData.String

# 基元类型
hou.primType.Polygon
hou.primType.NURBSCurve
hou.primType.NURBSSurface
hou.primType.BezierCurve
hou.primType.BezierSurface
hou.primType.Volume
hou.primType.VDB
hou.primType.PackedGeometry
hou.primType.Agent

# 节点标志
hou.nodeFlag.Display
hou.nodeFlag.Render
hou.nodeFlag.Template
hou.nodeFlag.Bypass
hou.nodeFlag.Lock

# 节点事件类型
hou.nodeEventType.ParmTupleChanged
hou.nodeEventType.FlagChanged
hou.nodeEventType.NameChanged
hou.nodeEventType.ChildCreated
hou.nodeEventType.ChildDeleted
hou.nodeEventType.InputRewired
```

### 异常类型

```python
hou.Error                      # 所有 hou 异常的基类
hou.ObjectWasDeleted           # 节点/对象已被删除
hou.OperationFailed            # 操作失败
hou.PermissionError            # 写权限被拒绝
hou.GeometryPermissionError    # 尝试修改只读几何体
hou.InvalidInput               # 无效输入连接
hou.InvalidSize                # 大小不匹配
hou.NodeError                  # 在 Python 节点中抛出以标记错误状态
hou.NodeWarning                # 在 Python 节点中抛出以标记警告状态
hou.NotAvailable               # 功能在当前上下文不可用
```

## 常用模式

### 获取当前选中节点并操作

```python
nodes = hou.selectedNodes()
for n in nodes:
    print(n.path(), n.type().name())
```

### 在 Python Shell 中快速创建网络

```python
geo = hou.node("/obj").createNode("geo", "my_geo")
box = geo.createNode("box", "my_box")
xform = box.createOutputNode("xform")
xform.parm("tx").set(2.0)
xform.setDisplayFlag(True)
xform.setRenderFlag(True)
geo.layoutChildren()
```

### 批量修改参数

```python
node = hou.node("/obj/geo1/box1")
node.setParms({
    "sizex": 2.0,
    "sizey": 3.0,
    "sizez": 1.0,
    "divsx": 10,
    "divsy": 10,
})
```
