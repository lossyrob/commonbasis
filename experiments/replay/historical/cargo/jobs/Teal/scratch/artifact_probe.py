"""Compare the supplied Cargo builds on host-only artifact fixtures."""
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

HOST = "aarch64-apple-darwin"
ROOT = Path.cwd()
PROBES = ROOT / "scratch" / "artifact-probe"
ENV = {
    **os.environ,
    "__CARGO_TEST_CHANNEL_OVERRIDE_DO_NOT_USE_THIS": "nightly",
}


def write_file(project, path, content):
    destination = project / path
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(content)


def make_project(name, *, build_dep, target, optional):
    project = PROBES / name
    section = "build-dependencies" if build_dep else "dependencies"
    target_field = f', target = "{target}"' if target else ""
    optional_field = ", optional = true" if optional else ""
    write_file(project, "Cargo.toml", f"""[package]
name = "{name}"
version = "0.1.0"
edition = "2021"

[{section}]
tool = {{ path = "tool", artifact = "bin"{target_field}{optional_field} }}
""")
    write_file(project, "tool/Cargo.toml", """[package]
name = "tool"
version = "0.1.0"
edition = "2021"
""")
    write_file(project, "tool/src/main.rs", "fn main() {}\n")
    guard = '#[cfg(feature = "tool")]\n    ' if optional else ""
    if build_dep:
        write_file(project, "src/lib.rs", "")
        write_file(project, "build.rs", f"""fn main() {{
    {guard}assert!(std::fs::metadata(std::env::var_os("CARGO_BIN_FILE_TOOL").unwrap())
        .unwrap().len() > 0);
}}
""")
    else:
        write_file(project, "src/main.rs", f"""fn main() {{
    {guard}assert!(!include_bytes!(env!("CARGO_BIN_FILE_TOOL")).is_empty());
}}
""")
    return project


def compare(project, label, *options):
    for version in ("base", "proposal"):
        output = PROBES / "output" / project.name / label / version
        output.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=output) as target_dir:
            result = subprocess.run(
                [
                    f"./{version}", "build", "-v", "-Z", "bindeps",
                    "--manifest-path", str(project / "Cargo.toml"), *options,
                ],
                env={**ENV, "CARGO_TARGET_DIR": target_dir},
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
        write_file(output, "probe.log", result.stdout)
        print(f"{project.name:22} {label:12} {version:8} exit {result.returncode}")
        if result.returncode:
            print("\n".join(
                line for line in result.stdout.splitlines()
                if line.startswith("error:") or "panicked at" in line
                or "features did not find" in line
            ))


def nested_project():
    project = make_project("nested_optional", build_dep=False, target=HOST, optional=False)
    tool = project / "tool"
    write_file(tool, "Cargo.toml", """[package]
name = "tool"
version = "0.1.0"
edition = "2021"

[features]
default = ["helper"]

[dependencies]
helper = { path = "helper", artifact = "bin", optional = true }
""")
    write_file(tool, "src/main.rs", """fn main() {
    let _bytes = include_bytes!(env!("CARGO_BIN_FILE_HELPER"));
}
""")
    write_file(tool, "helper/Cargo.toml", """[package]
name = "helper"
version = "0.1.0"
edition = "2021"
""")
    write_file(tool, "helper/src/main.rs", "fn main() {}\n")
    return project


def main():
    direct = make_project("optional_forced", build_dep=False, target=HOST, optional=True)
    compare(direct, "selected", "-F", "tool")
    compare(direct, "unselected")
    no_target = make_project("optional_implicit", build_dep=False, target=None, optional=True)
    compare(no_target, "selected", "-F", "tool")
    required = make_project("required_forced", build_dep=False, target=HOST, optional=False)
    compare(required, "selected")
    inherited = make_project("inherited_build_target", build_dep=True, target="target", optional=False)
    compare(inherited, "implicit")
    compare(inherited, "explicit", "--target", HOST)
    optional_build = make_project("optional_build_forced", build_dep=True, target=HOST, optional=True)
    compare(optional_build, "selected", "-F", "tool")
    compare(nested_project(), "selected")


if __name__ == "__main__":
    main()
