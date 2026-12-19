#!/usr/bin/env bash
# Run inside a disposable, network-disabled JDK 17 container per README.md.
set -euo pipefail
cd /tmp
export LOG_DIR=/tmp/logs
export KAFKA_HEAP_OPTS="-Xms256m -Xmx512m"
mkdir -p logs
echo '3724b4079cae960b06e5730af97134296bc9e0dfe02f4ffa9e440ea26f883d8c  /src/ConsumerGroupCommand.java' | sha256sum -c - >&2
libs='/kafka/libs/*'
javac -cp "$libs" -d . /src/Probe.java
for variant in A B C; do
    mkdir "$variant"
    case "$variant" in
        A) edit='673c\                        return;' ;;
        B) edit='690c\                if (opts.options.has(opts.executeOpt) \&\& !opts.options.has(opts.dryRunOpt)) {' ;;
        C) edit='689c\                boolean dryRun = opts.options.has(opts.dryRunOpt);' ;;
    esac
    sed "$edit" /src/ConsumerGroupCommand.java > "$variant/ConsumerGroupCommand.java"
    javac -cp "$libs" -d "$variant" "$variant/ConsumerGroupCommand.java"
done
config=/kafka/config/server.properties
/kafka/bin/kafka-storage.sh format --standalone -t "$(/kafka/bin/kafka-storage.sh random-uuid)" -c "$config" >&2
/kafka/bin/kafka-server-start.sh "$config" > /tmp/broker.log 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
for i in $(seq 1 90); do
    grep -q 'Kafka Server started' /tmp/broker.log && break
    kill -0 "$pid" 2>/dev/null || break
    sleep 1
done
grep -q 'Kafka Server started' /tmp/broker.log || { tail -50 /tmp/broker.log >&2; exit 1; }
echo "variant job step rows fresh0 old0 old1 exactRows verdict"
for variant in stock A B C; do
    timeout 160 java -cp "$variant:.:$libs" Probe "$variant"
done
