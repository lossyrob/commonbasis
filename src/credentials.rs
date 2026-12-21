//! Only opaque references leave the profile. Never use a configured string as
//! a native credential target or look for credentials under other names.
use anyhow::Result;
use std::path::Path;
use uuid::Uuid;
use zeroize::Zeroizing;

pub mod entra;

#[cfg(target_os = "macos")]
mod macos;
#[cfg(target_os = "macos")]
pub use macos::Credential;
#[cfg(windows)]
pub use windows::Credential;

#[cfg(not(any(windows, target_os = "macos")))]
pub struct Credential;

#[cfg(not(any(windows, target_os = "macos")))]
impl Credential {
    pub fn for_profile(_: &Path, _: &str, _: Uuid) -> Result<Self> {
        anyhow::bail!("native credentials require Windows Credential Manager or macOS Keychain")
    }

    pub fn read(&self) -> Result<Zeroizing<String>> {
        anyhow::bail!("native credentials require Windows Credential Manager or macOS Keychain")
    }

    pub fn write(&self, _: &str, _: bool) -> Result<()> {
        anyhow::bail!("native credentials require Windows Credential Manager or macOS Keychain")
    }

    pub fn forget(&self) -> Result<()> {
        anyhow::bail!("native credentials require Windows Credential Manager or macOS Keychain")
    }
}

#[cfg(windows)]
mod windows {
    use super::*;
    use anyhow::{Context, bail, ensure};
    use sha2::{Digest, Sha256};
    use std::{io, os::windows::ffi::OsStrExt};
    use windows_sys::Win32::{
        Foundation::ERROR_NOT_FOUND,
        Security::Credentials::{
            CRED_MAX_CREDENTIAL_BLOB_SIZE, CRED_PERSIST_LOCAL_MACHINE, CRED_TYPE_GENERIC,
            CREDENTIALW, CredDeleteW, CredFree, CredReadW, CredWriteW,
        },
    };
    use zeroize::Zeroize;

    const OWNER: &str = "Simplex PostgreSQL URI v1";

    fn wide(text: &str) -> Vec<u16> {
        text.encode_utf16().chain([0]).collect()
    }

    pub struct Credential {
        target: Vec<u16>,
    }

    struct Entry(*mut CREDENTIALW);

    impl Drop for Entry {
        fn drop(&mut self) {
            // SAFETY: CredReadW returns one owned allocation, released once here.
            unsafe {
                let entry = &*self.0;
                if !entry.CredentialBlob.is_null() {
                    std::slice::from_raw_parts_mut(
                        entry.CredentialBlob,
                        entry.CredentialBlobSize as usize,
                    )
                    .zeroize();
                }
                CredFree(self.0.cast());
            }
        }
    }

    impl Credential {
        pub fn for_profile(home: &Path, name: &str, id: Uuid) -> Result<Self> {
            // Windows folds target case. Hash the exact profile spelling and
            // canonical home so even a copied reference cannot alias another slot.
            let mut scope = Sha256::new();
            for unit in home
                .canonicalize()?
                .as_os_str()
                .encode_wide()
                .chain([0])
                .chain(name.encode_utf16())
            {
                scope.update(unit.to_le_bytes());
            }
            Ok(Self {
                target: wide(&format!("Simplex:postgres:v1:{id}:{:x}", scope.finalize())),
            })
        }

        fn entry(&self) -> Result<Option<Entry>> {
            let mut raw = std::ptr::null_mut();
            // SAFETY: the target is NUL-terminated and raw is a valid out pointer.
            if unsafe { CredReadW(self.target.as_ptr(), CRED_TYPE_GENERIC, 0, &mut raw) } == 0 {
                let err = io::Error::last_os_error();
                if err.raw_os_error() == Some(ERROR_NOT_FOUND as i32) {
                    return Ok(None);
                }
                return Err(err).context("Windows Credential Manager read failed");
            }
            ensure!(
                !raw.is_null(),
                "Windows Credential Manager returned no entry"
            );
            let entry = Entry(raw);
            // SAFETY: UserName is a nullable NUL-terminated string in the
            // returned allocation. Stop on the first mismatch, including NUL.
            let user = unsafe { (*entry.0).UserName };
            ensure!(
                !user.is_null()
                    && wide(OWNER)
                        .iter()
                        .enumerate()
                        .all(|(i, c)| unsafe { *user.add(i) == *c }),
                "credential target is not owned by Simplex"
            );
            Ok(Some(entry))
        }

        pub fn read(&self) -> Result<Zeroizing<String>> {
            let entry = self
                .entry()?
                .context("profile credential missing; use backend rotate")?;
            // SAFETY: the blob is owned by entry, and is read as bytes rather
            // than assuming that Windows aligned it for u16.
            let value = unsafe { &*entry.0 };
            let size = value.CredentialBlobSize;
            ensure!(
                !value.CredentialBlob.is_null()
                    && size > 0
                    && size <= CRED_MAX_CREDENTIAL_BLOB_SIZE
                    && size.is_multiple_of(2),
                "invalid Windows profile credential"
            );
            let bytes = unsafe { std::slice::from_raw_parts(value.CredentialBlob, size as usize) };
            let units = Zeroizing::new(
                bytes
                    .chunks_exact(2)
                    .map(|b| u16::from_le_bytes([b[0], b[1]]))
                    .collect::<Vec<_>>(),
            );
            Ok(Zeroizing::new(
                String::from_utf16(&units).context("invalid Windows profile credential")?,
            ))
        }

        pub fn write(&self, uri: &str, replace: bool) -> Result<()> {
            let mut units = Zeroizing::new(uri.encode_utf16().collect::<Vec<_>>());
            let size = units.len() * 2;
            ensure!(
                size <= CRED_MAX_CREDENTIAL_BLOB_SIZE as usize,
                "profile URI exceeds the Windows limit of 1280 UTF-16 code units"
            );
            if self.entry()?.is_some() && !replace {
                bail!("credential target already exists");
            }
            let mut owner = wide(OWNER);
            let entry = CREDENTIALW {
                Type: CRED_TYPE_GENERIC,
                TargetName: self.target.as_ptr().cast_mut(),
                UserName: owner.as_mut_ptr(),
                CredentialBlob: units.as_mut_ptr().cast(),
                CredentialBlobSize: size as u32,
                Persist: CRED_PERSIST_LOCAL_MACHINE,
                ..Default::default()
            };
            // SAFETY: all buffers outlive this synchronous write; the blob
            // holds UTF-16LE without a trailing terminator.
            if unsafe { CredWriteW(&entry, 0) } == 0 {
                return Err(io::Error::last_os_error())
                    .context("Windows Credential Manager write failed");
            }
            Ok(())
        }

        pub fn forget(&self) -> Result<()> {
            self.entry()?.context("profile credential missing")?;
            // SAFETY: only the checked, application-scoped target is supplied.
            if unsafe { CredDeleteW(self.target.as_ptr(), CRED_TYPE_GENERIC, 0) } == 0 {
                return Err(io::Error::last_os_error())
                    .context("Windows Credential Manager deletion failed");
            }
            Ok(())
        }
    }
}
