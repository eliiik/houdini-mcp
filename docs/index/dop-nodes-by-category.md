# DOP 节点按类别索引

详细文档: doc/11-dop-nodes.md

## 对象节点 (Objects)

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| RBD Packed Object | `rbdpackedobject` | 打包刚体 | soppath, density, friction, bounce |
| Static Object | `staticobject` | 静态碰撞体 | soppath, friction, bounce, usetransform |
| Ground Plane | `groundplane` | 无限地面 | position, direction, friction, bounce |
| Terrain Object | `terrainobject` | 地形碰撞 | soppath |
| FLIP Object | `flipobject` | FLIP 液体 | soppath, particle_separation, viscosity |
| Smoke Object | `smokeobject` | 烟雾/火焰 | initialsize, div_size |
| Cloth Object | `clothobject` | 布料 | soppath, stretch/shear/bend_stiffness |
| Wire Object | `wireobject` | 线/绳索 | soppath, linear/angular_stiffness |
| POP Object | `popobject` | 粒子系统 | |
| Empty Object | `emptyobject` | 空 DOP 对象 | |
| RBD Object | `rbdobject` | 旧版刚体对象 | soppath |

## 求解器 (Solvers)

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| Bullet RBD Solver | `bulletrbdsolver` | Bullet 刚体 | numsubsteps, sleeping_threshold |
| RBD Solver | `rbdsolver` | 旧版刚体 | |
| FLIP Solver | `flipsolver` / `flipsolver::3.0` | FLIP 液体 | substeps, cfl, pressureiterations |
| Pyro Solver | `pyrosolver::3.0` | 烟火 | substeps, buoyancy, turb, cooling_rate |
| POP Solver | `popsolver` | 粒子 | substeps, integrator |
| Vellum Solver | `vellumsolver` | Vellum 统一 | substeps, constraint_iterations |
| Cloth Solver | `clothsolver` | 布料 | substeps, collision_passes |
| Wire Solver | `wiresolver` | 线 | substeps |
| Finite Element Solver | `finiteelementsolver` | 有限元 | substeps, integrator |
| SOP Solver | `sopsolver` | SOP 自定义 | |
| Multi Solver | `multisolver` | 多求解器 | |
| Gas SubStep | `gassubstep` | Gas 子步 | |

## 力场 (Forces)

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| Gravity | `gravity` | 重力 | forcey |
| Uniform Force | `uniformforce` | 均匀力 | force |
| Fan Force | `fanforce` | 风扇力 | force |
| Drag Force | `dragforce` | 阻力 | drag |
| Field Force | `fieldforce` | 体积场力 | fielddataname |
| Magnet Force | `magnetforce` | 磁力 | |
| Fluid Force | `fluidforce` | 流体力 | |

## POP 节点 (粒子)

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| POP Source | `popsource::2.0` | 发射 | soppath, type, const_num_pts, life |
| POP Force | `popforce::2.0` | 力 | force, noise_amp |
| POP Wind | `popwind` | 风力 | velocity, airresist |
| POP Drag | `popdrag` | 阻力 | airresist |
| POP Attract | `popattract` | 吸引力 | type, position, force |
| POP Kill | `popkill` | 销毁 | rule |
| POP Wrangle | `popwrangle` | VEX | snippet |
| POP Replicate | `popreplicate` | 复制 | const_num_pts |
| POP Color | `popcolor` | 着色 | |
| POP Spin | `popspin` | 旋转 | |
| POP Steer | `popsteer` | 转向 | |
| POP Advect | `popadvectbyvolumes` | 体积推动 | |
| POP Group | `popgroup` | 分组 | |
| POP Property | `popproperty` | 属性 | |
| POP Collision Detect | `popcollisiondetect` | 碰撞检测 | |
| POP Interact | `popinteract` | 相互作用 | |
| POP Limit | `poplimit` | 约束 | |
| POP Speed Limit | `popspeedlimit` | 速度限制 | |

## 约束 (Constraints)

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| Constraint Network | `constraintnetwork` | 约束网络 | soppath, constraintname |
| Glue Constraint Rel | `glueconrel` | 胶合 | strength, propagation_rate |
| Spring Constraint Rel | `springconrel` | 弹簧 | stiffness, damping |
| Hard Constraint Rel | `hardconrel` | 硬约束 | type |
| Cone Twist Constraint | `conetwistandhinge` | 锥扭/铰链 | |
| Anchor: Obj Point Pos | `anchorobjpointpos` | 点锚 | objpath, pointgroup |
| Anchor: World Space | `anchorworldspacepos` | 世界锚 | |

## 数据/工具节点

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| SOP Scalar Field | `sopscalarfield` | 导入标量场 | soppath, fieldname |
| SOP Vector Field | `sopvectorfield` | 导入向量场 | soppath, fieldname |
| Gas Resize Fluid Domain | `gasresizefluiddomain` | 域调整 | padding, threshold |
| Gas Calculate | `gascalculate` | 场计算 | |
| Gas Linear Combination | `gaslinearcombination` | 线性组合 | |
| Gas Enforce Boundary | `gasenforceboundary` | 边界约束 | |
| Gas Up Res | `gasupres` | 上采样 | |
| Gas Dissipate | `gasdissipate` | 耗散 | |
| Merge | `merge` | DOP 合并 | |
| Switch | `switch` | DOP 切换 | input |
| Output | `output` | DOP 输出 | |
| Fetch Data | `fetchdata` | 获取数据 | |

## DOP Import (SOP 层级)

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| DOP Import | `dopimport` | 导入几何 | doppath, objectmask |
| DOP Import Records | `dopimportrecords` | 导入记录 | |
| DOP Import Field | `dopimportfield` | 导入场 | doppath, objectname, fieldname |
| DOP I/O | `dopio` | 缓存模拟 | doppath, file |

## Vellum (SOP 层级)

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| Vellum Constraints | `vellumconstraints::2.0` | 约束设置 | type, stretch/bend_stiffness |
| Vellum Solver | `vellumsolver` | 求解 | substeps, constraint_iterations |
| Vellum Drape | `vellumdrape` | 预模拟 | frames, substeps |
| Vellum Post Process | `vellumpostprocess` | 后处理 | computenormals, smooth_iterations |
| Vellum I/O | `vellumio` | 缓存 | |

## SOP 层级模拟 (H19.5+)

| 节点 | 类型名 | 用途 |
|------|--------|------|
| Pyro Source | `pyrosource::2.0` | Pyro 源 |
| Pyro Solver (SOP) | `pyrosolver::3.0` | SOP 层 Pyro |
| FLIP Source | `flipsource` | FLIP 源 |
| FLIP Solver (SOP) | `flipsolver::3.0` | SOP 层 FLIP |
| Particle Fluid Surface | `particlefluidsurface` | 粒子→网格 |
| Whitewater Source | `whitewatersource::3.0` | 白沫源 |
| Whitewater Solver | `whitewatersolver::3.0` | 白沫求解 |
| RBD Material Fracture | `rbdmaterialfracture` | 材质破碎 |
| Voronoi Fracture | `voronoifracture::2.0` | Voronoi 破碎 |
| RBD Bullet Solver (SOP) | `rbdbulletsolver::2.0` | SOP 层 Bullet |
