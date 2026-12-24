# -*- coding: utf-8 -*-
"""Compatibility guards for the "runs on old Python" promise.

Two checks, both mechanical:
1. AST scan for syntax that only exists in Python 3 (f-strings, annotations,
   walrus, keyword-only args, ``nonlocal``, ``yield from``, unpacking generalizations).
2. Import scan for stdlib modules / functions that do not exist on Python 2.7
   or on Python 3.0-3.3 (``enum``, ``typing``, ``pathlib``, ``fromisoformat`` ...).
"""
from __future__ import absolute_import, unicode_literals

import ast
import io
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACKAGE = os.path.join(ROOT, "cn_calendar")

# module names that cannot be imported on Python 2.7
PY3_ONLY_MODULES = set(
    [
        "enum",
        "typing",
        "pathlib",
        "asyncio",
        "dataclasses",
        "contextvars",
        "secrets",
        "statistics",
        "ipaddress",
        "concurrent.futures",
    ]
)

# attribute names that only exist on newer interpreters
PY3_ONLY_ATTRS = set(["fromisoformat", "as_integer_ratio", "is_ascii", "removeprefix", "removesuffix"])

# builtin names that only exist on Python 3 (calling them would break py2)
PY3_ONLY_BUILTINS = set(["breakpoint", "exec"])


def _py_files():
    for name in sorted(os.listdir(PACKAGE)):
        if name.endswith(".py"):
            yield os.path.join(PACKAGE, name)


def _parse(path):
    with io.open(path, "r", encoding="utf-8") as handle:
        return ast.parse(handle.read(), filename=path)


class SyntaxCompatibilityTest(unittest.TestCase):
    def test_no_python3_only_syntax(self):
        offenders = []
        for path in _py_files():
            tree = _parse(path)
            for node in ast.walk(tree):
                name = node.__class__.__name__
                # f-strings: JoinedStr (py3.6+ / ast change in 3.12)
                if name in ("JoinedStr", "FormattedValue"):
                    offenders.append((os.path.basename(path), "f-string", getattr(node, "lineno", 0)))
                elif name == "AnnAssign":
                    offenders.append((os.path.basename(path), "variable annotation", node.lineno))
                elif name == "Walrus" or (name == "NamedExpr"):
                    offenders.append((os.path.basename(path), "walrus :=", node.lineno))
                elif name == "Nonlocal":
                    offenders.append((os.path.basename(path), "nonlocal", node.lineno))
                elif name == "YieldFrom":
                    offenders.append((os.path.basename(path), "yield from", node.lineno))
                elif name == "MatMult":
                    offenders.append((os.path.basename(path), "matmul @", node.lineno))
                elif name in ("AsyncFunctionDef", "Await", "AsyncFor", "AsyncWith"):
                    offenders.append((os.path.basename(path), "async syntax", node.lineno))
                elif name == "Starred" and getattr(node, "ctx", None).__class__.__name__ == "Store":
                    offenders.append((os.path.basename(path), "starred assignment", node.lineno))
                elif name == "FunctionDef":
                    args = node.args
                    if getattr(args, "kwonlyargs", None):
                        offenders.append((os.path.basename(path), "keyword-only args", node.lineno))
                    if getattr(args, "posonlyargs", None):
                        offenders.append((os.path.basename(path), "positional-only args", node.lineno))
                    for default in list(getattr(args, "defaults", [])) + list(getattr(args, "kw_defaults", [])):
                        if default.__class__.__name__ == "Constant" and default.value is Ellipsis:
                            offenders.append((os.path.basename(path), "type stub ...", node.lineno))
                elif name == "Call":
                    func = node.func
                    if func.__class__.__name__ == "Name" and func.id == "super" and not node.args:
                        offenders.append((os.path.basename(path), "super() without args", node.lineno))
        self.assertEqual(offenders, [], "py3-only syntax found: {}".format(offenders))

    def test_no_python3_only_stdlib(self):
        offenders = []
        for path in _py_files():
            tree = _parse(path)
            basename = os.path.basename(path)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split(".")[0]
                        if top in PY3_ONLY_MODULES:
                            offenders.append((basename, "import " + alias.name, node.lineno))
                elif isinstance(node, ast.ImportFrom):
                    if node.module and node.module.split(".")[0] in PY3_ONLY_MODULES:
                        offenders.append((basename, "from %s import ..." % node.module, node.lineno))
                    for alias in node.names:
                        if alias.name in PY3_ONLY_ATTRS:
                            offenders.append((basename, "%s.%s" % (node.module, alias.name), node.lineno))
                elif node.__class__.__name__ == "Attribute" and node.attr in PY3_ONLY_ATTRS:
                    offenders.append((basename, "." + node.attr, node.lineno))
                elif node.__class__.__name__ == "Call":
                    func = node.func
                    if func.__class__.__name__ == "Name" and func.id in PY3_ONLY_BUILTINS:
                        offenders.append((basename, func.id + "()", node.lineno))
        self.assertEqual(offenders, [], "py3-only stdlib usage found: {}".format(offenders))

    def test_future_import_present(self):
        """absolute_import + unicode_literals keep py2 semantics aligned with py3."""
        for path in _py_files():
            if os.path.basename(path) == "__main__.py":
                continue  # print_function is what matters there
            tree = _parse(path)
            modules = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.module == "__future__":
                    modules.update(alias.name for alias in node.names)
            self.assertIn("absolute_import", modules, path)
            self.assertIn("unicode_literals", modules, path)

    def test_no_wildcard_or_bare_relative_imports(self):
        for path in _py_files():
            tree = _parse(path)
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom):
                    self.assertNotIn("*", [alias.name for alias in node.names], path)
                    self.assertEqual(node.level, 0, "%s: use absolute imports for py2.7 safety" % path)


class ByteCompileTest(unittest.TestCase):
    def test_package_compiles(self):
        import py_compile
        import tempfile

        for path in _py_files():
            handle, dest = tempfile.mkstemp(suffix=".pyc", dir=os.path.join(ROOT, "_tools"))
            os.close(handle)
            try:
                py_compile.compile(path, cfile=dest, doraise=True)
            finally:
                if os.path.exists(dest):
                    os.remove(dest)


if __name__ == "__main__":
    unittest.main(verbosity=2)
