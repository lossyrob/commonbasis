"""Project only the fields used to assess the operator reference update."""
from pathlib import Path
import json
import yaml


def cases(path):
    documents = [row for row in yaml.safe_load_all(path.read_text()) if row]
    spec, = [row["spec"] for row in documents if row["kind"] == "Cluster"]
    bootstrap = spec.get("bootstrap") or {}
    recovery = bootstrap.get("recovery") or {}
    sources = spec.get("externalClusters") or []
    return dict(
        profile=path.stem[6:],
        native_backup=(spec.get("backup") or {}).get("barmanObjectStore") is not None,
        native_external=any(item.get("barmanObjectStore") is not None for item in sources),
        named_backup=bool((recovery.get("backup") or {}).get("name")),
        recovery_source_validator=bool(recovery.get("source")),
        streaming_source="pg_basebackup" in bootstrap,
        automatic_monitors=[item["kind"] for item in documents
                            if (item.get("spec", {}).get("monitoring") or {}).get("enablePodMonitor")],
    )


if __name__=="__main__":
    for path in sorted(Path("renders").glob("0.5.0-*.txt")):
        print(json.dumps(cases(path)))
