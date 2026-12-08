#!/usr/bin/env python3
"""
Zero-dependency Project Knowledge Graph generator.
Scans a repository and writes:
  - <root>/.agent/knowledge-graph.json
  - <root>/.agent/KNOWLEDGE_GRAPH.md
Works across TypeScript/JS, Kotlin/Java, Python, and HTML/Config projects.
"""
import json
import os
import re
import sys
from pathlib import Path

IGNORE_DIRS = {
    ".git",
    "node_modules",
    ".expo",
    "dist",
    "build",
    ".gradle",
    ".kotlin",
    "coverage",
    "__pycache__",
    ".next",
    "release",
}

CODE_EXTS = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".kt", ".java", ".py", ".html"}

TS_EXPORT_RE = re.compile(
    r"^\s*export\s+(?:default\s+)?(?:async\s+)?(?:function|const|class|interface|type|enum)\s+([A-Za-z0-9_]+)"
)
KT_SYMBOL_RE = re.compile(
    r"^\s*(?:class|object|interface|fun|AsyncFunction)\s*(?:\(\s*\"([^\"]+)\"|([A-Za-z0-9_]+))"
)
PY_SYMBOL_RE = re.compile(r"^(?:def|class)\s+([A-Za-z0-9_]+)")
IMPORT_RE = re.compile(r"""import\s+.*?\s+from\s+['"]([^'"]+)['"]""")


def classify_role(rel: str) -> str:
    low = rel.lower()
    if low.startswith("tests/") or ".test." in low or ".spec." in low:
        return "Test"
    if "/components/" in low or low.startswith("src/components/"):
        return "Component"
    if "/db/" in low or "sqlite" in low or "repository" in low:
        return "Database"
    if "/services/" in low:
        return "Service"
    if "/stores/" in low:
        return "Store"
    if "/theme/" in low:
        return "Theme"
    if "/app/" in low or "/screens/" in low:
        return "Screen"
    if low.startswith("modules/") or low.endswith(".kt") or low.endswith(".java"):
        return "Native"
    if low.endswith(".html"):
        return "Web"
    if low in {"package.json", "app.json", "tsconfig.json"} or low.endswith("build.gradle"):
        return "Config"
    return "Module"


def extract_symbols_and_imports(path: Path, rel: str):
    symbols = []
    imports = []
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return symbols, imports, 0

    ext = path.suffix.lower()
    for idx, line in enumerate(lines, start=1):
        if ext in {".ts", ".tsx", ".js", ".jsx", ".mjs"}:
            m = TS_EXPORT_RE.match(line)
            if m:
                symbols.append({"name": m.group(1), "line": idx})
            im = IMPORT_RE.search(line)
            if im:
                imports.append(im.group(1))
        elif ext in {".kt", ".java"}:
            m = KT_SYMBOL_RE.match(line)
            if m:
                name = m.group(1) or m.group(2)
                if name:
                    symbols.append({"name": name, "line": idx})
        elif ext == ".py":
            m = PY_SYMBOL_RE.match(line)
            if m:
                symbols.append({"name": m.group(1), "line": idx})

    return symbols[:25], imports, len(lines)


def resolve_import(src_rel: str, imp: str, all_rels: set[str]) -> str | None:
    if imp.startswith("@/"):
        base = "src/" + imp[2:]
    elif imp.startswith("."):
        base = os.path.normpath(os.path.join(os.path.dirname(src_rel), imp)).replace("\\", "/")
    else:
        return None

    candidates = [
        base,
        f"{base}.ts",
        f"{base}.tsx",
        f"{base}.js",
        f"{base}.mjs",
        f"{base}/index.ts",
        f"{base}/index.tsx",
    ]
    for c in candidates:
        if c in all_rels:
            return c
    return None


def build_graph(root: Path):
    nodes = {}
    all_files = []

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS)
        for fname in sorted(filenames):
            p = Path(dirpath) / fname
            rel = p.relative_to(root).as_posix()
            if p.suffix.lower() in CODE_EXTS or rel in {"package.json", "app.json", "tsconfig.json"}:
                all_files.append((p, rel))

    all_rels = {rel for _, rel in all_files}

    for p, rel in all_files:
        symbols, raw_imports, line_count = extract_symbols_and_imports(p, rel)
        nodes[rel] = {
            "role": classify_role(rel),
            "lines": line_count,
            "symbols": symbols,
            "raw_imports": raw_imports,
            "imports": [],
            "imported_by": [],
        }

    for rel, data in nodes.items():
        resolved = []
        for imp in data.pop("raw_imports"):
            target = resolve_import(rel, imp, all_rels)
            if target and target != rel and target not in resolved:
                resolved.append(target)
                nodes[target]["imported_by"].append(rel)
        data["imports"] = resolved

    for data in nodes.values():
        data["imported_by"].sort()

    agent_dir = root / ".agent"
    agent_dir.mkdir(parents=True, exist_ok=True)

    graph = {
        "project": root.name,
        "file_count": len(nodes),
        "nodes": nodes,
    }
    (agent_dir / "knowledge-graph.json").write_text(
        json.dumps(graph, indent=2) + "\n", encoding="utf-8"
    )

    # Render compact KNOWLEDGE_GRAPH.md
    by_role: dict[str, list[tuple[str, dict]]] = {}
    for rel, data in sorted(nodes.items()):
        by_role.setdefault(data["role"], []).append((rel, data))

    md_lines = [
        f"# {root.name} — Project Knowledge Graph",
        "",
        f"Indexed **{len(nodes)}** files. Read this index first to jump directly to the right file & line without scanning the whole repo.",
        "",
    ]

    role_order = ["Screen", "Component", "Database", "Service", "Store", "Native", "Theme", "Web", "Test", "Config", "Module"]
    for role in role_order:
        items = by_role.get(role)
        if not items:
            continue
        md_lines.append(f"## {role}s")
        for rel, data in items:
            syms = ", ".join(f"`{s['name']}` (L{s['line']})" for s in data["symbols"][:8])
            used_by = f" · used by {len(data['imported_by'])}" if data["imported_by"] else ""
            sym_part = f" — {syms}" if syms else ""
            md_lines.append(f"- `{rel}` ({data['lines']}L{used_by}){sym_part}")
        md_lines.append("")

    (agent_dir / "KNOWLEDGE_GRAPH.md").write_text("\n".join(md_lines), encoding="utf-8")
    print(f"Generated Knowledge Graph for {root.name}: {len(nodes)} files -> .agent/KNOWLEDGE_GRAPH.md")


if __name__ == "__main__":
    target = Path(sys.argv[1] if len(sys.argv) > 1 else os.getcwd()).resolve()
    build_graph(target)
