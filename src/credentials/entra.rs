//! One Azure CLI invocation per connection. No login, token cache or provider chain.
use anyhow::{Context, Result, ensure};
use std::{env, path::PathBuf, process::Command};
use zeroize::Zeroizing;

fn azure_cli() -> Result<PathBuf> {
    #[cfg(windows)]
    let names = ["az.exe", "az.cmd"];
    #[cfg(not(windows))]
    let names = ["az"];

    // Do not let Windows search the current directory ahead of PATH.
    let path = env::var_os("PATH").unwrap_or_default();
    env::split_paths(&path)
        .filter(|dir| dir.is_absolute())
        .flat_map(|dir| names.map(|name| dir.join(name)))
        .find(|path| path.is_file())
        .context("Entra authentication requires Azure CLI (az) on PATH")
}

#[cfg(unix)]
fn token_output(command: &mut Command) -> Result<Zeroizing<Vec<u8>>> {
    use signal_hook::{
        consts::{SIGINT, SIGTERM},
        flag,
    };
    use std::sync::{
        Arc,
        atomic::{AtomicBool, Ordering},
    };

    // The CLI makes one connection. Defer termination only while its private
    // child group needs cleanup, not during subsequent database operations.
    let interrupted = Arc::new(AtomicBool::new(false));
    let finished = Arc::new(AtomicBool::new(false));
    for signal in [SIGINT, SIGTERM] {
        flag::register(signal, Arc::clone(&interrupted))?;
        flag::register_conditional_default(signal, Arc::clone(&finished))?;
    }
    let check = || {
        ensure!(
            !interrupted.load(Ordering::SeqCst),
            "Azure CLI request interrupted"
        );
        Ok(())
    };
    let output = crate::process::capture(command, "Azure CLI", check);
    finished.store(true, Ordering::SeqCst);
    check()?;
    output
}

#[cfg(not(unix))]
fn token_output(command: &mut Command) -> Result<Zeroizing<Vec<u8>>> {
    crate::process::capture(command, "Azure CLI", || Ok(()))
}

pub fn access_token() -> Result<Zeroizing<String>> {
    let mut command = Command::new(azure_cli()?);
    command.args([
        "account",
        "get-access-token",
        "--resource-type",
        "oss-rdbms",
        "--query",
        "accessToken",
        "--output",
        "json",
        "--only-show-errors",
    ]);
    let output = token_output(&mut command)
        .context("cannot acquire an Entra token; check the Azure CLI sign-in and active account outside Simplex")?;
    let token = Zeroizing::new(
        serde_json::from_slice::<String>(&output)
            .map_err(|_| anyhow::anyhow!("Azure CLI returned an invalid Entra token response"))?,
    );
    ensure!(
        !token.is_empty() && token.bytes().all(|b| b.is_ascii_graphic()),
        "Azure CLI returned an empty or malformed Entra token"
    );
    Ok(token)
}
