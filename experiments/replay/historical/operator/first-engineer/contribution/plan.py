"""Generate or check the broker node pool plans for the three bundled examples."""

import argparse
from copy import deepcopy
from pathlib import Path
import sys

import yaml


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
EXAMPLES = ROOT / "examples" / "kafka"
OUTPUT = HERE / "manifests"
API_VERSION = "kafka.strimzi.io/v1beta2"
CLUSTER = "my-cluster"
NODE_POOLS = "strimzi.io/node-pools"
LEGACY = {"kafka-persistent": [0], "kafka-jbod": [0, 1]}
ENABLED = "kafka-with-node-pools"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    with path.open(encoding="utf-8") as stream:
        return list(yaml.safe_load_all(stream))


def resource(kind, name):
    return {"apiVersion": API_VERSION, "kind": kind, "metadata": {"name": name}}


def persistent_storage(size):
    return {"type": "persistent-claim", "size": size, "deleteClaim": False}


def jbod(volumes, size):
    return {
        "type": "jbod",
        "volumes": [{"id": volume, **persistent_storage(size)} for volume in volumes],
    }


def pool(name, replicas, storage):
    node_pool = resource("KafkaNodePool", name)
    node_pool["metadata"]["labels"] = {"strimzi.io/cluster": CLUSTER}
    node_pool["spec"] = {
        "replicas": replicas,
        "roles": ["broker"],
        "storage": deepcopy(storage),
    }
    return node_pool


def kafka_sections(kafka, annotations):
    require(kafka["apiVersion"] == API_VERSION and kafka["kind"] == "Kafka",
            "expected a v1beta2 Kafka resource")
    expected_metadata = {"name": CLUSTER}
    if annotations:
        expected_metadata["annotations"] = annotations
    require(kafka["metadata"] == expected_metadata,
            "unexpected Kafka identity, namespace or annotations")
    spec = kafka["spec"]
    require(spec["zookeeper"] == {"replicas": 3, "storage": persistent_storage("100Gi")},
            "expected three persistent ZooKeeper nodes")
    brokers = spec["kafka"]
    require(brokers["version"] == "3.9.0", "expected Kafka 3.9.0")
    return brokers


def plans():
    require((ROOT / "release.version").read_text(encoding="utf-8").strip() == "0.45.0",
            "expected the Strimzi 0.45.0 snapshot")
    result = {}
    for case, volume_ids in LEGACY.items():
        try:
            kafka, = load(EXAMPLES / f"{case}.yaml")
            brokers = kafka_sections(kafka, {})
            require(brokers["replicas"] == 3, "expected three brokers")
            # Comparing serialized structures also distinguishes YAML booleans from integers.
            require(yaml.safe_dump(brokers["storage"]) == yaml.safe_dump(jbod(volume_ids, "100Gi")),
                    "unexpected broker storage, volume IDs or claim policy")

            enabled_kafka = deepcopy(kafka)
            enabled_kafka["metadata"]["annotations"] = {NODE_POOLS: "enabled"}
            result[f"{case}/01-pool.yaml"] = pool("kafka", brokers["replicas"], brokers["storage"])
            result[f"{case}/02-kafka.yaml"] = enabled_kafka
        except (ValueError, KeyError, TypeError) as error:
            raise ValueError(f"{case}: {error}") from error

    try:
        pool_a, pool_b, kafka = load(EXAMPLES / f"{ENABLED}.yaml")
        brokers = kafka_sections(kafka, {NODE_POOLS: "enabled"})
        require("replicas" not in brokers and "storage" not in brokers,
                "expected configuration in the two existing pools")
        require(yaml.safe_dump([pool_a, pool_b]) == yaml.safe_dump([
            pool("pool-a", 3, jbod([0], "100Gi")),
            pool("pool-b", 3, jbod([0], "200Gi")),
        ]), "unexpected pool identities, broker roles, replica counts or storage")
    except (ValueError, KeyError, TypeError) as error:
        raise ValueError(f"{ENABLED}: {error}") from error

    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate saved manifests")
    args = parser.parse_args()
    try:
        proposed = plans()
        for name, manifest in proposed.items():
            path = OUTPUT / name
            if args.write:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(yaml.safe_dump(manifest, sort_keys=False), encoding="utf-8")
            actual = load(path)
            require(yaml.safe_dump(actual) == yaml.safe_dump([manifest]),
                    f"{name}: saved manifest differs from the plan")
        extra = sorted(str(path.relative_to(OUTPUT)) for path in OUTPUT.rglob("*.yaml")
                       if path.relative_to(OUTPUT).as_posix() not in proposed)
        require(not extra, f"unexpected YAML in manifest directory: {', '.join(extra)}")
    except (OSError, ValueError, yaml.YAMLError) as error:
        print(error, file=sys.stderr)
        return 1

    for case in LEGACY:
        print(f"{case}: verified 01-pool.yaml then 02-kafka.yaml")
    print(f"{ENABLED}: already enabled with pool-a and pool-b; no action")
    return 0


if __name__ == "__main__":
    sys.exit(main())
