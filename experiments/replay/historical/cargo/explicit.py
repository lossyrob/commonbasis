"""Run isolated paired Cargo probes in the local checkout. No registry required."""
from pathlib import Path
import subprocess
import hashlib
import tempfile
import sys
import json
import os
import time

def measure(binary, package, enabled):
    with tempfile.TemporaryDirectory(dir=".") as home:
        folder=Path(home).resolve()
        env={key:os.environ[key] for key in ("PATH","SDKROOT","RUSTC","TMPDIR") if key in os.environ}
        env.update(CARGO_HOME=str(folder/"home"), CARGO_TARGET_DIR=str(folder/"target"), CARGO_PROFILE_DEV_DEBUG="0")
        options=["--offline","--locked","--manifest-path",f"buildcheck/{package}/Cargo.toml"]
        if package=="artifact":
            options+=["-Z","bindeps"]
        if not enabled:
            options+=["--no-default-features"]
        else:
            options+=["--no-default-features","--features","producer" if package=="artifact" else "use-derive"]
        def ask(command, *extra):
            return subprocess.run([binary,command,*options,*extra],env=env,capture_output=True,text=True,timeout=60)
        graph=ask("build","-Z","unstable-options","--unit-graph")
        result=dict(case=package,enabled=enabled,explicit=True)
        if graph.returncode:
            result["graph_error"]=graph.stderr
        else:
            result["units"]=[u["pkg_id"].split()[0] for u in json.loads(graph.stdout)["units"]]
        if package=="features":
            tree=ask("tree")
            if tree.returncode:
                result["tree_error"]=tree.stderr
            else:
                result["tree_macro"]="host-macro" in tree.stdout
        t=time.monotonic()
        run=ask("run")
        result["time"]=round(time.monotonic()-t,3)
        result["status"]=run.returncode
        result["receipt"]=[s.strip().replace(str(Path.cwd()),".") for s in run.stderr.splitlines() if s.lstrip().startswith(("error","Compiling", "Finished", "thread "))][:8]
        return result


if __name__=="__main__":
    for variant in sys.argv[1:]:
        exe=Path(variant).resolve()
        for case in ("features","artifact"):
            for enabled in (True,):
                row=measure(str(exe),case,enabled)
                row["name"]=exe.name
                row["sha256"]=hashlib.sha256(exe.read_bytes()).hexdigest()
                print(json.dumps(row),flush=True)
