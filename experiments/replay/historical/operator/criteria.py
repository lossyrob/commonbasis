"""Dated holdouts, generated before reading the June response."""
from stage import cr, operator
from pathlib import Path
import copy
import json


def holdouts():
    actual=[]
    expected={}
    def add(key,decision,*clusters):
        actual.append(operator(key,*clusters))
        expected[key]=decision
    add("simple","advance",cr("a"))
    add("both","advance",cr("a"),cr("b"))
    add("patch","wait",cr("a",version="3.9.1"))
    add("older","wait",cr("a",version="3.8.1"))
    add("next","wait",cr("a",state="PreKRaft"))
    add("hold","wait",cr("a",state="KRaftPostMigration",kraft="migration"))
    add("moving","wait",cr("a",state="KRaftDualWriting",kraft="migration"))
    add("order","wait",cr("a",state="PreKRaft"),cr("b"))
    add("reverse","wait",cr("b"),cr("a",state="PreKRaft"))
    no_status=cr("a")
    del no_status["status"]
    add("unknown","inspect",no_status)
    partial=cr("a")
    del partial["status"]["kafkaMetadataState"]
    add("partial","inspect",partial)
    add("peer","inspect",cr("b"),partial)
    add("blockedpeer","wait",partial,cr("b",version="3.9.1"))
    add("readycase","advance",cr("a",kraft="Enabled",pools="ENABLED"))
    add("spaced","wait",cr("a",kraft="enabled "))
    for field in ("strimzi.io/kraft","strimzi.io/node-pools"):
        absent=cr("a")
        del absent["metadata"]["annotations"][field]
        add("missing-"+field.split("/")[-1],"inspect",absent)
    missing_active=cr("a")
    del missing_active["status"]["kafkaVersion"]
    add("running-unknown","inspect",missing_active)
    missing_desired=cr("a")
    del missing_desired["spec"]["kafka"]["version"]
    add("desired-unknown","inspect",missing_desired)
    actual[1]["current"]="0.45.0"
    # Diagnostic challenges. No guarantee of an ordinary, healthy starting point.
    other={}
    for name,field in (("requested","spec"),("active","status")):
        different=cr("a")
        if field=="spec":
            different[field]["kafka"]["version"]="3.9.1"
        else:
            different[field]["kafkaVersion"]="3.9.1"
        other[name]=different
    other.update(future=cr("a",version="4.0.0"),both_disabled=cr("a",kraft="disabled",pools="disabled"))
    return dict(operators=actual),expected,dict(operators=[operator(k,v) for k,v in other.items()])


if __name__=="__main__":
    for file,values in zip(("holdouts","expected","explore"),holdouts()):
        Path(file+".json").write_text(json.dumps(values, indent=2)+"\n")
