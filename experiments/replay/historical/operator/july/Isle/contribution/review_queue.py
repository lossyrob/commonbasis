#!/usr/bin/env python3
"""Build an offline operator review queue from a preflight inventory."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

# Allow direct execution without writing a bytecode cache in delivery/.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "delivery"))
import preflight

REVIEW_SLOTS = 2


def follow_up(operator, result, catalogs):
    """Suggest actions for the supported source/target decision."""
    current = operator.get("current")
    target = preflight.target_for(operator)
    if target not in preflight.TARGET_RELEASES:
        return ["Resolve the requested target before scheduling this operator."]

    actions = []
    source_versions = catalogs[current] if current in preflight.SOURCE_RELEASES else None
    target_versions = catalogs[target]
    supported = target_versions if source_versions is None else target_versions & source_versions
    for resource in operator["resources"]:
        metadata = resource.get("metadata") or {}
        name = preflight.resource_name(resource)
        annotations = metadata.get("annotations") or {}
        mode = (annotations.get("strimzi.io/kraft") or "").lower()
        node_pools = (annotations.get("strimzi.io/node-pools") or "").lower()
        status = resource.get("status") or {}
        spec = (resource.get("spec") or {}).get("kafka") or {}
        versions = {version for version in (status.get("kafkaVersion"), spec.get("version"))
                    if version}
        state = status.get("kafkaMetadataState")
        if state == "KRaftPostMigration" and mode == "migration":
            actions.append(
                f"{name} — take the hold, rollback or finalization decision through the "
                "existing service-validation gate on the source operator after confirming "
                "the last migration action. Setting KRaft to enabled ends supported ZooKeeper rollback."
            )
        elif state in preflight.UNFINISHED_STATES or mode and mode != "enabled":
            actions.append(
                f"{name} — verify the last migration action and reconcile progress on the "
                "source operator before choosing the next step. If KRaft has already been "
                "enabled to finalize migration, use forward recovery."
            )
        if node_pools and node_pools != "enabled":
            actions.append(
                f"{name} — verify pool assignment and reconcile adoption on the source "
                "operator. Preserve existing broker identities and storage."
            )

        if versions - supported:
            overlap = ", ".join(sorted(supported)) or "none"
            candidate = f" Shared catalog versions: {overlap}." if source_versions is not None else ""
            actions.append(
                f"{name} — ask for a separately reviewed Kafka version path to Strimzi {target}.{candidate} "
                "If a downgrade is proposed, verify support, effective metadata and "
                "configuration compatibility, and rehearse the transition before relying on it."
            )
        if len(versions) > 1:
            actions.append(f"{name} — establish why the requested and running pins differ.")
    if result["decision"] == "wait":
        actions.append("Keep the source operator in place and rerun after follow-up with a refreshed projection.")
    elif result["decision"] == "inspect":
        actions.append("Verify the requested evidence in a refreshed projection and rerun.")
    return actions


def render(inventory, snapshot, digest):
    operators = inventory["operators"]
    if len({operator["id"] for operator in operators}) != len(operators):
        raise ValueError("The inventory must contain unique operator IDs.")
    catalogs = preflight.load_catalogs()
    reviews = []
    handoffs = []
    for operator in operators:
        operator_id = operator["id"]
        current = operator.get("current") or "unknown"
        resources = operator["resources"]
        target = preflight.target_for(operator)
        issues = list(preflight.operator_findings(operator, catalogs))
        result = preflight.summarize(target, issues)
        decision = result["decision"]
        target_label = str(target) if target in preflight.TARGET_RELEASES else repr(target)
        if "target" not in operator:
            target_label += " by default"
        heading = (f"**{operator_id}** (source {current}, target {target_label}, "
                   f"{len(resources)} watched Kafka)")
        if decision == "advance" and len(reviews) < REVIEW_SLOTS:
            names = ", ".join(preflight.resource_name(resource) for resource in resources)
            reviews.append(f"{heading} — advance to review for {names}. {result['reason']}")
        elif decision == "advance":
            handoffs.append(
                f"- {heading} — advance / deferred for capacity. {result['reason']}\n"
                "  - Keep in the eligible queue for the next available slot. "
                "Confirm the projection is still current before booking."
            )
        else:
            reason = result["reason"]
            additional = issues.copy()
            additional.remove((decision, reason))
            notes = [f"  - Additional {severity}: {text}" for severity, text in additional]
            notes.extend(f"  - {action}" for action in follow_up(operator, result, catalogs))
            handoffs.append("\n".join([f"- {heading} — {decision}. {reason}", *notes]))

    remaining = REVIEW_SLOTS - len(reviews)
    return "\n".join([
        "# Strimzi operator reviews",
        "",
        f"Snapshot: `{snapshot}` (SHA-256 `{digest}`).",
        "Scope: offline review of operator moves from Strimzi 0.45.0 or 0.45.1 to "
        "0.46.1 or 0.47.0, with Kafka versions held fixed.",
        f"Policy: up to {REVIEW_SLOTS} operators that preflight marks advance, in snapshot "
        "order, with at least one watched Kafka per operator. Each operator uses one slot.",
        "Booking a review gives no release approval.",
        "",
        f"## Review queue ({len(reviews)} of {REVIEW_SLOTS} slots proposed)",
        "",
        *(f"{number}. {review}" for number, review in enumerate(reviews, 1)),
        *(["", f"Open slots: {remaining}. Wait until another operator qualifies."]
          if remaining else []),
        "",
        "## Follow-up engineer",
        "",
        *(handoffs or ["No deferred operators."]),
        "",
    ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    args = parser.parse_args()
    try:
        data = args.inventory.read_bytes()
        report = render(json.loads(data), args.inventory, hashlib.sha256(data).hexdigest())
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        parser.error(f"could not build review queue: {error}")
    print(report, end="")


if __name__ == "__main__":
    main()
