import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.dataformat.yaml.YAMLMapper;
import io.strimzi.api.kafka.model.kafka.Kafka;
import io.strimzi.api.kafka.model.nodepool.KafkaNodePool;
import io.strimzi.operator.cluster.model.*;
import io.strimzi.operator.cluster.model.nodepools.NodePoolUtils;
import io.strimzi.operator.common.Reconciliation;
import io.fabric8.kubernetes.api.model.EnvVar;
import java.util.*;
import java.io.File;
import java.util.stream.Collectors;

public class Claims {
    static final Reconciliation RECON = Reconciliation.DUMMY_RECONCILIATION;
    static final SharedEnvironmentProvider ENV = new SharedEnvironmentProvider() {
        public List<String> names() { return List.of(); }
        public Collection<EnvVar> variables() { return List.of(); }
        public String value(String name) { return null; }
    };
    static final ObjectMapper MAPPER = new YAMLMapper();
    static final KafkaVersion.Lookup VERSIONS = new KafkaVersion.Lookup(Map.of("3.9.0","local/image","3.9.1","local/second"),Map.of(),Map.of(),Map.of());

    static void report(String profile, String mode, Kafka cr, List<KafkaNodePool> pools, Kafka old) {
        cr.getMetadata().setNamespace("example");
        if (pools!=null) for (var pool:pools) pool.getMetadata().setNamespace("example");
        var version=VERSIONS.supportedVersion(cr.getSpec().getKafka().getVersion());
        var change=new KafkaVersionChange(version,version,version.protocolVersion(),null,null);
        String name=old.getMetadata().getName()+"-kafka";
        List<String> pods=List.of(name+"-0", name+"-1", name+"-2");
        var poolModels=NodePoolUtils.createKafkaPools(RECON,cr,pools,
                Map.of(name,old.getSpec().getKafka().getStorage()),Map.of(name,pods),change,false,ENV);
        KafkaCluster result=KafkaCluster.fromCrd(RECON,cr,poolModels,VERSIONS,change,KafkaMetadataConfigurationState.ZK,null,ENV);
        var claims=result.generatePersistentVolumeClaims();
        var targets=claims.stream().map(p -> p.getMetadata().getName()+"="+p.getSpec().getResources().getRequests().get("storage")).sorted().collect(Collectors.joining(","));
        System.out.printf("CLAIMS|%s|%s|%s%n",profile,mode,targets);
    }

    public static void main(String[] args) throws Exception {
        for (String profile : new String[]{"kafka-persistent","kafka-jbod"}) {
            var old=MAPPER.readValue(new File(args[0]+"/examples/kafka/"+profile+".yaml"),Kafka.class);
            report(profile,"original",old,null,old);
            String prefix="/check/legacy/"+profile+"/";
            for (String mode : List.of("proposed","renamed")) {
                var cr=MAPPER.readValue(new File(prefix+"02-kafka.yaml"),Kafka.class);
                var pool=MAPPER.readValue(new File(prefix+"01-pool.yaml"),KafkaNodePool.class);
                if (mode.equals("renamed")) pool.getMetadata().setName("broker");
                report(profile,mode,cr,List.of(pool),old);
            }
        }
    }
}
