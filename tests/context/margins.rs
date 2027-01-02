use super::{Path, Uuid, json, ok};
use std::fs;
use tempfile::TempDir;

pub fn exercise(writer: &Path, reader: &Path) {
    let project = ok(
        writer,
        &["project", "create", &format!("notes-{}", Uuid::new_v4())],
    );
    let id = project["id"].as_str().unwrap();
    let call = |home, args: &[&str]| ok(home, &[&["--project", id][..], args].concat());
    let write = |args: &[&str]| call(writer, args);
    let read = |args: &[&str]| call(reader, args);
    let report = write(&[
        "note",
        &format!("Offset rounded. {}", "é".repeat(180)),
        "--source",
        "bench.log",
        "--revision",
        "7",
        "--run",
        "witness",
    ]);
    let original = report["receipt"].as_str().unwrap();
    let app = "app/reminders.py";
    assert!(
        read(&["context", "--source", app])
            .get("margin_notes")
            .is_none()
    );
    let suggestion = write(&[
        "relate",
        original,
        "Verify fractional zones in reminders.",
        "--source",
        app,
        "--run",
        "triage",
    ]);
    let usage = suggestion["receipt"].as_str().unwrap();
    let topic = write(&[
        "relate",
        original,
        "Verify fractional offsets.",
        "--topic",
        "rollout",
    ]);
    let query = ["discover", "--source", app, "--limit", "1"];
    let first = read(&query);
    let old = first["pin"].as_str().unwrap();
    assert_eq!(first["items"][0]["event"], suggestion["event"]);
    let note = &first["margin_notes"]["notes"][0];
    assert_eq!(note["observation"]["review"], "unreviewed");
    assert_eq!(note["observation"]["thread_changes"], json!([]));
    assert_eq!(note["uses"].as_array().unwrap().len(), 1);
    let grouped = read(&["context", "fractional"]);
    assert_eq!(
        grouped["margin_notes"]["notes"].as_array().unwrap().len(),
        1
    );
    assert_eq!(
        grouped["margin_notes"]["notes"][0]["uses"]
            .as_array()
            .unwrap()
            .len(),
        2
    );
    let nearby = read(&["discover", "--source", "bench.log"]);
    assert_eq!(
        nearby["margin_notes"]["notes"][0]["uses"][0]["matched"],
        false
    );

    let tmp = TempDir::new().unwrap();
    let path = tmp.path().join("change.json");
    let review = json!({
        "project": id, "base":0,
        "claim":{"id":"rounding","kind":"observation","text":"Rounding seen.","scope":"bench"},
        "inputs":[{"receipt":original,"part":"Offset rounded.","disposition":"incorporated",
                   "reason":"Observed on bench."}],
        "evidence":[{"source":"bench.log","revision":"7","passage":"rounded","sha256":"auto"}],
        "reason":"Read the log.", "holds":"Bench only.", "unknown":"Other runs", "next":"Check build."
    });
    fs::write(&path, serde_json::to_vec(&review).unwrap()).unwrap();
    let path = path.to_str().unwrap();
    let preview = write(&["preview", path]);
    write(&[
        "publish",
        path,
        "--digest",
        preview["digest"].as_str().unwrap(),
    ]);
    write(&["note", "Only on mobile.", "--corrects", original]);
    let correction = write(&["note", "Only on local fallback.", "--corrects", original]);
    let objection = write(&["note", "Different renderer.", "--challenges", usage]);
    write(&[
        "note",
        "Same renderer on restart.",
        "--corrects",
        objection["receipt"].as_str().unwrap(),
    ]);
    write(&[
        "note",
        "Wrong zones.",
        "--withdraws",
        usage,
        "--part",
        "fractional zones",
    ]);
    let current = read(&query);
    let margins = &current["margin_notes"];
    for q in [
        &["context", "--source", app, "--explain"][..],
        &["discover", "reminders", "--limit", "1"],
        &["context", "in reminders"],
    ] {
        assert_eq!(&read(q)["margin_notes"], margins);
    }
    let observation = &margins["notes"][0]["observation"];
    assert_eq!(observation["receipt"], original);
    assert_eq!(observation["run"], "witness");
    assert_eq!(observation["actor"], report["actor"]);
    assert_eq!(observation["source"], "bench.log");
    assert_eq!(observation["source_revision"], "7");
    assert_eq!(observation["clipped"], true);
    assert!(observation["excerpt"].as_str().unwrap().ends_with("é…"));
    assert_eq!(observation["review"], "parts_only");
    assert_eq!(observation["other_changes"], 1);
    assert_eq!(observation["omitted_on_receipt"]["corrections"], 1);
    assert_eq!(
        observation["thread_changes"][0]["receipt"],
        correction["receipt"]
    );
    let proposal = &margins["notes"][0]["uses"][0]["proposal"];
    assert_eq!(proposal["review"], "unreviewed");
    assert_eq!(proposal["run"], "triage");
    assert_eq!(proposal["excerpt"], suggestion["finding"]["note"]);
    let changes = &proposal["thread_changes"];
    assert_eq!(changes[0]["relation"]["challenges"], usage);
    assert_eq!(changes[1]["relation"]["corrects"], objection["receipt"]);
    assert_eq!(changes[2]["part"], "fractional zones");
    assert!(proposal.get("omitted_on_receipt").is_none());

    // A newer partial withdrawal can displace a whole withdrawal from
    // the preview. Do not present the withdrawn correction as current.
    write(&[
        "note",
        "Wrong build.",
        "--withdraws",
        correction["receipt"].as_str().unwrap(),
    ]);
    write(&[
        "note",
        "Rounding uncertain.",
        "--withdraws",
        original,
        "--part",
        "rounded",
    ]);
    for command in ["context", "discover"] {
        let page = read(&[command, "--source", app, "--limit", "1"]);
        let report = &page["margin_notes"]["notes"][0]["observation"];
        assert_eq!(
            report["thread_changes"][0]["receipt"],
            correction["receipt"]
        );
        assert_eq!(report["thread_changes"][0]["withdrawn"], true);
        assert_eq!(report["thread_changes"][1]["part"], "rounded");
        assert_eq!(report["thread_changes"][1]["withdrawn"], false);
        assert_eq!(report["other_changes"], 2);
    }
    let previous = read(&[&query[..], &["--at", current["pin"].as_str().unwrap()]].concat());
    assert_eq!(previous, current);
    assert_eq!(observation["thread_changes"][0]["withdrawn"], false);

    // A no-change review of the use leaves the report's partial coverage alone.
    let mut scope = review;
    scope["base"] = json!(1);
    scope["claim"] = json!({"id":"rollout-scope","kind":"assessment","text":"Scope uncertain.","scope":"rollout"});
    scope["inputs"] = json!([{"receipt":topic["receipt"],"disposition":"no_change","reason":"Only tested on the bench."}]);
    fs::write(path, serde_json::to_vec(&scope).unwrap()).unwrap();
    let preview = write(&["preview", path]);
    write(&[
        "publish",
        path,
        "--digest",
        preview["digest"].as_str().unwrap(),
    ]);
    for command in ["discover", "context"] {
        let page = read(&[command, "--topic", "rollout", "--limit", "1"]);
        if command == "discover" {
            assert_eq!(page["items"][0]["claim"], "rollout-scope");
            assert_eq!(page["items"][0]["via"][0]["route"], "selected_input");
            assert_eq!(
                page["margin_notes"]["notes"][0]["observation"]["thread_changes"][0]["withdrawn"],
                true
            );
        }
        let note = &page["margin_notes"]["notes"][0];
        assert_eq!(note["observation"]["review"], "parts_only");
        assert_eq!(note["uses"][0]["proposal"]["review"], "whole_selected");
    }

    write(&["note", "Obsolete reminder path.", "--withdraws", usage]);
    let retired = read(&query);
    assert_eq!(retired["margin_notes"]["notes"], json!([]));
    assert_eq!(
        retired["margin_notes"]["retired"][0]["suggestion_withdrawn"],
        true
    );
    assert!(!retired.to_string().contains("Offset rounded."));
    let direct = read(&["context", "--receipt", original]);
    assert_eq!(direct["matches"][0]["via"], json!(null));
    assert_eq!(direct["margin_notes"]["retired"][0]["suggestion"], usage);
    let live = &direct["margin_notes"]["notes"][0]["uses"];
    assert_eq!(live.as_array().unwrap().len(), 1);
    assert_eq!(live[0]["proposal"]["receipt"], topic["receipt"]);
    let rollout = ["discover", "--topic", "rollout", "--limit", "1"];
    let before = read(&rollout);
    let all = read(&rollout[..3]);
    assert_eq!(
        all["margin_notes"]["notes"][0]["uses"]
            .as_array()
            .unwrap()
            .len(),
        1
    );
    write(&[
        "note",
        "Rollout cancelled.",
        "--withdraws",
        topic["receipt"].as_str().unwrap(),
    ]);
    let after = read(&rollout);
    assert_eq!(after["items"][0]["claim"], "rollout-scope");
    assert_eq!(after["margin_notes"]["notes"], json!([]));
    assert_eq!(
        after["margin_notes"]["retired"][0]["suggestion_withdrawn"],
        true
    );
    assert_eq!(
        read(&[&rollout[..], &["--at", before["pin"].as_str().unwrap()]].concat()),
        before
    );
    write(&[
        "relate",
        original,
        "Also check bookings.",
        "--source",
        "issue/7",
    ]);
    write(&["note", "Wrong log.", "--withdraws", original]);
    for command in ["discover", "context"] {
        let gone = read(&[command, "--source", "issue/7", "--limit", "1"]);
        assert_eq!(gone["margin_notes"]["notes"], json!([]));
        assert_eq!(
            gone["margin_notes"]["retired"][0]["original_withdrawn"],
            true
        );
    }
    assert_eq!(read(&[&query[..], &["--at", old]].concat()), first);

    // A partial text match on a suggestion starts no discovery route.
    // A stronger match on its reply still needs the qualified use.
    let separate = write(&["note", "Cached run.", "--source", "cache.log"]);
    let use_row = write(&[
        "relate",
        separate["receipt"].as_str().unwrap(),
        "Verify fractional zones.",
        "--source",
        "issue/42",
    ]);
    let key = use_row["receipt"].as_str().unwrap();
    write(&[
        "note",
        "Narrow this.",
        "--withdraws",
        key,
        "--part",
        "fractional zones",
    ]);
    let reply = write(&[
        "note",
        "Unexpected renderer for fractional zones.",
        "--challenges",
        key,
    ]);
    let terms = ["discover", "fractional zones unexpected", "--limit", "1"];
    let first_reply = read(&terms);
    assert_eq!(first_reply["items"][0]["event"], reply["event"]);
    assert_eq!(first_reply["items"][0]["via"], json!([]));
    assert_eq!(
        first_reply["margin_notes"]["notes"][0]["uses"][0]["proposal"]["receipt"],
        key
    );
    write(&[
        "note",
        "The challenge used an old build.",
        "--withdraws",
        reply["receipt"].as_str().unwrap(),
    ]);
    for command in ["discover", "context"] {
        let page = read(&[command, "--source", "issue/42", "--limit", "1"]);
        let proposal = &page["margin_notes"]["notes"][0]["uses"][0]["proposal"];
        assert_eq!(proposal["thread_changes"][0]["withdrawn"], true);
        assert_eq!(
            proposal["omitted_on_receipt"],
            json!({"withdrawals":1, "challenges":0, "corrections":0})
        );
        assert_eq!(proposal["other_changes"], 1);
    }
    write(&[
        "note",
        "Unexpected behavior for fractional zones.",
        "--withdraws",
        key,
    ]);
    let last = read(&terms);
    assert_eq!(last["margin_notes"]["retired"][0]["suggestion"], key);
    assert_eq!(last["margin_notes"]["notes"], json!([]));
    assert_eq!(
        read(&[&terms[..], &["--at", first_reply["pin"].as_str().unwrap()]].concat()),
        first_reply
    );
}
