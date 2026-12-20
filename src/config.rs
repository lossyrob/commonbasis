use anyhow::{Context, Result, ensure};
use clap::Subcommand;
use percent_encoding::{NON_ALPHANUMERIC, utf8_percent_encode};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use simplex::store::SchemaMode;
use std::{
    collections::BTreeMap,
    env, fs,
    io::Write,
    path::{Path, PathBuf},
};
use url::Url;

#[derive(Subcommand)]
pub enum Backend {
    /// Register a PostgreSQL connection locally. Does not change the default.
    Add {
        name: String,
        /// postgresql://user@host:port/database (no password or query string).
        #[arg(long)]
        postgres: String,
        #[arg(long, default_value = "SIMPLEX_PG_PASSWORD")]
        password_env: String,
        /// PEM certificate authority for a privately issued server certificate.
        #[arg(long)]
        ca_cert: Option<PathBuf>,
    },
    /// Select a registered profile or the built-in "local" SQLite store.
    Default { name: String },
    /// Show the machine's profiles and default without opening a connection.
    List,
}

#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Profile {
    postgres: String,
    password_env: String,
    ca_cert: Option<PathBuf>,
}

impl Profile {
    fn endpoint(&self) -> Result<Url> {
        let url = Url::parse(&self.postgres).context("invalid PostgreSQL URL")?;
        ensure!(
            matches!(url.scheme(), "postgres" | "postgresql")
                && url.host_str().is_some_and(|h| !h.contains('%'))
                && !url.username().is_empty()
                && !url.path().trim_matches('/').is_empty()
                && url.password().is_none()
                && url.query().is_none()
                && url.fragment().is_none(),
            "use postgresql://user@host:port/database without password or options"
        );
        ensure!(
            !self.password_env.is_empty() && !self.password_env.contains(['=', '\0']),
            "invalid password environment variable name"
        );
        Ok(url)
    }

    fn connection_url(&self) -> Result<String> {
        let mut url = self.endpoint()?;
        let password = env::var(&self.password_env)
            .with_context(|| format!("set {} for this PostgreSQL profile", self.password_env))?;
        ensure!(!password.is_empty(), "empty PostgreSQL password");
        url.query_pairs_mut()
            .append_pair("sslmode", "verify-full")
            .append_pair("password", &password);
        if let Some(path) = &self.ca_cert {
            url.query_pairs_mut()
                .append_pair("sslrootcert", path.to_str().context("invalid CA path")?);
        }
        Ok(url.into())
    }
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
        match command {
            Backend::List => unreachable!("handled without a writer lock"),
            Backend::Default { name } => {
                config.profile(Some(&name))?;
                config.default = Some(name);
            }
            Backend::Add {
                name,
                postgres,
                password_env,
                ca_cert,
            } => {
                ensure!(
                    !name.trim().is_empty() && name == name.trim() && name != "local",
                    "choose a profile name other than local"
                );
                ensure!(
                    !config.profiles.contains_key(&name),
                    "backend already exists: {name}"
                );
                let profile = Profile {
                    postgres,
                    password_env,
                    ca_cert: ca_cert.map(std::path::absolute).transpose()?,
                };
                profile.endpoint()?;
                config.profiles.insert(name, profile);
            }
        }
        let mut tmp = tempfile::NamedTempFile::new_in(home)?;
        tmp.write_all(toml::to_string(&config)?.as_bytes())?;
        tmp.persist(home.join("config.toml"))?;
        Ok(config.list())
    }

    fn profile(&self, name: Option<&str>) -> Result<Option<&Profile>> {
        match name.or(self.default.as_deref()) {
            Some("local") | None => Ok(None),
            Some(name) => self
                .profiles
                .get(name)
                .map(Some)
                .with_context(|| format!("unknown backend: {name}")),
        }
    }

    pub fn connection(&self, home: &Path, name: Option<&str>, mode: SchemaMode) -> Result<String> {
        if let Some(profile) = self.profile(name)? {
            return profile.connection_url();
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
        Ok(format!("sqlite:{name}?mode={mode}"))
    }
}
