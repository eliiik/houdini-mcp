# Python 脚本模式 — Shelf Tools, HDAs, Callbacks, 自动化

## 脚本执行位置

Houdini 中 Python 可以在多个地方执行：

| 位置 | 用途 | 获取上下文 |
|------|------|-----------|
| Python Shell (Window > Python Shell) | 交互式脚本 | `hou.node()` |
| Shelf Tool | 工具栏按钮脚本 | `kwargs["toolname"]` |
| Python SOP | 几何生成/修改 | `hou.pwd().geometry()` |
| Parameter Expression | 参数表达式 | `hou.pwd()` |
| HDA Python Module | HDA 内部函数库 | `kwargs["node"]` |
| HDA Event Handlers | HDA 事件回调 | `kwargs` dict |
| Parameter Callback | 参数变化回调 | `kwargs["node"]`, `kwargs["parm"]` |
| Scene Event Script | 场景事件 | `kwargs` |
| OnCreated/OnLoaded | 节点生命周期 | `kwargs["node"]` |
| 456.py / 123.py | 启动脚本 | 全局 |
| PDG/TOP Processor | 任务处理器 | work item |

## Shelf Tool 脚本

### 创建 Shelf Tool

```python
# 通过 Python 创建 shelf 和 tool
shelves = hou.shelves

# 创建新 shelf
shelf = shelves.newShelf(
    file_path="$HOUDINI_USER_PREF_DIR/toolbar/my_tools.shelf",
    name="my_tools",
    label="My Tools"
)

# 创建 tool
tool = shelves.newTool(
    file_path="$HOUDINI_USER_PREF_DIR/toolbar/my_tools.shelf",
    name="create_cube_setup",
    label="Cube Setup",
    script='''
import hou
# Shelf tool 脚本
geo = hou.node("/obj").createNode("geo", "cube_setup")
box = geo.createNode("box")
box.setParms({"sizex": 2, "sizey": 2, "sizez": 2})
sub = box.createOutputNode("subdivide")
sub.parm("iterations").set(2)
norm = sub.createOutputNode("normal")
out = norm.createOutputNode("null", "OUT")
out.setDisplayFlag(True)
out.setRenderFlag(True)
geo.layoutChildren()
''',
    icon="SOP_box",
    help="Creates a subdivided cube setup"
)
```

### Shelf Tool 中的 kwargs

```python
# Shelf tool 中可用的 kwargs:
# kwargs["toolname"]    — 工具名称
# kwargs["altclick"]    — Alt 键是否按下
# kwargs["ctrlclick"]   — Ctrl 键是否按下
# kwargs["shiftclick"]  — Shift 键是否按下

# 示例: 根据修饰键选择不同行为
if kwargs.get("shiftclick"):
    # Shift+点击: 高级模式
    pass
else:
    # 普通点击: 标准模式
    pass
```

## HDA (Houdini Digital Asset) 开发

### 创建 HDA

```python
# 方法 1: 从现有子网络创建
subnet = hou.node("/obj/geo1/my_subnet")
hda_def = subnet.createDigitalAsset(
    name="my_custom_sop",
    hda_file_name="$HIP/otls/my_tools.hda",
    description="My Custom SOP",
    min_num_inputs=1,
    max_num_inputs=2,
    compress_contents=True,
    change_node_type=True
)

# 方法 2: 安装已有的 HDA
hou.hda.installFile("$HIP/otls/my_tools.hda")

# 卸载
hou.hda.uninstallFile("$HIP/otls/my_tools.hda")
```

### HDA Definition 操作

```python
# 获取 HDA 定义
node = hou.node("/obj/geo1/my_custom_sop1")
hda_def = node.type().definition()

# HDA 信息
hda_def.nodeTypeName()                # "my_custom_sop"
hda_def.description()                  # 描述
hda_def.libraryFilePath()              # .hda 文件路径
hda_def.version()                      # 版本号
hda_def.comment()                      # 注释
hda_def.icon()                         # 图标

# 修改 HDA
hda_def.setDescription("Updated Description")
hda_def.setComment("Version 2.0")
hda_def.setIcon("SOP_subnet")
hda_def.setMinNumInputs(0)
hda_def.setMaxNumInputs(4)

# 参数模板
group = hda_def.parmTemplateGroup()
group.append(hou.FloatParmTemplate("strength", "Strength", 1, default_value=(1.0,)))
hda_def.setParmTemplateGroup(group)

# HDA 内部 Section (存储代码/数据)
sections = hda_def.sections()
for name, section in sections.items():
    print(f"Section: {name}")

# 添加/修改 section
hda_def.addSection("PythonModule", '''
def my_function(node):
    geo = node.geometry()
    return len(geo.points())
''')

# 设置 section 为 Python (用于事件处理器)
hda_def.setExtraFileOption("OnCreated/IsPython", True)
hda_def.addSection("OnCreated", '''
node = kwargs["node"]
node.parm("strength").set(0.5)
print(f"Created: {node.path()}")
''')

# 保存修改
hda_def.save(hda_def.libraryFilePath())
```

### HDA Python Module

HDA 的 Python Module 是附加到 HDA 类型的可复用函数库。

```python
# 在 HDA 的 Scripts > Python Module 中编写:
def initialize(node):
    """初始化节点参数"""
    node.parm("strength").set(1.0)
    node.parm("iterations").set(3)

def update_preview(node):
    """更新预览"""
    strength = node.parm("strength").eval()
    geo = node.node("output").geometry()
    node.setComment(f"Points: {len(geo.points())}, Strength: {strength}")
    node.setGenericFlag(hou.nodeFlag.DisplayComment, True)

def on_input_changed(node, input_index):
    """输入改变时调用"""
    if input_index == 0:
        input_geo = node.inputGeometry(0)
        if input_geo:
            node.parm("point_count").set(len(input_geo.points()))

def process(node):
    """主处理函数 (可从参数回调调用)"""
    import math
    strength = node.parm("strength").eval()
    geo = node.node("internal_wrangle").geometry()
    # 处理逻辑...
```

### 从外部调用 HDA Module

```python
# 通过 hdaModule() 调用
node = hou.node("/obj/geo1/my_hda1")
module = node.hdaModule()
module.initialize(node)
result = module.process(node)

# 快捷方式 (在 HDA 内部使用)
hou.phm()  # 等价于 hou.pwd().hdaModule()

# 从参数回调中调用:
# hou.phm().on_strength_changed(kwargs)

# 从参数表达式中调用:
# hou.node("..").hdaModule().compute_value()

# 最佳实践: 所有逻辑放在 Python Module 中
# 事件处理器脚本只写一行调用:
# kwargs["node"].hdaModule().on_created(kwargs)
```

## 事件处理器 (Event Handlers)

### HDA 事件

```python
# 在 HDA Type Properties > Scripts 标签页中设置

# OnCreated — 节点创建时
# kwargs: {"node": hou.Node, "type": hou.NodeType}
node = kwargs["node"]
node.setColor(hou.Color(0.3, 0.7, 0.3))

# OnLoaded — 场景加载时
node = kwargs["node"]
# 恢复/验证状态

# OnUpdated — HDA 定义更新时
node = kwargs["node"]

# OnDeleted — 节点删除时
node = kwargs["node"]

# OnInputChanged — 输入连接改变时
# kwargs: {"node": hou.Node, "input_index": int}
node = kwargs["node"]
idx = kwargs["input_index"]

# OnNameChanged — 重命名时
node = kwargs["node"]
old_name = kwargs["old_name"]

# SyncNodeVersion — 版本更新时
node = kwargs["node"]
old_version = kwargs["old_version"]
new_version = kwargs["new_version"]
```

### 磁盘事件脚本

无需修改 HDA，可在文件系统放置事件脚本：

```
$HOUDINI_PATH/scripts/sop/
    box_OnCreated.py          # Box SOP 创建时
    attribwrangle_OnCreated.py

$HOUDINI_PATH/scripts/obj/
    geo_OnCreated.py          # Geo Object 创建时

# 文件名格式: {node_type_name}_{EventName}.py
```

## Parameter Callback 脚本

### 在参数模板中设置回调

```python
# 创建带回调的参数
button = hou.ButtonParmTemplate(
    "execute_btn", "Execute",
    script_callback="hou.pwd().hdaModule().execute(hou.pwd())",
    script_callback_language=hou.scriptLanguage.Python
)

# 带回调的 Float 参数
strength = hou.FloatParmTemplate(
    "strength", "Strength", 1,
    default_value=(1.0,),
    script_callback="hou.pwd().hdaModule().on_strength_changed(hou.pwd())",
    script_callback_language=hou.scriptLanguage.Python
)

# Callback kwargs (在回调脚本中可用):
# kwargs["node"]        — 当前节点
# kwargs["parm"]        — 触发的参数
# kwargs["script_parm"] — 参数名称字符串
# kwargs["script_value"]— 当前值 (字符串)
# kwargs["script_value0"]— 多分量参数的第一个值
```

### 使用 addEventCallback 动态回调

```python
def on_parm_changed(node, event_type, **kwargs):
    parm_tuple = kwargs.get("parm_tuple")
    if parm_tuple and parm_tuple.name() == "strength":
        print(f"Strength changed to: {parm_tuple.eval()}")

node = hou.node("/obj/geo1/my_node")
node.addEventCallback(
    [hou.nodeEventType.ParmTupleChanged],
    on_parm_changed
)

# 清理
# node.removeEventCallback([hou.nodeEventType.ParmTupleChanged], on_parm_changed)
```

**重要**: `addEventCallback` 注册的回调 **不会保存到 .hip 文件**！必须在 `OnCreated` 和 `OnLoaded` 事件处理器中重新注册。

### Hip 文件事件回调

```python
def scene_event_callback(event_type, **kwargs):
    if event_type == hou.hipFileEventType.AfterLoad:
        print(f"Loaded: {hou.hipFile.path()}")
    elif event_type == hou.hipFileEventType.BeforeSave:
        print("Saving...")
    elif event_type == hou.hipFileEventType.AfterSave:
        if kwargs.get("success"):
            print("Save succeeded")

hou.hipFile.addEventCallback(scene_event_callback)
# hou.hipFile.removeEventCallback(scene_event_callback)
```

### UI 事件循环回调

```python
# 每 ~50ms 调用一次 (空闲时)
def idle_check():
    pass  # 轻量检查

hou.ui.addEventLoopCallback(idle_check)
# hou.ui.removeEventLoopCallback(idle_check)

# 等待条件满足 (Houdini 保持响应)
hou.ui.waitUntil(lambda: hou.node("/obj/geo1").cookCount() > 0)
```

### Network Editor 自定义快捷键

```python
# 放在 $HOUDINI_USER_PREF_DIR/pythonX.Ylibs/nodegraphhooks.py
from canvaseventtypes import *

def createEventHandler(uievent, pending_actions):
    if isinstance(uievent, KeyboardEvent) and uievent.eventtype == 'keyhit':
        if uievent.key == 'F5':
            # 自定义快捷键处理
            return None, True   # handled
    return None, False  # pass through
```

## 启动脚本

```python
# $HOUDINI_USER_PREF_DIR/scripts/

# pythonrc.py — Python 初始化时最早执行（Houdini 尚未完全加载）
# 放在 python3.Xlibs/ 目录
import sys
sys.path.append("/path/to/my/python/modules")

# 123.py — Houdini 启动时执行一次 (仅 HoudiniFX, HoudiniCore 用 houdinicore.py)
# 用于自定义空场景。File > New 时不会重新调用
import hou
hou.ui.setStatusMessage("Welcome to Houdini!")

# 456.py — 每次打开场景文件时执行（包括初始 untitled.hip）
import hou
hou.ui.setStatusMessage(f"Loaded: {hou.hipFile.name()}")

# beforescenesave.py / afterscenesave.py — 保存前/后钩子
# afterscenesave 中可检查 kwargs["success"]

# 延迟执行 (解决启动时对话框阻塞问题)
import hdefereval
hdefereval.executeDeferred(lambda: hou.ui.displayMessage("Ready!"))
```

## hou.session 持久命名空间

```python
# hou.session 模块在整个会话中存活，可存储共享状态
import hou
hou.session.my_cache = {}
hou.session.my_dialog = None  # 防止 Qt 对话框被垃圾回收
```

## Qt UI 集成

```python
from PySide2 import QtWidgets, QtCore

# 简单对话框
class MyDialog(QtWidgets.QDialog):
    def __init__(self, parent=hou.qt.mainWindow()):
        super().__init__(parent)
        self.setWindowTitle("My Tool")
        self.setMinimumSize(300, 200)

        layout = QtWidgets.QVBoxLayout(self)

        # 控件
        self.label = QtWidgets.QLabel("Select operation:")
        layout.addWidget(self.label)

        self.combo = QtWidgets.QComboBox()
        self.combo.addItems(["Subdivide", "Smooth", "Remesh"])
        layout.addWidget(self.combo)

        self.slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.slider.setRange(1, 10)
        self.slider.setValue(3)
        layout.addWidget(self.slider)

        self.button = QtWidgets.QPushButton("Apply")
        self.button.clicked.connect(self.apply_action)
        layout.addWidget(self.button)

    def apply_action(self):
        op = self.combo.currentText().lower()
        value = self.slider.value()
        sel = hou.selectedNodes()
        if sel:
            new_node = sel[0].createOutputNode(op)
            new_node.parm("iterations").set(value)
            new_node.setDisplayFlag(True)
        self.close()

# 启动对话框
dialog = MyDialog()
dialog.show()
```

## 批处理与自动化

### 无头模式 (hython)

```python
# 命令行执行 (无 UI):
# hython my_script.py

# my_script.py:
import hou

hou.hipFile.load("/path/to/scene.hip")

# 批量操作
for obj in hou.node("/obj").children():
    if obj.type().name() == "geo":
        display = obj.displayNode()
        if display:
            geo = display.geometry()
            print(f"{obj.name()}: {len(geo.points())} points")

hou.hipFile.save()
```

### 批量导出

```python
import hou, os

output_dir = "$HIP/export/"
hou.hscript(f'unix mkdir -p {output_dir}')

for obj in hou.node("/obj").children():
    if obj.type().name() == "geo":
        display = obj.displayNode()
        if display:
            geo = display.geometry()
            path = f"{output_dir}{obj.name()}.bgeo.sc"
            geo.saveToFile(hou.text.expandString(path))
            print(f"Exported: {path}")
```

### 参数动画导出

```python
import json

node = hou.node("/obj/geo1")
anim_data = {}

for frame in range(1, 241):
    hou.setFrame(frame)
    anim_data[frame] = {
        "tx": node.parm("tx").eval(),
        "ty": node.parm("ty").eval(),
        "tz": node.parm("tz").eval(),
        "rx": node.parm("rx").eval(),
        "ry": node.parm("ry").eval(),
        "rz": node.parm("rz").eval(),
    }

with open(hou.text.expandString("$HIP/anim_export.json"), "w") as f:
    json.dump(anim_data, f, indent=2)
```

## Takes 系统

```python
# Takes 允许存储参数变体 (类似 override 层)
takes = hou.takes

# 当前 take
current = takes.currentTake()
print(current.name())

# 创建新 take
new_take = takes.rootTake().addChildTake("variation_A")

# 切换 take
takes.setCurrentTake(new_take)

# 在 take 中修改参数 (自动记录为 override)
node = hou.node("/obj/geo1/box1")
node.parm("sizex").set(5.0)  # 此修改只存在于当前 take

# 切回主 take
takes.setCurrentTake(takes.rootTake())
# sizex 恢复原值

# 列出所有 takes
def print_takes(take, indent=0):
    print("  " * indent + take.name())
    for child in take.children():
        print_takes(child, indent + 1)

print_takes(takes.rootTake())
```

## 场景遍历与查询工具

```python
# 查找所有使用特定材质的对象
def find_objects_with_material(mat_path):
    results = []
    for obj in hou.node("/obj").allSubChildren():
        if isinstance(obj, hou.ObjNode) and obj.type().name() == "geo":
            mat = obj.parm("shop_materialpath").eval()
            if mat == mat_path:
                results.append(obj)
    return results

# 统计场景复杂度
def scene_stats():
    total_points = 0
    total_prims = 0
    for obj in hou.node("/obj").children():
        if obj.type().name() == "geo":
            display = obj.displayNode()
            if display:
                geo = display.geometry()
                total_points += len(geo.iterPoints())
                total_prims += len(geo.iterPrims())
    return {"points": total_points, "prims": total_prims}

# 清理未使用节点
def cleanup_unused_nodes(parent):
    removed = 0
    for child in parent.children():
        if not child.outputs() and not child.isDisplayFlagSet() and not child.isRenderFlagSet():
            if child.type().name() != "null":  # 保留 null 输出节点
                child.destroy()
                removed += 1
    return removed
```
