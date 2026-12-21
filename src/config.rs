use crate::credentials::Credential;
use anyhow::{Context, Result, bail, ensure};
use clap::Subcommand;
use percent_encoding::{NON_ALPHANUMERIC, utf8_percent_encode};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use simplex::store::SchemaMode;
use std::{
    collections::BTreeMap,
    env, fs,
    io::{self, IsTerminal, Read, Write},
    path::{Path, PathBuf},
};
use url::Url;
use uuid::Uuid;
use zeroize::Zeroizing;

#[derive(Subcommand)]
pub enum Backend {
    /// Register a PostgreSQL connection locally. Does not change the default.
    Add {
        name: String,
        /// postgresql://user@host:port/database (no password or query string).
        #[arg(
            long,
            required_unless_present = "credential_stdin",
            conflicts_with = "credential_stdin"
        )]
        postgres: Option<String>,
        /// Environment variable for a password-free endpoint (default SIMPLEX_PG_PASSWORD).
        #[arg(long, requires = "postgres", conflicts_with = "credential_stdin")]
        password_env: Option<String>,
        /// Use the signed-in Azure CLI identity for PostgreSQL, without storing a token.
        #[arg(long, requires = "postgres", conflicts_with_all = ["password_env", "credential_stdin"])]
        entra: bool,
        /// Store one full PostgreSQL URI from redirected stdin in macOS Keychain or Windows Credential Manager.
        #[arg(long)]
        credential_stdin: bool,
        /// PEM certificate authority for a privately issued server certificate.
        #[arg(long)]
        ca_cert: Option<PathBuf>,
    },
    /// Replace a managed profile's URI without changing its name, CA or default.
    Rotate {
        name: String,
        #[arg(long, required = true)]
        credential_stdin: bool,
    },
    /// Delete only this managed profile's credential. Retain the profile and default.
    ForgetCredential { name: String },
    /// Select a registered profile or the built-in "local" SQLite store.
    Default { name: String },
    /// Show the machine's profiles and default without opening a connection.
    List,
}

#[derive(Serialize, Deserialize)]
#[serde(rename_all = "kebab-case")]
enum TokenProvider {
    EntraCli,
}

#[derive(Serialize, Deserialize)]
#[serde(untagged, deny_unknown_fields)]
enum Profile {
    Token {
        postgres: String,
        auth: TokenProvider,
        ca_cert: Option<PathBuf>,
    },
    Environment {
        postgres: String,
        password_env: String,
        ca_cert: Option<PathBuf>,
    },
    MacOS {
        macos_credential: Uuid,
        ca_cert: Option<PathBuf>,
    },
    Windows {
        windows_credential: Uuid,
        ca_cert: Option<PathBuf>,
    },
}

fn endpoint(raw: &str, managed: bool) -> Result<Url> {
    let mut url = Url::parse(raw).map_err(|_| anyhow::anyhow!("invalid PostgreSQL URI"))?;
    ensure!(
        matches!(url.scheme(), "postgres" | "postgresql")
            && url.host_str().is_some_and(|h| !h.contains('%'))
            && !url.username().is_empty()
            && !url.path().trim_matches('/').is_empty()
            && url.fragment().is_none(),
        "expected a PostgreSQL URI with user, host and database"
    );
    if managed {
        ensure!(
            url.password().is_some_and(|value| !value.is_empty())
                && matches!(url.query(), None | Some("sslmode=verify-full"))
                && !raw.contains(|c: char| c.is_control() || c.is_whitespace()),
            "provide a PostgreSQL password in URI userinfo; only sslmode=verify-full is supported"
        );
        for component in [
            url.username(),
            url.password().context("missing profile password")?,
            url.path(),
        ] {
            ensure!(
                component.split('%').skip(1).all(|s| s
                    .as_bytes()
                    .get(..2)
                    .is_some_and(|pair| pair.iter().all(u8::is_ascii_hexdigit)))
                    && percent_encoding::percent_decode_str(component)
                        .decode_utf8()
                        .is_ok_and(|v| !v.contains('\0')),
                "invalid PostgreSQL URI encoding"
            );
        }
        url.set_query(None);
    } else {
        ensure!(
            url.password().is_none() && url.query().is_none(),
            "use postgresql://user@host:port/database without password or options"
        );
    }
    Ok(url)
}

fn read_uri() -> Result<Zeroizing<String>> {
    ensure!(
        cfg!(any(windows, target_os = "macos")),
        "this option requires Windows Credential Manager or macOS Keychain"
    );
    let stdin = io::stdin();
    ensure!(
        !stdin.is_terminal(),
        "redirect a single UTF-8 URI to stdin; do not type secrets at the terminal"
    );
    // UTF-8 uses at most three bytes per UTF-16 code unit, plus an optional CRLF.
    let mut raw = Zeroizing::new(String::new());
    stdin
        .lock()
        .take(1280 * 3 + 3)
        .read_to_string(&mut raw)
        .map_err(|_| anyhow::anyhow!("could not read a UTF-8 profile URI"))?;
    if raw.ends_with('\n') {
        raw.pop();
        if raw.ends_with('\r') {
            raw.pop();
        }
    }
    ensure!(
        raw.encode_utf16().count() <= 1280,
        "profile URI exceeds the managed profile limit of 1280 UTF-16 code units"
    );
    endpoint(&raw, true)?;
    Ok(raw)
}

impl Profile {
    fn managed(ca_cert: Option<PathBuf>) -> Self {
        let id = Uuid::new_v4();
        if cfg!(target_os = "macos") {
            Self::MacOS {
                macos_credential: id,
                ca_cert,
            }
        } else {
            Self::Windows {
                windows_credential: id,
                ca_cert,
            }
        }
    }

    fn credential(&self, home: &Path, name: &str) -> Result<Credential> {
        match self {
            Self::Token { .. } => {
                bail!("Entra profiles use the signed-in Azure CLI, not a stored credential")
            }
            Self::Windows {
                windows_credential, ..
            } => {
                ensure!(
                    cfg!(windows),
                    "this profile requires Windows Credential Manager"
                );
                Credential::for_profile(home, name, *windows_credential)
            }
            Self::MacOS {
                macos_credential, ..
            } => {
                ensure!(
                    cfg!(target_os = "macos"),
                    "this profile requires macOS Keychain"
                );
                Credential::for_profile(home, name, *macos_credential)
            }
            Self::Environment { .. } => {
                bail!("profile uses an environment variable")
            }
        }
    }

    fn connection_url(&self, home: &Path, name: &str) -> Result<Zeroizing<String>> {
        let (url, ca_cert) = match self {
            Self::Token {
                postgres,
                auth: TokenProvider::EntraCli,
                ca_cert,
            } => {
                let mut url = endpoint(postgres, false)?;
                let token = crate::credentials::entra::access_token()?;
                url.query_pairs_mut().append_pair("password", &token);
                (url, ca_cert)
            }
            Self::Environment {
                postgres,
                password_env,
                ca_cert,
            } => {
                let mut url = endpoint(postgres, false)?;
                validate_env_name(password_env)?;
                let password = Zeroizing::new(env::var(password_env).map_err(|_| {
                    anyhow::anyhow!(
                        "set {password_env} to a UTF-8 password for this PostgreSQL profile"
                    )
                })?);
                ensure!(!password.is_empty(), "empty PostgreSQL password");
                url.query_pairs_mut().append_pair("password", &password);
                (url, ca_cert)
            }
            Self::Windows { ca_cert, .. } | Self::MacOS { ca_cert, .. } => {
                let secret = self.credential(home, name)?.read()?;
                (endpoint(&secret, true)?, ca_cert)
            }
        };
        secure_url(url, ca_cert)
    }
}

fn secure_url(mut url: Url, ca_cert: &Option<PathBuf>) -> Result<Zeroizing<String>> {
    url.query_pairs_mut().append_pair("sslmode", "verify-full");
    if let Some(path) = ca_cert {
        url.query_pairs_mut()
            .append_pair("sslrootcert", path.to_str().context("invalid CA path")?);
    }
    Ok(Zeroizing::new(url.into()))
}

fn validate_env_name(name: &str) -> Result<()> {
    ensure!(
        !name.is_empty() && !name.contains(['=', '\0']) && !name.contains("://"),
        "invalid password environment variable name"
    );
    Ok(())
}

#[derive(Default, Serialize, Deserialize)]
#[serde(default, deny_unknown_fields)]
pub struct Config {
    default: Option<String>,
    profiles: BTreeMap<String, Profile>,
}

pub fn home() -> Result<PathBuf> {
    match env::var_os("SIMPLEX_HOME") {
        Some(value) => {
            let path = PathBuf::from(value);
            ensure!(path.is_absolute(), "SIMPLEX_HOME must be absolute");
            Ok(path)
        }
        None => Ok(dirs::home_dir()
            .context("set SIMPLEX_HOME")?
            .join(".simplex")),
    }
}

pub fn create_private_dirs(path: &Path) -> Result<()> {
    let mut dirs = fs::DirBuilder::new();
    #[cfg(unix)]
    {
        use std::os::unix::fs::DirBuilderExt;
        dirs.mode(0o700);
    }
    dirs.recursive(true).create(path)?;
    Ok(())
}

impl Config {
    pub fn load(home: &Path) -> Result<Self> {
        let path = home.join("config.toml");
        match fs::read_to_string(&path) {
            Ok(text) => {
                toml::from_str(&text).map_err(|_| anyhow::anyhow!("invalid Simplex config.toml"))
            }
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => Ok(Self::default()),
            Err(e) => Err(e).with_context(|| format!("cannot read {}", path.display())),
        }
    }

    fn list(&self) -> Value {
        json!({
            "default": self.default.as_deref().unwrap_or("local"),
            "local": "sqlite", "postgres": self.profiles.keys().collect::<Vec<_>>()
        })
    }

    pub fn manage(home: &Path, command: Backend) -> Result<Value> {
        if matches!(command, Backend::List) {
            return Ok(Self::load(home)?.list());
        }
        let secret = match &command {
            Backend::Add {
                credential_stdin: true,
                ..
            }
            | Backend::Rotate {
                credential_stdin: true,
                ..
            } => Some(read_uri()?),
            _ => None,
        };
        create_private_dirs(home)?;
        // config.toml is replaced on each save; lock a stable sibling instead.
        let lock = fs::File::options()
            .read(true)
            .write(true)
            .create(true)
            .truncate(false)
            .open(home.join("config.lock"))?;
        lock.lock()
            .context("cannot lock the Simplex configuration")?;
        let mut config = Self::load(home)?;
        let mut created = None;
        match command {
            Backend::List => unreachable!("handled without a writer lock"),
            Backend::Rotate { name, .. } => {
                let uri = secret.context("rotation requires --credential-stdin")?;
                config.credential(home, &name)?.write(&uri, true)?;
                return Ok(config.list());
            }
            Backend::ForgetCredential { name } => {
                config.credential(home, &name)?.forget()?;
                return Ok(config.list());
            }
            Backend::Default { name } => {
                config.profile(&name)?;
                config.default = Some(name);
            }
            Backend::Add {
                name,
                postgres,
                password_env,
                entra,
                ca_cert,
                ..
            } => {
                ensure!(
                    !name.trim().is_empty()
                        && name == name.trim()
                        && name != "local"
                        && !name.contains("://"),
                    "choose a profile name other than local"
                );
                ensure!(
                    !config.profiles.contains_key(&name),
                    "backend already exists"
                );
                let ca_cert = ca_cert.map(std::path::absolute).transpose()?;
                let profile = if let Some(uri) = secret {
                    let profile = Profile::managed(ca_cert);
                    let entry = profile.credential(home, &name)?;
                    entry.write(&uri, false)?;
                    created = Some(entry);
                    profile
                } else {
                    let postgres = postgres.context("missing PostgreSQL endpoint")?;
                    endpoint(&postgres, false)?;
                    if entra {
                        Profile::Token {
                            postgres,
                            auth: TokenProvider::EntraCli,
                            ca_cert,
                        }
                    } else {
                        let password_env =
                            password_env.unwrap_or_else(|| "SIMPLEX_PG_PASSWORD".to_owned());
                        validate_env_name(&password_env)?;
                        Profile::Environment {
                            postgres,
                            password_env,
                            ca_cert,
                        }
                    }
                };
                config.profiles.insert(name, profile);
            }
        }
        if let Err(error) = config.save(home) {
            if let Some(entry) = created {
                entry
                    .forget()
                    .context("profile save and new credential cleanup both failed")?;
            }
            return Err(error);
        }
        Ok(config.list())
    }

    fn save(&self, home: &Path) -> Result<()> {
        let mut tmp = tempfile::NamedTempFile::new_in(home)?;
        tmp.write_all(toml::to_string(self)?.as_bytes())?;
        tmp.persist(home.join("config.toml"))?;
        Ok(())
    }

    fn profile(&self, name: &str) -> Result<Option<&Profile>> {
        match name {
            "local" => Ok(None),
            _ => self.profiles.get(name).map(Some).context("unknown backend"),
        }
    }

    fn credential(&self, home: &Path, name: &str) -> Result<Credential> {
        self.profile(name)?
            .context("local SQLite does not use a credential")?
            .credential(home, name)
    }

    pub fn connection(
        &self,
        home: &Path,
        name: Option<&str>,
        mode: SchemaMode,
        unattended_keychain: bool,
    ) -> Result<Zeroizing<String>> {
        let name = name.or(self.default.as_deref()).unwrap_or("local");
        let profile = self.profile(name)?;
        if unattended_keychain {
            #[cfg(target_os = "macos")]
            if let Some(Profile::MacOS {
                macos_credential,
                ca_cert,
            }) = profile
            {
                let secret = Credential::read_unattended(home, name, *macos_credential)?;
                return secure_url(endpoint(&secret, true)?, ca_cert);
            }
            bail!("--unattended-keychain requires a macOS Keychain profile on macOS");
        }
        if let Some(profile) = profile {
            return profile.connection_url(home, name);
        }
        let path = home.join("simplex.sqlite");
        let initialize = mode != SchemaMode::Check;
        if initialize {
            create_private_dirs(home)?;
        } else {
            ensure!(path.is_file(), "no local store; create a project first");
        }
        let mode = if initialize { "rwc" } else { "rw" };
        let name = utf8_percent_encode(
            path.to_str().context("invalid SQLite path")?,
            NON_ALPHANUMERIC,
        );
        Ok(Zeroizing::new(format!("sqlite:{name}?mode={mode}")))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn managed_uri_does_not_allow_alternate_connection_options() {
        let valid = "postgresql://user:p%40ss%3A%23@example.org/db";
        assert!(endpoint(valid, true).is_ok());
        assert!(endpoint(&format!("{valid}?sslmode=verify-full"), true).is_ok());
        for bad in [
            "?sslmode=prefer",
            "?sslmode=verify-full&sslmode=disable",
            "?host=other",
            "?password=other",
            "#fragment",
            "%00",
            "%GG",
            "%FF",
            "\nsecond line",
        ] {
            let input = format!("{valid}{bad}");
            let Err(error) = endpoint(&input, true) else {
                panic!("invalid URI was accepted");
            };
            assert!(!format!("{error:#}").contains("p%40ss"));
        }
        assert!(endpoint("postgres://user@example.org/db", true).is_err());
    }

    #[test]
    fn profile_sources_are_mutually_exclusive() {
        let environment =
            "postgres = 'postgresql://user@example.org/db'\npassword_env = 'TEST_PASSWORD'";
        let entra = "postgres = 'postgresql://user@example.org/db'\nauth = 'entra-cli'";
        let windows = format!("windows_credential = '{}'", Uuid::new_v4());
        let macos = format!("macos_credential = '{}'", Uuid::new_v4());
        for source in [environment, entra, &windows, &macos] {
            assert!(toml::from_str::<Profile>(source).is_ok());
        }
        for (first, second) in [
            (entra, "password_env = 'TEST_PASSWORD'"),
            (environment, &windows),
            (environment, &macos),
            (entra, &windows),
            (entra, &macos),
            (&windows, &macos),
        ] {
            assert!(toml::from_str::<Profile>(&format!("{first}\n{second}")).is_err());
        }
        assert!(toml::from_str::<Profile>(&entra.replace("entra-cli", "auto")).is_err());
    }

    #[test]
    fn foreign_profiles_round_trip_but_never_resolve_to_another_provider() -> Result<()> {
        let home = tempfile::tempdir()?;
        let mut config: Config = toml::from_str(&format!(
            "[profiles.win]\nwindows_credential = '{}'\n[profiles.mac]\nmacos_credential = '{}'",
            Uuid::new_v4(),
            Uuid::new_v4()
        ))?;
        config.save(home.path())?;
        config = Config::load(home.path())?;
        assert_eq!(config.list()["postgres"], json!(["mac", "win"]));
        for (name, supported, provider) in [
            ("win", cfg!(windows), "Windows Credential Manager"),
            ("mac", cfg!(target_os = "macos"), "macOS Keychain"),
        ] {
            if supported {
                continue;
            }
            config.default = Some(name.to_owned());
            assert!(
                config
                    .connection(home.path(), None, SchemaMode::CreateLocal, false)
                    .is_err_and(|err| err.to_string().contains(provider))
            );
            assert!(
                config
                    .credential(home.path(), name)
                    .is_err_and(|err| err.to_string().contains(provider))
            );
        }
        assert!(!home.path().join("simplex.sqlite").exists());
        Ok(())
    }
}
