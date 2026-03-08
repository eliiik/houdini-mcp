# DOP Nodes — 动力学模拟系统

DOP (Dynamic OPerator) 网络处理物理模拟，包含刚体、流体、布料、粒子、烟火等。默认网络路径为 `/obj/dopnet1/`。

## hou.DopNode 类

`hou.DopNode` 继承自 `hou.OpNode`，用于 DOP 网络中的节点操作。

```python
dopnet = hou.node("/obj/dopnet1")

# 获取模拟对象
sim = dopnet.simulation()                   # hou.DopSimulation

# DOP 网络参数
dopnet.parm("startframe").set(1)
dopnet.parm("timestep").set(1.0/24)          # 每帧步长
dopnet.parm("maxfeedback").set(0)            # 最大反馈迭代

# 重置模拟
dopnet.parm("resimulate").pressButton()
```

## hou.DopSimulation 类

```python
sim = dopnet.simulation()

# 获取所有模拟对象
objects = sim.objects()                       # tuple of hou.DopObject
obj = sim.findObject("box_object1")          # 按名称查找
objs = sim.findAllObjects("piece*")          # 模式匹配

# 获取关系
rels = sim.relationships()                   # tuple of hou.DopRelationship
rel = sim.findRelationship("merge_affectors")

# 数据查找 (斜杠分隔路径)
data = sim.findData("box_object1/Forces/Gravity_gravity1")
all_data = sim.findAllData("*/Geometry")

# 模拟时间信息
sim.timestep()                               # 时间步长
sim.time()                                   # 当前模拟时间
sim.memoryUsage()                            # 内存占用 (bytes)
sim.dopNetNode()                             # 父 DOP 网络节点

# 创建/删除对象 (仅 Script Solver 内)
# new_obj = sim.createObject("custom_obj", True)
# sim.removeObject(obj)
```

## hou.DopObject 类

```python
dop_obj = sim.findObject("box_object1")

# 基本信息
dop_obj.name()                               # 对象名称
dop_obj.objid()                              # 唯一对象 ID (int, 不复用)
dop_obj.id()                                 # GUID 字符串

# 获取几何体
geo = dop_obj.geometry()                     # hou.Geometry (只读)

# 获取变换
xform = dop_obj.transform()                  # hou.Matrix4 (世界变换)
pos = hou.Vector3(xform.extractTranslates())
rot = hou.Vector3(xform.extractRotates())

# 读取 DOP 数据
dop_obj.dopDataPath()                        # DOP 数据路径
dop_obj.path()                               # 数据树内路径
dop_obj.dataType()                           # 数据类型字符串

# 读取子数据
position_data = dop_obj.findSubData("Position")
if position_data:
    pos = position_data.options().field("t")  # (tx, ty, tz)

velocity_data = dop_obj.findSubData("Velocity")
if velocity_data:
    vel = velocity_data.options().field("v")

# 子数据操作
all_sub = dop_obj.subData()                  # dict: name → DopData
all_sub = dop_obj.findAllSubData("Forces/*", recurse=True)  # 递归搜索

# 记录操作
dop_obj.recordTypes()                        # 可用记录类型
opts = dop_obj.options()                     # "Options" 记录快捷方式
rec = dop_obj.record("Options")              # 按类型获取记录

# 冻结 (快照不随模拟更新)
frozen = dop_obj.freeze()
frozen.isFrozen()                            # True
```

## hou.DopData 类

```python
data = dop_obj.findSubData("Geometry")

# 数据信息
data.name()                                  # 数据名称
data.dataType()                              # 数据类型 (如 "SIM_EmptyData")
data.path()                                  # 数据树内路径
data.simulation()                            # 父模拟
data.creator()                               # 创建此数据的 DopNode

# 记录 (Records)
data.recordTypes()                           # 记录类型列表
opts = data.options()                        # "Options" 记录
rec = data.record("Options")                 # 按类型获取
recs = data.records("Impacts")              # 多行记录

# 子数据
sub_data = data.findSubData("child_name")    # 按名称查找
sub_data = data.findSubData("Forces/Gravity") # 斜杠路径
sub_data_dict = data.subData()               # dict: name → DopData
all_matching = data.findAllSubData("*", recurse=True)  # 递归匹配

# 创建/附加子数据 (仅 Script Solver 内)
# new_data = data.createSubData("custom", "SIM_EmptyData")
# data.attachSubData(existing_data, "custom_name")
# data.removeData("child_name")
# data.copyContentsFrom(other_data)

# 冻结
frozen = data.freeze()
```

## hou.DopRecord 类

DopData 内部的名-值对表。

```python
record = dop_obj.options()                  # "Options" 记录

# 读取字段
record.fieldNames()                         # 所有字段名 tuple
record.field("force")                       # 读取字段值 (auto type)
record.fieldType("force")                   # hou.fieldType (Vector3/Float/Int/String)
record.recordIndex()                        # 记录索引
record.recordType()                         # 记录类型名

# 写入字段 (仅 Script Solver 内可写)
record.setField("force", hou.Vector3(0, -9.81, 0))
record.setFieldBool("active", True)

# 转为字典
def record_to_dict(rec):
    return {name: rec.field(name) for name in rec.fieldNames()}

# 多行记录 (例: Impact Records)
impacts = dop_obj.findSubData("Impacts")
if impacts:
    for rec in impacts.records("Impacts"):
        t = rec.field("time")
        impulse = rec.field("impulse")
        pos = rec.field("position")
```

## hou.DopRelationship 类

存储 DOP 对象间的关系（如碰撞/约束关联）。

```python
for rel in sim.relationships():
    print(f"Relationship: {rel.name()}")
    print(f"  Object IDs: {rel.objectIds()}")
    # 继承 DopData 的所有方法 (subData, options, etc.)

# 查找特定关系
rel = sim.findRelationship("merge_affectors")
```

## hou.dop 模块 (Script Solver 支持)

```python
import hou

# Script Solver 内部使用 (两次执行: Pass 1 参数, Pass 2 求解)
if hou.dop.isScriptSolverRunning():
    # Pass 2: 只读访问
    solver_data = hou.dop.scriptSolverData()      # 只读 solver 数据
    objects = hou.dop.scriptSolverObjects()         # 已有对象
    new_objects = hou.dop.scriptSolverNewObjects()  # 新创建的对象

# Pass 1: 可写访问 (通过 DopNode)
# dopnode.pythonSolverData()                       # 可写 solver 数据
# dopnode.processedObjects()                       # 正在处理的对象
```

## DOP 网络结构

DOP 网络 **不是** 数据流图（不像 SOP）。它定义模拟对象的 **行为和关系**，求解器按时间步求值。

```
DOPnet
├── 对象节点 (Objects) — 定义模拟对象
├── 求解器 (Solvers) — 物理求解逻辑
├── 力场 (Forces) — 作用于对象的力
├── 约束 (Constraints) — 对象间的连接
├── 数据节点 (Data) — 附加到对象的自定义数据
└── merge — 合并流 (左输入影响右输入)
```

**典型连线模式:**
```
rbdpackedobject ──┐
groundplane ──────┤
bulletrbdsolver ──├── merge ──► output
gravity ──────────┤
constraintnetwork ┘
```

**DOP 对象上的常见数据名:**
- `Geometry` — SOP 几何体
- `ConstraintGeometry` — 约束基元 (RBD/Vellum)
- `Position` — 位置/朝向
- `Velocity` — 线速度/角速度
- `Solver` — 附加的求解器引用
- `Forces/*` — 力数据

## 一、DOP 对象节点 (Objects)

### 刚体对象

```python
dopnet = hou.node("/obj").createNode("dopnet", "sim")

# RBD Packed Object (推荐 — 最高效的刚体模拟)
rbd = dopnet.createNode("rbdpackedobject", "rbd_pieces")
rbd.setParms({
    "soppath": "/obj/fractured_geo/OUT",      # SOP 几何体路径
    "use_deforming_geometry": 0,               # 0=静态网格, 1=变形网格
    "obbpadding": 0.01,                        # 碰撞边距
    "computemass": 1,                          # 自动计算质量
    "density": 1000,                           # 密度 (kg/m³)
    "friction": 0.5,                           # 摩擦系数
    "bounce": 0.3,                             # 弹性系数
    "inertialtensorstiffness": 1.0,           # 惯性张量刚度
    "initialstate": 0,                         # 0=Active, 1=Passive
    "glue": -1,                                # 胶合强度 (-1=无限)
})

# Static Object (静态碰撞体)
static = dopnet.createNode("staticobject", "ground")
static.setParms({
    "soppath": "/obj/ground/grid1",
    "friction": 0.8,
    "bounce": 0.1,
    "usetransform": 1,                         # 使用 OBJ 变换
})

# Ground Plane (无限地面)
ground = dopnet.createNode("groundplane", "floor")
ground.setParms({
    "position": (0, 0, 0),
    "direction": (0, 1, 0),                    # 法线方向
    "friction": 0.5,
    "bounce": 0.3,
})

# Terrain Object (地形碰撞)
terrain = dopnet.createNode("terrainobject", "terrain_col")
terrain.setParms({
    "soppath": "/obj/terrain/heightfield1",
})
```

### 流体对象

```python
# FLIP Fluid Object (液体)
flip = dopnet.createNode("flipobject", "water")
flip.setParms({
    "soppath": "/obj/water_source/OUT",
    "particle_separation": 0.05,               # 粒子间距 (越小越精细)
    "grid_scale": 2.0,                         # 网格比例
    "viscosity": 0,                            # 粘度 (0=水, 高=蜂蜜)
    "surface_tension": 0,                      # 表面张力
    "density": 1000,                           # 密度 (水=1000)
    "bounce": 0.0,
    "friction": 0.0,
})

# Smoke Object (烟雾/火焰)
smoke = dopnet.createNode("smokeobject", "pyro")
smoke.setParms({
    "initialsize": (2, 2, 2),                  # 初始域大小
    "initialcenter": (0, 1, 0),
    "div_size": 0.05,                          # 体素大小
    "use_noise": 0,
    "initial_density": 0,
    "initial_temperature": 0,
    "initial_fuel": 0,
})
```

### 布料/线/Vellum 对象

```python
# Cloth Object (布料)
cloth = dopnet.createNode("clothobject", "fabric")
cloth.setParms({
    "soppath": "/obj/cloth_geo/grid1",
    "stretch_stiffness": 1000,
    "shear_stiffness": 100,
    "bend_stiffness": 10,
    "density": 0.1,
    "damping": 0.01,
})

# Wire Object (线/绳索)
wire = dopnet.createNode("wireobject", "rope")
wire.setParms({
    "soppath": "/obj/rope_geo/curve1",
    "linear_stiffness": 1000,
    "angular_stiffness": 100,
    "density": 1.0,
})

# Vellum Object (统一布料/气球/颗粒)
# 注: Vellum 通常在 SOP 层使用 Vellum Configure 节点
```

## 二、求解器节点 (Solvers)

### Bullet 刚体求解器

```python
# RBD Bullet Solver (推荐刚体求解器)
bullet = dopnet.createNode("bulletrbdsolver", "bullet_solver")
bullet.setParms({
    "numsubsteps": 2,                          # 子步数 (精度 vs 速度)
    "usepointvelocity": 1,                     # 使用点速度
    "use_ground_plane": 1,                     # 使用地面碰撞
    "collisionpadding": 0.005,                 # 碰撞填充
    "sleeping_threshold_linear": 0.4,          # 线性休眠阈值
    "sleeping_threshold_angular": 0.5,         # 角速度休眠阈值
    "sleeping_time": 2.0,                      # 休眠时间
})

# 连接: rbd_object → bullet_solver → merge
rbd.setInput(0, None)
bullet.setInput(0, rbd)

# RBD Solver (旧版)
rbd_solver = dopnet.createNode("rbdsolver", "rbd_legacy")
```

### FLIP 流体求解器

```python
# FLIP Solver
flip_solver = dopnet.createNode("flipsolver", "flip_solve")
flip_solver.setParms({
    "substeps": 1,                             # 最小子步
    "maxsubsteps": 5,                          # 最大子步
    "cfl": 1.0,                                # CFL 条件
    "pressureiterations": 100,                 # 压力迭代
    "viscosity_model": 0,                      # 粘度模型
    "surfacetension_enable": 0,                # 表面张力
    "particle_reseeding": 1,                   # 粒子重采样
    "reseed_min_particles": 4,                 # 最小粒子密度
    "reseed_max_particles": 16,                # 最大粒子密度
    "narrow_bandwidth": 3.0,                   # 窄带宽度
    "velocity_transfer_method": 1,             # 0=FLIP, 1=APIC
    "whitewater_enable": 0,                    # 白沫
})

flip_solver.setInput(0, flip)
```

### Pyro 求解器

```python
# Pyro Solver (烟火模拟)
pyro_solver = dopnet.createNode("pyrosolver::3.0", "pyro_solve")
pyro_solver.setParms({
    "substeps": 1,
    "timescale": 1.0,
    # 燃烧
    "burn_enable": 1,
    "burn_rate": 0.9,                          # 燃烧速率
    "burn_temp": 1.0,                          # 燃烧温度
    "fuel_inefficiency": 0.2,                  # 燃料低效率
    # 烟雾
    "smoke_amount": 1.0,
    "smoke_cooldown": 0.3,                     # 烟雾冷却
    # 浮力
    "buoyancy": 1.0,                           # 浮力
    "buoyancy_dir": (0, 1, 0),                # 浮力方向
    # 湍流
    "turb_enable": 1,
    "turb_scale": 1.0,
    "turb_detail": 3,
    # 耗散
    "dissipation": 0.1,                        # 密度耗散
    "cooling_rate": 0.5,                       # 温度冷却
    # 域调整
    "resize_enable": 1,
    "resize_threshold": 0.001,
})

pyro_solver.setInput(0, smoke)
```

### POP 粒子求解器

```python
# POP Solver (粒子)
pop_solver = dopnet.createNode("popsolver", "pop_solve")
pop_solver.setParms({
    "substeps": 1,
    "maxsubsteps": 10,
    "integrator": 1,                           # 0=Euler, 1=Midpoint, 2=RK4
    "drag": 0.0,
    "wind": (0, 0, 0),
})

# POP Source (粒子发射源)
pop_source = dopnet.createNode("popsource", "emitter")
pop_source.setParms({
    "soppath": "/obj/emitter/OUT",
    "type": 0,                                 # 0=Points, 1=Surface, 2=Volume
    "const_num_pts": 1000,                     # 每帧发射数
    "const_life_min": 1.0,                     # 最小寿命
    "const_life_max": 3.0,                     # 最大寿命
    "inheritvel": 0.5,                         # 继承速度
    "vel": (0, 2, 0),                          # 初始速度
    "var": (0.5, 0.5, 0.5),                   # 速度随机变化
})
```

### Vellum 求解器

```python
# Vellum 通常用 SOP 层级的一体化节点
geo = hou.node("/obj/geo1")

# Vellum Configure (SOP 层级设置)
vellum_config = geo.createNode("vellumconstraints::2.0", "vellum_setup")
vellum_config.setParms({
    "type": 0,                                 # 0=Cloth, 1=Hair, 2=String, 3=Strut, 4=SoftBody
    "stretch_stiffness": 1e10,
    "bend_stiffness": 1e5,
    "compression_stiffness": 1e10,
    "damping_ratio": 0.01,
})

# Vellum Solver (SOP 层级)
vellum_solver = geo.createNode("vellumsolver", "vellum_sim")
vellum_solver.setParms({
    "substeps": 5,
    "constraint_iterations": 100,
    "smoothing_iterations": 10,
    "timescale": 1.0,
    "groundposition": 0,                       # 地面高度
    "groundcol": 1,                            # 地面碰撞
    "selfcol": 1,                              # 自碰撞
    "friction": 0.5,
    "dynamic_friction_scale": 0.1,
})
vellum_solver.setInput(0, vellum_config, 0)    # Geometry
vellum_solver.setInput(1, vellum_config, 1)    # Constraints

# Vellum Drape (预模拟落位)
drape = geo.createNode("vellumdrape", "drape")
drape.setParms({
    "frames": 120,                             # 模拟帧数
    "substeps": 5,
})

# Vellum I/O
# Vellum Post Process (后处理)
post = geo.createNode("vellumpostprocess", "post")
post.setParms({
    "computenormals": 1,
    "smooth_iterations": 5,
    "thickness": 0.001,
})
```

### Cloth/Wire 求解器

```python
# Cloth Solver
cloth_solver = dopnet.createNode("clothsolver", "cloth_solve")
cloth_solver.setParms({
    "substeps": 5,
    "collision_passes": 20,
    "selfcollision_passes": 10,
})
cloth_solver.setInput(0, cloth)

# Wire Solver
wire_solver = dopnet.createNode("wiresolver", "wire_solve")
wire_solver.setParms({
    "substeps": 5,
    "spatial_scale": 1.0,
})
wire_solver.setInput(0, wire)
```

### Finite Element (有限元)

```python
# Finite Element Solver (高精度变形)
fe_solver = dopnet.createNode("finiteelementsolver", "fe_solve")
fe_solver.setParms({
    "substeps": 5,
    "integrator": 1,                           # 0=BE, 1=Newmark
    "damping": 0.01,
})
```

## 三、力场节点 (Forces)

```python
# Gravity (重力)
gravity = dopnet.createNode("gravity", "grav")
gravity.setParms({
    "forcey": -9.81,                           # 重力加速度
})

# Uniform Force (均匀力)
uniform = dopnet.createNode("uniformforce", "wind_force")
uniform.setParms({
    "force": (5, 0, 0),                        # 力方向和大小
})

# Fan Force (风扇力)
fan = dopnet.createNode("fanforce", "fan")
fan.setParms({
    "force": 100,
    "soppath": "",                              # 可选 SOP 形状
})

# Drag Force (阻力)
drag = dopnet.createNode("dragforce", "air_drag")
drag.setParms({
    "drag": 0.1,
})

# Field Force (体积场力)
field_force = dopnet.createNode("fieldforce", "custom_force")
field_force.setParms({
    "fielddataname": "vel",                    # 使用速度场
})

# POP 专用力 (在 POP Solver 内)
pop_force = dopnet.createNode("popforce::2.0", "push")
pop_force.setParms({
    "force": (0, 5, 0),
    "noise_amp": 1.0,
    "noise_freq": 2.0,
})

pop_wind = dopnet.createNode("popwind", "wind")
pop_wind.setParms({
    "velocity": (3, 0, 0),
    "airresist": 0.5,
})

pop_drag = dopnet.createNode("popdrag", "drag")
pop_drag.setParms({
    "airresist": 0.1,
    "windvel": (0, 0, 0),
})

# POP Attract (吸引力)
pop_attract = dopnet.createNode("popattract", "attract")
pop_attract.setParms({
    "type": 0,                                 # 0=Point, 1=Curve, 2=Surface
    "position": (0, 0, 0),
    "force": 10,
    "ambientspeed": 0,
})

# POP Kill (销毁粒子)
pop_kill = dopnet.createNode("popkill", "kill")
pop_kill.setParms({
    "rule": 0,                                 # 0=Age, 1=Group, 2=VEX
})
```

## 四、约束节点 (Constraints)

```python
# Constraint Network (约束网络 — 用于 RBD)
con_net = dopnet.createNode("constraintnetwork", "constraints")
con_net.setParms({
    "soppath": "/obj/constraints/OUT",         # SOP 约束几何
    "constraintname": "constraint",            # 约束属性名
})

# 约束类型 (通过 SOP 几何定义)
# 在 SOP 层级创建约束几何:
# - 两点线段连接两个 piece，prim attrib "constraint_name" 和 "constraint_type"
# - Glue: 胶合 (超过阈值断裂)
# - Spring: 弹簧 (可拉伸)
# - Hinge: 铰链 (旋转约束)
# - Slider: 滑块 (线性约束)
# - ConeTwist: 锥扭 (球窝关节)

# Glue Constraint Relationship
glue = dopnet.createNode("glueconrel", "glue_constraints")
glue.setParms({
    "strength": 1000,                          # 胶合强度
    "propagation_rate": -1,                    # 传播率 (-1=不传播)
    "propagation_iterations": 0,
})

# Spring Constraint
spring = dopnet.createNode("springconrel", "springs")
spring.setParms({
    "stiffness": 100,
    "damping": 10,
    "restlength": -1,                          # -1=自动
})

# Hard Constraint Relationship
hard = dopnet.createNode("hardconrel", "fixed")
hard.setParms({
    "type": 0,                                 # 0=Position, 1=Rotation, 2=All
})

# Pin Constraint (固定到世界)
pin = dopnet.createNode("anchorobjpointpos", "pin")
pin.setParms({
    "objpath": "/obj/geo1",
    "pointgroup": "pinned",
})
```

## 五、数据与工具节点

```python
# SOP Solver (在 DOP 中使用 SOP 逻辑)
sop_solver = dopnet.createNode("sopsolver", "custom_logic")
# 内部可以用 SOP 节点处理模拟几何

# Gas Resize Fluid Domain (自动调整流体域)
resize = dopnet.createNode("gasresizefluiddomain", "resize_domain")
resize.setParms({
    "padding": 1,
    "threshold": 0.001,
    "bound_min_padding": (2, 2, 2),
    "bound_max_padding": (2, 2, 2),
})

# SOP Scalar Field (从 SOP 导入标量场)
scalar_field = dopnet.createNode("sopscalarfield", "density_source")
scalar_field.setParms({
    "soppath": "/obj/source_geo/volume1",
    "fieldname": "density",
})

# SOP Vector Field (从 SOP 导入向量场)
vector_field = dopnet.createNode("sopvectorfield", "vel_source")
vector_field.setParms({
    "soppath": "/obj/vel_geo/volume1",
    "fieldname": "vel",
})

# Merge (合并多个 DOP 流)
merge = dopnet.createNode("merge", "merge_sim")
merge.setInput(0, bullet)
merge.setInput(1, gravity)
merge.setInput(2, con_net)

# Multi Solver (多求解器合并)
multi = dopnet.createNode("multisolver", "multi_solve")
multi.setInput(0, bullet)
multi.setInput(1, sop_solver)

# Switch (条件切换)
switch = dopnet.createNode("switch", "sim_switch")
switch.setParms({"input": 0})

# Output (DOP 输出)
output = dopnet.createNode("output", "OUT")
```

## 六、DOP Import (导出模拟结果到 SOP)

```python
geo = hou.node("/obj/result_geo")

# DOP Import (导入 DOP 几何)
dop_import = geo.createNode("dopimport", "import_sim")
dop_import.setParms({
    "doppath": "/obj/dopnet1",                 # DOP 网络路径
    "objectmask": "*",                         # 对象匹配
    "importstyle": 0,                          # 0=Fetch Geometry, 1=Fetch from DOP
})

# DOP Import Records (导入 DOP 数据记录)
dop_records = geo.createNode("dopimportrecords", "import_data")

# DOP Import Field (导入场数据)
dop_field = geo.createNode("dopimportfield", "import_density")
dop_field.setParms({
    "doppath": "/obj/dopnet1",
    "objectname": "pyro",
    "fieldname": "density",
})

# DOP I/O (缓存模拟)
dopio = geo.createNode("dopio", "cache_sim")
dopio.setParms({
    "doppath": "/obj/dopnet1",
    "file": "$HIP/sim/$OS.$SF4.sim",
    "loadfromdisk": 0,                         # 0=写入, 1=读取
})
```

## 七、POP 粒子完整工作流

```python
# 方法 1: DOP 层级 POP
dopnet = hou.node("/obj").createNode("dopnet", "particles")

# 创建 POP Object + Solver
pop_obj = dopnet.createNode("popobject", "particles")
pop_solver = dopnet.createNode("popsolver", "solver")
pop_source = dopnet.createNode("popsource::2.0", "source")

# 发射器设置
pop_source.setParms({
    "soppath": "/obj/emitter/OUT",
    "type": 1,                                 # 0=Points, 1=Surface, 2=Volume, 3=All Points
    "const_num_pts": 500,
    "const_life_min": 2.0,
    "const_life_max": 5.0,
    "inheritvel": 1.0,
    "vel": (0, 3, 0),
    "var": (1, 0.5, 1),
    "jitter_birth_time": 1,                    # 抖动出生时间
})

# POP Wrangle (VEX 操控粒子)
pop_wrangle = dopnet.createNode("popwrangle", "particle_vex")
pop_wrangle.setParms({
    "snippet": '''
        // 螺旋运动
        float t = @Time + @id * 0.1;
        @v += set(sin(t) * 2, 0, cos(t) * 2);

        // 按年龄设置颜色
        float ratio = @age / @life;
        @Cd = lerp({1, 0.5, 0}, {0, 0, 1}, ratio);

        // 按年龄缩小
        @pscale = fit(ratio, 0, 1, 0.1, 0.01);
    '''
})

# POP Replicate (粒子复制)
pop_rep = dopnet.createNode("popreplicate", "trails")
pop_rep.setParms({
    "const_num_pts": 3,
    "const_life_min": 0.2,
    "const_life_max": 0.5,
    "inheritvel": 0.5,
})

# 连接
pop_solver.setInput(0, pop_obj)
pop_source.setInput(0, pop_solver)
pop_wrangle.setInput(0, pop_source)
pop_drag.setInput(0, pop_wrangle)

# 方法 2: SOP 层级 POP (Particle SOP — 更简化)
# 使用 POP Network SOP 在 SOP 层级内嵌 DOP 粒子
```

## 八、RBD 破碎完整工作流

```python
import hou

obj = hou.node("/obj")

# 1. 创建源几何体
src_geo = obj.createNode("geo", "source")
box = src_geo.createNode("box")
box.setParms({"sizex": 2, "sizey": 2, "sizez": 2, "tx": 0, "ty": 3, "tz": 0})

# 2. 破碎 (Voronoi Fracture)
voronoi = box.createOutputNode("voronoifracture::2.0", "fracture")
voronoi.setParms({
    "npts": 50,                                # 碎片数
    "showguide": 0,
})

# 内部面材质
inside_mat = voronoi.createOutputNode("attribwrangle", "inside_mat")
inside_mat.setParms({
    "class": 2,  # Prim
    "snippet": '''
        if (s@name == "") s@name = "piece" + itoa(@primnum);
    '''
})

# Pack (打包用于 Bullet)
pack = inside_mat.createOutputNode("assemble")
pack.setParms({
    "create_packed": 1,
    "create_name": 1,
})
pack.setDisplayFlag(True)
pack.setRenderFlag(True)

# 3. 创建 DOP 网络
dopnet = obj.createNode("dopnet", "rbd_sim")
dopnet.setParms({"startframe": 1})

# RBD Packed Object
rbd = dopnet.createNode("rbdpackedobject", "pieces")
rbd.setParms({
    "soppath": "`opfullpath(\"../../source/assemble1\")`",
    "density": 1000,
    "friction": 0.5,
    "bounce": 0.2,
})

# 地面
ground = dopnet.createNode("groundplane", "floor")
ground.setParms({"friction": 0.8, "bounce": 0.1})

# Bullet 求解器
bullet = dopnet.createNode("bulletrbdsolver", "solver")
bullet.setParms({"numsubsteps": 3})

# 重力
gravity = dopnet.createNode("gravity", "grav")

# Merge
merge = dopnet.createNode("merge", "merge_all")
merge.setInput(0, rbd)
merge.setInput(1, ground)
merge.setInput(2, bullet)
merge.setInput(3, gravity)

output = merge.createOutputNode("output", "OUT")
output.setDisplayFlag(True)

dopnet.layoutChildren()

# 4. 创建导入 (DOP Import)
result_geo = obj.createNode("geo", "rbd_result")
dop_import = result_geo.createNode("dopimport")
dop_import.setParms({
    "doppath": dopnet.path(),
    "objectmask": "pieces",
})
dop_import.setDisplayFlag(True)

obj.layoutChildren()
```

## 九、Pyro (烟火) 完整工作流

```python
import hou

obj = hou.node("/obj")

# 方法 1: SOP 层级 Pyro (H19.5+ 推荐)
geo = obj.createNode("geo", "pyro_fx")

# 源几何
sphere = geo.createNode("sphere")
sphere.setParms({"radx": 0.3, "rady": 0.3, "radz": 0.3})

# Pyro Source (SOP)
pyro_src = sphere.createOutputNode("pyrosource::2.0", "pyro_source")
pyro_src.setParms({
    "mode": 0,                                 # 0=Surface, 1=Volume, 2=Points
    "scaleattrib": 1,
})

# Volume Rasterize Attributes (体素化属性)
rasterize = pyro_src.createOutputNode("volumerasterizeattributes", "rasterize")

# Pyro Solver (SOP 层级)
pyro_solver = geo.createNode("pyrosolver::3.0", "pyro_sim")
pyro_solver.setInput(0, rasterize)             # Source
pyro_solver.setParms({
    "substeps": 1,
    "timescale": 1.0,
    "buoyancy": 2.0,
    "cooling_rate": 0.5,
    "dissipation": 0.1,
    "turb_enable": 1,
    "turb_scale": 1.5,
})
pyro_solver.setDisplayFlag(True)

# 方法 2: DOP 层级 Pyro (传统)
# 见上面的 Smoke Object + Pyro Solver DOP 节点示例
```

## 十、FLIP 流体完整工作流

```python
import hou

obj = hou.node("/obj")

# SOP 层级 FLIP (H19.5+ 推荐)
geo = obj.createNode("geo", "flip_fx")

# 源几何 (水池)
box = geo.createNode("box", "water_volume")
box.setParms({"sizex": 4, "sizey": 2, "sizez": 4, "ty": 1})

# FLIP Source (SOP)
flip_src = box.createOutputNode("flipsource", "flip_source")
flip_src.setParms({
    "particle_separation": 0.05,               # 粒子间距
    "oversampling": 1,
    "jitter_scale": 1.0,
})

# FLIP Solver (SOP 层级)
flip_solver = geo.createNode("flipsolver::3.0", "flip_sim")
flip_solver.setInput(0, flip_src)
flip_solver.setParms({
    "substeps": 1,
    "maxsubsteps": 5,
    "cfl": 1.0,
    "gravity": (0, -9.81, 0),
    "viscosity_enable": 0,
    "surfacetension_enable": 0,
    "velocity_transfer_method": 1,             # APIC
    "narrow_bandwidth": 3.0,
    "particle_reseeding": 1,
})

# 表面重建 (Particles → Mesh)
particle_fluid_surf = geo.createNode("particlefluidsurface", "meshing")
particle_fluid_surf.setInput(0, flip_solver)
particle_fluid_surf.setParms({
    "particle_separation": 0.05,
    "voxel_scale": 2.0,
    "influence_scale": 2.0,
    "smoothing": 2.0,
    "dilate_erode": 0.0,
})

particle_fluid_surf.setDisplayFlag(True)
geo.layoutChildren()
```

## 十一、读取模拟数据

```python
import hou

# 读取 DOP 模拟数据
dopnet = hou.node("/obj/dopnet1")
sim = dopnet.simulation()

# 遍历所有模拟对象
for obj in sim.objects():
    print(f"Object: {obj.name()}, ID: {obj.objid()}")

    # 读取变换
    xform = obj.transform()
    pos = hou.Vector3(xform.extractTranslates())
    rot = hou.Vector3(xform.extractRotates())
    print(f"  Position: {pos}")
    print(f"  Rotation: {rot}")

    # 读取几何体
    geo = obj.geometry()
    if geo:
        print(f"  Points: {len(geo.points())}")
        print(f"  Prims: {len(geo.prims())}")

    # 读取子数据
    position_data = obj.findSubData("Position")
    if position_data:
        opts = position_data.options()
        print(f"  DOP Position: {opts.value('t')}")

    # 读取速度
    velocity_data = obj.findSubData("Velocity")
    if velocity_data:
        opts = velocity_data.options()
        print(f"  Velocity: {opts.value('v')}")

# 读取 Pyro 密度场
smoke_obj = sim.findObject("pyro")
if smoke_obj:
    density_field = smoke_obj.findSubData("Geometry/density")
    if density_field:
        # 获取体积数据
        geo = smoke_obj.geometry()
        for prim in geo.prims():
            if prim.attribValue("name") == "density":
                # 体积基元
                res = prim.resolution()
                print(f"  Density field resolution: {res}")
```

## DOP 节点类型速查

### 对象节点

| 节点 | 类型名 | 用途 |
|------|--------|------|
| RBD Packed Object | `rbdpackedobject` | 打包刚体对象 |
| Static Object | `staticobject` | 静态碰撞体 |
| Ground Plane | `groundplane` | 无限地面 |
| Terrain Object | `terrainobject` | 地形碰撞体 |
| FLIP Object | `flipobject` | FLIP 液体 |
| Smoke Object | `smokeobject` | 烟雾/火焰体积 |
| Cloth Object | `clothobject` | 布料 |
| Wire Object | `wireobject` | 线/绳索 |
| POP Object | `popobject` | 粒子系统 |
| Empty Object | `emptyobject` | 空 DOP 对象 |

### 求解器

| 节点 | 类型名 | 用途 |
|------|--------|------|
| Bullet RBD Solver | `bulletrbdsolver` | Bullet 刚体求解 |
| RBD Solver | `rbdsolver` | 旧版刚体求解 |
| FLIP Solver | `flipsolver` / `flipsolver::3.0` | FLIP 液体求解 |
| Pyro Solver | `pyrosolver::3.0` | 烟火求解 |
| POP Solver | `popsolver` | 粒子求解 |
| Vellum Solver | `vellumsolver` | Vellum 统一求解 |
| Cloth Solver | `clothsolver` | 布料求解 |
| Wire Solver | `wiresolver` | 线求解 |
| Finite Element Solver | `finiteelementsolver` | 有限元求解 |
| SOP Solver | `sopsolver` | SOP 自定义逻辑 |
| Multi Solver | `multisolver` | 多求解器合并 |
| Script Solver | `scriptsolver` | Python/HScript 自定义 |
| Copy Data Solver | `copydatasolver` | 对象间复制数据 |
| Whitewater Solver | `whitewatersolver::3.0` | 白沫/泡沫 |
| Ripple Solver | `ripplesolver` | 波纹传播 |
| Crowd Solver | `crowdsolver` | 群集代理 |
| Gas SubStep | `gassubstep` | Gas 子步 |

### 力场

| 节点 | 类型名 | 用途 |
|------|--------|------|
| Gravity | `gravity` | 重力 |
| Uniform Force | `uniformforce` | 均匀力 |
| Fan Force | `fanforce` | 风扇力 |
| Drag Force | `dragforce` | 阻力 |
| Field Force | `fieldforce` | 体积场力 |
| POP Force | `popforce::2.0` | POP 力 |
| POP Wind | `popwind` | POP 风力 |
| POP Drag | `popdrag` | POP 阻力 |
| POP Attract | `popattract` | POP 吸引力 |
| Magnet Force | `magnetforce` | 磁力 |
| Fluid Force | `fluidforce` | 流体力 |

### POP 节点

| 节点 | 类型名 | 用途 |
|------|--------|------|
| POP Source | `popsource::2.0` | 粒子发射 |
| POP Kill | `popkill` | 粒子销毁 |
| POP Wrangle | `popwrangle` | VEX 粒子操作 |
| POP Replicate | `popreplicate` | 粒子复制 |
| POP Color | `popcolor` | 粒子着色 |
| POP Spin | `popspin` | 粒子旋转 |
| POP Steer | `popsteer` | 粒子转向 |
| POP Advect | `popadvectbyvolumes` | 体积推动粒子 |
| POP Group | `popgroup` | 粒子分组 |
| POP Property | `popproperty` | 粒子属性设置 |
| POP Collision Detect | `popcollisiondetect` | 碰撞检测 |
| POP Interact | `popinteract` | 粒子间相互作用 |
| POP Limit | `poplimit` | 粒子约束 |
| POP Speed Limit | `popspeedlimit` | 速度限制 |

### 约束

| 节点 | 类型名 | 用途 |
|------|--------|------|
| Constraint Network | `constraintnetwork` | 约束网络 |
| Glue Constraint Rel | `glueconrel` | 胶合约束 (可断裂) |
| Spring Constraint Rel | `springconrel` | 弹簧约束 |
| Hard Constraint Rel | `hardconrel` | 硬约束 (刚性锁定) |
| Cone Twist Constraint Rel | `conetwistconrel` | 球窝关节 (Bullet) |
| Slider Constraint Rel | `sliderconrel` | 线性滑动 (Bullet) |
| RBD Hinge Constraint | `rbdhingeconstraint` | 铰链旋转 |
| RBD Pin Constraint | `rbdpinconstraint` | 固定到世界位置 |
| RBD Spring Constraint | `rbdspringconstraint` | RBD 弹簧 |
| Anchor: OBJ Point Position | `anchorobjpointpos` | 点位置锚点 |
| Anchor: World Space Pos | `anchorworldspacepos` | 世界空间锚点 |

### 数据/工具

| 节点 | 类型名 | 用途 |
|------|--------|------|
| SOP Scalar Field | `sopscalarfield` | 导入标量场 |
| SOP Vector Field | `sopvectorfield` | 导入向量场 |
| Gas Resize Fluid Domain | `gasresizefluiddomain` | 自动调整域 |
| Gas Calculate | `gascalculate` | 场计算 |
| Gas Linear Combination | `gaslinearcombination` | 线性组合 |
| Gas Enforce Boundary | `gasenforceboundary` | 边界约束 |
| Gas Up Res | `gasupres` | 上采样 |
| Gas Dissipate | `gasdissipate` | 耗散 |
| Merge | `merge` | DOP 合并 |
| Switch | `switch` | DOP 切换 |
| Output | `output` | DOP 输出 |
| Fetch Data | `fetchdata` | 获取数据 |

## Whitewater (白沫/泡沫)

```python
# Whitewater Source (在 FLIP 后)
ww_source = geo.createNode("whitewatersource::3.0", "ww_source")
ww_source.setInput(0, flip_solver)
ww_source.setParms({
    "emit_spray": 1,
    "emit_foam": 1,
    "emit_bubbles": 1,
    "curvature_emit": 1,
    "acceleration_emit": 1,
})

# Whitewater Solver (DOP 或 SOP)
ww_solver = geo.createNode("whitewatersolver::3.0", "ww_sim")
ww_solver.setInput(0, ww_source)
ww_solver.setParms({
    "life_spray": 2.0,
    "life_foam": 5.0,
    "life_bubbles": 3.0,
    "gravity": (0, -9.81, 0),
})
```
