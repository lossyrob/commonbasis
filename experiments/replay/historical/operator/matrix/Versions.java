import io.strimzi.operator.cluster.model.KafkaVersion;
import java.util.*;

public class Versions {
    public static void main(String[] args) throws Exception {
        var cons = Arrays.stream(KafkaVersion.Lookup.class.getConstructors())
            .filter(c -> Arrays.stream(c.getParameterTypes()).allMatch(t -> t.equals(Map.class)))
            .findFirst().orElseThrow();
        var lookup = (KafkaVersion.Lookup) cons.newInstance(Collections.nCopies(cons.getParameterCount(),Map.of()).toArray());
        for (String version : new String[]{null, "3.8.1", "3.9.0", "3.9.1", "4.0.0"}) {
            try {
                System.out.printf("VERSION|%s|%s%n",version,lookup.supportedVersion(version).version());
            } catch (KafkaVersion.UnsupportedKafkaVersionException ex) {
                System.out.printf("VERSION|%s|unsupported%n",version);
            }
        }
    }
}
