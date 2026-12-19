import io.strimzi.api.kafka.model.kafka.*;
import io.strimzi.operator.cluster.operator.assembly.KafkaMetadataStateManager;
import io.strimzi.operator.common.Reconciliation;
import io.fabric8.kubernetes.api.model.ObjectMeta;
import java.util.*;

public class Transitions {
    public static void main(String[] args) {
        for (var state : KafkaMetadataState.values()) {
            for (var desired : new String[]{"enabled","migration","disabled","rollback"}) {
                for (boolean done : new boolean[]{false,true}) {
                    var meta=new ObjectMeta();
                    meta.setName("sample");
                    meta.setAnnotations(new HashMap<>(Map.of("strimzi.io/kraft",desired)));
                    Kafka kafka=new Kafka();
                    kafka.setMetadata(meta);
                    KafkaStatus status=new KafkaStatus();
                    status.setKafkaMetadataState(state);
                    kafka.setStatus(status);
                    var manager=new KafkaMetadataStateManager(Reconciliation.DUMMY_RECONCILIATION,kafka);
                    manager.setMigrationDone(done);
                    try {
                    var config=manager.getMetadataConfigurationState();
                    boolean remove=manager.shouldDestroyZooKeeperNodes();
                    KafkaStatus next=new KafkaStatus();
                    var output=manager.computeNextMetadataState(next);
                    System.out.printf("MOVE|%s|%s|%b|%s|%b|%s%n",state,desired,done,config,remove,output);
                    } catch (IllegalArgumentException ex) {
                        if (!ex.getMessage().startsWith("Invalid internal Kafka metadata state")) throw ex;
                        System.out.printf("MOVE|%s|%s|%b|invalid%n",state,desired,done);
                    }
                }
            }
        }
    }
}
