use super::ok;
use serde_json::{Value, json};
use std::{fs, path::Path};
use tempfile::TempDir;
use uuid::Uuid;

pub fn exercise(writer: &Path, reader: &Path) {
    let project = ok(
        writer,
        &["project", "create", &format!("save-{}", Uuid::new_v4())],
    );
    let id = project["id"].as_str().unwrap();
    let call = |home, args: &[&str]| ok(home, &[&["--project", id][..], args].concat());
    let write = |args: &[&str]| call(writer, args);
    let dir = TempDir::new().unwrap();
    let file = dir.path().join("change.json");
    let path = file.to_str().unwrap();
    let publish = |base: i64, source: &str, passage: &str, claim: Value, next: &str| {
        let report = write(&["note", passage, "--source", source]);
        let change = json!({
            "project":id, "base":base, "claim":claim,
            "inputs":[{"receipt":report["receipt"],"disposition":"incorporated",
                       "reason":"Matches the cited passage."}],
            "evidence":[{"source":source,"revision":"8","passage":passage,"sha256":"auto"}],
            "reason":"Checked the named format.", "holds":claim["text"],
            "unknown":"Other formats", "next":next
        });
        fs::write(&file, serde_json::to_vec(&change).unwrap()).unwrap();
        let preview = write(&["preview", path]);
        let digest = preview["digest"].as_str().unwrap();
        write(&["publish", path, "--digest", digest]);
        report
    };

    let current = "src/serializer.rs";
    let old = "src/save.rs";
    let explain = |extra: &[&str]| {
        call(
            reader,
            &[&["context", "--source", current, "--explain"][..], extra].concat(),
        )
    };
    let round_trip = "Build 8 reads its own files.";
    let self_read = publish(
        0,
        current,
        "round_trip(writer=8, reader=8) passed",
        json!({"id":"round-trip","kind":"proof","text":round_trip,"scope":"shipping"}),
        "Check the release binary.",
    );
    publish(
        1,
        "cache.md",
        "Rebuild the cache on downgrade.",
        json!({"id":"cache","kind":"work","text":"Reuse cached saves.","scope":"same-build cache",
               "links":[{"kind":"depends_on","target":"round-trip","revision":1,
                         "reason":"Only build 8 reopens this cache."}]}),
        "Measure cache reuse.",
    );
    let requirement = "Build 7 must read files saved by build 8.";
    publish(
        2,
        "release.md",
        requirement,
        json!({"id":"rollback","kind":"condition","text":requirement,"scope":"shipping"}),
        "Check the shipping format after downgrade.",
    );
    let link = json!({"kind":"checks","target":"rollback","revision":3,
                      "reason":"Reopen the saved file after downgrade."});
    let check = |base, format: &str, next| {
        publish(
            base,
            old,
            &format!("8 to 7 passed on {format}"),
            json!({"id":"downgrade","kind":"proof","text":"Build 7 read a build 8 file.",
                   "scope":format,"links":[link]}),
            next,
        )
    };
    let preview = check(3, "preview", "Repeat with shipping.");
    let warning = write(&[
        "note",
        "The release binary may use different flags.",
        "--challenges",
        self_read["receipt"].as_str().unwrap(),
    ]);

    // A real hit at the new path can still miss the entire rollback question.
    let partial = explain(&[]);
    assert_eq!(partial["reviewed_ids"], json!(["round-trip"]));
    let records = &partial["explanation"]["records"];
    assert_eq!(records["round-trip"]["change"]["claim"]["text"], round_trip);
    assert_eq!(records["round-trip"]["challenges"], json!([warning]));
    assert_eq!(partial["notes"][1]["arrival"], warning);
    assert_eq!(partial["notes"][1]["whole_review"], Value::Null);
    assert_eq!(
        records["cache"]["change"]["claim"]["scope"],
        "same-build cache"
    );
    assert!(records.get("rollback").is_none() && records.get("downgrade").is_none());

    let suggestion = write(&[
        "relate",
        preview["receipt"].as_str().unwrap(),
        "The save code moved here.",
        "--source",
        current,
    ]);
    let linked = explain(&[]);
    let explanation = &linked["explanation"];
    assert_eq!(
        explanation["routes"][0],
        json!({"source":current,"evidence_ids":["round-trip"]})
    );
    assert_eq!(
        explanation["routes"][2],
        json!({
            "receipt":preview["receipt"], "input_ids":["downgrade"], "via":suggestion["receipt"],
            "via_input_ids":[], "source":old, "evidence_ids":["downgrade"]
        })
    );
    let links = explanation["links"].as_array().unwrap();
    assert!(
        links
            .iter()
            .any(|r| r["from"] == "downgrade" && r["link"] == link)
    );
    let records = &explanation["records"];
    assert_eq!(records["rollback"]["change"]["claim"]["text"], requirement);
    assert_eq!(records["rollback"]["change"]["claim"]["scope"], "shipping");
    let proof = &records["downgrade"]["change"];
    assert_eq!(proof["claim"]["scope"], "preview");
    assert_eq!(proof["evidence"][0]["passage"], "8 to 7 passed on preview");
    assert_eq!(proof["next"], "Repeat with shipping.");
    assert_eq!(explanation["neighbors"], json!(["cache", "rollback"]));

    // The next review cites the same old file but selects a different report.
    check(4, "shipping", "Archive the file.");
    let fresh = explain(&[]);
    let via = &fresh["explanation"]["routes"][2];
    assert_eq!(via["input_ids"], json!([]));
    assert_eq!(via["evidence_ids"], json!(["downgrade"]));
    let proof = &fresh["explanation"]["records"]["downgrade"]["change"];
    assert_eq!(proof["claim"]["scope"], "shipping");
    assert_eq!(proof["evidence"][0]["passage"], "8 to 7 passed on shipping");

    // Withdraw the report but leave the suggestion intact. The claim
    // still watches the earlier selection, even after a new publication.
    let first = preview["receipt"].as_str().unwrap();
    let retraction = write(&["note", "Wrong preview binary.", "--withdraws", first]);
    let questioned = explain(&[]);
    assert_eq!(questioned["withdrawn_matches"][0]["withdrawn"], true);
    let why = &questioned["explanation"];
    assert_eq!(why["routes"], partial["explanation"]["routes"]);
    assert_eq!(
        why["tracked_inputs"][first],
        json!({"withdrawn":true,"selected_at":{"downgrade":4}})
    );
    assert_eq!(
        why["records"]["downgrade"]["challenges"],
        json!([retraction])
    );
    assert_eq!(
        why["records"]["rollback"]["change"]["claim"]["text"],
        requirement
    );

    write(&[
        "note",
        "The code moved again.",
        "--withdraws",
        suggestion["receipt"].as_str().unwrap(),
    ]);
    let withdrawn = explain(&[]);
    assert_eq!(
        withdrawn["withdrawn_matches"][0]["via"]["receipt"],
        suggestion["receipt"]
    );
    let after = &withdrawn["explanation"];
    assert_eq!(after["routes"], partial["explanation"]["routes"]);
    assert!(after["records"].get("rollback").is_none());
    assert!(after["records"].get("downgrade").is_none());
    assert!(after["tracked_inputs"].get(first).is_none());

    // A new review names only its new input and a different evidence file.
    // No live evidence locator can recover this commitment from the file.
    publish(
        5,
        "CI.log",
        "New self-read passed.",
        json!({"id":"round-trip","kind":"proof","text":round_trip,"scope":"shipping"}),
        "Keep checking the release flags.",
    );
    let original = self_read["receipt"].as_str().unwrap();
    let late = write(&[
        "note",
        "Recheck the original artifact.",
        "--challenges",
        original,
    ]);
    let now = explain(&[]);
    assert_eq!(now["reviewed_ids"], json!([]));
    let why = &now["explanation"];
    assert_eq!(why["routes"][1]["input_ids"], json!([]));
    assert_eq!(
        why["tracked_inputs"][original],
        json!({"withdrawn":false,"selected_at":{"round-trip":1}})
    );
    let record = &why["records"]["round-trip"];
    assert_eq!(record["last_reviewed"], 6);
    assert_eq!(record["challenges"], json!([warning, late]));
    assert_eq!(why["neighbors"], json!(["cache"]));
    for saved in [partial, linked, fresh, questioned, withdrawn] {
        assert_eq!(explain(&["--at", saved["pin"].as_str().unwrap()]), saved);
    }
}
