# hou.Parm / hou.ParmTuple — 参数系统

Houdini 的每个节点都有参数 (Parameters)。`hou.Parm` 代表单个参数值，`hou.ParmTuple` 代表参数组（如位移 tx/ty/tz 的组合 t）。

## Parm vs ParmTuple

```
ParmTuple "t" (Translate)
├── Parm "tx"
├── Parm "ty"
└── Parm "tz"

ParmTuple "s" (Scale)
├── Parm "sx"
├── Parm "sy"
└── Parm "sz"

ParmTuple "r" (Rotate)
├── Parm "rx"
├── Parm "ry"
└── Parm "rz"
```

## 获取参数

```python
node = hou.node("/obj/geo1/box1")

# 获取单个参数
parm = node.parm("sizex")         # hou.Parm 对象
parm = node.parm("tx")            # 位移 X

# 获取参数组
pt = node.parmTuple("t")          # hou.ParmTuple (tx, ty, tz)
pt = node.parmTuple("size")       # hou.ParmTuple (sizex, sizey, sizez)

# 获取所有参数
all_parms = node.parms()          # 所有 hou.Parm 列表
all_tuples = node.parmTuples()    # 所有 hou.ParmTuple 列表
```

## 读取参数值

```python
# 单个参数
value = node.parm("sizex").eval()         # 在当前帧求值 → float/int/str
value = node.parm("sizex").evalAsFloat()  # 强制返回 float
value = node.parm("divsx").evalAsInt()    # 强制返回 int
value = node.parm("file").evalAsString()  # 强制返回 string
value = node.parm("sizex").rawValue()     # 未求值的原始值/表达式

# 在指定帧求值
value = node.parm("tx").evalAtFrame(24)
value = node.parm("tx").evalAtTime(1.0)   # 秒

# 参数组
values = node.parmTuple("t").eval()       # 返回 (tx, ty, tz) 的 tuple
```

## 设置参数值

```python
# 单个参数
node.parm("sizex").set(2.0)
node.parm("divsx").set(10)
node.parm("file").set("/path/to/file.bgeo")

# 参数组
node.parmTuple("t").set((1.0, 2.0, 3.0))
node.parmTuple("size").set([2, 3, 1])

# 批量设置（通过节点）
node.setParms({
    "sizex": 2.0,
    "sizey": 3.0,
    "sizez": 1.0,
    "tx": 5.0,
})

# 同时设置表达式和值
node.setParmExpressions({
    "tx": "$F * 0.1",
    "ry": "sin($T * 360) * 30",
})

# 恢复默认值
node.parm("sizex").revertToDefaults()
node.parmTuple("size").revertToDefaults()
```

## 表达式 (Expressions)

```python
# 设置 HScript 表达式
parm.setExpression("$F * 2")
parm.setExpression("sin($T * 360)", hou.exprLanguage.Hscript)

# 设置 Python 表达式
parm.setExpression("hou.frame() * 2", hou.exprLanguage.Python)

# 获取表达式
expr = parm.expression()                # 返回表达式字符串
lang = parm.expressionLanguage()        # 返回语言类型

# 删除表达式
parm.deleteAllKeyframes()

# 检查是否有表达式
parm.isTimeDependent()
```

## 关键帧 (Keyframes)

```python
# 创建关键帧
key = hou.Keyframe()
key.setFrame(1)
key.setValue(0)
key.setExpression("linear()")           # 设置插值

key2 = hou.Keyframe()
key2.setFrame(24)
key2.setValue(10)

# 设置关键帧
parm.setKeyframe(key)
parm.setKeyframe(key2)

# 获取关键帧
keys = parm.keyframes()                 # 所有关键帧列表
for k in keys:
    print(k.frame(), k.value(), k.expression())

# 删除关键帧
parm.deleteKeyframeAtFrame(1)
parm.deleteAllKeyframes()

# Bezier 关键帧
key = hou.Keyframe()
key.setFrame(1)
key.setValue(0)
key.setExpression("bezier()")
key.setInSlopeAuto(True)               # 自动切线
key.setAccel(2.0)                       # 加速度
```

## 参数模板 (Parameter Templates)

用于动态创建/修改节点参数界面。

```python
# 获取参数模板组
group = node.parmTemplateGroup()

# 各种参数模板类型
# Float
float_t = hou.FloatParmTemplate(
    "my_float",              # 内部名称
    "My Float",              # 显示标签
    1,                       # 组件数量
    default_value=(0.5,),    # 默认值
    min=0.0, max=1.0,        # 范围
    min_is_strict=False,     # 是否严格限制
    max_is_strict=False
)

# Float Vector
vec_t = hou.FloatParmTemplate("my_vec", "My Vector", 3,
    default_value=(1.0, 0.0, 0.0))

# Int
int_t = hou.IntParmTemplate("my_int", "My Int", 1,
    default_value=(5,), min=0, max=100)

# String
str_t = hou.StringParmTemplate("my_str", "My String", 1,
    default_value=("hello",),
    string_type=hou.stringParmType.Regular)

# File path
file_t = hou.StringParmTemplate("my_file", "File", 1,
    string_type=hou.stringParmType.FileReference,
    file_type=hou.fileType.Geometry)

# Toggle/Checkbox
toggle_t = hou.ToggleParmTemplate("my_toggle", "Enable", default_value=True)

# Menu/Dropdown
menu_t = hou.MenuParmTemplate("my_menu", "Style",
    menu_items=("option1", "option2", "option3"),
    menu_labels=("Option One", "Option Two", "Option Three"),
    default_value=0)

# Button
button_t = hou.ButtonParmTemplate("my_button", "Execute",
    script_callback="print('clicked')",
    script_callback_language=hou.scriptLanguage.Python)

# Color
color_t = hou.FloatParmTemplate("my_color", "Color", 3,
    default_value=(1.0, 1.0, 1.0),
    naming_scheme=hou.parmNamingScheme.RGBA,
    look=hou.parmLook.ColorSquare)

# Separator
sep_t = hou.SeparatorParmTemplate("my_sep")

# Label
label_t = hou.LabelParmTemplate("my_label", "Section Title")

# Folder
folder_t = hou.FolderParmTemplate("my_folder", "Settings",
    folder_type=hou.folderType.Tabs,
    parm_templates=[float_t, int_t])

# Ramp
ramp_t = hou.RampParmTemplate("my_ramp", "Ramp", hou.rampParmType.Color)
```

### 操作参数模板组

```python
group = node.parmTemplateGroup()

# 添加参数
group.append(float_t)                      # 添加到末尾
group.insertBefore("existing_parm", float_t)  # 在指定参数之前插入
group.insertAfter("existing_parm", float_t)   # 在指定参数之后插入
group.appendToFolder("folder_name", float_t)  # 添加到文件夹

# 替换参数
group.replace("old_parm", new_template)

# 删除参数
group.remove("parm_name")

# 查找参数
template = group.find("parm_name")         # 返回 ParmTemplate 或 None
entries = group.entries()                   # 所有模板列表

# 应用更改
node.setParmTemplateGroup(group)

# 对于 HDA
hda_def = node.type().definition()
hda_def.setParmTemplateGroup(group)
```

## 参数引用与依赖

```python
# 创建参数引用（channel reference）
# 让 node_b.tx 引用 node_a.tx
node_b.parm("tx").set(node_a.parm("tx"))   # 创建相对引用
node_b.parm("tx").setExpression('ch("../node_a/tx")')  # HScript 引用

# 检查引用
parm.getReferencedParm()       # 获取被引用的参数
parm.parmsReferencingThis()    # 获取引用此参数的所有参数
```

## 参数状态

```python
parm.isLocked()                # 是否锁定
parm.lock(True)                # 锁定参数
parm.isDisabled()              # 是否禁用
parm.disable(True)             # 禁用参数
parm.isHidden()                # 是否隐藏
parm.hide(True)                # 隐藏参数
parm.isAtDefault()             # 是否为默认值
parm.isSpare()                 # 是否为备用参数
parm.isMultiParmInstance()     # 是否为多重参数实例
```

## MultiParm (多重参数/列表)

```python
# 获取多重参数数量
count = node.parm("num_instances").eval()

# 设置多重参数数量
node.parm("num_instances").set(5)

# 访问多重参数实例
# 多重参数内部名称通常包含 # 作为索引占位符
# 实际访问时 # 替换为数字 (从 1 开始)
node.parm("name_1").eval()     # 第一个实例的 name
node.parm("name_2").eval()     # 第二个实例的 name

# 添加/删除实例
node.parm("num_instances").insertMultiParmInstance(0)   # 在索引 0 插入
node.parm("num_instances").removeMultiParmInstance(0)   # 删除索引 0
```

## 条件 (Conditionals)

```python
# 参数条件可见性
template = hou.FloatParmTemplate("detail_level", "Detail", 1)
template.setConditional(
    hou.parmCondType.DisableWhen,
    '{ enable_detail == 0 }'
)
template.setConditional(
    hou.parmCondType.HideWhen,
    '{ mode != 2 }'
)
```
