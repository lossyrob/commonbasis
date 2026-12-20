//! Local builds only. A running launcher is never replaced during a switch.
use anyhow::{Context, Result, bail, ensure};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::env;
use std::fs::{self, File};
use std::io::{self, Read, Seek, Write};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::time::{Duration, Instant};

const DIRECTORY: &str = "simplex-install";

fn name() -> String {
    format!("simplex{}", env::consts::EXE_SUFFIX)
}

pub fn digest(path: &Path) -> Result<String> {
    let mut hash = Sha256::new();
    io::copy(
        &mut File::open(path).with_context(|| format!("cannot open {}", path.display()))?,
        &mut hash,
    )?;
    Ok(format!("{:x}", hash.finalize()))
}

#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Selection {
    launcher: String,
    current: String,
    previous: Option<String>,
}

fn load(root: &Path) -> Result<Option<Selection>> {
    let path = root.join("selection.json");
    if !path.try_exists()? {
        return Ok(None);
    }
    let selection: Selection =
        serde_json::from_reader(File::open(path)?).context("invalid installation selection")?;
    for id in [
        Some(&selection.launcher),
        Some(&selection.current),
        selection.previous.as_ref(),
    ]
    .into_iter()
    .flatten()
    {
        ensure!(
            id.len() == 64
                && id
                    .bytes()
                    .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b)),
            "invalid installed build ID"
        );
    }
    Ok(Some(selection))
}

fn installed_root(exe: &Path) -> Option<&Path> {
    let parent = exe.parent()?;
    if parent.ends_with(Path::new(DIRECTORY).join("bin")) {
        return parent.parent();
    }
    let versions = parent.parent()?;
    if versions.ends_with(Path::new(DIRECTORY).join("versions")) {
        return versions.parent();
    }
    None
}

fn root() -> Result<PathBuf> {
    let exe = env::current_exe()?;
    match installed_root(&exe) {
        Some(root) => Ok(root.to_owned()),
        None => Ok(super::config::home()?.join(DIRECTORY)),
    }
}

pub fn status() -> Result<Value> {
    let exe = env::current_exe()?;
    let Some(root) = installed_root(&exe) else {
        return Ok(Value::Null);
    };
    // The initial staged build must report its identity before a selector exists.
    Ok(json!(load(root)?))
}

fn version(root: &Path, id: &str) -> PathBuf {
    root.join("versions").join(id).join(name())
}

fn checked(path: &Path, id: &str) -> Result<()> {
    ensure!(
        digest(path)? == id,
        "build digest mismatch: {}",
        path.display()
    );
    Ok(())
}

pub fn dispatch() -> Result<()> {
    let exe = env::current_exe()?;
    let Some(root) = installed_root(&exe) else {
        return Ok(());
    };
    if exe != root.join("bin").join(name()) {
        return Ok(());
    }
    let choice = load(root)?.context("missing installation selection")?;
    // Permit recovery even when the selected build is missing or damaged.
    if env::args_os().nth(1).is_some_and(|arg| arg == "rollback") {
        return Ok(());
    }
    let path = version(root, &choice.current);
    checked(&path, &choice.current).context("selected build unavailable; use simplex rollback")?;
    let status = Command::new(path).args(env::args_os().skip(1)).status()?;
    std::process::exit(status.code().unwrap_or(1))
}

fn probe(path: &Path, id: &str) -> Result<()> {
    checked(path, id)?;
    // Reject non-executables before Windows can open a loader dialog.
    #[cfg(windows)]
    {
        let mut magic = [0; 2];
        File::open(path)?
            .read_exact(&mut magic)
            .context("cannot run staged executable")?;
        ensure!(
            &magic == b"MZ",
            "cannot run staged executable: not a Windows binary"
        );
    }
    let home = tempfile::tempdir()?;
    let run = |arg: &str| -> Result<Vec<u8>> {
        // A stalled candidate must not hold the switch lock indefinitely.
        let mut output = tempfile::tempfile()?;
        let mut child = Command::new(path)
            .arg(arg)
            .env("SIMPLEX_HOME", home.path())
            .current_dir(home.path())
            .stdin(Stdio::null())
            .stdout(output.try_clone()?)
            .stderr(Stdio::null())
            .spawn()
            .with_context(|| format!("cannot run staged {arg}"))?;
        let start = Instant::now();
        loop {
            if let Some(status) = child.try_wait()? {
                ensure!(status.success(), "staged {arg} failed ({status})");
                break;
            }
            if start.elapsed() >= Duration::from_secs(15) {
                child.kill()?;
                child.wait()?;
                bail!("staged {arg} timed out");
            }
            std::thread::sleep(Duration::from_millis(25));
        }
        output.rewind()?;
        let mut bytes = Vec::new();
        output.take(1024 * 1024 + 1).read_to_end(&mut bytes)?;
        ensure!(bytes.len() <= 1024 * 1024, "oversized staged {arg} output");
        Ok(bytes)
    };
    let info: Value = serde_json::from_slice(&run("version")?).context("invalid staged version")?;
    ensure!(
        info["format"] == 1
            && info["build"] == id
            && info["target"] == env!("SIMPLEX_TARGET")
            && info["schema"].as_u64().is_some_and(|v| v > 0)
            && info["version"].is_string(),
        "incompatible staged version, target or build digest"
    );
    ensure!(
        std::str::from_utf8(&run("skill")?)?.contains("simplex note"),
        "invalid staged skill"
    );
    checked(path, id)
}

fn stage(root: &Path, source: &Path) -> Result<String> {
    ensure!(source.is_file(), "supply a trusted local executable");
    let id = digest(source)?;
    let dest = version(root, &id);
    if dest.try_exists()? {
        probe(&dest, &id)?;
        return Ok(id);
    }
    let versions = root.join("versions");
    fs::create_dir_all(&versions)?;
    let staging = tempfile::tempdir_in(versions)?;
    let path = staging.path().join(name());
    fs::copy(source, &path)?;
    File::options().write(true).open(&path)?.sync_all()?;
    probe(&path, &id)?;
    fs::rename(staging.path(), root.join("versions").join(&id))?;
    Ok(id)
}

pub enum Action {
    Install,
    Upgrade(PathBuf),
    Rollback,
}

pub fn switch(action: Action) -> Result<Value> {
    let root = root()?;
    let bin = root.join("bin");
    let launcher = bin.join(name());
    if matches!(action, Action::Install) {
        fs::create_dir_all(&bin)?;
    }
    let lock = File::options()
        .read(true)
        .write(true)
        .create(true)
        .truncate(false)
        .open(root.join("switch.lock"))
        .context("installation unavailable; run install first")?;
    lock.lock().context("cannot lock installation")?;
    let old = load(&root)?;
    if let Some(choice) = &old {
        checked(&launcher, &choice.launcher).context("launcher integrity check failed")?;
    }
    let next = match action {
        Action::Install => {
            let source = env::current_exe()?;
            let id = digest(&source)?;
            if let Some(choice) = old {
                ensure!(
                    choice.current == id,
                    "already installed; use upgrade --from instead"
                );
                checked(&version(&root, &id), &id)?;
                return Ok(json!({"selection":choice,"bin":bin,"changed":false}));
            }
            let current = stage(&root, &source)?;
            if launcher.try_exists()? {
                checked(&launcher, &id).context("refusing to overwrite existing launcher")?;
            } else {
                let tmp = tempfile::NamedTempFile::new_in(&bin)?;
                fs::copy(version(&root, &current), tmp.path())?;
                tmp.as_file().sync_all()?;
                checked(tmp.path(), &id)?;
                tmp.persist_noclobber(&launcher)?;
            }
            Selection {
                launcher: id,
                current,
                previous: None,
            }
        }
        Action::Upgrade(source) => {
            let choice = old.context("run install first")?;
            checked(&version(&root, &choice.current), &choice.current)?;
            let current = stage(&root, &source)?;
            if current == choice.current {
                return Ok(json!({"selection":choice,"bin":bin,"changed":false}));
            }
            Selection {
                launcher: choice.launcher,
                previous: Some(choice.current),
                current,
            }
        }
        Action::Rollback => {
            let choice = old.context("run install first")?;
            let current = choice.previous.context("no previous build")?;
            probe(&version(&root, &current), &current)?;
            Selection {
                launcher: choice.launcher,
                previous: Some(choice.current),
                current,
            }
        }
    };
    let mut tmp = tempfile::NamedTempFile::new_in(&root)?;
    tmp.write_all(&serde_json::to_vec(&next)?)?;
    tmp.as_file().sync_all()?;
    tmp.persist(root.join("selection.json"))
        .context("cannot switch the selected build")?;
    Ok(json!({"selection":next,"bin":bin,"changed":true}))
}
