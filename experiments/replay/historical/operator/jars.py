from layers import get
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json, zipfile, hashlib, re, tarfile

def extract(tag):
    meta=json.loads(Path(tag+"-config.json").read_text())
    image=json.loads(Path(tag+"-image.json").read_text())
    if "COPY tmp/lib/" not in [x for x in meta["history"] if not x.get("empty_layer")][-1]["created_by"]:
        raise ValueError("Unexpected image")
    layer=image["layers"][-1]
    file=tag+"-lib.tgz"
    get(layer["digest"],"blobs",file,80_000_000,accept="*/*")
    dest=Path("jars")/tag
    dest.mkdir(parents=True,exist_ok=True)
    sizes={}
    with tarfile.open(file,'r:gz') as source:
        if sum(x.size for x in source.getmembers())>220_000_000:raise ValueError("Too large")
        for member in source.getmembers():
            if not member.isfile() or not re.fullmatch(r"opt/strimzi/lib/[A-Za-z0-9_.+\-]+[.]jar",member.name):
                if member.isfile(): print("omitted",member.name)
                continue
            name=Path(member.name).name
            data=source.extractfile(member).read()
            sizes[name]=hashlib.sha256(data).hexdigest()
            (dest/name).write_bytes(data)
    print(tag,meta.get("created"),meta["config"].get("Labels",{}).get("vcs-ref"),len(sizes),[x for x in sizes if "cluster-operator" in x])
    Path(tag+"-jars.json").write_text(json.dumps(sizes,indent=2)+"\n")

if __name__=="__main__":
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(extract,["0.45.0","0.45.1","0.46.1"]))
