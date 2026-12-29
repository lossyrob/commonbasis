//! Keep the routes and identities in a successful reply. Select fields explicitly:
//! notes, passages, part keys, locators and reasons may all contain private text.
use serde_json::{Value, json};
use std::collections::BTreeSet;
use uuid::Uuid;

fn fields(data: &Value, names: &[&str]) -> Value {
    names
        .iter()
        .filter_map(|&key| data.get(key).map(|v| (key, v.clone())))
        .collect()
}

fn rows(data: &Value) -> &[Value] {
    data.as_array().map_or(&[], Vec::as_slice)
}

fn each(data: &Value, map: impl FnMut(&Value) -> Value) -> Value {
    Value::Array(rows(data).iter().map(map).collect())
}

fn keyed(data: &Value, mut map: impl FnMut(&str, &Value) -> Value) -> Value {
    data.as_object()
        .into_iter()
        .flatten()
        .map(|(id, value)| (id, map(id, value)))
        .collect()
}

#[derive(Default)]
struct Index {
    receipts: BTreeSet<String>,
    claims: BTreeSet<String>,
    revisions: BTreeSet<i64>,
}

impl Index {
    fn receipt_id(&mut self, id: &Value) {
        if let Some(id) = id.as_str() {
            self.receipts.insert(id.to_owned());
        }
    }

    fn claim_ids(&mut self, ids: &Value) {
        self.claims.extend(
            rows(ids)
                .iter()
                .filter_map(Value::as_str)
                .map(str::to_owned),
        );
    }

    fn revision(&mut self, rev: &Value) {
        self.revisions.extend(rev.as_i64());
    }

    fn receipt(&mut self, data: &Value) -> Value {
        self.receipt_id(&data["receipt"]);
        let mut out = fields(
            data,
            &[
                "receipt",
                "event",
                "actor",
                "run",
                "request",
                "received_under",
            ],
        );
        let finding = &data["finding"];
        if let Some(basis) = finding.get("basis") {
            out["basis"] = basis.clone();
        }
        if let Some(relation) = finding["relation"].as_object() {
            for target in relation.values() {
                self.receipt_id(target);
            }
            out["relation"] = finding["relation"].clone();
        }
        // A locator names a possible endpoint. Only a context hit establishes
        // that the store actually followed it.
        if finding["relation"].is_null()
            && finding["source_revision"].is_null()
            && let Some(locator) = finding["source"]
                .as_str()
                .and_then(|s| s.strip_prefix("commonbasis:relevance:v1:"))
            && let Some((id, target)) = locator.split_once(':')
            && let Some((kind @ ("source" | "topic"), name)) = target.split_once(':')
            && !name.trim().is_empty()
            && let Ok(id) = Uuid::parse_str(id)
        {
            self.receipts.insert(id.to_string());
            out["locator_receipt"] = json!(id);
            out["locator_kind"] = json!(kind);
        }
        if !finding["part"].is_null() {
            out["partial"] = json!(true);
        }
        if !finding["evidence"].is_null() {
            out["evidence"] = fields(&finding["evidence"], &["retained", "sha256"]);
        }
        out
    }

    // Inputs, report judgments, account evaluations and plan selections
    // share these fields. Their parent supplies any omitted identities.
    fn selection(&mut self, data: &Value) -> Value {
        self.receipt_id(&data["receipt"]);
        self.revision(&data["revision"]);
        if let Some(id) = data["claim"].as_str() {
            self.claims.insert(id.to_owned());
        }
        let mut out = fields(
            data,
            &["receipt", "event", "claim", "revision", "disposition"],
        );
        if !data["part"].is_null() {
            out["partial"] = json!(true);
        }
        out
    }

    fn parts(&mut self, data: &Value) -> Value {
        Value::Array(
            data.as_object()
                .into_iter()
                .flat_map(|m| m.values())
                .map(|v| self.selection(v))
                .collect(),
        )
    }

    fn selected_at(&mut self, data: &Value) -> Value {
        keyed(data, |id, revision| {
            self.claims.insert(id.to_owned());
            self.revision(revision);
            revision.clone()
        })
    }

    fn link(&mut self, link: &Value) -> Value {
        if let Some(target) = link["target"].as_str() {
            self.claims.insert(target.to_owned());
        }
        self.revision(&link["revision"]);
        fields(link, &["kind", "target", "revision"])
    }

    fn routes(&mut self, data: &Value) -> Value {
        each(data, |route| {
            let mut out = fields(route, &["from", "target_last_reviewed", "target_changed"]);
            out["link"] = self.link(&route["link"]);
            self.revision(&route["target_last_reviewed"]);
            out
        })
    }

    // Shared by previews, publications, current readings and plan steps.
    fn change(&mut self, data: &Value) -> Value {
        let claim = &data["claim"];
        if let Some(id) = claim["id"].as_str() {
            self.claims.insert(id.to_owned());
        }
        let mut out = fields(claim, &["id", "kind"]);
        if !claim["links"].is_null() {
            out["links"] = each(&claim["links"], |link| self.link(link));
        }
        out["inputs"] = each(&data["inputs"], |input| self.selection(input));
        out["source_count"] = json!(rows(data.get("evidence").unwrap_or(&data["sources"])).len());
        out
    }

    fn publication(&mut self, data: &Value) -> Value {
        self.revision(&data["revision"]);
        let mut out = fields(
            data,
            &["revision", "event", "reviewer", "request", "digest"],
        );
        out["base"] = data["change"]["base"].clone();
        out["change"] = self.change(&data["change"]);
        out
    }

    fn preview(&mut self, data: &Value) -> Value {
        let mut out = fields(data, &["digest"]);
        out["base"] = data["candidate"]["base"].clone();
        out["candidate"] = self.change(&data["candidate"]);
        out["inputs"] = each(&data["inputs"], |r| self.receipt(r));
        out["challenges"] = each(&data["challenges"], |r| self.receipt(r));
        out
    }

    fn records(&mut self, data: &Value) -> Value {
        keyed(data, |id, reading| {
            self.claims.insert(id.to_owned());
            self.revision(&reading["last_reviewed"]);
            let mut out = fields(
                reading,
                &["last_reviewed", "carried_forward", "comparison_result"],
            );
            out["change"] = self.change(&reading["change"]);
            if !reading["challenges"].is_null() {
                out["challenges"] = each(&reading["challenges"], |r| self.receipt(r));
            }
            out
        })
    }

    fn timeline(&mut self, data: &Value) -> Value {
        let mut step = |s: &Value| {
            self.revision(&s["revision"]);
            let mut out = fields(s, &["event", "revision"]);
            out["change"] = self.change(s);
            out
        };
        let mut out = json!({});
        out["current"] = step(&data["current"]);
        out["earlier"] = each(&data["earlier"], step);
        out["challenges"] = each(&data["challenges"], |r| self.receipt(r));
        out
    }

    fn withdrawal(&mut self, data: &Value) -> Value {
        let mut out = fields(data, &["open_challenges", "distance", "boundary"]);
        out["withdrawal"] = self.receipt(&data["withdrawal"]);
        out["report"] = self.receipt(&data["report"]);
        out["selected_at"] = self.selected_at(&data["selected_at"]);
        out["records"] = self.records(&data["records"]);
        out["links"] = self.routes(&data["links"]);
        out["earlier_inputs"] = keyed(&data["earlier_inputs"], |_, past| {
            each(past, |entry| {
                self.revision(&entry["revision"]);
                let mut item = fields(entry, &["revision"]);
                item["inputs"] = each(&entry["inputs"], |i| self.selection(i));
                item
            })
        });
        out["input_receipts"] = keyed(&data["input_receipts"], |id, origin| {
            self.receipts.insert(id.to_owned());
            self.receipt(origin)
        });
        out
    }

    fn explanation(&mut self, data: &Value) -> Value {
        let mut out = fields(data, &["neighbors"]);
        out["routes"] = each(&data["routes"], |route| {
            self.receipt_id(&route["receipt"]);
            self.receipt_id(&route["via"]);
            for key in ["input_ids", "via_input_ids", "evidence_ids"] {
                self.claim_ids(&route[key]);
            }
            // selected_receipt echoes the selector even on a miss.
            fields(
                route,
                &[
                    "selected_receipt",
                    "receipt",
                    "via",
                    "input_ids",
                    "via_input_ids",
                    "evidence_ids",
                ],
            )
        });
        out["tracked_inputs"] = keyed(&data["tracked_inputs"], |id, tracked| {
            self.receipts.insert(id.to_owned());
            self.receipt_id(&tracked["reply_under"]);
            let mut entry = fields(tracked, &["withdrawn", "reply_under"]);
            entry["selected_at"] = self.selected_at(&tracked["selected_at"]);
            entry
        });
        out["records"] = self.records(&data["records"]);
        out["links"] = self.routes(&data["links"]);
        out
    }

    fn context(&mut self, data: &Value) -> Value {
        self.claim_ids(&data["reviewed_ids"]);
        let mut out = fields(data, &["after", "reviewed_ids"]);
        let mut count = rows(&data["reviewed_ids"]).len();
        for key in ["matches", "withdrawn_matches"] {
            count += rows(&data[key]).len();
            out[key] = each(&data[key], |hit| {
                self.receipt_id(&hit["receipt"]);
                let mut entry = fields(hit, &["receipt", "event", "withdrawn"]);
                let via = &hit["via"];
                if !via.is_null() {
                    self.receipt_id(&via["receipt"]);
                    entry["via"] = fields(via, &["receipt", "withdrawn"]);
                    if let Some(kind) = via["target"].as_object().and_then(|t| t.keys().next()) {
                        entry["via"]["kind"] = json!(kind);
                    }
                }
                entry
            });
        }
        out["notes"] = each(&data["notes"], |note| {
            let mut entry = self.receipt(&note["arrival"]);
            if !note["whole_review"].is_null() {
                entry["whole_review"] = self.selection(&note["whole_review"]);
            }
            if !note["part_reviews"].is_null() {
                entry["part_reviews"] = self.parts(&note["part_reviews"]);
            }
            entry
        });
        if let Some(explanation) = data.get("explanation") {
            out["explanation"] = self.explanation(explanation);
        }
        out["count"] = json!(count);
        out["miss"] = json!(count == 0 && data["after"] == 0 && data["next_after"].is_null());
        out
    }

    fn view(&mut self, data: &Value) -> Value {
        let account = data.get("account").unwrap_or(data);
        let mut out = fields(data, &["reviewed_only", "unlinked_pending"]);
        out["records"] = self.records(&account["claims"]);
        out["considered"] = keyed(&account["considered"], |id, review| {
            self.receipts.insert(id.to_owned());
            self.selection(review)
        });
        out["considered_parts"] = keyed(&account["considered_parts"], |id, parts| {
            self.receipts.insert(id.to_owned());
            self.parts(parts)
        });
        if let Some(threads) = data.get("threads") {
            out["threads"] = each(threads, |thread| {
                json!({"original": self.receipt(&thread["original"]),
                       "replies": each(&thread["replies"], |r| self.receipt(r))})
            });
            out["thread_count"] = json!(rows(threads).len());
        }
        out
    }
}

pub(super) fn project(op: &str, data: &mut Value) -> Value {
    let mut index = Index::default();
    let mut out = match op {
        "impact" => {
            let mut projection = fields(
                data,
                &[
                    "total",
                    "after",
                    "invalid_workstream_entries",
                    "checks_only",
                    "all_items",
                ],
            );
            if let Some(map) = data["path_claims"].as_object() {
                index
                    .claims
                    .extend(map.values().filter_map(Value::as_str).map(str::to_owned));
            }
            projection["count"] = json!(rows(&data["items"]).len());
            projection["miss"] = json!(data["total"] == 0);
            projection["items"] = each(&data["items"], |item| {
                if let Some(id) = item["claim"].as_str() {
                    index.claims.insert(id.to_owned());
                }
                let mut output = fields(
                    item,
                    &[
                        "kind",
                        "event",
                        "receipt",
                        "revision",
                        "check",
                        "route",
                        "reported",
                        "report_count",
                        "disputed_count",
                        "disputed_history",
                        "reconsider_count",
                        "open_challenges",
                        "withdrawn",
                        "omitted_steps",
                        "omitted_attention",
                        "omitted_reconsider",
                        "prior",
                    ],
                );
                output["path"] = each(&item["path"], |step| {
                    index.receipt_id(&step["receipt"]);
                    if let Some(relation) = step["objection_target"]["relation"].as_object() {
                        for target in relation.values() {
                            index.receipt_id(target);
                        }
                    }
                    for key in ["revision", "cited", "target_current"] {
                        index.revision(&step[key]);
                    }
                    fields(
                        step,
                        &[
                            "to",
                            "via",
                            "check",
                            "receipt",
                            "link",
                            "revision",
                            "cited",
                            "target_current",
                            "citation",
                            "suggested_citation",
                            "input",
                            "publication",
                            "response",
                            "suggestion",
                            "assessment",
                            "partial",
                            "disposition",
                            "open_challenge",
                            "thread_objection",
                            "objection_target",
                            "withdrawn",
                            "relies",
                        ],
                    )
                });
                output
            });
            projection
        }
        "revisit" => {
            let mut out = fields(data, &["total", "after", "matched"]);
            out["miss"] = json!(data["matched"] == false);
            out["count"] = json!(rows(&data["items"]).len());
            out["items"] = each(&data["items"], |item| {
                for k in ["claim", "target", "selected_by"] {
                    if let Some(id) = item[k].as_str() {
                        index.claims.insert(id.to_owned());
                    }
                }
                for k in [
                    "revision",
                    "before",
                    "cited",
                    "target_before",
                    "target_current",
                    "last_selection",
                ] {
                    index.revision(&item[k]);
                }
                let mut row = fields(
                    item,
                    &[
                        "kind",
                        "event",
                        "claim",
                        "revision",
                        "before",
                        "updates",
                        "relation",
                        "target",
                        "cited",
                        "target_before",
                        "target_current",
                        "at_start",
                        "at_end",
                        "open_at_start",
                        "open_at_end",
                        "receipt",
                        "root",
                        "suggested",
                        "last_selection",
                        "selections",
                        "selected_by",
                        "disposition",
                        "selection_part",
                        "part",
                        "whole_selected",
                        "withdrawn",
                        "arrived",
                        "source_match",
                    ],
                );
                for k in ["receipt", "root", "suggested"] {
                    index.receipt_id(&item[k]);
                }
                if let Some(relation) = item["relation"].as_object() {
                    for id in relation.values() {
                        index.receipt_id(id);
                    }
                }
                for name in ["anchor", "anchor_at_start"] {
                    let anchor = &item[name];
                    if !anchor.is_object() {
                        continue;
                    }
                    index.revision(&anchor["revision"]);
                    index.receipt_id(&anchor["receipt"]);
                    index.receipt_id(&anchor["source_receipt"]);
                    index.receipt_id(&anchor["original_receipt"]);
                    row[name] = fields(
                        anchor,
                        &[
                            "via",
                            "revision",
                            "receipt",
                            "source_receipt",
                            "original_receipt",
                            "source_event",
                            "withdrawn",
                        ],
                    );
                }
                row
            });
            out
        }
        "discover" => {
            let mut projection = fields(
                data,
                &["total", "after", "unmatched", "invalid_workstream_entries"],
            );
            let mut guide = fields(&data["guide"], &["not_on_page", "other_reads"]);
            guide["reads"] = each(&data["guide"]["reads"], |read| {
                fields(read, &["event", "action", "suggestion"])
            });
            projection["guide"] = guide;
            projection["miss"] = json!(data["total"] == 0);
            projection["count"] = json!(rows(&data["items"]).len());
            projection["items"] = each(&data["items"], |item| {
                index.receipt_id(&item["receipt"]);
                if let Some(id) = item["claim"].as_str() {
                    index.claims.insert(id.to_owned());
                    index.revision(&item["revision"]);
                }
                for route in rows(&item["via"]) {
                    index.revision(&route["revision"]);
                }
                fields(
                    item,
                    &[
                        "event",
                        "receipt",
                        "claim",
                        "revision",
                        "stream",
                        "exact",
                        "matched_terms",
                        "via",
                        "more_routes",
                        "target_event",
                        "latest_reply",
                        "withdrawn",
                        "thread_disputed",
                    ],
                )
            });
            projection
        }
        "context" => index.context(data),
        "find" => {
            index.claim_ids(&data["ids"]);
            let count = rows(&data["ids"]).len();
            json!({"ids":data["ids"], "count":count, "miss":count == 0})
        }
        "trace" => json!({"focus":data["focus"], "records":index.records(&data["records"]),
            "incoming": index.routes(&data["incoming"]), "outgoing": index.routes(&data["outgoing"])}),
        "plan" => json!({"focus":data["focus"], "plan":index.timeline(&data["plan"]),
            "targets":keyed(&data["targets"], |_, t| index.timeline(t))}),
        "workstream-record" => index.receipt(data),
        "workstream" => {
            // Output is already serialized. Move the complete maps rather
            // than cloning every check a second time for activity.
            let mut projection = fields(data, &["matched", "invalid"]);
            projection["streams"] = data["streams"].take();
            projection["delegation"] = data["delegation"].take();
            projection["checks"] = data["checks"].take();
            projection["entries"] = each(&data["entries"], |e| {
                index.receipt_id(&e["receipt"]);
                let mut item = fields(e, &["stream", "event", "receipt", "basis"]);
                item["kind"] = e["entry"]["action"]["kind"].clone();
                item
            });
            projection["replies"] = each(&data["replies"], |r| index.receipt(r));
            projection["records"] = index.records(&data["records"]);
            // Invalid markers are project-wide diagnostics, independent of this selector.
            projection["miss"] = json!(rows(&data["entries"]).is_empty());
            projection
        }
        "reconcile" => {
            for entry in rows(&data["thread"]) {
                index.receipt_id(&entry["receipt"]);
            }
            let mut projection = fields(
                data,
                &[
                    "receipt",
                    "thread",
                    "results_through",
                    "prefix_sha256",
                    "other_source_claims",
                ],
            );
            projection["basis"] = data["plan"]["basis"].clone();
            projection["records"] = index.records(&data["records"]);
            projection["original"] = index.records(&data["original"]);
            projection
        }
        "withdrawal" => index.withdrawal(data),
        "note" | "relate" | "receipt" => index.receipt(data),
        "preview" => index.preview(data),
        "publish" => index.publication(data),
        "preview-set" => {
            let mut out = fields(data, &["digest", "requests", "through", "reviewer"]);
            out["changes"] = each(&data["changes"], |p| index.preview(p));
            // Later candidates may cite earlier members of this uncommitted set.
            if let Some(base) = data["changes"][0]["candidate"]["base"].as_i64() {
                index.revisions.retain(|revision| *revision <= base);
            }
            out["count"] = json!(rows(&data["changes"]).len());
            out
        }
        "view" => index.view(data),
        "reports" => {
            let reports = each(&data["reports"], |report| {
                let mut item = index.receipt(&report["arrival"]);
                index.claim_ids(&report["open_challenges"]);
                item["open_challenges"] = report["open_challenges"].clone();
                item["coverage"] = report["coverage"].clone();
                item["evaluations"] = each(&report["evaluations"], |v| index.selection(v));
                item
            });
            json!({"count":rows(&reports).len(), "reports":reports})
        }
        "history" | "publish-set" => {
            let mut out = fields(data, &["digest", "after_revision"]);
            out["publications"] = each(&data["revisions"], |p| index.publication(p));
            out["count"] = json!(rows(&data["revisions"]).len());
            out
        }
        "changes" => {
            let mut out = fields(data, &["after", "after_revision", "read_through"]);
            out["events"] = each(&data["events"], |e| {
                let mut event = if e["kind"] == "receipt" {
                    index.receipt(e)
                } else {
                    index.publication(e)
                };
                event["kind"] = e["kind"].clone();
                event
            });
            out["count"] = json!(rows(&data["events"]).len());
            out
        }
        "evidence" => {
            index.receipt_id(&data["receipt"]);
            fields(data, &["receipt", "bytes", "encoding", "evidence"])
        }
        "inbox" => json!({"count":rows(&data["receipts"]).len(),
            "arrivals":each(&data["receipts"], |r| index.receipt(r))}),
        _ => json!({}),
    };
    if matches!(op, "impact" | "workstream") && data.get("guide").is_some() {
        out["guide"] = json!({"reads":each(&data["guide"]["reads"], |read| fields(read, &["action", "event"]))});
    }
    if data.get("next_after").is_some() || data.get("next_cursor").is_some() {
        out["more"] = json!(!data["next_after"].is_null() || !data["next_cursor"].is_null());
    }
    out["receipts"] = json!(index.receipts);
    out["claims"] = json!(index.claims);
    out["revisions"] = json!(index.revisions);
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    const A: &str = "00000000-0000-4000-8000-000000000001";
    const B: &str = "00000000-0000-4000-8000-000000000002";
    const C: &str = "00000000-0000-4000-8000-000000000003";

    #[test]
    fn an_empty_tail_or_withdrawn_route_is_not_a_miss() {
        let mut page = json!({"after":0, "next_after":null, "reviewed_ids":[], "matches":[],
            "withdrawn_matches":[], "notes":[]});
        assert_eq!(project("context", &mut page)["miss"], true);
        page["after"] = json!(3);
        assert_eq!(project("context", &mut page)["miss"], false);
        page["after"] = json!(0);
        page["next_after"] = json!(2);
        page["withdrawn_matches"] = json!([{"event":2, "receipt":A, "withdrawn":false,
            "via":{"receipt":B, "withdrawn":true, "target":{"source":"private path"}}}]);
        page["notes"] = json!([{"arrival":{"receipt":C, "event":3, "finding":{
            "relation":{"withdraws":B}, "note":"private note"}},
            "part_reviews":{"private excerpt":{"revision":5,"claim":"b","reason":"private reason"}}}]);
        page["explanation"] = json!({"tracked_inputs":{(C):{"reply_under":B,"selected_at":{"a":2}}},
            "routes":[], "records":{"a":{"last_reviewed":7, "change":{"claim":{"id":"a"}}}}});
        let result = project("context", &mut page);
        assert_eq!(result["more"], true);
        assert_eq!(result["miss"], false);
        assert_eq!(result["withdrawn_matches"][0]["via"]["withdrawn"], true);
        assert_eq!(result["receipts"], json!([A, B, C]));
        assert_eq!(result["claims"], json!(["a", "b"]));
        assert_eq!(result["revisions"], json!([2, 5, 7]));
        assert!(!result.to_string().contains("private"));
    }

    #[test]
    fn page_head_and_receipt_arrival_are_not_reviews() {
        let arrival = json!({"kind":"receipt", "receipt":B, "event":4, "actor":"author", "run":"original",
            "received_under":2, "finding":{"source":format!("commonbasis:relevance:v1:{A}:topic:private")}});
        let mut page = json!({"revision":9,"events":[arrival],"next_cursor":"later"});
        let first = project("changes", &mut page);
        assert_eq!(first["revisions"], json!([]));
        assert_eq!(first["receipts"], json!([A, B]));
        assert_eq!(first["events"][0]["run"], "original");
        assert!(!first.to_string().contains("private"));
        page["events"] = json!([{"kind":"publication","revision":3,"event":5,"reviewer":"editor",
            "change":{"base":2,"claim":{"id":"new","links":[{"target":"old","revision":1,
            "kind":"mentions","reason":"private"}]}, "inputs":[{"receipt":B, "part":"private",
            "disposition":"incorporated"}],"evidence":[{"passage":"private"}]}}]);
        let second = project("changes", &mut page);
        assert_eq!(second["revisions"], json!([1, 3]));
        assert_eq!(second["claims"], json!(["new", "old"]));
        assert_eq!(second["receipts"], json!([B]));
        assert_eq!(second["events"][0]["reviewer"], "editor");
        assert!(!second.to_string().contains("private"));
    }

    #[test]
    fn a_set_preview_can_cite_an_unpublished_member() {
        let mut set = json!({"changes":[
            {"candidate":{"base":1,"claim":{"id":"a"}}},
            {"candidate":{"base":2,"claim":{"id":"b","links":[
                {"target":"a","revision":2},{"target":"older","revision":1}]}}}
        ]});
        let result = project("preview-set", &mut set);
        assert_eq!(result["revisions"], json!([1]));
        assert_eq!(result["changes"][1]["candidate"]["links"][0]["revision"], 2);
    }
}
