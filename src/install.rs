//! Local builds only. A running launcher is never replaced during a switch.
use anyhow::{Context, Result, bail, ensure};
use clap::Parser;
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

enum Role {
    Launcher,
    Build,
}

fn executable() -> Result<PathBuf> {
    let exe = env::current_exe()?;
    #[cfg(windows)]
    let exe = exe
        .canonicalize()
        .context("cannot resolve executable path")?;
    Ok(exe)
}

fn named(path: &Path, name: &str) -> bool {
    path.file_name().is_some_and(|part| {
        if cfg!(windows) {
            part.eq_ignore_ascii_case(std::ffi::OsStr::new(name))
        } else {
            part == name
        }
    })
}

fn location(exe: &Path) -> Option<(&Path, Role)> {
    let parent = exe.parent()?;
    if named(parent, "bin") && named(parent.parent()?, DIRECTORY) {
        return Some((parent.parent()?, Role::Launcher));
    }
    let versions = parent.parent()?;
    if named(versions, "versions") && named(versions.parent()?, DIRECTORY) {
        return Some((versions.parent()?, Role::Build));
    }
    None
}

fn root() -> Result<PathBuf> {
    let exe = executable()?;
    match location(&exe) {
        Some((root, _)) => Ok(root.to_owned()),
        None => Ok(super::config::home()?.join(DIRECTORY)),
    }
}

pub fn status() -> Result<Value> {
    let exe = executable()?;
    let Some((root, _)) = location(&exe) else {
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
    let exe = executable()?;
    let Some((root, Role::Launcher)) = location(&exe) else {
        return Ok(());
    };
    let choice = load(root)?.context("missing installation selection")?;
    // Permit recovery even when the selected build is missing or damaged.
    if matches!(
        super::Cli::try_parse().map(|cli| cli.command),
        Ok(Some(super::Command::Rollback))
    ) {
        return Ok(());
    }
    let path = version(root, &choice.current);
    checked(&path, &choice.current).context("selected build unavailable; use simplex rollback or reinstall the matching standalone build")?;
    let mut command = Command::new(path);
    command.args(env::args_os().skip(1));
    #[cfg(unix)]
    {
        use std::os::unix::process::CommandExt;
        Err(command.exec()).context("cannot launch selected build")
    }
    #[cfg(not(unix))]
    std::process::exit(command.status()?.code().unwrap_or(1))
}

fn probe(root: &Path, path: &Path, id: &str) -> Result<()> {
    checked(path, id)?;
    // Avoid a Windows loader dialog or a Unix shell fallback on malformed input.
    #[cfg(any(windows, target_os = "linux", target_os = "macos"))]
    {
        let mut magic = [0; 4];
        File::open(path)?
            .read_exact(&mut magic)
            .context("cannot run staged executable")?;
        #[cfg(windows)]
        let native = magic.starts_with(b"MZ");
        #[cfg(target_os = "linux")]
        let native = &magic == b"\x7fELF";
        #[cfg(target_os = "macos")]
        let native = matches!(
            u32::from_be_bytes(magic),
            0xcffaedfe | 0xcafebabe | 0xcafebabf
        );
        ensure!(
            native,
            "cannot run staged executable: expected a native binary"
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
            && info.get("install") == Some(&json!(load(root)?))
            && info["build"] == id
            && info["target"] == env!("SIMPLEX_TARGET")
            && info["schema"].as_u64().is_some_and(|v| v > 0)
            && info["version"].is_string(),
        "incompatible staged version, installation selection, target or build digest"
    );
    ensure!(
        std::str::from_utf8(&run("skill")?)?.contains("simplex note"),
        "invalid staged skill"
    );
    checked(path, id)
}

fn copy_executable(source: &Path, dest: &Path, id: &str, repair: bool) -> Result<()> {
    let parent = dest.parent().context("missing executable directory")?;
    fs::create_dir_all(parent).context("cannot create executable directory")?;
    let mut tmp = tempfile::NamedTempFile::new_in(parent).context("cannot stage executable")?;
    io::copy(&mut File::open(source)?, &mut tmp).context("cannot copy executable")?;
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        tmp.as_file()
            .set_permissions(fs::Permissions::from_mode(0o700))?;
    }
    tmp.as_file().sync_all().context("cannot sync executable")?;
    checked(tmp.path(), id)?;
    if repair {
        // Replace a mismatched cache entry atomically, never write through
        // a running image or truncate a file that another reader has open.
        tmp.persist(dest)
            .with_context(|| format!("cannot repair {}", dest.display()))?;
    } else {
        tmp.persist_noclobber(dest)
            .with_context(|| format!("cannot install {}", dest.display()))?;
    }
    Ok(())
}

fn stage(root: &Path, source: &Path) -> Result<String> {
    ensure!(source.is_file(), "supply a trusted local executable");
    let id = digest(source)?;
    let dest = version(root, &id);
    let exists = dest.try_exists()?;
    if !exists || digest(&dest)? != id {
        copy_executable(source, &dest, &id, exists)?;
    }
    // Probe in place: Windows can hold an executable's directory open after
    // process exit. Only the selector needs to move after verification.
    probe(root, &dest, &id)?;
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
        fs::create_dir_all(&bin).context("cannot create launcher directory")?;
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
                let path = version(&root, &id);
                let repair = !path.try_exists()? || digest(&path)? != id;
                if repair {
                    stage(&root, &source)?;
                }
                return Ok(json!({"selection":choice,"bin":bin,"changed":repair}));
            }
            let current = stage(&root, &source)?;
            if launcher.try_exists()? {
                checked(&launcher, &id).context("refusing to overwrite existing launcher")?;
            } else {
                copy_executable(&version(&root, &current), &launcher, &id, false)?;
            }
            Selection {
                launcher: id,
                current,
                previous: None,
            }
        }
        Action::Upgrade(source) => {
            let choice = old.context("run install first")?;
            checked(&version(&root, &choice.current), &choice.current).context(
                "use rollback or install from the matching trusted standalone build first",
            )?;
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
            probe(&root, &version(&root, &current), &current)?;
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
