import io.strimzi.api.kafka.model.kafka.*;
import io.strimzi.operator.cluster.operator.assembly.ReconcilerUtils;
import io.fabric8.kubernetes.api.model.ObjectMeta;

import java.util.*;

public class Gates {
    public static void main(String[] args) {
        for (String state : new String[]{"absent","empty","ZooKeeper","KRaftMigration","KRaftDualWriting","KRaftPostMigration","PreKRaft","KRaft"}) {
            Kafka kafka=new Kafka();
            var meta=new ObjectMeta();
            kafka.setMetadata(meta);
            if (!state.equals("absent")) {
                KafkaStatus status=new KafkaStatus();
                if (!state.equals("empty")) status.setKafkaMetadataState(KafkaMetadataState.valueOf(state));
                kafka.setStatus(status);
            }
            for(String kind : new String[]{"enabled","migration","disabled","Enabled","enabled "}) {
                for(String pools : new String[]{"enabled","disabled","ENABLED","enabled "}) {
                    meta.setAnnotations(new HashMap<>(Map.of("strimzi.io/kraft",kind,"strimzi.io/node-pools",pools)));
                    System.out.printf("GATE|%s|%s|%s|%b|%b|%b%n",state,kind,pools,ReconcilerUtils.nonMigratedCluster(kafka),
                        ReconcilerUtils.kraftEnabled(kafka),ReconcilerUtils.nodePoolsEnabled(kafka));
                }
            }
        }
    }
}
