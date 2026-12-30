//! Optional projection. Hits always resolve to authoritative project events.
use super::{Project, Receipt, Store, reconcile, review, workstream};
use anyhow::{Result, ensure};
use serde_json::{Value, json};
use sqlx::{Connection, query, query_scalar};
use std::collections::{BTreeMap, BTreeSet};

const MAX: usize = 512;
const KNOWLEDGE: &str = "commonbasis:knowledge:v1\n";
const WORK: &str = "commonbasis:workstream:v1\n";
// A non-digest term cannot collide with a searchable key. Every rebuild,
// including an older writer's, removes the project's previous marker.
const MENTION_INDEX: &str = "mentions-v1";
type Keys = BTreeSet<String>;

fn execution_digest(s: &str) -> bool {
    s.len() == 64 && s.bytes().all(|b| matches!(b, b'0'..=b'9' | b'a'..=b'f'))
}

fn receipt_keys(r: &Receipt) -> Keys {
    let mut k = Keys::from([format!("receipt:{}", r.receipt)]);
    let f = &r.finding;
    if let Some(rel) = &f.relation {
        k.insert(format!("reply:{}", rel.target()));
    }
    if let Some(s) = &f.source {
        k.insert(format!("source:{s}"));
    }
    if let Some(raw) = f.note.strip_prefix(WORK) {
        k.insert(format!("work:{}", r.event));
        if let Ok(v) = serde_json::from_str::<Value>(raw) {
            let a = &v["action"];
            for name in ["revises", "proposal", "adoption", "replaces", "request"] {
                if let Some(id) = a[name].as_i64() {
                    k.insert(format!("work:{id}"));
                }
            }
            for check in a["checks"].as_array().into_iter().flatten() {
                for u in check["uses"].as_array().into_iter().flatten() {
                    if let Some(id) = u["proposal"].as_i64() {
                        k.insert(format!("work:{id}"));
                    }
                }
                for name in check["claims"]
                    .as_array()
                    .into_iter()
                    .flatten()
                    .filter_map(Value::as_str)
                {
                    k.insert(format!("claim:{name}"));
                }
            }
        }
    } else if let Some(raw) = f.note.strip_prefix(KNOWLEDGE) {
        if let Ok(v) = serde_json::from_str::<Value>(raw) {
            for name in v["keys"]
                .as_array()
                .into_iter()
                .flatten()
                .filter_map(Value::as_str)
            {
                k.insert(format!("term:{name}"));
            }
        }
    } else {
        for text in std::iter::once(f.note.as_str()).chain(f.source.as_deref()) {
            add_words(&mut k, text);
        }
        // Match projection.ingest's plain receipt mentions for execution
        // digests. Python str.split() also separates ASCII U+001C..U+001F.
        if !f.note.starts_with("commonbasis:") && f.source.as_deref() != Some("knowledge/upkeep") {
            for token in f
                .note
                .split(|c: char| c.is_whitespace() || ('\u{1c}'..='\u{1f}').contains(&c))
                .chain(f.source.as_deref())
                .chain(f.source_revision.as_deref())
                .filter(|token| execution_digest(token))
            {
                k.insert(format!("mention:{token}"));
            }
        }
    }
    k
}

fn add_words(keys: &mut Keys, text: &str) {
    for word in super::terms::words(text) {
        keys.insert(format!("word:{}", word.to_lowercase()));
    }
}

fn review_keys(p: &review::Publication) -> Keys {
    let mut k = Keys::from([format!("claim:{}", p.change.claim.id)]);
    for s in &p.change.evidence {
        k.insert(format!("evidence:{}", s.source));
    }
    for i in &p.change.inputs {
        k.insert(format!("review:{}", i.receipt));
    }
    k
}

fn key_digest(key: &str) -> String {
    super::evidence::digest(key.as_bytes())
}

struct Lookup {
    indexed: i64,
    through: i64,
    tail: BTreeMap<String, Vec<i64>>,
    visits: usize,
}

impl Store {
    async fn catalog_range(
        &mut self,
        p: &Project,
        after: i64,
        end: i64,
        mut streams: Option<&mut workstream::StreamIndex>,
    ) -> Result<Vec<(i64, Keys)>> {
        let mut rows = Vec::new();
        for row in
            query("SELECT * FROM simplex_revision WHERE project_id=$1 AND event>$2 AND event<=$3 ORDER BY event")
                .bind(&p.id)
                .bind(after)
                .bind(end)
                .fetch_all(&mut self.db)
                .await?
        {
            let v = review::Publication::read(row)?;
            if let Some(index) = streams.as_deref_mut() {
                index.published(&v);
            }
            rows.push((v.event, review_keys(&v)));
        }
        for row in
            query("SELECT * FROM simplex_receipt WHERE project_id=$1 AND event>$2 AND event<=$3 ORDER BY event")
                .bind(&p.id)
                .bind(after)
                .bind(end)
                .fetch_all(&mut self.db)
                .await?
        {
            let r = Receipt::read(row)?;
            let mut keys = receipt_keys(&r);
            // On rebuild use the ordinary validator with all earlier
            // entries. It checks each reference at the entry's own cutoff.
            // For the bounded uncovered interval, include every candidate
            // and let the scoped workstream read finish validation.
            if r.finding.relation.is_none()
                && r.finding.note.starts_with(WORK)
                && streams.as_deref_mut().is_none_or(|index| index.record(&r).is_none())
            {
                keys.insert("work-candidate".into());
            }
            rows.push((r.event, keys));
        }
        ensure!(
            rows.len() as i64 == end - after,
            "incomplete project interval"
        );
        Ok(rows)
    }

    async fn rebuild(&mut self, p: &Project) -> Result<Value> {
        // Replace this project's cache atomically. A concurrent arrival
        // beyond the original cutoff is still read in the uncovered tail.
        let mut rows = Vec::new();
        let mut streams = workstream::StreamIndex::default();
        let mut n = 0;
        while n < p.last_event {
            let end = (n + 500).min(p.last_event);
            rows.extend(self.catalog_range(p, n, end, Some(&mut streams)).await?);
            n = end;
        }
        let mut tx = self.db.begin_with(self.begin_statement(true)).await?;
        sqlx::raw_sql(include_str!("../../migrations/catalog-002.sql"))
            .execute(&mut *tx)
            .await?;
        let updated = query(
            "INSERT INTO simplex_catalog_v2_head(project_id,covered) VALUES($1,$2)
            ON CONFLICT(project_id) DO UPDATE SET covered=excluded.covered
            WHERE simplex_catalog_v2_head.covered<=excluded.covered",
        )
        .bind(&p.id)
        .bind(n)
        .execute(&mut *tx)
        .await?;
        ensure!(updated.rows_affected() == 1, "newer catalog already built");
        query("DELETE FROM simplex_catalog_v2 WHERE project_id=$1")
            .bind(&p.id)
            .execute(&mut *tx)
            .await?;
        query("INSERT INTO simplex_catalog_v2(project_id,term,event) VALUES ($1,$2,0)")
            .bind(&p.id)
            .bind(MENTION_INDEX)
            .execute(&mut *tx)
            .await?;
        let mut count = 0;
        let entries: Vec<_> = rows
            .iter()
            .flat_map(|(e, k)| k.iter().map(move |s| (e, s)))
            .collect();
        for batch in entries.chunks(200) {
            let slots = (0..batch.len())
                .map(|i| format!("($1,${},${})", 2 * i + 2, 2 * i + 3))
                .collect::<Vec<_>>()
                .join(",");
            let sql =
                format!("INSERT INTO simplex_catalog_v2(project_id,term,event) VALUES {slots}");
            let mut q = query(&sql).bind(&p.id);
            for (e, s) in batch {
                q = q.bind(key_digest(s)).bind(**e);
            }
            count += q.execute(&mut *tx).await?.rows_affected();
        }
        tx.commit().await?;
        Ok(json!({"covered":n,"keys":count,"project":p.id}))
    }

    async fn lookup(&mut self, p: &Project, through: i64) -> Result<Lookup> {
        let schema = if self.postgres_endpoint.is_some() {
            "SELECT count(*) FROM information_schema.tables WHERE table_schema=current_schema() AND table_name IN ('simplex_catalog_v2','simplex_catalog_v2_head')"
        } else {
            "SELECT count(*) FROM sqlite_master WHERE type='table' AND name IN ('simplex_catalog_v2','simplex_catalog_v2_head')"
        };
        let tables: i64 = query_scalar(schema).fetch_one(&mut self.db).await?;
        ensure!(tables == 0 || tables == 2, "incomplete catalog, rebuild");
        let indexed = if tables == 0 {
            0
        } else {
            query_scalar::<_, i64>(
                "SELECT covered FROM simplex_catalog_v2_head WHERE project_id=$1",
            )
            .bind(&p.id)
            .fetch_optional(&mut self.db)
            .await?
            .unwrap_or(0)
            .min(through)
        };
        ensure!(
            (0..=MAX as i64).contains(&(through - indexed)),
            "incomplete: refresh catalog to cover unindexed events"
        );
        let mut tail = BTreeMap::<String, Vec<i64>>::new();
        for (e, keys) in self.catalog_range(p, indexed, through, None).await? {
            for key in keys {
                tail.entry(key).or_default().push(e);
            }
        }
        Ok(Lookup {
            indexed,
            through,
            tail,
            visits: 0,
        })
    }
}

#[derive(serde::Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Request {
    at: Option<String>,
    #[serde(default)]
    keys: Vec<String>,
    // Older clients must reject an exact mention search rather than quietly
    // returning zero matches. Leave the field out on legacy requests.
    #[serde(default)]
    expect_mentions: bool,
    proposal: Option<i64>,
    #[serde(default)]
    follow: bool,
    #[serde(default)]
    replies: bool,
    select: Option<String>,
}

impl Store {
    // Consume the connection. No scoped history may be used to publish or
    // leaked into a subsequent operation on a long-lived Store.
    pub async fn catalog(
        mut self,
        p: &Project,
        req: Request,
        projection: Option<&std::path::Path>,
    ) -> Result<Value> {
        let through = match req.at {
            Some(pin) => self.cutoff(p, &pin, false).await?,
            None => p.last_event,
        };
        let rev = review::head(&mut self.db, &p.id, through).await?;
        let pin = format!("at:{}:{rev}:{through}", p.id);
        ensure!(
            projection.is_none() || req.proposal.is_some(),
            "proposal required"
        );
        let mut keys = Keys::new();
        for key in req.keys {
            if let Some(text) = key.strip_prefix("text:") {
                add_words(&mut keys, text);
            } else {
                if let Some(identity) = key.strip_prefix("mention:") {
                    ensure!(
                        req.expect_mentions && execution_digest(identity),
                        "mention requires expect_mentions and a lowercase execution digest"
                    );
                }
                keys.insert(key);
            }
        }
        ensure!(keys.len() <= MAX, "split the lookup");
        if let Some(e) = req.proposal {
            keys.insert(format!("work:{e}"));
            keys.insert("work-candidate".into());
        }
        if let Some(claim) = &req.select {
            ensure!(
                keys.is_empty() && req.proposal.is_none(),
                "one selector required"
            );
            keys.insert(format!("claim:{claim}"));
        }
        if keys.is_empty() {
            return Ok(json!({"pin":pin,"actor":self.actor}));
        }
        let mut ix = self.lookup(p, through).await?;
        let mut events = BTreeSet::new();
        let mut seen = Keys::new();
        let mut reports = Vec::new();
        let mut history = Vec::new();
        while !keys.is_empty() {
            ensure!(
                seen.len() + keys.len() <= MAX * 4,
                "incomplete: split the lookup"
            );
            let mut add = BTreeSet::new();
            let batch = std::mem::take(&mut keys);
            for key in &batch {
                if let Some(ids) = ix.tail.get(key) {
                    add.extend(ids);
                }
            }
            if ix.indexed > 0 {
                // Probe the version in the very same statement as every
                // indexed read. Under READ COMMITTED an older rebuild could
                // otherwise replace the index between the check and the hit.
                let check = if req.expect_mentions {
                    format!(
                        "UNION ALL SELECT CAST(0 AS BIGINT) WHERE NOT EXISTS (
                         SELECT 1 FROM simplex_catalog_v2
                         WHERE project_id=$1 AND term='{MENTION_INDEX}' AND event=0)"
                    )
                } else {
                    String::new()
                };
                let terms = batch.iter().map(|k| key_digest(k)).collect::<Vec<_>>();
                for group in terms.chunks(200) {
                    let slots = (3..group.len() + 3)
                        .map(|n| format!("${n}"))
                        .collect::<Vec<_>>()
                        .join(",");
                    let sql = format!(
                        "SELECT event FROM simplex_catalog_v2 WHERE project_id=$1 AND term IN ({slots}) AND event<=$2 {check} LIMIT 6145"
                    );
                    let mut read = query_scalar(&sql).bind(&p.id).bind(ix.indexed);
                    for term in group {
                        read = read.bind(term);
                    }
                    let ids: Vec<i64> = read.fetch_all(&mut self.db).await?;
                    ensure!(
                        !ids.contains(&0),
                        "incomplete execution mentions: run rebuild-catalog with this client"
                    );
                    ix.visits += ids.len();
                    ensure!(
                        ix.visits <= MAX * 12,
                        "incomplete: narrow the keys or split the investigation"
                    );
                    add.extend(ids);
                }
            }
            seen.extend(batch);
            add.retain(|id| events.insert(*id));
            ensure!(events.len() <= MAX, "incomplete: split the investigation");
            if add.is_empty() {
                break;
            }
            let mut receipts = self
                .receipts_at(p, &add.iter().copied().collect::<Vec<_>>())
                .await?;
            for event in add {
                if let Some(r) = receipts.remove(&event) {
                    if req.proposal.is_some() {
                        keys.extend(
                            receipt_keys(&r)
                                .into_iter()
                                .filter(|s| s.starts_with("work:") || s.starts_with("claim:")),
                        );
                        if r.finding.note.starts_with(WORK)
                            && serde_json::from_str::<Value>(&r.finding.note[WORK.len()..])
                                .is_ok_and(|v| v["action"]["kind"] == "proposal")
                            && let Some(ref src) = r.finding.source
                        {
                            keys.insert(format!("evidence:{src}"));
                        }
                    }
                    if req.follow || req.replies || req.proposal.is_some() {
                        keys.insert(format!("reply:{}", r.receipt));
                        if let Some(rel) = &r.finding.relation {
                            keys.insert(format!("receipt:{}", rel.target()));
                        }
                        if req.follow {
                            keys.insert(format!("review:{}", r.receipt));
                        }
                    }
                    reports.push(r);
                } else {
                    let row =
                        query("SELECT * FROM simplex_revision WHERE project_id=$1 AND event=$2")
                            .bind(&p.id)
                            .bind(event)
                            .fetch_one(&mut self.db)
                            .await?;
                    let published = review::Publication::read(row)?;
                    if req.proposal.is_some() {
                        keys.insert(format!("claim:{}", published.change.claim.id));
                        for link in &published.change.claim.links {
                            keys.insert(format!("claim:{}", link.target));
                        }
                    }
                    history.push(published);
                }
            }
            keys.retain(|key| !seen.contains(key));
        }
        let mut loaded = events.len();
        let result = if let Some(claim) = req.select {
            let chosen = history
                .into_iter()
                .filter(|r| r.change.claim.id == claim)
                .max_by_key(|r| r.event);
            let mut receipt = None;
            let mut challenges = Vec::new();
            if let Some(r) = chosen {
                let first = r
                    .change
                    .inputs
                    .first()
                    .ok_or_else(|| anyhow::anyhow!("empty selection"))?;
                ensure!(
                    first.part.is_none() && first.disposition == review::Disposition::Incorporated,
                    "no full selection"
                );
                receipt = Some(first.receipt);
                // A change of selection cannot silence a late objection to
                // an earlier input. Use native whole and excerpt dispositions.
                let mut readings = BTreeMap::from([(claim, r.into_reading(rev))]);
                let related = self
                    .attach_challenges(p, rev, through, &mut readings)
                    .await?;
                loaded += related.len();
                ensure!(
                    loaded <= MAX,
                    "incomplete: too many inputs and replies to this selection"
                );
                for pending in readings
                    .into_values()
                    .flat_map(|v| v.challenges.unwrap_or_default())
                {
                    let target = pending.finding.relation.as_ref().unwrap().target();
                    let kind = related
                        .get(&target)
                        .and_then(|r| r.finding.note.strip_prefix(KNOWLEDGE))
                        .and_then(|s| serde_json::from_str::<Value>(s).ok())
                        .and_then(|obj| obj["kind"].as_str().map(str::to_owned));
                    challenges.push(json!({"report":pending,"target":target,"input":kind}));
                }
            }
            json!({"selected":receipt, "challenges":challenges})
        } else if let Some(event) = req.proposal {
            ensure!(events.contains(&event), "proposal not found");
            self.scope = Some(
                events
                    .iter()
                    .map(i64::to_string)
                    .collect::<Vec<_>>()
                    .join(","),
            );
            if let Some(path) = projection {
                json!(
                    self.reconcile(p, reconcile::Input::File(path), through, None)
                        .await?
                )
            } else {
                json!(
                    self.workstream(p, workstream::Query::Event(event), through)
                        .await?
                )
            }
        } else {
            reports.sort_by_key(|r| r.event);
            history.sort_by_key(|r| r.event);
            json!({"reports":reports,"history":history})
        };
        let stats = json!({"indexed":ix.indexed,"scanned":ix.through-ix.indexed,"hits":ix.visits,"loaded":loaded,"keys":seen.len()});
        Ok(json!({"pin":pin,"cost":stats,"result":result}))
    }

    pub async fn rebuild_catalog(mut self, p: &Project) -> Result<Value> {
        self.rebuild(p).await
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::from_value;
    use uuid::Uuid;

    async fn sample(id: &str, indexed: i64) -> Result<(Store, Project)> {
        let mut store = Store::open("sqlite::memory:", true).await?;
        let project = store.create("mentions").await?;
        for finding in [
            json!({"note":"see revision", "source":"log", "source_revision":id}),
            json!({"note":"see source", "source":id}),
            json!({"note":format!("see\u{1e}{id}\u{a0}here")}),
            json!({"note":format!("punctuation ({id})"), "source":format!("source/{id}")}),
            json!({"note":id.to_uppercase()}),
            json!({"note":id, "source":"knowledge/upkeep"}),
            json!({"note":format!("commonbasis:unknown {id}")}),
        ] {
            let receipt = store
                .submit(
                    &project,
                    from_value(finding)?,
                    Uuid::new_v4(),
                    "run",
                    "test",
                )
                .await?;
            if receipt.event == indexed {
                let head = store.project(&project.id).await?;
                store.rebuild(&head).await?;
            }
        }
        let p = store.project(&project.id).await?;
        Ok((store, p))
    }

    #[tokio::test]
    async fn exact_mentions_agree_across_index_tail_and_cutoff() -> Result<()> {
        let id = "ab".repeat(32);
        for (indexed, end) in [(0, 7), (1, 7), (7, 7), (7, 2), (7, 0)] {
            let (store, p) = sample(&id, indexed).await?;
            let request = from_value(json!({
                "expect_mentions":true, "keys":[format!("mention:{id}")],
                "at":format!("at:{}:0:{end}",p.id)
            }))?;
            let answer = store.catalog(&p, request, None).await?;
            let events: Vec<_> = answer["result"]["reports"]
                .as_array()
                .unwrap()
                .iter()
                .map(|r| r["event"].as_i64().unwrap())
                .collect();
            assert_eq!(events, (1..=end.min(3)).collect::<Vec<_>>());
            assert_eq!(answer["cost"]["scanned"], end - indexed.min(end));
        }
        let (store, p) = sample(&id, 0).await?;
        let missing_flag = from_value(json!({"keys":[format!("mention:{id}")]}))?;
        assert!(store.catalog(&p, missing_flag, None).await.is_err());
        Ok(())
    }

    #[tokio::test]
    async fn older_catalog_cannot_certify_an_empty_mention_search() -> Result<()> {
        let id = "ab".repeat(32);
        for (mentions, end) in [(true, 1), (true, 7), (false, 7)] {
            let (mut store, p) = sample(&id, 1).await?;
            // Simulate a legacy rebuild of this project only. A current
            // marker in another project and matching tail events cannot help.
            let other = store.create("other").await?;
            store.rebuild(&other).await?;
            let key = format!("mention:{id}");
            query("DELETE FROM simplex_catalog_v2 WHERE project_id=$1 AND term IN ($2,$3)")
                .bind(&p.id)
                .bind(MENTION_INDEX)
                .bind(key_digest(&key))
                .execute(&mut store.db)
                .await?;
            if mentions {
                let request = from_value(json!({
                    "expect_mentions":true, "keys":[key], "at":format!("at:{}:0:{end}",p.id)
                }))?;
                let err = store.catalog(&p, request, None).await.unwrap_err();
                assert!(err.to_string().contains("rebuild-catalog"));
            } else {
                let request = from_value(json!({"keys":["word:revision"]}))?;
                let answer = store.catalog(&p, request, None).await?;
                assert_eq!(answer["result"]["reports"][0]["event"], 1);
            }
        }
        Ok(())
    }
}
