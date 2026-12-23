//! A receipt pins the source; only explicitly retained bytes enter the store.
use super::{Finding, Project, Store};
use anyhow::{Context, Result, ensure};
use serde::de::{Error, MapAccess, Visitor};
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use sqlx::{AnyConnection, query, query_scalar};
use std::collections::HashMap;
use std::path::{Component, Path};
use std::{fs::File, io::Read};
use uuid::Uuid;

const MAX_BYTES: usize = 8 * 1024 * 1024;

#[derive(Clone, Serialize, Deserialize, PartialEq)]
pub struct Attachment {
    pub sha256: String,
    pub retained: bool,
}

pub(super) fn digest(bytes: &[u8]) -> String {
    format!("{:x}", Sha256::digest(bytes))
}

impl Attachment {
    pub fn from_bytes(content: &[u8]) -> Self {
        Self {
            sha256: digest(content),
            retained: true,
        }
    }

    fn verify(&self, bytes: &[u8]) -> Result<()> {
        ensure!(bytes.len() <= MAX_BYTES, "evidence exceeds 8 MiB");
        ensure!(
            digest(bytes) == self.sha256,
            "evidence_mismatch: expected SHA-256 {}",
            self.sha256
        );
        Ok(())
    }
}

pub fn read_bytes(path: &Path) -> Result<Vec<u8>> {
    ensure!(
        path.is_file(),
        "evidence_unavailable: expected a regular file"
    );
    let mut bytes = Vec::new();
    File::open(path)
        .context("evidence_unavailable: cannot open file")?
        .take(MAX_BYTES as u64 + 1)
        .read_to_end(&mut bytes)
        .context("evidence_unavailable: cannot read file")?;
    ensure!(bytes.len() <= MAX_BYTES, "evidence exceeds 8 MiB");
    Ok(bytes)
}

pub(super) fn validate(finding: &Finding, content: Option<&[u8]>) -> Result<()> {
    let Some(attachment) = &finding.evidence else {
        ensure!(content.is_none(), "missing attachment metadata");
        return Ok(());
    };
    ensure!(
        [&finding.source, &finding.source_revision]
            .iter()
            .all(|v| v.as_ref().is_some_and(|text| !text.trim().is_empty())),
        "evidence requires a nonempty source and revision"
    );
    ensure!(
        attachment.retained == content.is_some(),
        "retention choice does not match supplied bytes"
    );
    ensure!(
        attachment.sha256.len() == 64
            && attachment
                .sha256
                .bytes()
                .all(|b| b.is_ascii_hexdigit() && !b.is_ascii_uppercase()),
        "expected a lowercase SHA-256 digest"
    );
    if let Some(bytes) = content {
        attachment.verify(bytes)?;
    }
    Ok(())
}

pub(super) async fn retain(
    db: &mut AnyConnection,
    project: &str,
    attachment: &Attachment,
    bytes: &[u8],
) -> Result<()> {
    let inserted = query(
        "INSERT INTO simplex_evidence (project_id, sha256, content) VALUES ($1,$2,$3)
         ON CONFLICT (project_id, sha256) DO NOTHING",
    )
    .bind(project)
    .bind(&attachment.sha256)
    .bind(bytes)
    .execute(&mut *db)
    .await?;
    if inserted.rows_affected() == 0 {
        retained(db, project, attachment).await?;
    }
    Ok(())
}

async fn retained(
    db: &mut AnyConnection,
    project: &str,
    attachment: &Attachment,
) -> Result<Vec<u8>> {
    let bytes: Vec<u8> =
        query_scalar("SELECT content FROM simplex_evidence WHERE project_id=$1 AND sha256=$2")
            .bind(project)
            .bind(&attachment.sha256)
            .fetch_optional(db)
            .await?
            .context("evidence_unavailable: retained content missing")?;
    attachment.verify(&bytes)?;
    Ok(bytes)
}

#[derive(Deserialize)]
struct Archive {
    #[serde(deserialize_with = "unique_paths")]
    archive_paths: HashMap<String, String>,
}

fn unique_paths<'de, D: serde::Deserializer<'de>>(
    deserializer: D,
) -> Result<HashMap<String, String>, D::Error> {
    struct Paths;
    impl<'de> Visitor<'de> for Paths {
        type Value = HashMap<String, String>;

        fn expecting(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
            f.write_str("a unique mapping from source locators to archive paths")
        }

        fn visit_map<A: MapAccess<'de>>(self, mut map: A) -> Result<Self::Value, A::Error> {
            let mut paths = HashMap::new();
            while let Some((source, path)) = map.next_entry()? {
                if paths.insert(source, path).is_some() {
                    return Err(A::Error::custom("ambiguous source in archive"));
                }
            }
            Ok(paths)
        }
    }
    deserializer.deserialize_map(Paths)
}

// Only a reader-supplied archive authorizes file access. The submitted locator
// is an opaque key, never a path to open or a URL to fetch.
fn archived(manifest: &Path, source: &str) -> Result<Vec<u8>> {
    let index: Archive =
        serde_json::from_slice(&read_bytes(manifest)?).context("invalid evidence archive")?;
    let relative = index
        .archive_paths
        .get(source)
        .context("evidence_unavailable: exact source not mapped in archive")?;
    ensure!(
        !relative.is_empty()
            && Path::new(relative)
                .components()
                .all(|c| matches!(c, Component::Normal(_))),
        "expected a relative path inside the archive"
    );
    let root = manifest
        .canonicalize()?
        .parent()
        .context("missing archive root")?
        .to_owned();
    let path = root
        .join(relative)
        .canonicalize()
        .context("evidence_unavailable: mapped file missing")?;
    ensure!(path.starts_with(&root), "mapped file outside archive");
    read_bytes(&path)
}

impl Store {
    pub async fn evidence(
        &mut self,
        project: &Project,
        id: Uuid,
        through: i64,
        archive: Option<&Path>,
    ) -> Result<(Finding, Vec<u8>)> {
        let receipt = self.receipt(project, id).await?;
        ensure!(
            receipt.event <= through && through <= project.last_event,
            "receipt not available at this pin"
        );
        let finding = receipt.finding;
        let attachment = finding
            .evidence
            .as_ref()
            .context("evidence_unavailable: no pinned bytes or reference")?;
        let bytes = if attachment.retained {
            ensure!(archive.is_none(), "omit --archive for retained evidence");
            retained(&mut self.db, &project.id, attachment).await?
        } else {
            let archive =
                archive.context("evidence_unavailable: supply a trusted --archive manifest")?;
            let source = finding
                .source
                .as_deref()
                .context("missing evidence locator")?;
            let bytes = archived(archive, source)?;
            attachment.verify(&bytes)?;
            bytes
        };
        Ok((finding, bytes))
    }
}
