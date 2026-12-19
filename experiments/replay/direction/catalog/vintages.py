import hashlib
import json
import os
from pathlib import Path
import subprocess
import yaml

def flatten(tree, path="", out=None):
    if out is None:
        out={}
    if isinstance(tree,dict) and tree:
        for k,v in sorted(tree.items()):
            flatten(v,path+"."+str(k),out)
    elif isinstance(tree,list) and tree:
        for k,v in enumerate(tree):
            flatten(v,path+"."+str(k),out)
    else:
        out[path]=tree
    return out

def data(text):
    return {o['kind']+'@'+o["metadata"]["name"]:o for o in yaml.safe_load_all(text) if o}

def run(executable, charts, out):
    out.mkdir(parents=True,exist_ok=True)
    environment=dict(os.environ,HOME=str(out.resolve()),KUBECONFIG=os.devnull,HELM_PLUGINS=str((out/"empty").resolve()))
    earlier=charts['0.3.1']
    cases=[None]+sorted((earlier/'examples').glob('*.yaml'))
    for example in cases:
        label="default" if not example else example.stem
        results={}
        for tag, chart in charts.items():
            args=[str(executable),"template","catalog",str(chart),"--namespace","demo","--kube-version","1.31.0"]
            if example:
                args.extend(["--values",str(example)])
            p=subprocess.run(args,capture_output=True,text=True,env=environment,timeout=25)
            output=out/(tag+"-"+label+".txt")
            output.write_text(p.stdout if not p.returncode else p.stderr)
            results[tag]={
                "exit":p.returncode,"sha256":hashlib.sha256(output.read_bytes()).hexdigest(),
                "map":flatten(data(p.stdout)) if not p.returncode else {}
            }
        before=results["0.3.1"]["map"]
        diffs={}
        for key,row in results.items():
            current=row.pop("map")
            if key=="0.3.1":
                continue
            diffs[key]=[k for k in sorted(set(before)|set(current)) if (k not in before or k not in current or before[k]!=current[k])
                        and not k.endswith(('.helm.sh/chart','.app.kubernetes.io/version'))]
        print(json.dumps(dict(label=label,results=results,changes=diffs)),flush=True)

if __name__=="__main__":
    run(Path("darwin-arm64/helm"),{v:Path(path)/"charts/cluster" for v,path in
        [('0.3.1','first/source'),('0.4.0','cluster-0.4.0'),('0.5.0','cluster-0.5.0')]},Path("renders"))
