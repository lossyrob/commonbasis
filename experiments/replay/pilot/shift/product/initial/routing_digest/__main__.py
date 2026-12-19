import argparse
import json
from pathlib import Path

from .board import write_board
from .dispatch import dispatch_summary
from .manifest import load_manifest
from .run_info import run_info


def write_json(path, payload):
    path.write_text(json.dumps(payload) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Publish one terminal's shift digest.")
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    manifest = load_manifest(args.manifest)
    args.output.mkdir(parents=True, exist_ok=True)
    write_board(manifest, args.output / "site-board.csv")
    write_json(args.output / "dispatch.json", dispatch_summary(manifest))
    write_json(args.output / "run-info.json", run_info(manifest))
    write_json(args.output / "volume.json", {"cartons": int(manifest["cartons"].sum().compute())})


if __name__ == "__main__":
    main()
