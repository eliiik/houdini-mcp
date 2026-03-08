# SOP Verbs — 无节点程序化几何生成

SOP Verbs 允许在 Python 中直接调用 SOP 节点的核心功能，无需创建实际的节点网络。这是 Houdini 18+ 引入的高效几何处理方式。

## 基本概念

- **Verb**: SOP 节点操作逻辑的独立可执行体
- 不创建节点、不依赖网络、不触发 cooking
- 直接操作 `hou.Geometry` 对象
- 比节点网络方式更快（无 UI/依赖开销）
- 适用于批处理、程序化生成、Python SOP 内部

## 基本用法

```python
# 获取 verb
box_verb = hou.sopNodeTypeCategory().nodeVerb("box")

# 设置参数 (与 SOP 节点参数名相同)
box_verb.setParms({
    "sizex": 2.0, "sizey": 1.0, "sizez": 3.0,
    "divsx": 4, "divsy": 2, "divsz": 6,
})

# 执行到目标几何体
geo = hou.Geometry()
box_verb.execute(geo, [])      # 第二个参数是输入几何体列表

# 结果在 geo 中
print(f"Points: {len(geo.points())}, Prims: {len(geo.prims())}")
```

## 链式操作

```python
# 创建 box → 细分 → 法线

# Step 1: Box
geo = hou.Geometry()
box_verb = hou.sopNodeTypeCategory().nodeVerb("box")
box_verb.setParms({"sizex": 2, "sizey": 2, "sizez": 2, "divsx": 3, "divsy": 3, "divsz": 3})
box_verb.execute(geo, [])

# Step 2: Subdivide (输入 = 上一步的输出)
subdiv_geo = hou.Geometry()
subdiv_verb = hou.sopNodeTypeCategory().nodeVerb("subdivide")
subdiv_verb.setParms({"iterations": 2})
subdiv_verb.execute(subdiv_geo, [geo])   # geo 作为输入

# Step 3: Normal
result = hou.Geometry()
normal_verb = hou.sopNodeTypeCategory().nodeVerb("normal")
normal_verb.setParms({"type": 0})
normal_verb.execute(result, [subdiv_geo])

print(f"Final: {len(result.points())} points")
```

## 多输入操作

```python
# Boolean 运算需要两个输入
box_geo = hou.Geometry()
box_verb = hou.sopNodeTypeCategory().nodeVerb("box")
box_verb.setParms({"sizex": 2, "sizey": 2, "sizez": 2})
box_verb.execute(box_geo, [])

sphere_geo = hou.Geometry()
sphere_verb = hou.sopNodeTypeCategory().nodeVerb("sphere")
sphere_verb.setParms({"type": 1, "rows": 16, "cols": 32})
sphere_verb.execute(sphere_geo, [])

# Boolean: box - sphere
result = hou.Geometry()
bool_verb = hou.sopNodeTypeCategory().nodeVerb("boolean::2.0")
bool_verb.setParms({"booleanop": 2})   # 2 = A minus B
bool_verb.execute(result, [box_geo, sphere_geo])
```

## 参数设置技巧

### 基本类型

```python
verb = hou.sopNodeTypeCategory().nodeVerb("attribcreate::2.0")
verb.setParms({
    "name1": "my_float",       # 字符串参数
    "class1": 0,               # 整数 (枚举)
    "value1v1": 1.5,           # 浮点数
    "numattribs": 1,           # 整数
})
```

### Ramp 参数

```python
verb = hou.sopNodeTypeCategory().nodeVerb("mountain::2.0")
# Ramp 通过特殊格式设置
ramp = hou.Ramp(
    (hou.rampBasis.Linear, hou.rampBasis.Linear, hou.rampBasis.Linear),
    (0.0, 0.5, 1.0),           # keys
    (0.0, 0.8, 1.0)            # values
)
verb.setParms({
    "height": 2.0,
    # ramp 参数通常需要直接在节点上设置
})
```

### MultiParm (多重参数)

```python
# 多重参数通过列表字典设置
verb = hou.sopNodeTypeCategory().nodeVerb("attribcreate::2.0")
verb.setParms({
    "numattribs": 2,
    # 用 # 代替索引号
    "name#": ["attr_a", "attr_b"],
    "class#": [0, 0],
    "type#": [0, 0],
    "value#v1": [1.0, 2.0],
})
```

## 重要注意事项

### execute 覆盖目标

```python
# execute 总是覆盖目标几何体！
geo = hou.Geometry()
# ... geo 中已有数据 ...

# 这会覆盖 geo 中所有数据
verb.execute(geo, [])

# 如果要追加，先 execute 到临时 geo，再 merge
temp = hou.Geometry()
verb.execute(temp, [])
geo.merge(temp)
```

### Data IDs (Houdini 18+)

```python
# 手动修改几何体后传给 verb 前，必须更新 data IDs
geo = hou.Geometry()
pt = geo.createPoint()
pt.setPosition((1, 2, 3))

# 更新所有 data IDs (简单但不高效)
geo.incrementAllDataIds()

# 然后才能安全传给 verb
verb.execute(result, [geo])
```

### 绝对路径

```python
# Verb 执行时没有节点上下文
# 如果参数引用了路径，必须使用绝对路径
verb.setParms({
    "file": "/absolute/path/to/file.bgeo",  # 不能用 $HIP
})

# 可以先展开变量
expanded = hou.text.expandString("$HIP/geo/mesh.bgeo.sc")
verb.setParms({"file": expanded})
```

## 常用 Verb 配方

### 程序化地形

```python
def generate_terrain(size=100, resolution=200, height=10, seed=0):
    # 创建网格
    geo = hou.Geometry()
    grid_verb = hou.sopNodeTypeCategory().nodeVerb("grid")
    grid_verb.setParms({
        "sizex": size, "sizey": size,
        "rows": resolution, "cols": resolution,
        "orient": 2,  # ZX 平面
    })
    grid_verb.execute(geo, [])

    # 应用噪声变形
    result = hou.Geometry()
    mountain_verb = hou.sopNodeTypeCategory().nodeVerb("mountain::2.0")
    mountain_verb.setParms({
        "height": height,
        "elementsize": size * 0.3,
        "offset": (seed * 100, 0, seed * 100),
        "roughness": 0.6,
        "maxoctaves": 8,
    })
    mountain_verb.execute(result, [geo])

    # 计算法线
    final = hou.Geometry()
    normal_verb = hou.sopNodeTypeCategory().nodeVerb("normal")
    normal_verb.setParms({"type": 0})
    normal_verb.execute(final, [result])

    return final
```

### 程序化建筑

```python
def create_building(width=4, depth=4, floors=5, floor_height=3):
    # 底面
    geo = hou.Geometry()
    box_verb = hou.sopNodeTypeCategory().nodeVerb("box")
    box_verb.setParms({
        "sizex": width, "sizey": floor_height * floors, "sizez": depth,
        "ty": floor_height * floors / 2,
        "divsx": 4, "divsy": floors * 2, "divsz": 4,
    })
    box_verb.execute(geo, [])

    return geo
```

### 散点 + 复制实例

```python
def scatter_instances(base_geo, instance_geo, count=100, seed=0):
    # 散布点
    scatter_result = hou.Geometry()
    scatter_verb = hou.sopNodeTypeCategory().nodeVerb("scatter::2.0")
    scatter_verb.setParms({
        "npts": count,
        "seed": seed,
        "relaxpoints": 1,
        "relaxiterations": 10,
    })
    scatter_verb.execute(scatter_result, [base_geo])

    # 复制到点
    result = hou.Geometry()
    copy_verb = hou.sopNodeTypeCategory().nodeVerb("copytopoints")
    copy_verb.setParms({"pack": 1})
    copy_verb.execute(result, [instance_geo, scatter_result])

    return result
```

### 批量处理多个几何体文件

```python
import os

def batch_process(input_dir, output_dir, operation="subdivide", iterations=2):
    verb = hou.sopNodeTypeCategory().nodeVerb(operation)
    if operation == "subdivide":
        verb.setParms({"iterations": iterations})

    for filename in os.listdir(hou.text.expandString(input_dir)):
        if filename.endswith(".bgeo.sc"):
            # 加载
            input_path = os.path.join(hou.text.expandString(input_dir), filename)
            input_geo = hou.Geometry()
            input_geo.loadFromFile(input_path)

            # 处理
            output_geo = hou.Geometry()
            verb.execute(output_geo, [input_geo])

            # 保存
            output_path = os.path.join(hou.text.expandString(output_dir), filename)
            output_geo.saveToFile(output_path)
            print(f"Processed: {filename}")
```

## 可用 Verb 列表查询

```python
# 获取所有支持 verb 的 SOP 节点类型
sop_category = hou.sopNodeTypeCategory()
for name, node_type in sorted(sop_category.nodeTypes().items()):
    try:
        verb = sop_category.nodeVerb(name)
        if verb:
            print(f"  {name}")
    except:
        pass
```

## 性能对比

```python
import time

# Verb 方式
t0 = time.time()
for i in range(100):
    geo = hou.Geometry()
    verb = hou.sopNodeTypeCategory().nodeVerb("box")
    verb.setParms({"sizex": 1 + i * 0.01})
    verb.execute(geo, [])
print(f"Verb: {time.time() - t0:.3f}s")

# 节点方式
t0 = time.time()
parent = hou.node("/obj/geo1")
for i in range(100):
    box = parent.createNode("box")
    box.parm("sizex").set(1 + i * 0.01)
    box.cook()
    geo = box.geometry()
    box.destroy()
print(f"Node: {time.time() - t0:.3f}s")

# Verb 方式通常快 5-10 倍
```
