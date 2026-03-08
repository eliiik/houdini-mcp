# Houdini Python 类快速索引

按类名查找 → 对应文档和关键方法。

## 核心类

| 类名 | 文档 | 关键方法 |
|------|------|---------|
| `hou` (模块) | doc/01-hou-module | `node()`, `pwd()`, `selectedNodes()`, `frame()`, `setFrame()` |
| `hou.Node` | doc/02-nodes | `createNode()`, `parm()`, `setParms()`, `children()`, `path()`, `type()` |
| `hou.Parm` | doc/03-parameters | `eval()`, `set()`, `setExpression()`, `setKeyframe()`, `rawValue()` |
| `hou.ParmTuple` | doc/03-parameters | `eval()`, `set()`, `revertToDefaults()` |
| `hou.Geometry` | doc/04-geometry | `createPoint()`, `createPolygon()`, `addAttrib()`, `points()`, `prims()` |

## 节点类

| 类名 | 文档 | 继承自 | 关键方法 |
|------|------|--------|---------|
| `hou.ObjNode` | doc/06-obj-nodes | Node | `worldTransform()`, `setWorldTransform()`, `origin()`, `displayNode()` |
| `hou.SopNode` | doc/05-sop-nodes | Node | `geometry()`, `verb()`, `selection()`, `inputGeometry()` |
| `hou.VopNode` | doc/07-vop-nodes | Node | `shaderName()`, `shaderString()`, `shaderType()`, `shaderCode()`, `inputDataTypes()` |
| `hou.Cop2Node` | doc/08-cop-nodes | Node | `allPixels()`, `allPixelsAsString()`, `xRes()`, `yRes()` |
| `hou.CopNode` | doc/08-cop-nodes | Node | `geometry()`, `geometryAtFrame()` (Copernicus H20.5+) |
| `hou.DopNode` | doc/11-dop-nodes | Node | `simulation()` |

## 动力学类

| 类名 | 文档 | 关键方法 |
|------|------|---------|
| `hou.DopSimulation` | doc/11-dop-nodes | `objects()`, `findObject()`, `findAllObjects()`, `relationships()`, `findData()`, `time()`, `memoryUsage()` |
| `hou.DopObject` | doc/11-dop-nodes | `name()`, `objid()`, `geometry()`, `transform()`, `findSubData()`, `findAllSubData()`, `freeze()` |
| `hou.DopData` | doc/11-dop-nodes | `name()`, `dataType()`, `options()`, `record()`, `records()`, `findSubData()`, `subData()`, `creator()` |
| `hou.DopRecord` | doc/11-dop-nodes | `field()`, `fieldNames()`, `fieldType()`, `setField()`, `recordType()`, `recordIndex()` |
| `hou.DopRelationship` | doc/11-dop-nodes | `name()`, `objectIds()` (继承 DopData) |

## 几何元素类

| 类名 | 文档 | 关键方法 |
|------|------|---------|
| `hou.Point` | doc/04-geometry | `position()`, `setPosition()`, `attribValue()`, `setAttribValue()`, `number()` |
| `hou.Prim` | doc/04-geometry | `vertices()`, `attribValue()`, `type()`, `intrinsicValue()`, `edges()` |
| `hou.Vertex` | doc/04-geometry | `point()`, `prim()`, `attribValue()`, `setAttribValue()`, `linearNumber()` |
| `hou.Edge` | doc/04-geometry | `points()`, `prims()` |
| `hou.Attrib` | doc/04-geometry | `name()`, `dataType()`, `size()`, `type()`, `destroy()`, `defaultValue()` |
| `hou.Face` | doc/04-geometry | `addVertex()`, `setIsClosed()`, `vertices()` (继承 Prim) |
| `hou.Volume` | doc/04-geometry | `resolution()`, `voxel()`, `setVoxel()`, `allVoxels()`, `sample()`, `gradient()` |
| `hou.VDB` | doc/04-geometry | `activeVoxelCount()`, `dataType()`, `sample()` (继承 Prim, 稀疏体积) |
| `hou.PackedPrim` | doc/04-geometry | `transform()`, `setTransform()`, `fullTransform()` |
| `hou.Selection` | doc/04-geometry | `add()`, `remove()`, `grow()`, `shrink()`, `boundary()`, `convert()`, `invert()` |

## 参数模板类

| 类名 | 文档 | 用途 |
|------|------|------|
| `hou.FloatParmTemplate` | doc/03-parameters | 浮点参数 |
| `hou.IntParmTemplate` | doc/03-parameters | 整数参数 |
| `hou.StringParmTemplate` | doc/03-parameters | 字符串/文件路径参数 |
| `hou.ToggleParmTemplate` | doc/03-parameters | 布尔开关 |
| `hou.MenuParmTemplate` | doc/03-parameters | 下拉菜单 |
| `hou.ButtonParmTemplate` | doc/03-parameters | 按钮（含回调） |
| `hou.FolderParmTemplate` | doc/03-parameters | 参数文件夹 |
| `hou.RampParmTemplate` | doc/03-parameters | 渐变曲线 |
| `hou.SeparatorParmTemplate` | doc/03-parameters | 分隔线 |
| `hou.LabelParmTemplate` | doc/03-parameters | 标签 |
| `hou.ParmTemplateGroup` | doc/03-parameters | `append()`, `insertBefore()`, `remove()`, `find()` |

## 变换/数学类

| 类名 | 文档 | 关键方法 |
|------|------|---------|
| `hou.Vector2` | doc/01-hou-module | `length()`, `normalized()` |
| `hou.Vector3` | doc/01-hou-module | `length()`, `normalized()`, `dot()`, `cross()` |
| `hou.Vector4` | doc/01-hou-module | |
| `hou.Matrix3` | doc/01-hou-module | `inverted()`, `transposed()` |
| `hou.Matrix4` | doc/01-hou-module | `inverted()`, `extractTranslates()`, `extractRotates()`, `extractScales()` |
| `hou.Quaternion` | doc/01-hou-module | |
| `hou.BoundingBox` | doc/01-hou-module | |
| `hou.Color` | doc/01-hou-module | |

## HDA 类

| 类名 | 文档 | 关键方法 |
|------|------|---------|
| `hou.HDADefinition` | doc/09-scripting-patterns | `addSection()`, `parmTemplateGroup()`, `setParmTemplateGroup()`, `save()` |
| `hou.HDAModule` | doc/09-scripting-patterns | (通过 `node.hdaModule()` 获取) |
| `hou.NodeType` | doc/02-nodes | `name()`, `description()`, `category()`, `instances()`, `definition()` |
| `hou.NodeTypeCategory` | doc/02-nodes | `nodeTypes()`, `nodeVerb()` |

## 动画类

| 类名 | 文档 | 关键方法 |
|------|------|---------|
| `hou.Keyframe` | doc/03-parameters | `setFrame()`, `setValue()`, `setExpression()` |
| `hou.Ramp` | doc/03-parameters | 渐变曲线数据 |

## 其他重要类

| 类名 | 文档 | 关键方法 |
|------|------|---------|
| `hou.SopVerb` | doc/10-sop-verbs | `setParms()`, `execute()` |
| `hou.Selection` | doc/05-sop-nodes | 几何选择 |
| `hou.hipFile` | doc/01-hou-module | `save()`, `load()`, `clear()`, `name()`, `path()` |
| `hou.ui` | doc/01-hou-module | `displayMessage()`, `readInput()`, `selectFile()`, `selectNode()` |
| `hou.hda` | doc/09-scripting-patterns | `installFile()`, `uninstallFile()` |
| `hou.shelves` | doc/09-scripting-patterns | `newShelf()`, `newTool()` |
| `hou.takes` | doc/09-scripting-patterns | `currentTake()`, `setCurrentTake()`, `rootTake()` |
