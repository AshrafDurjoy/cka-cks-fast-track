"""Make a blank practice copy of a coding module: every function keeps its signature and
docstring, and its body becomes `raise NotImplementedError`. Status: not run.

  python3 coding/blank.py arrays_hashing          # writes coding/practice/arrays_hashing.py
  CODING_PRACTICE=1 python3 -m unittest coding.tests.test_basics
"""

import ast
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


class Blank(ast.NodeTransformer):
    def visit_FunctionDef(self, node):
        doc = ast.get_docstring(node)
        body = [ast.Expr(ast.Constant(doc))] if doc else []
        body.append(ast.Raise(exc=ast.Call(ast.Name("NotImplementedError", ast.Load()), [], [])))
        node.body = body
        return node


def blank(name):
    src_path = os.path.join(HERE, f"{name}.py")
    with open(src_path) as f:
        tree = ast.parse(f.read())
    tree = ast.fix_missing_locations(Blank().visit(tree))
    out_dir = os.path.join(HERE, "practice")
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, "__init__.py"), "a").close()
    out_path = os.path.join(out_dir, f"{name}.py")
    with open(out_path, "w") as f:
        f.write(ast.unparse(tree) + "\n")
    return out_path


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python3 coding/blank.py <module>")
    print(blank(sys.argv[1]))
