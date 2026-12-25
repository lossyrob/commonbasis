"""Snapshot-specific witness. Python 3.9+. Parse only. No imports from source trees.
Pass the stable, candidate and Jupytext export directories, in that order.
Assume an authorized GET /api/contents/readme.txt, an ordinary readable UTF-8
file, working extension initialization when enabled, and no later overrides.
This checks Python argument binding and model shape, not HTTP execution.
"""
import ast
import inspect
import json
from pathlib import Path
import sys

if not __debug__:
    raise SystemExit("Run with assertions enabled")

stable, candidate, client = map(Path, sys.argv[1:])
sizes = {}

def read(path):
    data = path.read_bytes()
    sizes[path] = len(data)
    return data.decode("utf8")

def member(tree, name):
    result, = [node for node in tree.body if getattr(node, "name", None) == name]
    return result

def signature(method):
    a = method.args
    assert not (a.posonlyargs or a.vararg or a.kwonlyargs or a.kwarg)
    assert a.args[0].arg == "self" and not method.decorator_list
    defaults = [inspect.Parameter.empty] * (len(a.args) - len(a.defaults))
    defaults.extend(map(ast.literal_eval, a.defaults))
    return inspect.Signature(inspect.Parameter(arg.arg, inspect.Parameter.POSITIONAL_OR_KEYWORD,
                             default=value) for arg, value in zip(a.args[1:], defaults[1:]))

def field(function, name):
    value, = [n.value for n in function.body if isinstance(n, ast.Assign)
              and ast.unparse(n.targets[0]) == name]
    return ast.literal_eval(value)

def get_contract(root):
    contents = root / "jupyter_server/services/contents"
    h = ast.parse(read(contents / "handlers.py"))
    query = member(member(h, "ContentsHandler"), "get")
    calls = [n for n in ast.walk(query) if isinstance(n, ast.Call)]
    call, = [n for n in calls if ast.unparse(n.func) == "self.contents_manager.get"]
    assert not call.args and all(ast.unparse(k.value) == k.arg for k in call.keywords)
    defaults = {ast.literal_eval(n.args[0]):ast.literal_eval(n.keywords[0].value) for n in calls
                if ast.unparse(n.func) == "self.get_query_argument"}
    assert defaults.pop("content") == "1"
    kwargs = dict(path="readme.txt", type=None, format=None, content=1)
    if root == candidate:
        assert defaults.pop("md5") == "0"
        assert "md5 = int(md5_str or '')" in ast.unparse(query)
        kwargs["md5"] = 0
    assert defaults == dict(type=None, format=None)
    assert {k.arg for k in call.keywords} == set(kwargs)
    validate = member(h, "validate_model")
    if root == candidate:
        assert "validate_model(model, expect_content=content, expect_md5=md5)" in ast.unparse(query)
        assert "missing = required_keys - set(model.keys())" in ast.unparse(validate)
        assert "raise web.HTTPError(500," in ast.unparse(validate)
        assert "_validate_in_or_not(expect_md5, model, md5_keys)" in ast.unparse(validate)
        assert field(validate, "md5_keys") == ["md5"]
    required = field(validate, "required_keys")
    return kwargs, required

old_call, old_keys = get_contract(stable)
new_call, new_keys = get_contract(candidate)
assert len(old_keys) == 9 and new_keys == old_keys | {"md5"}
server = candidate / "jupyter_server"
contents = server / "services/contents"
assert "default_value=AsyncLargeFileManager" in read(server / "serverapp.py")
config = read(client / "jupyter-config/jupyter_server_config.d/jupytext.json")
assert json.loads(config)["ServerApp"]["jpserver_extensions"]["jupytext"]
entry = read(client / "jupytext/__init__.py")
for fragment in ('if "async" in base_class.__name__.lower()', 'base_class = LargeFileManager',
                 'app.contents_manager_class = build_jupytext_contents_manager_class(base_class)',
                 'app.web_app.settings["contents_manager"] = app.contents_manager'):
    assert fragment in entry
assert 'self.settings["contents_manager"]' in read(server / "base/handlers.py")
client_tree = ast.parse(read(client / "jupytext/contentsmanager.py"))
wrapper = member(member(client_tree, "build_jupytext_contents_manager_class"), "JupytextContentsManager")
custom = signature(member(wrapper, "get"))
large = member(ast.parse(read(contents / "largefilemanager.py")), "AsyncLargeFileManager")
assert ast.unparse(large.bases[0]) == "AsyncFileContentsManager"
assert not any(getattr(n, "name", None) == "get" for n in large.body)
fm = ast.parse(read(contents / "filemanager.py"))
direct = member(fm, "AsyncFileContentsManager")
builtin = signature(member(direct, "get"))
base_model = member(member(fm, "FileContentsManager"), "_base_model")
base_fields = {ast.literal_eval(n.targets[0].slice) for n in base_model.body
               if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Subscript)}
assert field(base_model, "model['md5']") is None
assert "self._file_model(path, content=content, format=format, md5=md5)" in ast.unparse(member(direct, "get"))
file_model = ast.unparse(member(direct, "_file_model"))
for fragment in ("model = self._base_model(path)", "model['type'] = 'file'",
                 "model.update(content=content, format=format)", "if md5:"):
    assert fragment in file_model
assert new_keys <= base_fields | {"type"}
assert 'return bcontent.decode("utf8"), "text"' in read(contents / "fileio.py")
managers = ast.parse(read(contents / "manager.py"))
interface = signature(member(member(managers, "AsyncContentsManager"), "get"))
assert str(interface) == "(path, content=True, type=None, format=None)"
interface.bind(**old_call)
assert new_call.keys() - interface.parameters.keys() == {"md5"}
print("Candidate async base declaration also lacks the new argument", interface)
custom.bind(**old_call)
print("Stable call binds Jupytext", custom)
try:
    custom.bind(**new_call)
except TypeError as e:
    assert "md5" in str(e)
    print("Candidate call fails before Jupytext body", e)
else:
    raise AssertionError("Expected an unsupported argument")
builtin.bind(**new_call)
print("Built-in async control binds", builtin, "and file model covers required keys with md5=None")
custom.bind(**{k:v for k,v in new_call.items() if k != "md5"})
print("Omitting the keyword restores binding. Separate nine-key model still lacks", new_keys - old_keys)
print("Unique input files", len(sizes), "bytes", sum(sizes.values()))
