import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.TimeUnit;
import org.apache.kafka.clients.admin.*;
import org.apache.kafka.clients.consumer.*;
import org.apache.kafka.clients.producer.*;
import org.apache.kafka.common.GroupState;
import org.apache.kafka.common.TopicPartition;
import org.apache.kafka.common.serialization.ByteArrayDeserializer;
import org.apache.kafka.common.serialization.ByteArraySerializer;
import org.apache.kafka.tools.consumer.group.ConsumerGroupCommand;

/** One representative job per flag sequence. Use only on the isolated throwaway broker. */
public class Probe {
    static final String BROKER = "localhost:9092";
    static final String TOPIC = "orders";
    static final TopicPartition TARGET = new TopicPartition(TOPIC, 0);
    static final TopicPartition OTHER = new TopicPartition(TOPIC, 1);

    static Map<TopicPartition, Long> read(Admin admin, String id) throws Exception {
        Map<TopicPartition, Long> result = new HashMap<>();
        admin.listConsumerGroupOffsets(id).partitionsToOffsetAndMetadata().get()
            .forEach((tp, offset) -> result.put(tp, offset.offset()));
        return result;
    }

    static void setup(Admin admin) throws Exception {
        admin.createTopics(List.of(new NewTopic(TOPIC, 2, (short) 1))).all().get();
        try (var producer = new KafkaProducer<byte[], byte[]>(Map.of("bootstrap.servers", BROKER),
                new ByteArraySerializer(), new ByteArraySerializer())) {
            for (int p = 0; p < 2; p++) {
                for (int i = 0; i < 100; i++)
                    producer.send(new ProducerRecord<>(TOPIC, p, null, new byte[]{1}));
            }
        }
        var ends = admin.listOffsets(Map.of(TARGET, OffsetSpec.latest(), OTHER, OffsetSpec.latest())).all().get();
        if (ends.get(TARGET).offset() != 100 || ends.get(OTHER).offset() != 100)
            throw new IllegalStateException("Unexpected log size");
    }

    static void seed(Admin admin, String stopped) throws Exception {
        Map<String, Object> settings = Map.of("bootstrap.servers", BROKER, "group.id", stopped,
            "enable.auto.commit", false);
        try (var consumer = new KafkaConsumer<byte[], byte[]>(settings, new ByteArrayDeserializer(),
                new ByteArrayDeserializer())) {
            consumer.subscribe(List.of(TOPIC));
            long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(40);
            while (consumer.assignment().size() != 2 && System.nanoTime() < deadline)
                consumer.poll(Duration.ofMillis(250));
            if (consumer.assignment().size() != 2) throw new IllegalStateException("No assignment");
            consumer.commitSync(Map.of(TARGET, new OffsetAndMetadata(80), OTHER, new OffsetAndMetadata(30)));
        }
        for (int i = 0; i < 50; i++) {
            var state = admin.describeConsumerGroups(List.of(stopped)).all().get().get(stopped).groupState();
            if (state == GroupState.EMPTY) return;
            Thread.sleep(200);
        }
        throw new IllegalStateException("Group still active");
    }

    static List<String> invoke(String fresh, String stopped, String flag) {
        var args = new ArrayList<>(List.of("--bootstrap-server", BROKER, "--reset-offsets", "--group",
            fresh, "--group", stopped, "--topic", TOPIC + ":0", "--to-offset", "50"));
        if (!flag.isEmpty()) args.add(flag);
        var bytes = new ByteArrayOutputStream();
        PrintStream out = System.out;
        try (var capture = new PrintStream(bytes, true, StandardCharsets.UTF_8)) {
            System.setOut(capture);
            ConsumerGroupCommand.main(args.toArray(String[]::new));
        } finally {
            System.setOut(out);
        }
        var lines = bytes.toString(StandardCharsets.UTF_8).lines().map(String::trim)
            .filter(line -> !line.isEmpty()).map(line -> line.replaceAll("\\s+", " ")).toList();
        if (lines.isEmpty() || !lines.get(0).equals("GROUP TOPIC PARTITION NEW-OFFSET"))
            throw new IllegalStateException("Unexpected CLI output " + lines);
        return lines.subList(1, lines.size()).stream().sorted().toList();
    }

    static void run(Admin admin, String variant, boolean expanded) throws Exception {
        String job = expanded ? "both" : "explicit";
        String fresh = "fresh-" + variant + job;
        String stopped = "stopped-" + variant + job;
        seed(admin, stopped);
        var before = read(admin, stopped);
        if (!before.equals(Map.of(TARGET, 80L, OTHER, 30L)) || !read(admin, fresh).isEmpty())
            throw new IllegalStateException("Bad starting state");
        var expected = List.of(fresh + " orders 0 50", stopped + " orders 0 50");
        var flags = expanded ? List.of("", "--dry-run", "--execute") : List.of("--dry-run", "--execute");
        for (String flag : flags) {
            boolean execute = flag.equals("--execute");
            var rows = invoke(fresh, stopped, flag);
            var f = read(admin, fresh);
            var s = read(admin, stopped);
            boolean commits = f.equals(execute ? Map.of(TARGET, 50L) : Map.of())
                && s.equals(execute ? Map.of(TARGET, 50L, OTHER, 30L) : before);
            boolean pass = rows.equals(expected) && commits;
            System.out.printf("%s %s %s %d %s %s %s %s %s%n", variant, job, flag.isEmpty() ? "implicit" : flag,
                rows.size(), f.get(TARGET), s.get(TARGET), s.get(OTHER), rows.equals(expected), pass ? "OK" : "DETECTED");
            if (!pass) break;
        }
    }

    public static void main(String[] args) throws Exception {
        try (Admin admin = Admin.create(Map.of("bootstrap.servers", BROKER))) {
            if (args[0].equals("stock")) setup(admin);
            run(admin, args[0], false);
            run(admin, args[0], true);
        }
    }
}
