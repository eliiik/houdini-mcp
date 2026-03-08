# 任务配方索引 — 按需求快速查找

## 建模操作

| 任务 | 方法 | 文档 |
|------|------|------|
| 创建基础形体 (box/sphere/grid...) | `createNode("box")` + setParms | doc/05-sop-nodes §一 |
| 程序化地形 | Grid + Mountain/Heightfield | doc/05-sop-nodes, doc/10-sop-verbs |
| 挤出面 | `polyextrude::2.0` | doc/05-sop-nodes §三 |
| 布尔运算 (并/交/差) | `boolean::2.0`, booleanop 0-3 | doc/05-sop-nodes §三 |
| 细分曲面 | `subdivide`, iterations | doc/05-sop-nodes §三 |
| 镜像几何体 | `mirror`, dir | doc/05-sop-nodes §三 |
| 倒角 | `polybevel::3.0` | index/sop-nodes-by-category |
| 从头构建多边形 | `geo.createPoint()` + `geo.createPolygon()` + `addVertex()` | doc/04-geometry |
| 创建网格 | 循环 createPoint + createPolygon | doc/04-geometry |
| 创建点云 | 循环 createPoint + setAttribValue("pscale") | doc/04-geometry |

## 散点与实例化

| 任务 | 方法 | 文档 |
|------|------|------|
| 在表面散布点 | `scatter::2.0`, npts | doc/05-sop-nodes §四 |
| 复制到点 | `copytopoints`, pack | doc/05-sop-nodes §四 |
| 控制实例方向 | 点属性 N/up/orient | doc/05-sop-nodes §四 |
| 控制实例大小 | 点属性 pscale/scale | doc/05-sop-nodes §四 |
| 循环处理 | block_begin + block_end | doc/05-sop-nodes §四 |

## 属性操作

| 任务 | 方法 | 文档 |
|------|------|------|
| 创建自定义属性 | `geo.addAttrib()` 或 `attribcreate::2.0` | doc/04-geometry, doc/05-sop-nodes §五 |
| VEX 修改属性 | `attribwrangle`, snippet | doc/05-sop-nodes §五 |
| 传递属性 | `attribtransfer` | doc/05-sop-nodes §五 |
| 计算法线 | `normal` | doc/05-sop-nodes §五 |
| 批量读取属性 | `geo.pointFloatAttribValues()` | doc/04-geometry |
| 批量写入属性 | `geo.setPointFloatAttribValues()` | doc/04-geometry |
| 删除属性 | `attrib.destroy()` 或 `attribdelete` | doc/04-geometry, doc/05-sop-nodes §五 |

## 选择与分组

| 任务 | 方法 | 文档 |
|------|------|------|
| 删除基元/点 | `blast`, group + negate | doc/05-sop-nodes §六 |
| 创建组 | `groupcreate` 或 `geo.createPointGroup()` | doc/05-sop-nodes §六, doc/04-geometry |
| 按法线方向选择 | `groupcreate`, groupnormal + dir + angle | doc/05-sop-nodes §六 |
| 按边界盒选择 | `groupcreate`, groupbounding | doc/05-sop-nodes §六 |
| 模式匹配点/基元 | `geo.globPoints("0-10")`, `geo.globPrims("@group")` | doc/04-geometry |

## 变换操作

| 任务 | 方法 | 文档 |
|------|------|------|
| 移动/旋转/缩放 SOP | `xform`, t/r/s | doc/05-sop-nodes §二 |
| 移动/旋转/缩放 OBJ | `obj.parmTuple("t").set()` 或 `setWorldTransform()` | doc/06-obj-nodes |
| 获取世界位置 | `obj.origin()` 或 `obj.worldTransform()` | doc/06-obj-nodes |
| 父子关系 | `child.setFirstInput(parent)` | doc/06-obj-nodes |
| 保持位置取消父子 | 存储 worldTransform, 断开, 恢复 | doc/06-obj-nodes |
| 对齐两个对象 | `obj1.setWorldTransform(obj2.worldTransform())` | doc/06-obj-nodes |
| 构建变换矩阵 | `hou.hmath.buildTranslate/Rotate/Scale` | doc/01-hou-module |

## 场景管理

| 任务 | 方法 | 文档 |
|------|------|------|
| 创建几何体容器 | `hou.node("/obj").createNode("geo")` | doc/06-obj-nodes |
| 创建摄像机 | `createNode("cam")`, focal/resx/resy | doc/06-obj-nodes |
| 创建灯光 | `createNode("hlight::2.0")`, light_type | doc/06-obj-nodes |
| 遍历场景对象 | `hou.node("/obj").children()` | doc/06-obj-nodes |
| 保存/加载场景 | `hou.hipFile.save/load()` | doc/01-hou-module |
| 导出几何体文件 | `geo.saveToFile(path)` | doc/04-geometry |

## 材质与着色

| 任务 | 方法 | 文档 |
|------|------|------|
| 创建 PBR 材质 | `mat.createNode("principledshader::2.0")` | doc/07-vop-nodes |
| 设置材质参数 | basecolor, rough, metallic, etc. | doc/07-vop-nodes |
| 指定对象材质 | `obj.parm("shop_materialpath").set()` | doc/07-vop-nodes |
| 逐面材质 | Wrangle: `s@shop_materialpath = "/mat/..."` | doc/07-vop-nodes |
| 自定义着色器 | `materialbuilder` | doc/07-vop-nodes |
| VOP 噪声 | `unifiednoise` | doc/07-vop-nodes |
| 纹理查找 | `texture` VOP | doc/07-vop-nodes |

## 图像处理 (COP)

| 任务 | 方法 | 文档 |
|------|------|------|
| 读取图片 | `file` COP | doc/08-cop-nodes |
| 合成两张图 | `composite`/`over` COP | doc/08-cop-nodes |
| 模糊 | `blur` COP | doc/08-cop-nodes |
| 颜色校正 | `colorcorrect` COP | doc/08-cop-nodes |
| 读取像素数据 | `cop.allPixelsAsString("C")` | doc/08-cop-nodes |
| 用 COP 做 SOP 纹理 | `"op:/img/comp/OUT"` 作为纹理路径 | doc/08-cop-nodes |

## HDA 开发

| 任务 | 方法 | 文档 |
|------|------|------|
| 创建 HDA | `subnet.createDigitalAsset()` | doc/09-scripting-patterns |
| 安装 HDA | `hou.hda.installFile()` | doc/09-scripting-patterns |
| 添加 HDA 参数 | `hda_def.parmTemplateGroup()` + append | doc/09-scripting-patterns |
| HDA Python Module | `node.hdaModule().my_function()` | doc/09-scripting-patterns |
| HDA 事件处理 | OnCreated/OnInputChanged in kwargs | doc/09-scripting-patterns |
| 参数回调 | `script_callback` in ParmTemplate | doc/09-scripting-patterns |

## 自动化与批处理

| 任务 | 方法 | 文档 |
|------|------|------|
| 无节点几何处理 | SOP Verbs | doc/10-sop-verbs |
| 批量处理文件 | Verb + loadFromFile/saveToFile | doc/10-sop-verbs |
| Shelf Tool | `hou.shelves.newTool()` | doc/09-scripting-patterns |
| Qt 对话框 | PySide2 + `hou.qt.mainWindow()` | doc/09-scripting-patterns |
| 启动脚本 | 123.py / 456.py / pythonrc.py | doc/09-scripting-patterns |
| Takes (参数变体) | `hou.takes` | doc/09-scripting-patterns |
| 动画导出 | 遍历帧 + `parm.evalAtFrame()` | doc/09-scripting-patterns |

## 动力学模拟

| 任务 | 方法 | 文档 |
|------|------|------|
| RBD 刚体模拟 | `rbdpackedobject` + `bulletrbdsolver` | doc/11-dop-nodes |
| RBD 破碎 | `voronoifracture::2.0` → `assemble` → Bullet | doc/11-dop-nodes §八 |
| FLIP 液体 | `flipobject` + `flipsolver` / SOP `flipsolver::3.0` | doc/11-dop-nodes §十 |
| Pyro 烟火 | `smokeobject` + `pyrosolver::3.0` / SOP Pyro | doc/11-dop-nodes §九 |
| 粒子系统 | `popobject` + `popsolver` + `popsource` | doc/11-dop-nodes §七 |
| Vellum 布料 | `vellumconstraints::2.0` + `vellumsolver` (SOP) | doc/11-dop-nodes |
| Wire/绳索 | `wireobject` + `wiresolver` | doc/11-dop-nodes |
| 约束网络 | `constraintnetwork` + glue/spring/hard rel | doc/11-dop-nodes §四 |
| 导入模拟结果 | `dopimport` / `dopimportfield` SOP | doc/11-dop-nodes §六 |
| 读取 DOP 数据 | `dopnet.simulation().findObject()` | doc/11-dop-nodes §十一 |
| 白沫/泡沫 | `whitewatersource::3.0` + `whitewatersolver::3.0` | doc/11-dop-nodes |
| 表面重建 | `particlefluidsurface` | doc/11-dop-nodes §十 |
| 自定义 DOP 逻辑 | `sopsolver` (在 DOP 内用 SOP) | doc/11-dop-nodes |

## 常用属性速查

| 属性名 | 类型 | 级别 | 用途 |
|--------|------|------|------|
| `P` | vec3 | Point | 位置 (内建) |
| `N` | vec3 | Point/Vertex | 法线 |
| `Cd` | vec3 | Point/Vertex | 顶点颜色 |
| `Alpha` | float | Point | 透明度 |
| `uv` | vec3 | Vertex | UV 坐标 |
| `pscale` | float | Point | 统一缩放 |
| `scale` | vec3 | Point | 非统一缩放 |
| `orient` | vec4 | Point | 四元数方向 |
| `up` | vec3 | Point | 上方向 |
| `v` | vec3 | Point | 速度 |
| `id` | int | Point | 粒子 ID |
| `name` | string | Prim | 基元名称 |
| `shop_materialpath` | string | Prim | 材质路径 |
| `rest` | vec3 | Point | 静止位置 |
| `width` | float | Point | 线宽 |
| `density` | float | Point | 密度 |
