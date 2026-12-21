//! Bounded, noninteractive subprocess capture for CLI credentials and build probes.
use anyhow::{Context, Result, ensure};
use command_group::CommandGroup;
use std::io::{self, Read};
use std::process::{Command, Stdio};
use std::time::{Duration, Instant};
use zeroize::Zeroizing;

pub fn capture(
    command: &mut Command,
    label: &str,
    check: impl Fn() -> Result<()>,
) -> Result<Zeroizing<Vec<u8>>> {
    const LIMIT: usize = 1024 * 1024;
    check()?;
    let mut group = command
        .stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::null())
        .group();
    #[cfg(windows)]
    group.creation_flags(windows_sys::Win32::System::Threading::CREATE_NO_WINDOW);
    let mut child = group
        .spawn()
        .with_context(|| format!("cannot run {label}"))?;
    let stdout = child.inner().stdout.take().expect("child stdout is piped");
    // Bound both output and runtime, including a child that closes stdout
    // early or keeps writing after crossing the limit.
    let reader = std::thread::spawn(move || -> io::Result<_> {
        let mut bytes = Zeroizing::new(Vec::new());
        stdout.take(LIMIT as u64 + 1).read_to_end(&mut bytes)?;
        Ok(bytes)
    });
    let start = Instant::now();
    let pause = || -> Result<()> {
        check()?;
        ensure!(
            start.elapsed() < Duration::from_secs(15),
            "{label} timed out"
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
            .map_err(|_| anyhow::anyhow!("{label} reader failed"))??;
        ensure!(bytes.len() <= LIMIT, "oversized {label} output");
        loop {
            check()?;
            if let Some(status) = child.inner().try_wait()? {
                ensure!(status.success(), "{label} failed ({status})");
                return Ok(bytes);
            }
            pause()?;
        }
    })();
    if result.is_err() {
        // A descendant can hold the pipe open after the leader exits.
        if let Err(err) = child.kill()
            && child.inner().try_wait()?.is_none()
        {
            child.inner().kill()?;
            child.inner().wait()?;
            return Err(err).with_context(|| format!("cannot stop {label} group"));
        }
        child.inner().wait()?;
    }
    result
}
