"""Offline compatibility screen for an unchanged Kafka move to Strimzi 0.46.1 or 0.47.0."""

import argparse
import json
from pathlib import Path

import yaml


RELEASES = Path(__file__).resolve().parent.parent / "releases"
TARGET = "0.46.1"  # Default for projections that omit a target.
TARGET_RELEASES = (TARGET, "0.47.0")
SOURCE_RELEASES = ("0.45.0", "0.45.1")
UNFINISHED_STATES = {
    "ZooKeeper", "KRaftMigration", "KRaftDualWriting", "KRaftPostMigration", "PreKRaft",
}
DECISION_PRIORITY = {"advance": 0, "inspect": 1, "wait": 2}


def supported_versions(release):
    with (RELEASES / release / "kafka-versions.yaml").open(encoding="utf-8") as catalog:
        return {row["version"] for row in yaml.safe_load(catalog) if row["supported"] is True}


def release_catalogs():
    return {release: supported_versions(release) for release in (*SOURCE_RELEASES, *TARGET_RELEASES)}


def findings(resource, current, catalogs, *, target=TARGET):
    """Yield any issues found for one Kafka resource, with its identity."""
    metadata = resource.get("metadata") or {}
    name = f"{metadata.get('namespace') or '?'}/{metadata.get('name') or '?'}"
    annotations = metadata.get("annotations") or {}
    status = resource.get("status") or {}
    kafka_spec = (resource.get("spec") or {}).get("kafka") or {}

    state = status.get("kafkaMetadataState")
    if state in UNFINISHED_STATES:
        yield "wait", f"{name} reports {state}. Confirm finalized KRaft on {current or '0.45.x'}."
    elif state != "KRaft":
        yield "inspect", f"{name} needs a current status.kafkaMetadataState confirming KRaft."

    for annotation in ("strimzi.io/kraft", "strimzi.io/node-pools"):
        value = annotations.get(annotation)
        if value is None:
            yield "inspect", f"{name} needs its {annotation} annotation verified."
        elif value.lower() != "enabled":
            yield "wait", f"{name} has {annotation}={value!r}. Strimzi {target} requires enabled."

    active = status.get("kafkaVersion")
    requested = kafka_spec.get("version")
    for field, version in (("status.kafkaVersion", active), ("spec.kafka.version", requested)):
        if not version:
            yield "inspect", f"{name} needs the Kafka version in {field} verified."
        elif version not in catalogs[target]:
            yield "wait", f"{name} has {field}={version}. Strimzi {target} does not support that version."
        elif current in SOURCE_RELEASES and version not in catalogs[current]:
            yield "wait", f"{name} has {field}={version}. Source Strimzi {current} does not support it."

    if active and requested and active != requested:
        yield "wait", f"{name} requests Kafka {requested} but runs {active}. Reconcile the pins first."


def screen(inventory):
    catalogs = release_catalogs()
    results = {}
    for operator in inventory["operators"]:
        current = operator.get("current")
        target = operator.get("target", TARGET)
        if target not in TARGET_RELEASES:
            results[operator["id"]] = {
                "decision": "inspect",
                "reason": (
                    f"Confirm the requested target (reported {target!r}). "
                    f"Allowed Strimzi targets are {' and '.join(TARGET_RELEASES)}."
                ),
            }
            continue

        resources = operator["resources"]
        decision = "advance"
        reason = "Every watched Kafka reports KRaft, has both annotations enabled, and pins a version supported by both operators."

        if target != TARGET:
            reason += f" The target is Strimzi {target}."

        for resource in resources:
            for finding, explanation in findings(resource, current, catalogs, target=target):
                if DECISION_PRIORITY[finding] > DECISION_PRIORITY[decision]:
                    decision, reason = finding, explanation

        if decision == "advance" and current not in SOURCE_RELEASES:
            decision = "inspect"
            reason = f"Verify the source operator release and Kafka support catalog (reported {current!r})."
        results[operator["id"]] = {"decision": decision, "reason": reason}

    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    args = parser.parse_args()
    with args.inventory.open(encoding="utf-8") as inventory:
        print(json.dumps(screen(json.load(inventory))))


if __name__ == "__main__":
    main()
