#!/bin/bash
set -euo pipefail
cp=$(find /product/{clients,server-common,metadata,raft,storage,storage/api}/build/libs -name 'kafka-*.jar' ! -name '*test-fixtures*' | sort | paste -sd : -)
api=$(find /cache/org.slf4j/slf4j-api/2.0.17 -name 'slf4j-api-*.jar'| sort | sed -n 1p)
javac -cp "$cp:$api" -d /tmp /probes/Verify.java
java -version
java -cp "/tmp:$cp:$api" org.apache.kafka.controller.Verify standard compact,delete delete,compact compact
