use std::process::Command;

fn git(args: &[&str]) -> Option<String> {
    let output = Command::new("git").args(args).output().ok()?;
    output
        .status
        .success()
        .then(|| String::from_utf8_lossy(&output.stdout).trim().to_owned())
}

fn main() {
    let inputs = [
        "Cargo.toml",
        "Cargo.lock",
        "rust-toolchain.toml",
        "build.rs",
        "src",
        "migrations",
        "SKILL.md",
        "SPECIALIST.md",
    ];
    for input in inputs {
        println!("cargo:rerun-if-changed={input}");
    }
    let in_repo = std::path::Path::new(".git").exists();
    if !in_repo {
        println!("cargo:rerun-if-changed=.git");
    }
    // In a linked worktree HEAD and its branch ref live in different directories.
    if in_repo {
        for name in [
            Some("HEAD".to_owned()),
            git(&["symbolic-ref", "-q", "HEAD"]),
        ]
        .into_iter()
        .flatten()
        {
            if let Some(path) = git(&["rev-parse", "--git-path", &name]) {
                println!("cargo:rerun-if-changed={path}");
            }
        }
    }
    let revision = in_repo
        .then(|| git(&["rev-parse", "--verify", "HEAD"]))
        .flatten();
    let args = [&["status", "--porcelain", "--"][..], &inputs].concat();
    let state = match revision.as_ref().and_then(|_| git(&args)) {
        Some(changes) if changes.is_empty() => "clean",
        Some(_) => "dirty",
        None => "unknown",
    };
    println!(
        "cargo:rustc-env=SIMPLEX_REVISION={}",
        revision.as_deref().unwrap_or("unknown")
    );
    println!("cargo:rustc-env=SIMPLEX_TREE={state}");
    println!(
        "cargo:rustc-env=SIMPLEX_TARGET={}",
        std::env::var("TARGET").unwrap()
    );
}
