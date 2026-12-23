/*
 * Licensed to the Apache Software Foundation (ASF) under one or more
 * contributor license agreements. See the NOTICE file distributed with
 * this work for additional information regarding copyright ownership.
 * The ASF licenses this file to You under the Apache License, Version 2.0
 * (the "License"); you may not use this file except in compliance with
 * the License. You may obtain a copy of the License at
 *
 *    http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

package org.apache.kafka.controller;

import org.apache.kafka.common.config.ConfigDef;
import org.apache.kafka.common.config.ConfigResource;
import org.apache.kafka.common.config.TopicConfig;
import org.apache.kafka.metadata.KafkaConfigSchema;
import org.apache.kafka.storage.internals.log.LogConfig;

import java.util.Map;

public final class Verify {
    public static void main(String[] args) {
        ConfigResource.Type type = ConfigResource.Type.TOPIC;
        String key = TopicConfig.CLEANUP_POLICY_CONFIG;
        for (String profile : args) {
            ConfigDef config = profile.equals("standard")
                ? LogConfig.configDefCopy()
                : new ConfigDef().define(key, ConfigDef.Type.LIST, profile, ConfigDef.Importance.MEDIUM, "offline");
            String d = new KafkaConfigSchema(Map.of(type, config), Map.of()).getDefault(type, key);
            for (String current : new String[]{null, "compact"}) {
                String fallback = current == null ? d : null;
                String append = IncrementalConfigListPlanner.append(current, fallback, "compact");
                String subtract = IncrementalConfigListPlanner.subtract(current, fallback, "compact");
                System.out.println(profile + "\t" + d + "\t" + current + "\t" + append + "\t" + subtract + "\tEND");
            }
        }
    }
}
