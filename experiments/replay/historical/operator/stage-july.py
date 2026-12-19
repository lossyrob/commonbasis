from pathlib import Path
import json
import shutil
import sys
from stage import sample, operator, cr


def revised():
    data=sample()
    for i in (0,2):
        data["operators"][i]["target"]="0.47.0"
    more=operator("north",cr("wind",version="3.9.1"))
    more["target"]="0.46.1"
    data["operators"].append(more)
    return data


def main(where):
    d=Path("july")/where
    shutil.copytree("june/Strand",d)
    (d/"task.md").rename(d/"june.md")
    for name in ["schedule", "resume"]:
        shutil.copytree(name+"/contribution", d/"incoming"/name/"contribution")
        shutil.copyfile(name+".md",d/"incoming"/name/"task.md")
    shutil.copytree("0.47.0/strimzi-kafka-operator",d/"releases/0.47.0")
    (d/"contribution").mkdir()
    shutil.copyfile("july.md", d/"task.md")
    (d/"july.json").write_text(json.dumps(revised(),indent=2)+"\n")


if __name__=="__main__":
    main(sys.argv[1])
