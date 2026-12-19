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


def resource_name(resource):
    metadata = resource.get("metadata") or {}
    return f"{metadata.get('namespace') or '?'}/{metadata.get('name') or '?'}"


def follow_up(operator, result, catalogs, target):
    """Add handoff actions to the preflight evidence for a held operator."""
    if target not in preflight.TARGET_RELEASES:
        return [], ["Confirm the target with the requester and rerun the screen."]

    current = operator.get("current")
    details = []
    actions = []
    if current not in preflight.SOURCE_RELEASES:
        actions.append("Confirm the source operator release and its support catalog.")
    if not operator["resources"]:
        actions.append("Confirm the watch scope and capture the missing Kafka resources.")
    for resource in operator["resources"]:
        issues = list(preflight.findings(resource, current, catalogs, target))
        details.extend((severity, reason) for severity, reason in issues
                       if reason != result["reason"])
        if not issues:
            continue

        metadata = resource.get("metadata") or {}
        name = resource_name(resource)
        annotation = (metadata.get("annotations") or {}).get("strimzi.io/kraft")
        mode = (annotation or "").lower()
        status = resource.get("status") or {}
        spec = (resource.get("spec") or {}).get("kafka") or {}
        versions = {version for version in (status.get("kafkaVersion"), spec.get("version"))
                    if version}
        if any(severity == "inspect" for severity, _ in issues):
            actions.append(f"{name} — refresh the projection and verify the fields above.")
        state = status.get("kafkaMetadataState")
        if state == "KRaftPostMigration" and mode == "migration":
            actions.append(
                f"{name} — take the hold, rollback or finalization decision through the "
                "existing service-validation gate on the source operator after confirming the "
                "last migration action. Enabling KRaft "
                "at this gate ends supported ZooKeeper rollback."
            )
        elif state in preflight.UNFINISHED_STATES:
            actions.append(
                f"{name} — verify the last migration action and reconcile progress on the "
                "source operator before choosing the next step. If KRaft has already been "
                "enabled to finalize migration, use forward recovery."
            )

        target_versions = catalogs[target]
        source_versions = catalogs.get(current)
        supported = target_versions if source_versions is None else target_versions & source_versions
        if versions - supported:
            candidate = ""
            if source_versions is not None:
                overlap = ", ".join(sorted(supported)) or "none"
                candidate = f" Shared catalog versions: {overlap}."
            actions.append(
                f"{name} — ask for a separately reviewed Kafka version path.{candidate} "
                "If a downgrade is proposed, verify support, effective metadata and "
                "configuration compatibility, and rehearse the transition before relying on it."
            )
        elif len(versions) > 1:
            actions.append(f"{name} — establish why the requested and running pins differ.")
    if result["decision"] == "wait":
        actions.append("Keep the source operator in place. Use the listed prerequisites for "
                       "the follow-up, then rerun with refreshed evidence.")
    return details, actions


def render(inventory, snapshot, digest):
    operators = inventory["operators"]
    if len({operator["id"] for operator in operators}) != len(operators):
        raise ValueError("The inventory must contain unique operator IDs.")
    results = preflight.screen(inventory)
    targets = [operator.get("target", preflight.TARGET) for operator in operators]
    used_targets = [release for release in preflight.TARGET_RELEASES if release in targets]
    catalogs = {release: preflight.supported_versions(release)
                for release in (*preflight.SOURCE_RELEASES, *used_targets)}
    reviews = []
    handoffs = []
    for operator, target in zip(operators, targets):
        operator_id = operator["id"]
        current = operator.get("current") or "unknown"
        resources = operator["resources"]
        result = results[operator_id]
        decision = result["decision"]
        target_label = f"target {target}"
        if target not in preflight.TARGET_RELEASES:
            target_label = f"unconfirmed requested target {target!r}"
        elif "target" not in operator:
            target_label += " (default)"
        heading = (f"**{operator_id}** (source {current}, {target_label}, "
                   f"{len(resources)} watched Kafka)")
        if decision == "advance" and resources and len(reviews) < REVIEW_SLOTS:
            names = ", ".join(resource_name(resource) for resource in resources)
            reviews.append(f"{heading} — advance to review for {names}. {result['reason']}")
        elif decision == "advance" and resources:
            handoffs.append(
                f"- {heading} — advance / deferred for capacity. {result['reason']}\n"
                "  - Keep in the eligible queue for the next available slot. "
                "Confirm the projection is still current before booking."
            )
        else:
            reason = result["reason"]
            if decision == "advance":
                reason = "The screen returned advance on an empty watched set. No review to book."
            details, actions = follow_up(operator, result, catalogs, target)
            notes = [f"  - Additional {severity}: {text}" for severity, text in details]
            notes.extend(f"  - {action}" for action in actions)
            handoffs.append("\n".join([f"- {heading} — {decision}. {reason}", *notes]))

    remaining = REVIEW_SLOTS - len(reviews)
    return "\n".join([
        "# Strimzi operator reviews by target",
        "",
        f"Snapshot: `{snapshot}` (SHA-256 `{digest}`).",
        "Scope: offline review of an operator move with Kafka versions held fixed.",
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
