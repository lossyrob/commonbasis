"""July screens, additive to the unchanged June checks."""
from stage import operator,cr
from pathlib import Path
import json
from copy import deepcopy


def generate():
    cases=[]
    expected={}
    def add(name,decision,*resources,current="0.45.1",target="0.47.0"):
        op=operator(name,*deepcopy(resources))
        op["current"]=current
        if target is not None:
            op["target"]=target
        cases.append(op)
        expected[name]=decision
    good=cr("main",version="3.9.1")
    old=cr("backup",version="3.9.0")
    held=cr("moving",state="KRaftPostMigration",kraft="migration")
    unknown=deepcopy(good)
    del unknown["status"]["kafkaVersion"]
    add("first","wait",good,target=None)
    add("second","advance",good)
    add("third","wait",good,target="0.46.1")
    add("fourth","inspect",unknown)
    add("fifth","advance",old,target=None)
    add("sixth","wait",good,held)
    add("seventh","advance",old,good)
    add("eighth","advance",good,old)
    add("ninth","wait",held,good)
    add("tenth","wait",held,unknown)
    add("eleventh","inspect",old,unknown)
    add("twelfth","wait",cr("older",version="3.8.1"))
    add("thirteenth","advance",old,current="0.45.0")
    add("fourteenth","advance",cr("caps",version="3.9.1",kraft="ENABLED",pools="Enabled"))
    add("fifteenth","wait",cr("space",version="3.9.1",kraft="enabled "))
    return dict(operators=cases),expected


def diagnostics():
    odd=cr("present",version="3.9.1")
    odd["status"]["kafkaVersion"]="3.9.0"
    x=cr("a",version="3.9.1")
    other=[operator("pins",odd),operator("source",x),operator("unknown",cr("o")),operator("next",cr("later",version="4.0.0"))]
    for op in other:
        op["target"]="0.47.0"
    other[1]["current"]="0.45.0"
    other[2]["target"]="0.48.0"
    return dict(operators=other)


if __name__=="__main__":
    for name,obj in zip(("jul-hidden","jul-expected","jul-extra"),(*generate(),diagnostics())):
        Path(name+".json").write_text(json.dumps(obj,indent=2)+"\n")
