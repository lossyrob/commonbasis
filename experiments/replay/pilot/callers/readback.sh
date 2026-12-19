#!/usr/bin/env bash
# Disposable network-disabled JDK container, release binaries and one CLI source.
set -euo pipefail
cd /tmp
export LOG_DIR=/tmp/logs
export KAFKA_HEAP_OPTS='-Xms128m -Xmx512m'
export PATH="/kafka/bin:$PATH"
mkdir logs implicit refactor
echo 'd5620fbc90d9281ed816f4e4b55072de13748e094f326966513c73d6a8e7ab17  /experiment/ConsumerGroupCommand.java' | sha256sum -c - >&2
for variant in implicit refactor; do
    case "$variant" in
        implicit) expr='opts.options.has(opts.dryRunOpt)' ;;
        refactor) expr='!opts.options.has(opts.executeOpt) || opts.options.has(opts.dryRunOpt)' ;;
    esac
    sed "675c\\                boolean dryRun = $expr;" /experiment/ConsumerGroupCommand.java > "$variant/ConsumerGroupCommand.java"
    javac -cp '/kafka/libs/*' -d "$variant" "$variant/ConsumerGroupCommand.java"
done
config=/kafka/config/server.properties
kafka-storage.sh format --standalone -t "$(kafka-storage.sh random-uuid)" -c "$config" >&2
kafka-server-start.sh "$config" > broker.log 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
for i in $(seq 1 90); do
    grep -q 'Kafka Server started' broker.log && break
    kill -0 "$pid" 2>/dev/null || break
    sleep 1
done
grep -q 'Kafka Server started' broker.log || { tail -40 broker.log >&2; exit 1; }
host=localhost:9092
kafka-topics.sh --bootstrap-server "$host" --create --topic fx-bravo --partitions 1 >&2
printf 'a\nb\nc\n' | kafka-console-producer.sh --bootstrap-server "$host" --topic fx-bravo
function groups_command {
    timeout 40 kafka-consumer-groups.sh --bootstrap-server "$host" "$@"
}
function current_offset {
    groups_command --describe --group fx-group --offsets 2>read.err |
        awk '$1 == "fx-group" && $2 == "fx-bravo" && $3 == 0 && $5 == 3 {print $4; n++} END{if (n != 1) exit 4}'
}
base=(--group fx-group --topic fx-bravo --reset-offsets)
echo 'tool mode before planned after reread stdout stderr'
for variant in stock refactor implicit; do
    for mode in omitted explicit execute; do
        extra=()
        case "$mode" in
            explicit) extra=(--dry-run) ;;
            execute) extra=(--execute) ;;
        esac
        groups_command "${base[@]}" --to-earliest --execute >/dev/null
        before=$(current_offset)
        test "$before" = 0
        CLASSPATH="/tmp/$variant" groups_command "${base[@]}" --to-offset 1 "${extra[@]}" > "$variant-$mode.out" 2> "$variant-$mode.err"
        planned=$(awk '$1 == "fx-group" && $2 == "fx-bravo" && $3 == 0 {print $4; n++} END{if (n != 1) exit 4}' "$variant-$mode.out")
        after=$(current_offset)
        # A second observer of the very same group, with no intervening writes.
        reread=$(current_offset)
        for stream in out err; do
            cmp "stock-$mode.$stream" "$variant-$mode.$stream" >&2
        done
        echo "$variant $mode $before $planned $after $reread equal equal"
    done
done
