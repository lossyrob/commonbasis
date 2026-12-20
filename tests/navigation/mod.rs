use super::{client, ok, rejected, result};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{fs, path::Path};
use tempfile::TempDir;
use uuid::Uuid;

pub fn exercise(writer: &Path, reader: &Path) {
    let project = ok(
        writer,
        &["project", "create", &format!("trace-{}", Uuid::new_v4())],
    );
    let id = project["id"].as_str().unwrap();
    let read = |args: &[&str]| {
        result(
            client(reader)
                .args(["--project", id])
                .args(args)
                .output()
                .unwrap(),
        )
    };
    let dir = TempDir::new().unwrap();
    let file = dir.path().join("change.json");
    let path = file.to_str().unwrap();
    let save = |change: &Value| fs::write(&file, serde_json::to_vec(change).unwrap()).unwrap();
    let preview = |change: &Value| {
        save(change);
        ok(writer, &["--project", id, "preview", path])
    };
    let publish = |change: &Value| {
        let p = preview(change);
        ok(
            writer,
            &[
                "--project",
                id,
                "publish",
                path,
                "--digest",
                p["digest"].as_str().unwrap(),
            ],
        )
    };
    let change = |base: i64, receipt: &str, claim: Value, source: &str, passage: &str| {
        json!({"project":id,"base":base,"claim":claim,
            "inputs":[{"receipt":receipt,"disposition":"incorporated","reason":"Checked this scope"}],
            "evidence":[{"source":source,"revision":"sample","passage":passage,
                         "sha256":format!("{:x}",Sha256::digest(passage))}],
            "reason":"Read the specified source","holds":"Only the named case",
            "unknown":"Other environments","next":"Check the executable"})
    };

    let note = read(&["note", "The runner reused a binary; disable caching."]);
    let receipt = note["receipt"].as_str().unwrap();
    let mut observed = change(
        0,
        receipt,
        json!({"id":"run","kind":"observation","text":"Both runs passed.","scope":"warm and cold"}),
        "run.log",
        "warm passed; cold passed",
    );
    observed["inputs"][0]["part"] = "reused a binary".into();
    let observation = preview(&observed);
    let mut remedy = observed.clone();
    remedy["claim"] =
        json!({"id":"remedy","kind":"proposal","text":"Disable caching.","scope":"runner"});
    remedy["inputs"][0]["part"] = "disable caching".into();
    let proposal = preview(&remedy);
    rejected(
        reader,
        &[
            "--project",
            id,
            "note",
            "Withdraw",
            "--withdraws",
            receipt,
            "--part",
            "not in note",
        ],
        "not in the original",
    );
    let withdrawn = read(&[
        "note",
        "Keep the cache.",
        "--withdraws",
        receipt,
        "--part",
        "disable caching",
    ]);
    rejected(
        writer,
        &[
            "--project",
            id,
            "publish",
            path,
            "--digest",
            proposal["digest"].as_str().unwrap(),
        ],
        "withdrawn",
    );
    remedy["inputs"][0]["part"] = "caching".into();
    save(&remedy);
    rejected(writer, &["--project", id, "preview", path], "withdrawn");
    remedy["inputs"][0].as_object_mut().unwrap().remove("part");
    save(&remedy);
    rejected(writer, &["--project", id, "preview", path], "withdrawn");
    assert_eq!(preview(&observed), observation);
    publish(&observed);
    let scoped = read(&[]);
    assert!(scoped["considered"].get(receipt).is_none());
    assert_eq!(
        scoped["considered_parts"][receipt]["reused a binary"]["revision"],
        1
    );
    assert_eq!(
        read(&["view", receipt])["threads"][0]["replies"],
        json!([withdrawn])
    );
    assert_eq!(read(&[])["claims"]["run"]["challenges"], json!([]));

    let independent = read(&["note", "Cold build ID matches."]);
    let cold = independent["receipt"].as_str().unwrap();
    let proof = change(
        1,
        cold,
        json!({"id":"cold-proof","kind":"proof","text":"Fresh executable.","scope":"cold"}),
        "cold.log",
        "build 8",
    );
    publish(&proof);
    let goal = read(&["note", "Verify the source before the demo."]);
    let intent = change(
        2,
        goal["receipt"].as_str().unwrap(),
        json!({"id":"intent","kind":"intent","text":"Verify this source.","scope":"demo"}),
        "plan",
        "test build 8",
    );
    publish(&intent);
    let mut work = change(
        3,
        cold,
        json!({"id":"warm","kind":"work","text":"Run warm demo.","scope":"warm","owner":"runner","wait":"Need a fresh warm run",
        "links":[{"kind":"depends_on","target":"run","revision":2,"reason":"Need a warm check"},
                 {"kind":"implements","target":"intent","revision":3,"reason":"Verify build 8"}]}),
        "demo",
        "check warm",
    );
    save(&work);
    rejected(
        writer,
        &["--project", id, "preview", path],
        "does not identify",
    );
    work["claim"]["links"][0]["revision"] = 1.into();
    publish(&work);
    work["base"] = 4.into();
    work["claim"] = json!({"id":"cold","kind":"work","text":"Cold demo.","scope":"cold",
        "links":[{"kind":"depends_on","target":"run","revision":1,"reason":"Cold run"},
                 {"kind":"depends_on","target":"cold-proof","revision":2,"reason":"Separate build check"}]});
    publish(&work);
    work["base"] = 5.into();
    work["claim"] =
        json!({"id":"separate","kind":"work","text":"Write documentation.","scope":"docs"});
    publish(&work);

    let old = read(&["trace", "run"]);
    let pin = old["pin"].as_str().unwrap();
    assert_eq!(old["incoming"][0]["target_changed"], false);
    let correction = read(&[
        "note",
        "Warm build ID is stale; cold passed.",
        "--corrects",
        receipt,
        "--part",
        "reused a binary",
    ]);
    let challenged = read(&["trace", "run"]);
    assert_eq!(
        challenged["records"]["run"]["challenges"],
        json!([correction])
    );
    let mut narrow = change(
        6,
        correction["receipt"].as_str().unwrap(),
        json!({"id":"run","kind":"assessment","text":"Only cold verified build 8.","scope":"cold"}),
        "run.log",
        "warm build 7; cold build 8",
    );
    narrow["next"] = "Rebuild and run warm.".into();
    narrow["inputs"][0]["part"] = "cold passed".into();
    narrow["inputs"][0]["reason"] = "Independent identity confirmed.".into();
    assert_eq!(preview(&narrow)["challenges"], json!([correction]));
    publish(&narrow);
    let current = read(&[]);
    assert_eq!(current["claims"]["run"]["challenges"], json!([correction]));
    assert_eq!(read(&["find", "identity confirmed"])["ids"], json!(["run"]));
    let now = current["pin"].as_str().unwrap();
    let from_source = read(&["find", "--source", "run.log", "--at", now]);
    assert_eq!(from_source["ids"], json!(["run"]));
    assert_eq!(
        read(&["find", "--receipt", correction["receipt"].as_str().unwrap()])["ids"],
        json!(["run"])
    );
    assert_eq!(
        read(&["find", "FRESH EXECUTABLE"])["ids"],
        json!(["cold-proof"])
    );
    let trace = read(&["trace", "run", "--at", now]);
    assert_eq!(trace["incoming"].as_array().unwrap().len(), 2);
    assert!(
        trace["incoming"]
            .as_array()
            .unwrap()
            .iter()
            .all(|link| link["target_changed"] == true)
    );
    assert_eq!(
        trace["records"]["warm"]["change"]["claim"]["wait"],
        "Need a fresh warm run"
    );
    assert!(trace["records"].get("separate").is_none());
    let reverse = read(&["trace", "cold", "--at", now]);
    assert_eq!(reverse["outgoing"][1]["target_changed"], false);
    assert_eq!(
        reverse["records"]["cold-proof"]["change"]["evidence"][0]["passage"],
        "build 8"
    );
    assert_eq!(
        read(&["trace", "warm", "--at", now])["records"]["intent"]["last_reviewed"],
        3
    );
    assert_eq!(read(&["trace", "run", "--at", pin]), old);
    assert_eq!(
        read(&["trace", "run", "--at", challenged["pin"].as_str().unwrap()]),
        challenged
    );

    for (name, base, prior) in [
        ("older", 7, "absent"),
        ("removal", 8, "present"),
        ("missing", 9, "unavailable"),
    ] {
        let comparison = change(
            base,
            cold,
            json!({"id":name,"kind":"proposal","text":"APPEND path check","scope":"candidate",
            "comparison":{"path":"product/append.rs","base":{"revision":format!("{name}-base"),"state":prior},
                "tip":{"revision":format!("{name}-tip"),"state":"absent"}}}),
            "inventory",
            &format!("{name}: {prior} to absent"),
        );
        publish(&comparison);
    }
    let final_view = read(&[]);
    assert_eq!(
        final_view["claims"]["older"]["comparison_result"],
        "absent_at_both"
    );
    assert_eq!(
        final_view["claims"]["removal"]["comparison_result"],
        "deleted"
    );
    assert_eq!(
        final_view["claims"]["missing"]["comparison_result"],
        "missing_history"
    );
    assert_eq!(read(&["trace", "run", "--at", now]), trace);
}
