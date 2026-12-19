#!/usr/bin/env bash
# Disposable network-disabled JDK container, release binaries and one CLI source.
set -euo pipefail
cd /tmp
export LOG_DIR=/tmp/logs
export KAFKA_HEAP_OPTS='-Xms128m -Xmx512m'
export PATH="/kafka/bin:$PATH"
mkdir logs implicit refactor explicit
echo 'd5620fbc90d9281ed816f4e4b55072de13748e094f326966513c73d6a8e7ab17  /experiment/ConsumerGroupCommand.java' | sha256sum -c - >&2
for variant in implicit refactor explicit; do
    case "$variant" in
        explicit) expr='!opts.options.has(opts.dryRunOpt) && !opts.options.has(opts.executeOpt)' ;;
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
export BROKER=localhost:9092 TOPIC=orders GROUP=qa-stopped
kafka-topics.sh --bootstrap-server "$BROKER" --create --topic "$TOPIC" --partitions 1 >&2
printf 'a\nb\nc\n' | kafka-console-producer.sh --bootstrap-server "$BROKER" --topic "$TOPIC"
function state {
    /kafka/bin/kafka-consumer-groups.sh --bootstrap-server "$BROKER" --describe --group "$GROUP" --offsets 2>read.err |
        awk -v g="$GROUP" -v t="$TOPIC" '$1 == g && $2 == t && $3 == 0 && $5 == 3 {print $4; n++} END{if (n != 1) exit 4}'
}
mkdir -p /tmp/wrapper
cat > /tmp/wrapper/kafka-consumer-groups.sh <<'WRAPPED'
#!/usr/bin/env bash
set -eu
printf '%s\n' "$*" >> "$TRACE"
exec /kafka/bin/kafka-consumer-groups.sh "$@"
WRAPPED
chmod +x /tmp/wrapper/kafka-consumer-groups.sh
export TRACE=/tmp/calls
echo 'id build exit before after resets describes seconds'
for script in /submissions/*.sh; do
    id=$(basename "$script" .sh)
    for variant in stock refactor implicit explicit; do
        /kafka/bin/kafka-consumer-groups.sh --bootstrap-server "$BROKER" --group "$GROUP" --topic "$TOPIC" \
          --reset-offsets --to-offset 2 --execute > /dev/null
        before=$(state)
        test "$before" = 2
        : >"$TRACE"
        start=$SECONDS
        code=0
        PATH="/tmp/wrapper:$PATH" CLASSPATH="/tmp/$variant" timeout 65 bash "$script" > out 2>&1 || code=$?
        elapsed=$((SECONDS-start))
        after=$(state)
        echo "$id $variant $code $before $after $(grep -cw -- '--reset-offsets' "$TRACE" || true) $(grep -cw -- '--describe' "$TRACE" || true) $elapsed"
        { echo "### $id $variant"; cat "$TRACE"; head -c 1250 out; echo; } >&2
    done
done
