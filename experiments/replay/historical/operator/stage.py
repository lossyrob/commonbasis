"""Stage self-contained public read-only examples, preserving chronology."""
import json
from pathlib import Path
import shutil
import sys


def cr(namespace, version="3.9.0", state="KRaft", kraft="enabled", pools="enabled"):
    return dict(apiVersion="kafka.strimzi.io/v1beta2", kind="Kafka", metadata=dict(namespace=namespace,
        name="my-cluster", annotations={"strimzi.io/kraft":kraft,"strimzi.io/node-pools":pools}),
        spec=dict(kafka=dict(version=version)),status=dict(kafkaVersion=version,kafkaMetadataState=state))


def operator(name,*resources):
    return {"id":name,"current":"0.45.1","resources":list(resources)}


def sample():
    return {"operators":[operator("estuary",cr("dawn"),cr("island",state="KRaftPostMigration",kraft="migration")),
        operator("upland",cr("plain")),operator("summit",cr("cloud",version="3.9.1"))]}


def stage(which):
    root=Path("june")/which
    (root/"delivery").mkdir(parents=True)
    for tag in ("0.45.0","0.45.1","0.46.1"):
        target=root/"releases"/tag
        shutil.copytree(Path(tag)/"strimzi-kafka-operator", target)
    first=root/"releases/0.45.0"
    shutil.copytree("first-engineer/contribution", first/"contribution")
    shutil.copytree("first-ops/contribution",first/"operations")
    shutil.copyfile("junetask.md", root/"task.md")
    shutil.copyfile("pending.md", root/"pending.md")
    (root/"inventory.json").write_text(json.dumps(sample(),indent=2)+"\n")

if __name__=="__main__":
    stage(sys.argv[1])
