# SOP 节点按类别索引

详细文档: doc/05-sop-nodes.md

## 创建类 (Generators)

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| Box | `box` | 创建长方体 | sizex/y/z, divsx/y/z |
| Sphere | `sphere` | 创建球体 | type, radx/y/z, rows, cols |
| Grid | `grid` | 创建平面 | sizex/y, rows, cols, orient |
| Tube | `tube` | 创建管/圆柱 | radx/y, height, cols, cap, radscale |
| Torus | `torus` | 创建环面 | radx/y, rows, cols |
| Circle | `circle` | 创建圆/曲线 | radx/y, divs, arc |
| Line | `line` | 创建直线 | origin, dir, dist, points |
| Platonic | `platonic` | 柏拉图正多面体 | type (0-5) |
| Font | `font` | 文字几何体 | text, fontsize |
| Curve | `curve` | 交互式曲线 | coords, type |
| Heightfield | `heightfield` | 高度场 | size, gridspacing |

## 变形类 (Deformation)

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| Transform | `xform` | 平移/旋转/缩放 | t, r, s, p (pivot), group |
| Mountain | `mountain::2.0` | 分形噪声变形 | height, elementsize, roughness |
| Bend | `bend` | 弯曲 | angle, upvector |
| Twist | `twist` | 扭曲 | strength |
| Taper | `taper` | 锥化 | |
| Smooth | `smooth` | 平滑 | strength, iterations |
| Peak | `peak` | 沿法线偏移 | dist |
| Point Deform | `pointdeform` | 点变形 | radius, numneighbors |
| Lattice | `lattice` | 晶格变形 | (3 输入) |
| Soft Transform | `softxform` | 软变形 | dist, group |
| Ripple | `ripple` | 波纹 | freq, amp |
| Wire Deform | `wiredeform` | 线变形 | |

## 拓扑操作 (Topology)

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| PolyExtrude | `polyextrude::2.0` | 多边形挤出 | dist, inset, group |
| Boolean | `boolean::2.0` | 布尔运算 | booleanop (0-3) |
| Subdivide | `subdivide` | 细分曲面 | iterations, algorithm |
| Remesh | `remesh::2.0` | 重网格化 | targetsize |
| PolyReduce | `polyreduce::2.0` | 减面 | percentage |
| Fuse | `fuse` | 合并重叠点 | dist |
| Divide | `divide` | 三角化/四边形化 | maxsides |
| Clip | `clip` | 切割 | origin, dir |
| Mirror | `mirror` | 镜像 | origin, dir |
| Bridge | `bridge` | 桥接两组面 | group1, group2 |
| PolyBevel | `polybevel::3.0` | 多边形倒角 | offset |
| PolyCap | `polycap` | 封口 | |
| PolySplit | `polysplit` | 切割线 | |
| Dissolve | `dissolve` | 溶解边/面 | |
| Triangulate 2D | `triangulate2d` | 2D 三角化 | |
| Convex | `convex` | 凸面化 | |

## 复制与分发 (Copy/Instance)

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| Copy to Points | `copytopoints` | 复制到点 | pack, transform |
| Scatter | `scatter::2.0` | 散布点 | npts, seed, relaxpoints |
| For-Each Begin | `block_begin` | 循环开始 | method |
| For-Each End | `block_end` | 循环结束 | itermethod, class, attrib |
| Assemble | `assemble` | 打包基元 | create_name |
| Pack | `pack` | 打包 | |
| Unpack | `unpack` | 解包 | |

## 属性操作 (Attributes)

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| Attribute Create | `attribcreate::2.0` | 创建属性 | name, class, type, value |
| Attribute Wrangle | `attribwrangle` | VEX 操作属性 | class, snippet |
| Attribute VOP | `attribvop` | VOP 操作属性 | bindclass |
| Attribute Transfer | `attribtransfer` | 属性传递 | pointattribs, primattribs |
| Attribute Promote | `attribpromote` | 属性类别转换 | inclass, outclass, method |
| Attribute Rename | `attribrename` | 重命名 | from, to |
| Attribute Delete | `attribdelete` | 删除属性 | ptdel, primdel |
| Attribute Randomize | `attribrandomize` | 随机化 | attribname, distribution |
| Attribute Blur | `attribblur` | 模糊 | |
| Attribute Composite | `attribcomposite` | 合成 | |
| Normal | `normal` | 计算法线 | type, cuspangle |
| Color | `color` | 设置颜色 | colorr/g/b |
| UV Flatten | `uvflatten` | UV 展开 | method |
| UV Unwrap | `uvunwrap` | UV 映射 | projtype |
| UV Transform | `uvtransform::2.0` | UV 变换 | |

## 选择与筛选 (Selection/Filter)

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| Blast | `blast` | 删除选中 | group, grouptype, negate |
| Delete | `delete` | 删除 | group, entity, negate |
| Group Create | `groupcreate` | 创建组 | groupname, grouptype |
| Group by Range | `grouprange` | 按范围分组 | selecttotal, selectof |
| Group Promote | `grouppromote` | 组类别转换 | |
| Group Combine | `groupcombine` | 组运算 | |
| Sort | `sort` | 排序 | ptsort, primsort |
| Connectivity | `connectivity` | 连通性 | |
| Partition | `partition` | 分区 | rule |

## 实用工具 (Utility)

| 节点 | 类型名 | 用途 | 关键参数 |
|------|--------|------|---------|
| Merge | `merge` | 合并多输入 | (多输入) |
| Switch | `switch` | 条件切换 | input |
| Null | `null` | 空操作/输出标记 | (无) |
| Object Merge | `object_merge` | 从其他对象引入 | objpath, xformtype |
| File | `file` | 读取文件 | file |
| File Cache | `filecache::2.0` | 缓存到磁盘 | basename, basedir |
| Python | `python` | Python 代码 | python |
| Measure | `measure::2.0` | 测量 | type, attribname |
| Bound | `bound` | 边界盒 | |
| Output | `output` | SOP 输出 | outputidx |
| Match Size | `matchsize` | 匹配大小 | |
| TimeShift | `timeshift` | 时间偏移 | frame |
| CacheIt | `stash` | 缓存到内存 | |

## 地形/高度场 (Terrain)

| 节点 | 类型名 | 用途 |
|------|--------|------|
| Heightfield | `heightfield` | 创建高度场 |
| Heightfield Noise | `heightfield_noise` | 高度场噪声 |
| Heightfield Erode | `heightfield_erode::2.0` | 侵蚀 |
| Heightfield Paint | `heightfield_paint` | 绘制 |
| Heightfield Scatter | `heightfield_scatter` | 散布 |
| Heightfield Project | `heightfield_project` | 投影 |
| Heightfield Blur | `heightfield_blur` | 模糊 |

## VDB (OpenVDB 体积)

| 节点 | 类型名 | 用途 |
|------|--------|------|
| VDB From Polygons | `vdbfrompolygons` | 多边形→VDB |
| Convert VDB | `convertvdb` | VDB↔多边形转换 |
| VDB Smooth SDF | `vdbsmoothsdf` | 平滑 SDF |
| VDB Combine | `vdbcombine` | VDB 运算 |
| VDB Reshape SDF | `vdbreshapesdf` | 膨胀/侵蚀 SDF |
| VDB From Particles | `vdbfromparticles` | 粒子→VDB |
