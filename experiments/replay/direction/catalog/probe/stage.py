from pathlib import Path
import json
import yaml

entries=[]
for version,tag in [('0.3.1','v1.26.0'),('0.4.0','v1.28.0'),('0.5.0','v1.28.0')]:
    for kind,field in [('Cluster','externalClusters'), ('ScheduledBackup','method')]:
        directory=Path(tag)/'cloudnative-pg/config/crd/bases'
        crd=yaml.safe_load((directory/('postgresql.cnpg.io_'+kind.lower()+'s.yaml')).read_text())
        spec=next(v for v in crd["spec"]["versions"] if v["name"]=="v1")
        definition=spec["schema"]["openAPIV3Schema"]["properties"]["spec"]
        for path in sorted(Path("renders").glob(version+"-*.txt")):
            if path.read_text().startswith("Error:"):
                continue
            for doc in yaml.safe_load_all(path.read_text()):
                if not doc or doc["kind"]!=kind:
                    continue
                row={"Version":version,"Label":path.stem[6:],"Kind":kind,"Field":field,
                     "Definition":definition,"Input":{k:v for k,v in doc["spec"].items() if k==field}}
                entries.append(row)
Path("probe/inputs.json").write_text(json.dumps(entries)+"\n")
print(len(entries))
