"""Inspect the public image manifest, select only the application library layer."""
import hashlib, json, re, subprocess, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
BASE="https://quay.io/v2/strimzi/operator/"
def get(digest,kind,output,limit=2_000_000,accept="application/vnd.docker.distribution.manifest.v2+json"):
    if not re.fullmatch("sha256:[a-f0-9]{64}",digest):raise ValueError(digest)
    dest=Path(output)
    if not dest.exists():
        subprocess.run(["curl","-qfsSL","--max-filesize",str(limit),"--retry","2","--max-time","110",
                        "--proto","=https","-H","Accept: "+accept,BASE+kind+"/"+digest,"-o",str(dest)+".partial"],check=True)
        Path(str(dest)+".partial").rename(dest)
    if hashlib.sha256(dest.read_bytes()).hexdigest()!=digest[7:]:
        raise ValueError(output)

def process(tag):
    info=json.loads(Path("quay-"+tag+".json").read_text())
    platform=next(x for x in info["manifests"] if x["platform"]["architecture"]=="arm64" and x["platform"]["os"]=="linux")
    name=tag+"-image.json"
    get(platform["digest"],"manifests",name)
    img=json.loads(Path(name).read_text())
    meta=tag+"-config.json"
    get(img["config"]["digest"],"blobs",meta,accept="*/*")
    config=json.loads(Path(meta).read_text())
    history=[h.get("created_by","") for h in config["history"] if not h.get("empty_layer")]
    print(tag, len(history),len(img["layers"]))
    for i,(layer,description) in enumerate(zip(img["layers"],history)):
        print(i,layer["size"],description[:95])
if __name__=="__main__":
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(process,sys.argv[1:]))
