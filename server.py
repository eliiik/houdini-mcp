"""Houdini MCP Server — Remote control SideFX Houdini via RPYC.

Prerequisites:
    1. Start the RPYC server inside Houdini:
           import hrpyc; hrpyc.start_server(port=18811)
    2. Run this MCP server:
           uv run server.py

Configure in Claude Code (.claude/settings.json):
    "mcpServers": {
        "houdini": {
            "command": "uv",
            "args": ["--directory", "/path/to/houdini-mcp", "run", "server.py"]
        }
    }
"""

import sys
import json
import fnmatch
import logging
from pathlib import Path
from typing import Optional

import rpyc
from mcp.server.fastmcp import FastMCP

logging.basicConfig(level=logging.INFO, stream=sys.stderr)
log = logging.getLogger("houdini-mcp")

# ---------------------------------------------------------------------------
# Local documentation path (relative to this server's location)
# ---------------------------------------------------------------------------

_DOCS_ROOT = Path(__file__).resolve().parent / "docs"

mcp = FastMCP(
    "houdini",
    instructions=(
        "Houdini MCP Server — Control SideFX Houdini via RPYC.\n"
        "Call houdini_connect() first, then use other tools.\n"
        "For complex operations, use houdini_execute() to run arbitrary Python in Houdini.\n\n"
        "LOCAL DOCUMENTATION: This server includes comprehensive Houdini Python (HOM) "
        "reference documentation. Before searching the web for Houdini API info, use "
        "houdini_docs_list() to see available topics, then houdini_docs_read() to read "
        "the relevant doc. Topics cover: hou module, nodes, parameters, geometry, "
        "SOP/OBJ/VOP/COP/DOP nodes, scripting patterns, SOP verbs, and quick-reference indexes.\n\n"
        "When writing Houdini Python code, ALWAYS consult the local docs first via "
        "houdini_docs_read() for accurate node type names, parameter names, and API usage."
    ),
)

# ---------------------------------------------------------------------------
# Connection state
# ---------------------------------------------------------------------------

_conn: Optional[rpyc.Connection] = None
_hou = None  # proxy to remote hou module


def _check():
    """Ensure active Houdini connection. Returns the hou proxy."""
    if _conn is None or _conn.closed:
        raise RuntimeError("Not connected to Houdini. Call houdini_connect() first.")
    return _hou


def _obtain(obj):
    """Deep-copy an rpyc proxy object to a local Python object."""
    try:
        return rpyc.utils.classic.obtain(obj)
    except Exception:
        return str(obj)


# ===========================================================================
# CONNECTION
# ===========================================================================


@mcp.tool()
def houdini_connect(host: str = "localhost", port: int = 18811) -> str:
    """Connect to Houdini's RPYC server.

    Start the server in Houdini first:
        import hrpyc; hrpyc.start_server(port=18811)

    Args:
        host: Hostname or IP of the Houdini machine.
        port: RPYC port (default 18811).
    """
    global _conn, _hou
    try:
        if _conn is not None and not _conn.closed:
            _conn.close()
        _conn = rpyc.classic.connect(host, port)
        _hou = _conn.modules.hou
        hip = str(_hou.hipFile.basename())
        ver = str(_hou.applicationVersionString())
        return f"Connected to Houdini {ver}\nCurrent file: {hip}"
    except Exception as e:
        _conn = None
        _hou = None
        return f"Connection failed: {e}"


@mcp.tool()
def houdini_disconnect() -> str:
    """Close the connection to Houdini."""
    global _conn, _hou
    if _conn is not None:
        try:
            _conn.close()
        except Exception:
            pass
    _conn = None
    _hou = None
    return "Disconnected."


# ===========================================================================
# SCENE / HIP FILE
# ===========================================================================


@mcp.tool()
def houdini_scene_info() -> str:
    """Get current scene information — hip file, frame, FPS, node count."""
    hou = _check()
    fr = hou.playbar.frameRange()
    info = {
        "hip_file": str(hou.hipFile.path()),
        "name": str(hou.hipFile.basename()),
        "unsaved_changes": bool(hou.hipFile.hasUnsavedChanges()),
        "frame": float(hou.frame()),
        "frame_range": [float(fr[0]), float(fr[1])],
        "fps": float(hou.fps()),
        "version": str(hou.applicationVersionString()),
        "obj_node_count": len(hou.node("/obj").children()),
    }
    return json.dumps(info, indent=2)


@mcp.tool()
def houdini_scene_new() -> str:
    """Create a new empty scene (clears current)."""
    hou = _check()
    hou.hipFile.clear(suppress_save_prompt=True)
    return "New scene created."


@mcp.tool()
def houdini_scene_open(path: str) -> str:
    """Open a .hip / .hipnc / .hiplc file.

    Args:
        path: Absolute path to the hip file.
    """
    hou = _check()
    hou.hipFile.load(path, suppress_save_prompt=True)
    return f"Opened: {path}"


@mcp.tool()
def houdini_scene_save(path: str = "") -> str:
    """Save the current scene. If path is empty, saves to current location.

    Args:
        path: Optional save-as path.
    """
    hou = _check()
    if path:
        hou.hipFile.save(path)
        return f"Saved to: {path}"
    else:
        hou.hipFile.save()
        return f"Saved: {str(hou.hipFile.path())}"


@mcp.tool()
def houdini_set_frame(frame: float) -> str:
    """Set the current frame.

    Args:
        frame: Frame number.
    """
    hou = _check()
    hou.setFrame(frame)
    return f"Frame set to {frame}"


# ===========================================================================
# NODE — NAVIGATION
# ===========================================================================


@mcp.tool()
def houdini_node_info(path: str) -> str:
    """Get detailed information about a node.

    Args:
        path: Node path (e.g. "/obj/geo1", "/obj/geo1/box1").
    """
    hou = _check()
    node = hou.node(path)
    if node is None:
        return f"Node not found: {path}"

    info = {
        "path": str(node.path()),
        "name": str(node.name()),
        "type": str(node.type().name()),
        "category": str(node.type().category().name()),
        "is_network": bool(node.isNetwork()),
    }

    # Flags (SOP/OBJ nodes)
    for flag_name, method in [
        ("display_flag", "isDisplayFlagSet"),
        ("render_flag", "isRenderFlagSet"),
        ("bypass", "isBypassed"),
    ]:
        try:
            info[flag_name] = bool(getattr(node, method)())
        except Exception:
            pass

    # Children count
    if info["is_network"]:
        info["children_count"] = len(node.children())

    # Connections
    inputs = node.inputs()
    outputs = node.outputs()
    info["inputs"] = [str(n.path()) if n is not None else None for n in inputs]
    info["outputs"] = [str(n.path()) for n in outputs]

    # Errors / warnings
    errors = node.errors()
    if errors:
        info["errors"] = [str(e) for e in errors]
    warnings = node.warnings()
    if warnings:
        info["warnings"] = [str(w) for w in warnings]

    return json.dumps(info, indent=2)


@mcp.tool()
def houdini_node_children(path: str = "/obj", recursive: bool = False) -> str:
    """List children of a network node.

    Args:
        path: Parent node path (default "/obj").
        recursive: List all descendants recursively.
    """
    hou = _check()
    node = hou.node(path)
    if node is None:
        return f"Node not found: {path}"

    def _collect(n):
        results = []
        for child in n.children():
            entry = {
                "path": str(child.path()),
                "name": str(child.name()),
                "type": str(child.type().name()),
            }
            try:
                if bool(child.isDisplayFlagSet()):
                    entry["display"] = True
            except Exception:
                pass
            results.append(entry)
            if recursive and bool(child.isNetwork()):
                results.extend(_collect(child))
        return results

    return json.dumps(_collect(node), indent=2)


@mcp.tool()
def houdini_node_find(
    node_type: str = "",
    name_pattern: str = "",
    root: str = "/",
) -> str:
    """Find nodes by type and/or name pattern.

    Args:
        node_type: Node type filter (e.g. "box", "grid", "geo").
        name_pattern: Name glob (e.g. "wall*").
        root: Root path to search from.
    """
    hou = _check()
    root_node = hou.node(root)
    if root_node is None:
        return f"Root not found: {root}"

    results = []
    for child in root_node.allSubChildren():
        t_match = not node_type or str(child.type().name()) == node_type
        n_match = not name_pattern or fnmatch.fnmatch(str(child.name()), name_pattern)
        if t_match and n_match:
            results.append({
                "path": str(child.path()),
                "name": str(child.name()),
                "type": str(child.type().name()),
            })
            if len(results) >= 200:
                break

    return json.dumps(results, indent=2)


# ===========================================================================
# NODE — OPERATIONS
# ===========================================================================


@mcp.tool()
def houdini_node_create(
    parent_path: str,
    node_type: str,
    name: str = "",
) -> str:
    """Create a new node inside a network.

    Args:
        parent_path: Parent network path (e.g. "/obj", "/obj/geo1").
        node_type: Node type (e.g. "geo", "box", "grid", "merge", "xform", "null").
        name: Optional node name.
    """
    hou = _check()
    parent = hou.node(parent_path)
    if parent is None:
        return f"Parent not found: {parent_path}"

    node = parent.createNode(node_type, name) if name else parent.createNode(node_type)
    return json.dumps({
        "path": str(node.path()),
        "type": str(node.type().name()),
        "name": str(node.name()),
    }, indent=2)


@mcp.tool()
def houdini_node_delete(path: str) -> str:
    """Delete a node.

    Args:
        path: Node path to delete.
    """
    hou = _check()
    node = hou.node(path)
    if node is None:
        return f"Node not found: {path}"
    node.destroy()
    return f"Deleted: {path}"


@mcp.tool()
def houdini_node_connect(
    from_path: str,
    to_path: str,
    from_output: int = 0,
    to_input: int = 0,
) -> str:
    """Wire from_path's output into to_path's input.

    Args:
        from_path: Source node path.
        to_path: Destination node path.
        from_output: Output index on source (default 0).
        to_input: Input index on destination (default 0).
    """
    hou = _check()
    src = hou.node(from_path)
    dst = hou.node(to_path)
    if src is None:
        return f"Source not found: {from_path}"
    if dst is None:
        return f"Destination not found: {to_path}"

    dst.setInput(to_input, src, from_output)
    return f"Connected {from_path}[{from_output}] -> {to_path}[{to_input}]"


@mcp.tool()
def houdini_node_set_flags(
    path: str,
    display: Optional[bool] = None,
    render: Optional[bool] = None,
    bypass: Optional[bool] = None,
) -> str:
    """Set display / render / bypass flags on a node.

    Args:
        path: Node path.
        display: Blue flag (SOP display).
        render: Purple flag (SOP render).
        bypass: Yellow bypass flag.
    """
    hou = _check()
    node = hou.node(path)
    if node is None:
        return f"Node not found: {path}"

    changed = []
    if display is not None:
        node.setDisplayFlag(display)
        changed.append(f"display={display}")
    if render is not None:
        node.setRenderFlag(render)
        changed.append(f"render={render}")
    if bypass is not None:
        node.bypass(bypass)
        changed.append(f"bypass={bypass}")

    return f"Flags on {path}: {', '.join(changed)}" if changed else "No flags changed."


@mcp.tool()
def houdini_node_cook(path: str) -> str:
    """Force-cook a node and return errors/warnings.

    Args:
        path: Node path.
    """
    hou = _check()
    node = hou.node(path)
    if node is None:
        return f"Node not found: {path}"

    node.cook(force=True)
    result = {"path": str(node.path()), "cooked": True}
    errors = node.errors()
    warnings = node.warnings()
    if errors:
        result["errors"] = [str(e) for e in errors]
    if warnings:
        result["warnings"] = [str(w) for w in warnings]
    return json.dumps(result, indent=2)


@mcp.tool()
def houdini_node_rename(path: str, new_name: str) -> str:
    """Rename a node.

    Args:
        path: Current node path.
        new_name: New name.
    """
    hou = _check()
    node = hou.node(path)
    if node is None:
        return f"Node not found: {path}"
    node.setName(new_name)
    return f"Renamed to: {str(node.path())}"


@mcp.tool()
def houdini_node_layout(path: str) -> str:
    """Auto-layout children of a network node.

    Args:
        path: Network node whose children to layout.
    """
    hou = _check()
    node = hou.node(path)
    if node is None:
        return f"Node not found: {path}"
    node.layoutChildren()
    return f"Layout applied: {path}"


# ===========================================================================
# PARAMETERS
# ===========================================================================


@mcp.tool()
def houdini_parm_get(node_path: str, parm_name: str) -> str:
    """Get a parameter value.

    For vector parms, use the tuple name (e.g. "t" returns [tx, ty, tz]).

    Args:
        node_path: Node path.
        parm_name: Parameter name (e.g. "tx", "sizex", "file", "t", "r", "s").
    """
    hou = _check()
    node = hou.node(node_path)
    if node is None:
        return f"Node not found: {node_path}"

    # Try parmTuple first (vector params)
    pt = node.parmTuple(parm_name)
    if pt is not None:
        vals = []
        for p in pt:
            v = p.eval()
            vals.append(float(v) if isinstance(v, (int, float)) else str(v))
        value = vals if len(vals) > 1 else vals[0]
        return json.dumps({"name": parm_name, "value": value})

    # Single parm
    p = node.parm(parm_name)
    if p is not None:
        v = p.eval()
        value = float(v) if isinstance(v, (int, float)) else str(v)
        return json.dumps({"name": parm_name, "value": value})

    return f"Parameter not found: {parm_name} on {node_path}"


@mcp.tool()
def houdini_parm_set(node_path: str, parm_name: str, value: str) -> str:
    """Set a parameter value.

    For vectors, pass a JSON array: "[1, 2, 3]".
    For numbers, pass the number as string: "5.0".
    For strings, pass the string directly.

    Args:
        node_path: Node path.
        parm_name: Parameter name. Use tuple name for vectors (e.g. "t" sets tx/ty/tz).
        value: Value to set.
    """
    hou = _check()
    node = hou.node(node_path)
    if node is None:
        return f"Node not found: {node_path}"

    parsed = _parse_value(value)

    if isinstance(parsed, list):
        pt = node.parmTuple(parm_name)
        if pt is None:
            return f"ParmTuple not found: {parm_name}"
        pt.set(parsed)
        return f"Set {node_path}/{parm_name} = {parsed}"

    p = node.parm(parm_name)
    if p is None:
        return f"Parameter not found: {parm_name}"
    p.set(parsed)
    return f"Set {node_path}/{parm_name} = {parsed}"


@mcp.tool()
def houdini_parm_list(node_path: str) -> str:
    """List all parameters on a node with current values.

    Args:
        node_path: Node path.
    """
    hou = _check()
    node = hou.node(node_path)
    if node is None:
        return f"Node not found: {node_path}"

    parms = []
    for pt in node.parmTuples():
        entry = {
            "name": str(pt.name()),
            "label": str(pt.parmTemplate().label()),
            "type": str(pt.parmTemplate().type().name()),
        }
        try:
            vals = []
            for p in pt:
                v = p.eval()
                vals.append(float(v) if isinstance(v, (int, float)) else str(v))
            entry["value"] = vals if len(vals) > 1 else vals[0]
        except Exception:
            entry["value"] = "?"
        parms.append(entry)

    return json.dumps(parms, indent=2)


@mcp.tool()
def houdini_parm_set_expression(
    node_path: str,
    parm_name: str,
    expression: str,
    language: str = "python",
) -> str:
    """Set a parameter expression.

    Args:
        node_path: Node path.
        parm_name: Parameter name.
        expression: Expression string (e.g. "$F * 2", "hou.frame() * 2").
        language: "python" or "hscript" (default "python").
    """
    hou = _check()
    node = hou.node(node_path)
    if node is None:
        return f"Node not found: {node_path}"

    p = node.parm(parm_name)
    if p is None:
        return f"Parameter not found: {parm_name}"

    lang = hou.exprLanguage.Python if language == "python" else hou.exprLanguage.Hscript
    p.setExpression(expression, lang)
    return f"Expression set: {node_path}/{parm_name} = {expression} ({language})"


def _parse_value(value: str):
    """Parse a string into the appropriate Python type."""
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        pass
    try:
        f = float(value)
        return int(f) if f == int(f) else f
    except ValueError:
        pass
    return value


# ===========================================================================
# GEOMETRY
# ===========================================================================


@mcp.tool()
def houdini_geo_info(node_path: str) -> str:
    """Get geometry summary from a SOP node — counts, bounding box, attributes.

    Args:
        node_path: SOP node path (e.g. "/obj/geo1/box1").
    """
    hou = _check()
    node = hou.node(node_path)
    if node is None:
        return f"Node not found: {node_path}"

    geo = node.geometry()
    if geo is None:
        return f"No geometry on: {node_path}"

    bbox = geo.boundingBox()
    info = {
        "point_count": int(geo.intrinsicValue("pointcount")),
        "prim_count": int(geo.intrinsicValue("primitivecount")),
        "vertex_count": int(geo.intrinsicValue("vertexcount")),
        "bounding_box": {
            "min": [float(bbox.minvec()[i]) for i in range(3)],
            "max": [float(bbox.maxvec()[i]) for i in range(3)],
            "center": [float(bbox.center()[i]) for i in range(3)],
            "size": [float(bbox.sizevec()[i]) for i in range(3)],
        },
        "point_attribs": [],
        "prim_attribs": [],
        "vertex_attribs": [],
        "detail_attribs": [],
    }

    for scope, method in [
        ("point_attribs", "pointAttribs"),
        ("prim_attribs", "primAttribs"),
        ("vertex_attribs", "vertexAttribs"),
        ("detail_attribs", "globalAttribs"),
    ]:
        for attrib in getattr(geo, method)():
            info[scope].append({
                "name": str(attrib.name()),
                "type": str(attrib.dataType().name()),
                "size": int(attrib.size()),
            })

    return json.dumps(info, indent=2)


@mcp.tool()
def houdini_geo_read_points(
    node_path: str,
    attribs: str = "P",
    start: int = 0,
    limit: int = 100,
) -> str:
    """Read point attribute values from a SOP node.

    Args:
        node_path: SOP node path.
        attribs: Comma-separated attribute names (default "P"). E.g. "P,N,Cd,uv".
        start: Starting point index.
        limit: Max points to read (default 100, max 10000).
    """
    hou = _check()
    node = hou.node(node_path)
    if node is None:
        return f"Node not found: {node_path}"

    geo = node.geometry()
    if geo is None:
        return f"No geometry on: {node_path}"

    limit = min(limit, 10000)
    total = int(geo.intrinsicValue("pointcount"))
    end = min(start + limit, total)

    result = {"total_points": total, "range": [start, end], "attributes": {}}

    for attr_name in (a.strip() for a in attribs.split(",")):
        attrib = geo.findPointAttrib(attr_name)
        if attrib is None:
            result["attributes"][attr_name] = "NOT FOUND"
            continue

        size = int(attrib.size())
        dtype = str(attrib.dataType().name())

        try:
            if dtype == "Float":
                all_vals = _obtain(geo.pointFloatAttribValues(attr_name))
                data = []
                for i in range(start, end):
                    idx = i * size
                    if size == 1:
                        data.append(round(all_vals[idx], 6))
                    else:
                        data.append([round(all_vals[idx + j], 6) for j in range(size)])
                result["attributes"][attr_name] = data
            elif dtype == "Int":
                all_vals = _obtain(geo.pointIntAttribValues(attr_name))
                data = []
                for i in range(start, end):
                    idx = i * size
                    if size == 1:
                        data.append(int(all_vals[idx]))
                    else:
                        data.append([int(all_vals[idx + j]) for j in range(size)])
                result["attributes"][attr_name] = data
            elif dtype == "String":
                all_vals = _obtain(geo.pointStringAttribValues(attr_name))
                result["attributes"][attr_name] = list(all_vals[start:end])
        except Exception as e:
            result["attributes"][attr_name] = f"Error: {e}"

    return json.dumps(result, indent=2)


@mcp.tool()
def houdini_geo_read_prims(
    node_path: str,
    start: int = 0,
    limit: int = 100,
) -> str:
    """Read primitive info — type, vertex count, point indices.

    Args:
        node_path: SOP node path.
        start: Starting prim index.
        limit: Max prims to read (default 100).
    """
    hou = _check()
    node = hou.node(node_path)
    if node is None:
        return f"Node not found: {node_path}"

    geo = node.geometry()
    if geo is None:
        return f"No geometry on: {node_path}"

    limit = min(limit, 5000)
    total = int(geo.intrinsicValue("primitivecount"))
    end = min(start + limit, total)

    prims_data = []
    prims = geo.prims()
    for i in range(start, end):
        prim = prims[i]
        entry = {
            "index": i,
            "type": str(prim.type().name()),
            "vertex_count": int(prim.numVertices()),
            "points": [int(v.point().number()) for v in prim.vertices()],
        }
        prims_data.append(entry)

    return json.dumps({
        "total_prims": total,
        "range": [start, end],
        "primitives": prims_data,
    }, indent=2)


@mcp.tool()
def houdini_geo_export(node_path: str, output_path: str) -> str:
    """Export geometry from a SOP node to a file.

    Format is determined by extension: .geo (JSON), .bgeo (binary), .obj, .ply.

    Args:
        node_path: SOP node path (e.g. "/obj/geo1/box1").
        output_path: Output file path (e.g. "/tmp/model.geo").
    """
    hou = _check()
    node = hou.node(node_path)
    if node is None:
        return f"Node not found: {node_path}"

    geo = node.geometry()
    if geo is None:
        return f"No geometry on: {node_path}"

    geo.saveToFile(output_path)
    return json.dumps({
        "exported": output_path,
        "points": int(geo.intrinsicValue("pointcount")),
        "prims": int(geo.intrinsicValue("primitivecount")),
    }, indent=2)


@mcp.tool()
def houdini_geo_bbox(node_path: str) -> str:
    """Get bounding box of a SOP node's geometry.

    Args:
        node_path: SOP node path.
    """
    hou = _check()
    node = hou.node(node_path)
    if node is None:
        return f"Node not found: {node_path}"

    geo = node.geometry()
    if geo is None:
        return f"No geometry on: {node_path}"

    bbox = geo.boundingBox()
    return json.dumps({
        "min": [float(bbox.minvec()[i]) for i in range(3)],
        "max": [float(bbox.maxvec()[i]) for i in range(3)],
        "center": [float(bbox.center()[i]) for i in range(3)],
        "size": [float(bbox.sizevec()[i]) for i in range(3)],
    }, indent=2)


# ===========================================================================
# OBJECT TRANSFORMS
# ===========================================================================


@mcp.tool()
def houdini_transform_get(node_path: str, space: str = "world") -> str:
    """Get transform of an OBJ node.

    Args:
        node_path: OBJ node path (e.g. "/obj/geo1").
        space: "world" or "local".
    """
    hou = _check()
    node = hou.node(node_path)
    if node is None:
        return f"Node not found: {node_path}"

    m = node.localTransform() if space == "local" else node.worldTransform()

    result = {
        "translate": [float(node.parm(p).eval()) for p in ("tx", "ty", "tz")],
        "rotate": [float(node.parm(p).eval()) for p in ("rx", "ry", "rz")],
        "scale": [float(node.parm(p).eval()) for p in ("sx", "sy", "sz")],
        "matrix": [[float(m.at(r, c)) for c in range(4)] for r in range(4)],
    }
    return json.dumps(result, indent=2)


@mcp.tool()
def houdini_transform_set(
    node_path: str,
    tx: Optional[float] = None,
    ty: Optional[float] = None,
    tz: Optional[float] = None,
    rx: Optional[float] = None,
    ry: Optional[float] = None,
    rz: Optional[float] = None,
    sx: Optional[float] = None,
    sy: Optional[float] = None,
    sz: Optional[float] = None,
) -> str:
    """Set transform parameters on an OBJ node. Only provided values are changed.

    Args:
        node_path: OBJ node path.
        tx: Translate X.
        ty: Translate Y.
        tz: Translate Z.
        rx: Rotate X (degrees).
        ry: Rotate Y (degrees).
        rz: Rotate Z (degrees).
        sx: Scale X.
        sy: Scale Y.
        sz: Scale Z.
    """
    hou = _check()
    node = hou.node(node_path)
    if node is None:
        return f"Node not found: {node_path}"

    changed = []
    for name, val in [
        ("tx", tx), ("ty", ty), ("tz", tz),
        ("rx", rx), ("ry", ry), ("rz", rz),
        ("sx", sx), ("sy", sy), ("sz", sz),
    ]:
        if val is not None:
            node.parm(name).set(val)
            changed.append(f"{name}={val}")

    return f"Transform on {node_path}: {', '.join(changed)}" if changed else "No values changed."


# ===========================================================================
# EXECUTE — ESCAPE HATCH
# ===========================================================================


@mcp.tool()
def houdini_execute(code: str) -> str:
    """Execute arbitrary Python code inside Houdini's Python environment.

    The code has full access to the `hou` module. To return data,
    assign it to a variable named `result`.

    Examples:
        "result = [n.path() for n in hou.node('/obj').allSubChildren()]"
        "hou.node('/obj/geo1').parm('tx').set(5)"
        "result = hou.nodeTypeCategories().keys()"

    Args:
        code: Python code to execute.
    """
    _check()
    try:
        # Clear previous result
        try:
            _conn.execute("result = None")
        except Exception:
            pass

        _conn.execute(code)

        # Try to retrieve result
        try:
            raw = _conn.eval("result")
            if raw is None:
                return "Executed successfully (result is None)."
            local = _obtain(raw)
            try:
                return json.dumps(local, indent=2, default=str)
            except (TypeError, ValueError):
                return str(local)
        except Exception:
            return "Executed successfully."
    except Exception as e:
        return f"Execution error: {e}"


@mcp.tool()
def houdini_hscript(command: str) -> str:
    """Run an HScript command in Houdini.

    Args:
        command: HScript command (e.g. "opls /obj", "opparm /obj/geo1/box1 sizex 2").
    """
    hou = _check()
    output = hou.hscript(command)
    stdout = str(output[0]) if output[0] else ""
    stderr = str(output[1]) if output[1] else ""
    parts = []
    if stdout:
        parts.append(stdout)
    if stderr:
        parts.append(f"[stderr] {stderr}")
    return "\n".join(parts).strip() or "OK (no output)."


# ===========================================================================
# LOCAL DOCUMENTATION
# ===========================================================================


@mcp.tool()
def houdini_docs_list() -> str:
    """List all available local Houdini Python (HOM) documentation topics.

    Returns doc/ files (detailed references) and index/ files (quick lookups).
    Use houdini_docs_read() to read a specific topic.

    No Houdini connection required.
    """
    if not _DOCS_ROOT.is_dir():
        return f"Documentation not found at: {_DOCS_ROOT}"

    sections = {}
    for subdir in sorted(_DOCS_ROOT.iterdir()):
        if subdir.is_dir():
            files = sorted(subdir.glob("*.md"))
            if files:
                entries = []
                for f in files:
                    # Read first line as title
                    title = f.stem
                    try:
                        first_line = f.read_text(encoding="utf-8").split("\n", 1)[0]
                        if first_line.startswith("# "):
                            title = first_line[2:].strip()
                    except Exception:
                        pass
                    entries.append({"file": f"{subdir.name}/{f.name}", "title": title})
                sections[subdir.name] = entries

    return json.dumps(sections, indent=2, ensure_ascii=False)


@mcp.tool()
def houdini_docs_read(topic: str) -> str:
    """Read a local Houdini Python documentation file.

    No Houdini connection required.

    Args:
        topic: File path relative to docs root, e.g. "doc/05-sop-nodes.md",
               "index/task-recipes.md", "doc/04-geometry.md".
               Use houdini_docs_list() to see available topics.
    """
    path = _DOCS_ROOT / topic
    if not path.is_file():
        available = houdini_docs_list()
        return f"Topic not found: {topic}\n\nAvailable topics:\n{available}"

    try:
        content = path.read_text(encoding="utf-8")
        # Truncate very large files to stay within reasonable limits
        if len(content) > 50000:
            content = content[:50000] + "\n\n... (truncated, file too large)"
        return content
    except Exception as e:
        return f"Error reading {topic}: {e}"


@mcp.tool()
def houdini_docs_search(query: str) -> str:
    """Search local Houdini Python docs for a keyword or phrase.

    Searches all doc and index files, returns matching lines with context.
    No Houdini connection required.

    Args:
        query: Search term (case-insensitive). E.g. "polyextrude", "hou.Geometry",
               "principledshader", "vellum", "hou.Selection".
    """
    if not _DOCS_ROOT.is_dir():
        return f"Documentation not found at: {_DOCS_ROOT}"

    query_lower = query.lower()
    results = []

    for md_file in sorted(_DOCS_ROOT.rglob("*.md")):
        rel = md_file.relative_to(_DOCS_ROOT)
        try:
            lines = md_file.read_text(encoding="utf-8").splitlines()
        except Exception:
            continue

        matches = []
        for i, line in enumerate(lines):
            if query_lower in line.lower():
                # Include surrounding context (1 line before, 1 after)
                start = max(0, i - 1)
                end = min(len(lines), i + 2)
                context = "\n".join(f"  {lines[j]}" for j in range(start, end))
                matches.append({"line": i + 1, "context": context})

                if len(matches) >= 5:  # Max 5 matches per file
                    break

        if matches:
            results.append({"file": str(rel), "matches": matches})

        if len(results) >= 10:  # Max 10 files
            break

    if not results:
        return f"No results for '{query}' in local Houdini docs."

    return json.dumps(results, indent=2, ensure_ascii=False)


# ===========================================================================
# MAIN
# ===========================================================================


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
