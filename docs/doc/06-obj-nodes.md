# OBJ Nodes — 对象节点与场景层级

OBJ 层级是 Houdini 场景的顶层，包含几何体容器、灯光、摄像机等。路径起始于 `/obj/`。

## hou.ObjNode 类

`hou.ObjNode` 继承自 `hou.Node`，添加了变换和场景层级相关的方法。

### 变换方法

```python
obj = hou.node("/obj/geo1")

# 世界变换 (包含所有父变换)
world_xform = obj.worldTransform()         # hou.Matrix4
obj.setWorldTransform(matrix)              # 设置世界变换

# 局部/参数变换 (仅当前节点的 t/r/s)
local_xform = obj.parmTransform()          # hou.Matrix4
obj.setParmTransform(matrix)

# 预变换 (在参数变换之前应用的额外变换)
pre_xform = obj.preTransform()             # hou.Matrix4
obj.setPreTransform(matrix)

# 将预变换合并到参数变换中
obj.movePreTransformIntoParmTransform()

# 获取原点世界位置
origin = obj.origin()                      # hou.Vector3

# 节点间变换
xform = obj1.getTransformToNode(obj2)
# 满足: obj1.worldTransform() * xform == obj2.worldTransform()

# 朝向矩阵
lookat = obj.buildLookatRotation(target_obj, up_vector=hou.Vector3(0,1,0))

# 完整变换链
# world = preTransform * parmTransform * parentWorldTransform * containingNetworkTransform
```

### 变换参数

OBJ 节点的标准变换参数：

```python
obj = hou.node("/obj/geo1")

# 位移
obj.parmTuple("t").set((1, 2, 3))          # tx, ty, tz
obj.parm("tx").set(5.0)

# 旋转 (欧拉角，度)
obj.parmTuple("r").set((0, 45, 0))         # rx, ry, rz

# 缩放
obj.parmTuple("s").set((1, 2, 1))          # sx, sy, sz

# 均匀缩放
obj.parm("scale").set(2.0)

# 枢轴
obj.parmTuple("p").set((0, 0, 0))          # px, py, pz

# 旋转顺序
obj.parm("rOrd").set(0)  # 0=XYZ, 1=XZY, 2=YXZ, 3=YZX, 4=ZXY, 5=ZYX

# 变换顺序
obj.parm("xOrd").set(0)  # 0=SRT, 1=STR, 2=RST, 3=RTS, 4=TSR, 5=TRS

# 保持位置 (Keep Position When Parenting)
obj.parm("keeppos").set(1)
```

### 父子关系

```python
# 设置父节点 (通过第一个输入连接)
child_obj.setFirstInput(parent_obj)

# 断开父子关系
child_obj.setFirstInput(None)

# 保持世界位置的取消父子关系
def unparent_keep_pos(node):
    world = node.worldTransform()
    node.setFirstInput(None)
    node.setWorldTransform(world)

# 保持世界位置的重新指定父节点
def reparent_keep_pos(node, new_parent):
    world = node.worldTransform()
    node.setFirstInput(new_parent)
    node.setWorldTransform(world)

# 获取子对象 (仅直接子)
children = parent_obj.children()
```

### Display / Render 节点

```python
obj = hou.node("/obj/geo1")

# 获取显示/渲染 SOP
display_sop = obj.displayNode()            # 有 Display Flag 的 SOP
render_sop = obj.renderNode()              # 有 Render Flag 的 SOP

# 对于 geo 容器，可以直接获取几何体
geo = display_sop.geometry() if display_sop else None
```

### 合并几何体

```python
# 将多个对象合并为一个 (会删除源对象)
target_obj = hou.node("/obj/merged_geo")
source_objs = [hou.node("/obj/geo1"), hou.node("/obj/geo2")]
target_obj.combineGeometry(source_objs)
```

### 显示选项

```python
obj.showOrigin()                   # 是否显示原点标记
obj.setShowOrigin(True)
obj.isUsingXray()                  # 是否 X 射线模式
obj.setUsingXray(True)
obj.isSelectableInViewport()       # 是否可在视口中选择
obj.setSelectableInViewport(False)
```

## OBJ 节点类型

### Geometry (geo)
几何体容器，包含 SOP 网络。

```python
geo = hou.node("/obj").createNode("geo", "my_geo")

# geo 容器参数
geo.setParms({
    "tx": 0, "ty": 0, "tz": 0,
    "rx": 0, "ry": 0, "rz": 0,
    "sx": 1, "sy": 1, "sz": 1,
    "shop_materialpath": "/mat/my_material",  # 指定材质
    "categories": "",                          # 渲染类别
})

# 在 geo 内创建 SOP 节点
box = geo.createNode("box")
box.setDisplayFlag(True)
```

### Subnet
子网（子节点为其他 OBJ 节点）。

```python
subnet = hou.node("/obj").createNode("subnet", "character")

# 在 subnet 内创建子对象
body = subnet.createNode("geo", "body")
head = subnet.createNode("geo", "head")
head.setFirstInput(body)  # 父子关系
```

### Camera (cam)
摄像机。

```python
cam = hou.node("/obj").createNode("cam", "render_cam")
cam.setParms({
    "tx": 5, "ty": 3, "tz": 10,
    "rx": -15, "ry": 30, "rz": 0,
    "focal": 50,               # 焦距 (mm)
    "aperture": 41.4214,       # 光圈大小 (mm) — 默认 = 标准 35mm
    "near": 0.01,              # 近裁剪面
    "far": 10000,              # 远裁剪面
    "resx": 1920, "resy": 1080,# 分辨率
    "aspect": 1.0,             # 像素宽高比
    "projection": 0,           # 0=透视, 1=正交, 2=Polar, 3=Cylindrical, 4=Lens Shader
    "orthowidth": 5,           # 正交宽度
    "fstop": 5.6,              # 光圈 (DoF)
    "focus": 10,               # 对焦距离
    "win": (0, 0),             # 画面偏移
    "winsize": (1, 1),         # 画面缩放
})

# 烘焙摄像机变换 (每帧创建关键帧)
import hou
src_cam = hou.node("/obj/animated_cam")
dst_cam = hou.node("/obj/baked_cam")

for frame in range(1, 241):
    hou.setFrame(frame)
    xform = src_cam.worldTransform()
    dst_cam.setWorldTransform(xform)
    for parm_name in ["tx","ty","tz","rx","ry","rz"]:
        key = hou.Keyframe()
        key.setFrame(frame)
        key.setValue(dst_cam.parm(parm_name).eval())
        dst_cam.parm(parm_name).setKeyframe(key)
```

### Light (hlight)
灯光。

```python
light = hou.node("/obj").createNode("hlight::2.0", "key_light")
light.setParms({
    "tx": 5, "ty": 8, "tz": 3,
    "rx": -50, "ry": 30, "rz": 0,
    "light_type": 0,           # 0=Point, 1=Directional/Distant, 2=Spot, 3=Area, 4=Environment
    "light_intensity": 1.0,
    "light_color": (1.0, 0.95, 0.9),  # 暖白色
    "light_exposure": 0,       # EV 曝光补偿
    "atten_type": 0,           # 0=No Attenuation, 1=Half Distance, 2=Physical
    "atten_dist": 100,         # 衰减距离
    "coneenable": 0,           # 聚光灯锥体
    "coneangle": 45,           # 锥角
    "conedelta": 10,           # 锥体柔化角
    "shadow_type": 1,          # 0=无阴影, 1=深度图, 2=光线追踪
    "shadow_intensity": 1.0,
    "shadowmap_res": 1024,
})

# 环境光
env_light = hou.node("/obj").createNode("envlight", "env")
env_light.setParms({
    "env_map": "$HIP/tex/studio_hdri.exr",
    "light_intensity": 0.5,
})
```

### Null Object
空对象（用作变换控制器）。

```python
ctrl = hou.node("/obj").createNode("null", "look_at_target")
ctrl.setParms({"tx": 0, "ty": 5, "tz": -10})

# 其他对象可以约束到此 null
```

### Bone / Skeleton
骨骼节点。

```python
bone = hou.node("/obj").createNode("bone", "upper_arm")
bone.setParms({
    "length": 2.0,
    "tx": 0, "ty": 5, "tz": 0,
})
```

### Fetch Object
引用另一个对象的变换/几何。

```python
fetch = hou.node("/obj").createNode("fetch", "ref_obj")
fetch.setParms({
    "fetchobj": "/obj/geo1",               # 引用对象路径
    "useinputoffset": 0,                    # 使用输入偏移
})
```

### DOP Network (dopnet)
动力学模拟网络容器。

```python
dopnet = hou.node("/obj").createNode("dopnet", "simulation")
dopnet.setParms({
    "startframe": 1,
    "timestep": 1.0/24,                    # 子帧时间步长
    "maxfeedback": 0,
})
# DOP 网络内创建 DOP 节点
# 详见 doc/11-dop-nodes.md
```

### Alembic Archive
加载 Alembic (.abc) 文件为场景层级。

```python
abc = hou.node("/obj").createNode("alembicarchive", "anim_cache")
abc.setParms({
    "fileName": "$HIP/cache/animation.abc",
    "buildHierarchy": 1,                    # 构建层级
    "channelRef": 1,                        # 通道引用
    "flattenVisibility": 0,
    "polysoup": 0,
})
# 自动展开为子对象层级
abc.parm("buildHierarchy").pressButton()
```

### Muscle
肌肉系统 (角色 TD)。

```python
muscle = hou.node("/obj").createNode("muscle", "bicep")
muscle.setParms({
    "length": 3.0,
    "radius": 0.3,
})
```

### Agent
群集 (Crowd) 代理对象。

```python
agent = hou.node("/obj").createNode("agent", "crowd_agent")
# 群集工作流使用 Agent SOP 和 Crowd Solver DOP
```

### Blend Object
混合/约束对象。

```python
blend = hou.node("/obj").createNode("blend", "constrained_obj")
# 混合多个目标变换
blend.setInput(0, target1)
blend.setInput(1, target2)
blend.setParms({
    "weight0": 0.5,            # 目标 0 的权重
    "weight1": 0.5,            # 目标 1 的权重
})
```

## OBJ 层级常用模式

### 创建完整场景

```python
obj = hou.node("/obj")

# 地面
ground_geo = obj.createNode("geo", "ground")
grid = ground_geo.createNode("grid")
grid.setParms({"sizex": 50, "sizey": 50})
grid.setDisplayFlag(True)

# 主角色
char = obj.createNode("subnet", "character")
body = char.createNode("geo", "body")
head = char.createNode("geo", "head")
head.setFirstInput(body)  # head 跟随 body
body.setParms({"ty": 1.0})
head.setParms({"ty": 1.5})

# 灯光
key = obj.createNode("hlight::2.0", "key_light")
key.setParms({"tx": 5, "ty": 8, "tz": 3, "light_intensity": 1.5})

fill = obj.createNode("hlight::2.0", "fill_light")
fill.setParms({"tx": -4, "ty": 5, "tz": 5, "light_intensity": 0.5})

# 摄像机
cam = obj.createNode("cam", "render_cam")
cam.setParms({"tx": 3, "ty": 2, "tz": 8, "rx": -10, "ry": 20, "focal": 50})

obj.layoutChildren()
```

### 遍历场景中所有对象

```python
def list_scene_objects(parent=None):
    if parent is None:
        parent = hou.node("/obj")
    for child in parent.children():
        if isinstance(child, hou.ObjNode):
            pos = child.origin()
            print(f"{child.path()} type={child.type().name()} pos=({pos.x():.2f}, {pos.y():.2f}, {pos.z():.2f})")
            if child.type().name() == "subnet":
                list_scene_objects(child)

list_scene_objects()
```

### 批量设置材质

```python
import hou
for obj in hou.node("/obj").children():
    if obj.type().name() == "geo":
        obj.parm("shop_materialpath").set("/mat/default_material")
```
