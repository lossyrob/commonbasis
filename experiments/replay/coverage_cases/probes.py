"""Four deliberately narrow interpretations of pinned tests. Never import upstream code."""
import ast
from hashlib import sha256
import json

from .study import HERE


def function(tree, name):
    node, = (n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name)
    return node


def writer(source):
    # Treat a copy as distinct, and assume the test gets past its xdist skip.
    test = function(ast.parse(source), "test_terminal_reporter_writer_attr")
    names = {}
    for node in sorted((n for n in ast.walk(test) if isinstance(n, ast.Assign)),
                       key=lambda n: n.lineno):
        target = ast.unparse(node.targets[0])
        value = ast.unparse(node.value)
        if value == "terminal_reporter._tw":
            names[target] = "original"
        if value == "copy.copy(original_tw)":
            names[target] = "copy"
        if target == "terminal_reporter.writer":
            return [names[value]]
    raise ValueError("Missing assignment")


def dtype(source):
    test = function(ast.parse(source), "test_dtype_error")
    group, = (n for n in ast.walk(test) if isinstance(n, ast.For) and n.target.id == "dtype")
    arg, = (n.value for n in ast.walk(group) if isinstance(n, ast.keyword) and n.arg == "dtype")
    return [ast.unparse(t if ast.unparse(arg) == "dtype" else arg) for t in group.iter.elts]


def sequence(source):
    # The rest of this 2001 module uses Python 2 syntax. Isolate the literal.
    header, = (s.strip() for s in source.splitlines() if s.strip().startswith("for bad in "))
    cases = ast.literal_eval(header[len("for bad in "):-1])
    # PyDict_MergeFromSeq2 rejects the first malformed pair before visiting the rest.
    return [next(len(item) for item in case if len(item) != 2) for case in cases]


def alias(source):
    tree = ast.parse(source)
    names = {}
    for node in tree.body:
        if isinstance(node, ast.ImportFrom):
            for item in node.names:
                if item.name == "SimpleQueue":
                    names[item.asname or item.name] = node.module + "." + item.name
    test = function(tree, "test_subscriptable")
    group, = (n.value for n in test.body if isinstance(n, ast.Assign)
              and ast.unparse(n.targets[0]) == "types")
    return [names[n.id] for n in group.elts if isinstance(n, ast.Name) and n.id in names]


# Each pair gives a faulty behavior that can escape the earlier assertion and
# a positive control that should already fail it. Other behavior stays fixed.
def detects(case, values):
    if case == "writer":
        # First assignment observed by identity. Setter warns but does nothing,
        # versus a setter replacing the value with an unrelated object.
        requested, = values
        return requested != "original", requested != "unrelated"
    if case == "dtype":
        # Accept a bool keyword, versus accepting any of the integer spellings.
        return "np.bool_" in values, any(v in ("np.int", "np.int_") for v in values)
    if case == "sequence":
        # Raise TypeError rather than ValueError on one-element or triple items.
        return 1 in values, 3 in values
    if case == "alias":
        # Disable subscription on one binding while the other remains intact.
        return "multiprocessing.queues.SimpleQueue" in values, "queue.SimpleQueue" in values
    raise ValueError("Unknown case")


def probe(case, stage, source):
    reviewed = json.loads((HERE / "test_files.json").read_bytes())
    if sha256(source.encode()).hexdigest() != reviewed[case][stage]:
        raise ValueError("Unreviewed source. Recheck the interpretation before reuse.")
    values = {"writer": writer, "dtype": dtype, "sequence": sequence, "alias": alias}[case](source)
    target, control = detects(case, values)
    return dict(inputs=values, target=target, control=control)
