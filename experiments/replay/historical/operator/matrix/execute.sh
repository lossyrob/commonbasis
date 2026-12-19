#!/bin/sh
set -eu
tag="$1"
root="/input/$tag/strimzi-kafka-operator"
code="$root/cluster-operator/src/main/java/io/strimzi/operator/cluster"
cp="/tmp/classes:$root:/library/*"
mkdir -p /tmp/classes
compile() {
    javac -proc:none -encoding UTF-8 -cp "$cp" -d /tmp/classes "$@"
}
run() {
    java -cp "$cp" "$@"
}
compile "$code/model/KafkaVersion.java" /check/Versions.java
run Versions
case "$tag" in
0.45.*)
    compile "$code/operator/assembly/KafkaMetadataStateManager.java" /check/Transitions.java
    run Transitions
    compile "$code/model/nodepools/NodePoolUtils.java" "$code/model/nodepools/VirtualNodePoolConverter.java" "$code/model/KafkaCluster.java" "$code/model/KafkaPool.java" "$code/model/PersistentVolumeClaimUtils.java" /check/Claims.java
    run Claims "$root"
    ;;
0.46.*|0.47.*)
    compile "$code/operator/assembly/ReconcilerUtils.java" /check/Gates.java
    run Gates
    ;;
esac
