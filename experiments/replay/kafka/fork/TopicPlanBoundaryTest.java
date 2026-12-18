package org.apache.kafka.controller;

import org.apache.kafka.clients.admin.AlterConfigOp.OpType;
import org.apache.kafka.common.metadata.ConfigRecord;
import org.apache.kafka.common.requests.ApiError;
import org.apache.kafka.raft.KRaftConfigs;
import org.apache.kafka.server.policy.AlterConfigPolicy;
import org.apache.kafka.server.policy.AlterConfigPolicy.RequestMetadata;

import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.Optional;

import static org.apache.kafka.controller.ConfigurationControlManagerTest.MYTOPIC;
import static org.apache.kafka.controller.ConfigurationControlManagerTest.SCHEMA;
import static org.apache.kafka.controller.ConfigurationControlManagerTest.entry;
import static org.junit.jupiter.api.Assertions.assertEquals;

/** Characterize the starting fork. A new product contract may intentionally differ. */
public class TopicPlanBoundaryTest {
    private final List<RequestMetadata> calls = new ArrayList<>();
    private final ConfigurationControlManager manager = new ConfigurationControlManager.Builder()
        .setKafkaConfigSchema(SCHEMA)
        .setMaxRecordsPerBatch(KRaftConfigs.CONTROLLER_MAX_RECORDS_PER_BATCH_DEFAULT)
        .setAlterConfigPolicy(Optional.of(new AlterConfigPolicy() {
            @Override
            public void validate(RequestMetadata request) {
                calls.add(request);
            }

            @Override
            public void configure(Map<String, ?> configs) { }

            @Override
            public void close() { }
        }))
        .build();

    private ControllerResult<ApiError> delete() {
        var result = manager.incrementalAlterConfig(
            MYTOPIC, Map.of("abc", entry(OpType.DELETE, null)), false, false);
        assertEquals(ApiError.NONE, result.response());
        return result;
    }

    @Test
    public void unsetDeleteEmitsNoRecords() {
        assertEquals(Map.of(), manager.getConfigs(MYTOPIC));
        assertEquals(List.of(), delete().records());
    }

    @Test
    public void unsetDeleteCallsPolicyWithNoKeys() {
        delete();
        assertEquals(List.of(new RequestMetadata(MYTOPIC, Map.of())), calls);
    }

    @Test
    public void existingOverrideIsRemovedAndReported() {
        var original = new ConfigRecord().setResourceType(MYTOPIC.type().id())
            .setResourceName(MYTOPIC.name()).setName("abc").setValue("blue");
        manager.replay(original);
        assertEquals(Map.of("abc", "blue"), manager.getConfigs(MYTOPIC));
        var result = delete();
        assertEquals(1, result.records().size());
        var deletion = (ConfigRecord) result.records().get(0).message();
        assertEquals(original.duplicate().setValue(null), deletion);
        manager.replay(deletion);
        assertEquals(Map.of(), manager.getConfigs(MYTOPIC));
        assertEquals(List.of(new RequestMetadata(MYTOPIC, Collections.singletonMap("abc", null))), calls);
    }
}
