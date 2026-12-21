//! Bind every operation to the same default keychain, never the search list.
use super::*;
use anyhow::{Context, ensure};
use core_foundation::base::TCFType;
use security_framework::os::macos::{
    keychain::SecKeychain, keychain_item::SecKeychainItem, passwords::SecKeychainItemPassword,
};
use security_framework_sys::{base::errSecItemNotFound, keychain_item::SecKeychainItemDelete};
use sha2::{Digest, Sha256};
use std::fmt;
use std::os::unix::ffi::OsStrExt;
use std::sync::mpsc::{self, RecvTimeoutError};
use std::time::Duration;

const SERVICE: &str = "Simplex PostgreSQL URI v1";

pub struct Credential {
    keychain: SecKeychain,
    account: String,
}

// Preserve fixed profile diagnostics without forwarding the error chain.
#[derive(Debug)]
enum ProfileProblem {
    Home,
    Missing,
    Invalid,
}

impl fmt::Display for ProfileProblem {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(match self {
            Self::Home => "cannot resolve the Simplex home",
            Self::Missing => "profile credential missing; use backend rotate",
            Self::Invalid => "invalid macOS profile credential",
        })
    }
}

fn decode(value: Option<&[u8]>) -> Result<Zeroizing<String>> {
    let bytes = value.context(ProfileProblem::Missing)?;
    let uri = std::str::from_utf8(bytes).context(ProfileProblem::Invalid)?;
    Ok(Zeroizing::new(uri.to_owned()))
}

fn account(home: &Path, name: &str, id: Uuid) -> Result<String> {
    let home = home.canonicalize().context(ProfileProblem::Home)?;
    let scope = Sha256::new()
        .chain_update(home.as_os_str().as_bytes())
        .chain_update([0])
        .chain_update(name.as_bytes())
        .finalize();
    Ok(format!("{id}:{scope:x}"))
}

// One CLI process makes one credential read before connecting. Suppress UI
// before even opening the default keychain. The guard re-enables UI on drop,
// so don't create one if interaction was already disabled.
fn without_prompt(read: impl FnOnce() -> Result<Zeroizing<String>>) -> Result<Zeroizing<String>> {
    let _guard = SecKeychain::user_interaction_allowed()?
        .then(SecKeychain::disable_user_interaction)
        .transpose()?;
    ensure!(
        !SecKeychain::user_interaction_allowed()?,
        "cannot disable macOS Keychain prompts"
    );
    read()
}

fn bounded_read(
    timeout: Duration,
    read: impl FnOnce() -> Result<Zeroizing<String>> + Send + 'static,
) -> Result<Zeroizing<String>> {
    // Security.framework is synchronous. Never wait for a blocked worker on
    // timeout. This read-only worker dies with the failing CLI process.
    let (send, receive) = mpsc::channel();
    std::thread::Builder::new().spawn(move || {
        let _ = send.send(without_prompt(read));
    })?;
    match receive.recv_timeout(timeout) {
        Ok(Ok(secret)) => Ok(secret),
        // Never format an arbitrary error chain or call Security.framework
        // for an error description after the deadline.
        Ok(Err(error)) => {
            if let Some(problem) = error.downcast_ref::<ProfileProblem>() {
                anyhow::bail!("{problem}");
            }
            if let Some(status) = error.downcast_ref::<security_framework::base::Error>() {
                anyhow::bail!(
                    "macOS Keychain unavailable without interaction (status {})",
                    status.code()
                );
            }
            anyhow::bail!("macOS Keychain read failed")
        }
        Err(RecvTimeoutError::Timeout) => anyhow::bail!("macOS Keychain read timed out"),
        Err(RecvTimeoutError::Disconnected) => anyhow::bail!("macOS Keychain reader stopped"),
    }
}

impl Credential {
    pub fn read_unattended(home: &Path, name: &str, id: Uuid) -> Result<Zeroizing<String>> {
        let home = home.to_owned();
        let name = name.to_owned();
        bounded_read(Duration::from_secs(15), move || {
            Self::for_profile(&home, &name, id)?.read()
        })
    }

    pub fn for_profile(home: &Path, name: &str, id: Uuid) -> Result<Self> {
        Ok(Self {
            account: account(home, name, id)?,
            keychain: SecKeychain::default().context("cannot open the default macOS Keychain")?,
        })
    }

    fn entry(&self) -> Result<Option<(SecKeychainItemPassword, SecKeychainItem)>> {
        match self.keychain.find_generic_password(SERVICE, &self.account) {
            Ok(entry) => Ok(Some(entry)),
            Err(error) if error.code() == errSecItemNotFound => Ok(None),
            Err(error) => Err(error).context("macOS Keychain lookup failed"),
        }
    }

    pub fn read(&self) -> Result<Zeroizing<String>> {
        let entry = self.entry()?;
        decode(entry.as_ref().map(|(value, _)| value.as_ref()))
    }

    pub fn write(&self, uri: &str, replace: bool) -> Result<()> {
        if replace && let Some((_, mut item)) = self.entry()? {
            return item
                .set_password(uri.as_bytes())
                .context("macOS Keychain update failed");
        }
        // Add only. A collision must never overwrite an existing credential.
        self.keychain
            .add_generic_password(SERVICE, &self.account, uri.as_bytes())
            .context("macOS Keychain creation failed")
    }

    pub fn forget(&self) -> Result<()> {
        let (_, item) = self.entry()?.context("profile credential missing")?;
        // The safe delete wrapper discards the status. Report failed cleanup.
        // SAFETY: item owns this exact reference for the duration of the call.
        let status = unsafe { SecKeychainItemDelete(item.as_concrete_TypeRef()) };
        ensure!(
            status == 0,
            "macOS Keychain deletion failed (status {status})"
        );
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn unattended_reads_suppress_ui_and_stop_on_denial_or_a_stall() -> Result<()> {
        // Only exercise the process UI switch. Stand-ins replace every lookup.
        let before = SecKeychain::user_interaction_allowed()?;
        let timeout = Duration::from_secs(5);
        let secret = bounded_read(timeout, || {
            assert!(!SecKeychain::user_interaction_allowed()?);
            Ok(Zeroizing::new("synthetic".into()))
        })?;
        assert_eq!(*secret, "synthetic");
        assert_eq!(SecKeychain::user_interaction_allowed()?, before);

        for (value, expected) in [
            (None, "profile credential missing; use backend rotate"),
            (
                Some(b"synthetic\xff".as_slice()),
                "invalid macOS profile credential",
            ),
        ] {
            let error =
                bounded_read(timeout, move || decode(value).context("synthetic")).unwrap_err();
            assert_eq!(format!("{error:#}"), expected);
        }
        let home = tempfile::tempdir()?;
        let missing = home.path().join("synthetic");
        let error = bounded_read(timeout, move || {
            account(&missing, "lab", Uuid::new_v4()).map(Zeroizing::new)
        })
        .unwrap_err();
        assert_eq!(format!("{error:#}"), "cannot resolve the Simplex home");
        let error = bounded_read(timeout, || anyhow::bail!("synthetic")).unwrap_err();
        assert_eq!(format!("{error:#}"), "macOS Keychain read failed");

        // errSecAuthFailed, errSecInteractionNotAllowed, errSecUserCanceled
        for code in [-25293, -25308, -128] {
            let error = bounded_read(timeout, move || {
                assert!(!SecKeychain::user_interaction_allowed()?);
                Err(security_framework::base::Error::from_code(code)).context("synthetic")
            })
            .unwrap_err();
            assert_eq!(
                format!("{error:#}"),
                format!("macOS Keychain unavailable without interaction (status {code})")
            );
            assert_eq!(SecKeychain::user_interaction_allowed()?, before);
        }

        // A blocked worker must not hold up the caller. Release it after
        // timeout so the test leaves the process UI switch as it found it.
        let (release, wait) = mpsc::channel();
        let (done, finished) = mpsc::channel();
        let error = bounded_read(Duration::from_millis(50), move || {
            wait.recv_timeout(timeout)?;
            done.send(())?;
            Ok(Zeroizing::new("late".into()))
        })
        .unwrap_err();
        assert!(error.to_string().contains("timed out"));
        release.send(())?;
        finished.recv_timeout(timeout)?;
        Ok(())
    }

    #[test]
    fn account_binds_the_reference_to_exact_name_and_canonical_home() -> Result<()> {
        let home = tempfile::tempdir()?;
        let other = tempfile::tempdir()?;
        let id = Uuid::new_v4();
        let key = account(home.path(), "lab", id)?;
        assert_eq!(key, account(&home.path().join("."), "lab", id)?);
        assert_ne!(key, account(home.path(), "LAB", id)?);
        assert_ne!(key, account(other.path(), "lab", id)?);
        assert_ne!(key, account(home.path(), "lab", Uuid::new_v4())?);
        Ok(())
    }
}
