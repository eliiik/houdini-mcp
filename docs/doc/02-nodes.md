# hou.Node — 节点操作

所有 Houdini 节点的基类。`ObjNode`、`SopNode`、`VopNode`、`Cop2Node` 等都继承自 `Node`。

## 节点层级关系

```
hou.NetworkItem
└── hou.NetworkMovableItem    # position, color, name, path
    └── hou.Node              # 基类 (H20+ 重构)
        └── hou.OpNode        # 所有 OP 节点的基类 (H20 前的 hou.Node)
            ├── hou.ObjNode   # /obj 下的对象节点
            ├── hou.SopNode   # SOP (Surface Operator) 几何节点
            ├── hou.VopNode   # VOP (VEX Operator) 着色节点
            ├── hou.Cop2Node  # COP2 合成节点
            ├── hou.DopNode   # DOP 动力学节点
            ├── hou.RopNode   # ROP 渲染输出节点
            ├── hou.TopNode   # TOP PDG 节点
            ├── hou.LopNode   # LOP Solaris USD 节点
            └── hou.ChopNode  # CHOP 通道操作节点
```

> **H20+ 注意**: Houdini 20 将 `hou.Node` 重构为更通用基类，原功能移到 `hou.OpNode`。实际使用中 `hou.node()` 返回具体子类，大部分代码无需修改。

## 节点创建与销毁

```python
# 创建子节点
child = parent_node.createNode(
    node_type_name,              # 节点类型名 (如 "box", "xform", "geo")
    node_name=None,              # 可选名称，None 则自动命名
    run_init_scripts=True,       # 是否运行初始化脚本
    load_contents=True,          # 是否加载 HDA 内容
    exact_type_name=False,       # True 时精确匹配类型名
    force_valid_node_name=False  # True 时强制名称合法
)

# 创建并连接到输出
output_node = node.createOutputNode("xform", "my_xform")

# 创建并连接到输入
input_node = node.createInputNode(0, "box", "my_box")

# 销毁节点
node.destroy()

# 复制节点
new_nodes = hou.copyNodesTo([node1, node2], destination_node)
```

## 节点导航

```python
node.name()                    # 节点名称 (如 "box1")
node.setName("new_name")       # 重命名
node.setName("new_name", unique_name=True)  # 自动避免冲突

node.path()                    # 完整路径 (如 "/obj/geo1/box1")
node.parent()                  # 父节点
node.children()                # 所有子节点 (tuple)
node.allSubChildren()          # 所有递归子节点

# 相对路径查找
node.node("relative/path")    # 从当前节点找子/相对节点
node.node("../sibling")       # 找兄弟节点

# 模式匹配
node.glob("box*")             # 匹配名称模式的子节点
node.recursiveGlob("*box*", hou.nodeTypeFilter.Sop)  # 递归匹配
```

## 节点连接 (Inputs/Outputs)

```python
# 获取连接
node.inputs()                  # 输入节点列表
node.outputs()                 # 输出节点列表
node.input(0)                  # 第 N 个输入
node.inputConnections()        # 所有输入连接信息
node.outputConnections()       # 所有输出连接信息
node.inputNames()              # 输入接口名称列表
node.outputNames()             # 输出接口名称列表

# 设置连接
node.setInput(input_index, source_node, output_index=0)
node.setFirstInput(source_node, output_index=0)
node.setNextInput(source_node, output_index=0)

# 断开连接
node.setInput(input_index, None)    # 断开指定输入
node.inputConnectors()              # 获取连接器
node.outputConnectors()
```

## 节点类型

```python
node.type()                    # hou.NodeType 对象
node.type().name()             # 类型名 (如 "box", "xform")
node.type().description()      # 类型描述 (如 "Box")
node.type().category()         # hou.NodeTypeCategory
node.type().category().name()  # 类别名 (如 "Sop", "Object")
node.type().instances()        # 该类型所有实例节点

# 创建指定类型
hou.nodeType(hou.sopNodeTypeCategory(), "box")
hou.sopNodeTypeCategory().nodeTypes()   # 所有 SOP 节点类型字典
```

## 节点标志

```python
# Display Flag (蓝色，决定显示哪个节点的输出)
node.isDisplayFlagSet()
node.setDisplayFlag(True)

# Render Flag (紫色，决定渲染哪个节点的输出)
node.isRenderFlagSet()
node.setRenderFlag(True)

# Bypass Flag (黄色，跳过该节点)
node.isBypassed()
node.bypass(True)

# Template Flag (粉色，在视口中显示辅助线框)
node.isTemplateFlagSet()
node.setTemplateFlag(True)

# Lock Flag (锁定，阻止重新计算)
node.isLocked()
node.setLocked(True)

# Select Flag (选中状态)
node.isSelected()
node.setSelected(True, clear_all_selected=False)

# Hidden (网络编辑器中隐藏)
node.isHidden()
node.hide(True)
```

## 节点 Cooking

```python
node.cook(force=False)             # 触发 cook
node.needsToCook()                 # 是否需要 cook
node.cookCount()                   # cook 次数
node.errors()                      # 错误列表
node.warnings()                    # 警告列表
node.isTimeDependent()             # 是否时间依赖
```

## 节点布局

```python
node.layoutChildren()              # 自动布局所有子节点
node.layoutChildren(items=None, horizontal_spacing=-1, vertical_spacing=-1)
node.position()                    # 获取网络编辑器中的位置 hou.Vector2
node.setPosition(hou.Vector2(x, y))
node.move(hou.Vector2(dx, dy))
node.moveToGoodPosition()          # 移动到合适位置（避免重叠）
node.setColor(hou.Color(r, g, b))  # 设置节点颜色
node.color()                       # 获取节点颜色
node.setComment("My comment")      # 设置注释
node.comment()                     # 获取注释
node.setGenericFlag(hou.nodeFlag.DisplayComment, True)  # 显示注释
```

## User Data (自定义数据)

```python
node.setUserData("key", "value")       # 设置自定义数据
node.userData("key")                   # 获取自定义数据
node.userDataDict()                    # 获取所有自定义数据
node.destroyUserData("key")            # 删除自定义数据

# Cached User Data (不保存到 hip 文件)
node.setCachedUserData("key", value)   # 可以是任何 Python 对象
node.cachedUserData("key")
```

## 节点事件回调

```python
def my_callback(node, event_type, **kwargs):
    if event_type == hou.nodeEventType.ParmTupleChanged:
        print(f"Parameter changed: {kwargs['parm_tuple'].name()}")

node.addEventCallback(
    [hou.nodeEventType.ParmTupleChanged,
     hou.nodeEventType.FlagChanged],
    my_callback
)
node.removeEventCallback(
    [hou.nodeEventType.ParmTupleChanged],
    my_callback
)
node.removeAllEventCallbacks()
```

## 常见节点事件类型

| 事件类型 | 触发条件 |
|---------|---------|
| `ParmTupleChanged` | 参数值改变 |
| `FlagChanged` | 标志改变 (display/render/bypass 等) |
| `NameChanged` | 节点重命名 |
| `ChildCreated` | 子节点被创建 |
| `ChildDeleted` | 子节点被删除 |
| `InputRewired` | 输入连接改变 |
| `AppearanceChanged` | 外观改变 |
| `PositionChanged` | 网络编辑器中位置改变 |
| `InputDataChanged` | 输入数据改变 |
| `BeingDeleted` | 节点即将被删除 |

## 节点组 (Node Groups)

```python
# 创建节点组 (在网络中)
group = parent.addNodeGroup("my_group")
group.addNode(node)
group.removeNode(node)
group.nodes()                  # 组中的节点列表
group.destroy()                # 删除组

parent.nodeGroups()            # 所有节点组
parent.nodeGroup("my_group")   # 获取指定节点组
```

## 实用操作

```python
# 快速连接节点链
box = geo.createNode("box")
sub = box.createOutputNode("subdivide")
xform = sub.createOutputNode("xform")
xform.setDisplayFlag(True)
xform.setRenderFlag(True)
geo.layoutChildren()

# 查找特定类型的所有节点
for child in geo.children():
    if child.type().name() == "box":
        print(child.path())

# 递归查找
for node in geo.allSubChildren():
    if node.type().name() == "attribwrangle":
        print(node.path(), node.parm("snippet").eval())
```
