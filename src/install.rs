//! Local builds only. A running launcher is never replaced during a switch.
use super::config::create_private_dirs;
use anyhow::{Context, Result, ensure};
use clap::Parser;
use command_group::CommandGroup;
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::env;
use std::fs::File;
use std::io::{self, Read, Write};
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
#[cfg(unix)]
use std::sync::{
    Arc, LazyLock,
    atomic::{AtomicBool, Ordering},
};
use std::time::{Duration, Instant};

const DIRECTORY: &str = "simplex-install";

#[cfg(unix)]
static INTERRUPTED: LazyLock<Arc<AtomicBool>> = LazyLock::new(Arc::default);

fn check_interruption() -> Result<()> {
    #[cfg(unix)]
    ensure!(
        !INTERRUPTED.load(Ordering::Relaxed),
        "installation interrupted"
    );
    Ok(())
}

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
    #[cfg(any(windows, target_os = "macos"))]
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
    if !named(exe, &name()) {
        return None;
    }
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
        path.symlink_metadata()?.is_file() && digest(path)? == id,
        "expected a regular file with the recorded build digest: {}",
        path.display()
    );
    Ok(())
}

fn needs_repair(path: &Path, id: &str) -> Result<bool> {
    if !path.try_exists()? {
        return Ok(true);
    }
    let metadata = path.symlink_metadata()?;
    if !metadata.is_file() {
        return Ok(true);
    }
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        if metadata.permissions().mode() & 0o100 == 0 {
            return Ok(true);
        }
    }
    Ok(digest(path)? != id)
}

#[cfg(windows)]
fn bind_launcher_lifetime() -> Result<()> {
    use std::os::windows::io::{AsRawHandle, FromRawHandle, OwnedHandle};
    use windows_sys::Win32::System::JobObjects::{
        AssignProcessToJobObject, CreateJobObjectW, JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE,
        JOBOBJECT_EXTENDED_LIMIT_INFORMATION, JobObjectExtendedLimitInformation,
        SetInformationJobObject,
    };
    use windows_sys::Win32::System::Threading::GetCurrentProcess;

    // Join before spawning so even immediate cancellation cannot orphan a
    // writer. Children inherit membership, but not the launcher's job handle.
    let raw = unsafe { CreateJobObjectW(std::ptr::null(), std::ptr::null()) };
    if raw.is_null() {
        return Err(io::Error::last_os_error()).context("cannot create launcher job");
    }
    // SAFETY: creation returned a new, non-null handle owned by this process.
    let job = unsafe { OwnedHandle::from_raw_handle(raw) };
    let mut limits = JOBOBJECT_EXTENDED_LIMIT_INFORMATION::default();
    limits.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
    // SAFETY: the handle and correctly sized limits remain live for both calls.
    unsafe {
        if SetInformationJobObject(
            job.as_raw_handle(),
            JobObjectExtendedLimitInformation,
            std::ptr::from_ref(&limits).cast(),
            std::mem::size_of_val(&limits) as u32,
        ) == 0
            || AssignProcessToJobObject(job.as_raw_handle(), GetCurrentProcess()) == 0
        {
            return Err(io::Error::last_os_error())
                .context("cannot bind the selected build to launcher lifetime");
        }
    }
    // Closing the handle kills this process too. Let Windows close it on exit.
    std::mem::forget(job);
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
    #[cfg(windows)]
    bind_launcher_lifetime()?;
    #[cfg(unix)]
    {
        use std::os::unix::process::CommandExt;
        Err(command.exec()).context("cannot launch selected build")
    }
    #[cfg(not(unix))]
    std::process::exit(command.status()?.code().unwrap_or(1))
}

fn probe_output(command: &mut Command, arg: &str) -> Result<Vec<u8>> {
    const LIMIT: usize = 1024 * 1024;
    check_interruption()?;
    let mut child = command
        .stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::null())
        .group_spawn()
        .with_context(|| format!("cannot run staged {arg}"))?;
    let stdout = child.inner().stdout.take().expect("probe stdout is piped");
    // Bound both output and runtime, including a child that closes stdout
    // early or keeps writing after crossing the limit.
    let reader = std::thread::spawn(move || -> io::Result<Vec<u8>> {
        let mut bytes = Vec::new();
        stdout.take(LIMIT as u64 + 1).read_to_end(&mut bytes)?;
        Ok(bytes)
    });
    let start = Instant::now();
    let pause = || -> Result<()> {
        check_interruption()?;
        ensure!(
            start.elapsed() < Duration::from_secs(15),
            "staged {arg} timed out"
        );
        std::thread::sleep(Duration::from_millis(25));
        Ok(())
    };
    let result = (|| {
        while !reader.is_finished() {
            pause()?;
        }
        let bytes = reader
            .join()
            .map_err(|_| anyhow::anyhow!("staged {arg} reader failed"))??;
        ensure!(bytes.len() <= LIMIT, "oversized staged {arg} output");
        loop {
            check_interruption()?;
            if let Some(status) = child.inner().try_wait()? {
                ensure!(status.success(), "staged {arg} failed ({status})");
                return Ok(bytes);
            }
            pause()?;
        }
    })();
    if result.is_err() {
        // A descendant can hold the pipe open after the probe exits. Kill
        // the private group before reaping its leader, not just the leader.
        if let Err(err) = child.kill()
            && child.inner().try_wait()?.is_none()
        {
            child.inner().kill()?;
            child.inner().wait()?;
            return Err(err).context("cannot stop staged probe group");
        }
        child.inner().wait()?;
    }
    result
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
    let run = |arg: &str| {
        probe_output(
            Command::new(path)
                .arg(arg)
                .env("SIMPLEX_HOME", home.path())
                .current_dir(home.path()),
            arg,
        )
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
    create_private_dirs(parent).context("cannot create executable directory")?;
    let mut tmp = tempfile::NamedTempFile::new_in(parent).context("cannot stage executable")?;
    io::copy(&mut File::open(source)?, &mut tmp).context("cannot copy executable")?;
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        tmp.as_file()
            .set_permissions(std::fs::Permissions::from_mode(0o700))?;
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
    let exists = match dest.symlink_metadata() {
        Ok(_) => true,
        Err(err) if err.kind() == io::ErrorKind::NotFound => false,
        Err(err) => return Err(err).context("cannot inspect cached build"),
    };
    if needs_repair(&dest, &id)? {
        // The selector can already point at a damaged destination. Probe a
        // private sibling first so a failed check never makes it runnable.
        let versions = root.join("versions");
        create_private_dirs(&versions).context("cannot create build directory")?;
        let staging = tempfile::tempdir_in(versions).context("cannot stage build")?;
        let candidate = staging.path().join(name());
        copy_executable(source, &candidate, &id, false)?;
        probe(root, &candidate, &id)?;
        check_interruption()?;
        // Windows can hold the probe directory open. Copy the verified bytes
        // rather than moving a directory that just contained a running image.
        copy_executable(&candidate, &dest, &id, exists)?;
    } else {
        probe(root, &dest, &id)?;
    }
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
    let bin_name = bin.to_str().context("installation path must be UTF-8")?;
    let launcher = bin.join(name());
    if matches!(action, Action::Install) {
        create_private_dirs(&bin).context("cannot create launcher directory")?;
    }
    let lock = File::options()
        .read(true)
        .write(true)
        .create(true)
        .truncate(false)
        .open(root.join("switch.lock"))
        .context("installation unavailable; run install first")?;
    lock.lock().context("cannot lock installation")?;
    // The probe is outside the terminal's process group. Keep this one-shot
    // installer alive to stop and reap it through the normal failure path.
    #[cfg(unix)]
    for signal in [signal_hook::consts::SIGINT, signal_hook::consts::SIGTERM] {
        signal_hook::flag::register(signal, Arc::clone(&INTERRUPTED))
            .context("cannot monitor installation signals")?;
    }
    let old = load(&root)?;
    let mut restored_launcher = false;
    if let Some(choice) = &old {
        if matches!(action, Action::Install) && !launcher.try_exists()? {
            let source = executable()?;
            checked(&source, &choice.launcher)
                .context("recreate the launcher from its original trusted standalone build")?;
            copy_executable(&source, &launcher, &choice.launcher, false)?;
            restored_launcher = true;
        } else {
            ensure!(
                !needs_repair(&launcher, &choice.launcher)?,
                "launcher missing or damaged; move any damaged launcher aside and reinstall from the original trusted build"
            );
        }
    }
    let next = match action {
        Action::Install => {
            let source = env::current_exe()?;
            let id = digest(&source)?;
            if let Some(choice) = old {
                ensure!(
                    choice.current == id || restored_launcher,
                    "already installed; use upgrade --from instead"
                );
                let path = version(&root, &choice.current);
                let repair = needs_repair(&path, &choice.current)?;
                if repair {
                    ensure!(
                        choice.current == id,
                        "launcher restored but selected build unavailable; reinstall from the matching selected build or use rollback"
                    );
                    stage(&root, &source)?;
                }
                return Ok(
                    json!({"selection":choice,"bin":bin_name,"changed":repair || restored_launcher}),
                );
            }
            let current = stage(&root, &source)?;
            if launcher.try_exists()? {
                ensure!(
                    !needs_repair(&launcher, &id)?,
                    "refusing to overwrite existing launcher; move it aside and retry install"
                );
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
            ensure!(
                !needs_repair(&version(&root, &choice.current), &choice.current)?,
                "use rollback or install from the matching trusted standalone build first"
            );
            let current = stage(&root, &source)?;
            if current == choice.current {
                return Ok(json!({"selection":choice,"bin":bin_name,"changed":false}));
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
    let response = json!({"selection":next,"bin":bin_name,"changed":true});
    let mut tmp = tempfile::NamedTempFile::new_in(&root)?;
    tmp.write_all(&serde_json::to_vec(&next)?)?;
    tmp.as_file().sync_all()?;
    check_interruption()?;
    tmp.persist(root.join("selection.json"))
        .context("cannot switch the selected build")?;
    Ok(response)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn oversized_probe_is_stopped_before_timeout() -> Result<()> {
        const WRITER: &str = "SIMPLEX_TEST_NOISY_PROBE";
        let mut command = Command::new(env::current_exe()?);
        command.args(["--nocapture", "oversized_probe_is_stopped_before_timeout"]);
        if let Some(role) = env::var_os(WRITER) {
            if role == "leader" {
                // Leave stdout open in a helper after the direct probe exits.
                let _helper = command.env(WRITER, "helper").spawn()?;
                std::process::exit(0);
            }
            let lock = File::options().write(true).open("helper.lock")?;
            lock.lock()?;
            io::stdout().write_all(&vec![b'x'; 1024 * 1024 + 1])?;
            io::stdout().flush()?;
            std::thread::sleep(Duration::from_secs(30));
            return Ok(());
        }
        let home = tempfile::tempdir()?;
        let lock = File::create(home.path().join("helper.lock"))?;
        command.current_dir(home.path());
        for role in ["writer", "leader"] {
            let error = probe_output(command.env(WRITER, role), "version").unwrap_err();
            assert!(error.to_string().contains("oversized staged version"));
            let start = Instant::now();
            while lock.try_lock().is_err() {
                ensure!(
                    start.elapsed() < Duration::from_secs(3),
                    "probe helper survived"
                );
                std::thread::sleep(Duration::from_millis(25));
            }
            lock.unlock()?;
        }
        Ok(())
    }
}
