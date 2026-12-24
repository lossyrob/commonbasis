"""Check only the shape of the manager calls and extension signatures."""
import ast
import inspect
import json
from pathlib import Path


def declared(path, name):
    defs = [x for x in ast.walk(ast.parse(path.read_bytes()))
            if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)) and x.name == name]
    func, = defs
    a = func.args
    if a.posonlyargs or a.kwonlyargs or a.vararg or a.kwarg:
        raise ValueError("Unexpected signature")
    param = inspect.Parameter
    return inspect.Signature([
        param(x.arg, param.POSITIONAL_OR_KEYWORD,
              default=None if i >= len(a.args) - len(a.defaults) else param.empty)
        for i, x in enumerate(a.args)
    ])


def calls(source, method, signature):
    out = []
    for x in sorted((x for x in ast.walk(ast.parse(source.read_bytes()))
                     if isinstance(x, ast.Call) and
                     ast.unparse(x.func) == f"self.contents_manager.{method}"),
                    key=lambda c: c.lineno):
        keywords = [k.arg for k in x.keywords]
        try:
            signature.bind(None, *([None] * len(x.args)), **dict.fromkeys(keywords))
            match = True
        except TypeError:
            match = False
        out.append(dict(line=x.lineno, keywords=keywords, args=len(x.args), matches=match))
    return out


if __name__ == "__main__":
    pairs = [("old", "client", "get"), ("fixed", "client", "get"),
             ("save", "client2", "save"), ("base", "client2", "save"),
             ("revised", "client2", "save")]
    records = []
    for server, extension, name in pairs:
        sig = declared(Path(extension) / "src/jupytext/contentsmanager.py", name)
        data = calls(Path(server) / "jupyter_server/services/contents/handlers.py", name, sig)
        records.append(dict(server=server, plugin=extension, method=name,
                            parameters=list(sig.parameters), calls=data))
    print(json.dumps(records, indent=2))
