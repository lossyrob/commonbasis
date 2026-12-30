use serde_json::Value;
use sha2::{Digest, Sha256};
use std::{
    env, fs,
    path::Path,
    process::{Command, Output},
};
use tempfile::TempDir;
use uuid::Uuid;

mod context;
mod navigation;

fn client(home: &Path) -> Command {
    let mut command = Command::new(env!("CARGO_BIN_EXE_simplex"));
    command
        .env("SIMPLEX_HOME", home)
        .env_remove("SIMPLEX_PROJECT")
        .env_remove("SIMPLEX_BACKEND")
        .env_remove("SIMPLEX_TEST_UNSET")
        .env_remove("SIMPLEX_RUN");
    command
}

fn result(output: Output) -> Value {
    assert!(
        output.status.success(),
        "{}",
        String::from_utf8_lossy(&output.stderr)
    );
    let mut response: Value = serde_json::from_slice(&output.stdout).unwrap();
    assert_eq!(
        response.as_object_mut().unwrap().remove("format"),
        Some(1.into())
    );
    response
}

fn ok(home: &Path, args: &[&str]) -> Value {
    result(client(home).args(args).output().unwrap())
}

fn rejected(home: &Path, args: &[&str], reason: &str) {
    let output = client(home).args(args).output().unwrap();
    let err = String::from_utf8_lossy(&output.stderr);
    assert!(
        !output.status.success() && output.stdout.is_empty() && err.contains(reason),
        "{output:?}"
    );
}

fn concurrent(homes: [&Path; 2], args: &[&str]) -> [Output; 2] {
    let writers = homes.map(|home| {
        client(home)
            .args(args)
            .stdout(std::process::Stdio::piped())
            .stderr(std::process::Stdio::piped())
            .spawn()
            .unwrap()
    });
    writers.map(|p| p.wait_with_output().unwrap())
}

fn race(homes: [&Path; 2], args: &[&str]) -> [Value; 2] {
    concurrent(homes, args).map(result)
}

// Each invocation is a fresh process. No in-memory connection, session or
// receipt cache can supply what the next participant sees.
fn handoff(a: &Path, b: &Path) {
    let name = format!("demo-{}", Uuid::new_v4());
    let project = ok(a, &["project", "create", &name]);
    let id = project["id"].as_str().unwrap();
    assert_eq!(ok(b, &["project", "show", &name]), project);
    rejected(b, &["project", "create", &name], "already exists");
    let note = "Two jobs wrote to the same output file.";
    let sent = client(a)
        .args(["--project", id, "note", note, "--run", "A"])
        .output()
        .unwrap();
    // Lose stdout. The key announced before submission suffices to recover.
    let stderr = String::from_utf8(sent.stderr).unwrap();
    let request = stderr.split("request=").nth(1).unwrap().trim();
    let original = ok(a, &["--project", id, "receipt", "--request", request]);
    assert_eq!(original["finding"]["note"], note);
    assert_eq!(original["state"], "pending");
    let received = original["received_at"].as_str().unwrap();
    assert_eq!(
        received.replace(|c: char| c.is_ascii_digit(), "0"),
        "0000-00-00T00:00:00.000Z"
    );
    assert_eq!(original["run"], "A");
    assert!(original["finding"]["relation"].is_null());
    assert_eq!(
        ok(a, &["--project", id, "note", note, "--request", request]),
        original
    );
    rejected(
        a,
        &["--project", id, "note", "different", "--request", request],
        "request_conflict",
    );

    let pending = ok(b, &["--project", id, "inbox"]);
    assert_eq!(pending["receipts"], serde_json::json!([original]));
    let first = pending["receipts"][0]["receipt"].as_str().unwrap();
    let response = result(
        client(b)
            .env("SIMPLEX_PROJECT", &name)
            .env("SIMPLEX_RUN", "B")
            .args([
                "note",
                "They used different directories.",
                "--challenges",
                first,
                "--source",
                "jobs.conf",
                "--revision",
                "build-8",
            ])
            .output()
            .unwrap(),
    );
    assert_eq!(response["event"], 2);
    assert_eq!(response["run"], "B");
    assert_eq!(response["finding"]["relation"]["challenges"], first);
    assert_eq!(response["finding"]["source_revision"], "build-8");
    assert_eq!(
        ok(a, &["--project", id, "inbox"])["receipts"],
        serde_json::json!([original, response])
    );
    assert_eq!(ok(a, &["--project", id, "receipt", first]), original);

    let other = ok(b, &["project", "create", &format!("{name}-other")]);
    let other_id = other["id"].as_str().unwrap();
    rejected(b, &["--project", other_id, "receipt", first], "not found");
    rejected(
        b,
        &[
            "--project",
            other_id,
            "note",
            "correction",
            "--corrects",
            first,
        ],
        "not found",
    );
    assert_eq!(ok(b, &["--project", other_id, "inbox"])["through"], 0);

    let page = ok(a, &["--project", id, "inbox", "--limit", "1"]);
    assert_eq!(page["through"], 2);
    let cursor = page["next_cursor"].as_str().unwrap();
    rejected(
        a,
        &["--project", other_id, "inbox", "--cursor", cursor],
        "different project",
    );
    let key = Uuid::new_v4().to_string();
    let args = ["--project", id, "note", note, "--request", &key];
    let [left, right] = race([a, b], &args);
    assert_eq!(left, right);
    assert_eq!(left["event"], 3);
    assert_ne!(left["receipt"], first);
    let last = ok(b, &["--project", id, "inbox", "--cursor", cursor]);
    assert_eq!(last["receipts"], serde_json::json!([response]));
    assert!(last["next_cursor"].is_null());
    assert_eq!(
        ok(a, &["--project", id, "inbox", "--after", "2"])["receipts"],
        serde_json::json!([left])
    );
    assert_eq!(ok(a, &["--project", id, "inbox"])["through"], 3);

    let mut events = race(
        [a, b],
        &[
            "--project",
            id,
            "note",
            "A separate report.",
            "--corroborates",
            first,
        ],
    )
    .map(|row| row["event"].as_i64().unwrap());
    events.sort();
    assert_eq!(events, [4, 5]);
    let correction = ok(
        a,
        &[
            "--project",
            id,
            "note",
            "Only the second job wrote it.",
            "--corrects",
            first,
        ],
    );
    assert_eq!(correction["finding"]["relation"]["corrects"], first);
    assert_eq!(ok(b, &["--project", id, "receipt", first]), original);
}

fn late_challenge(writer: &Path, reader: &Path) {
    let project = ok(
        writer,
        &["project", "create", &format!("late-{}", Uuid::new_v4())],
    );
    let id = project["id"].as_str().unwrap();
    assert_eq!(
        ok(reader, &["--project", id])["threads"],
        serde_json::json!([])
    );
    let note = "Test compatibility before the next patch.";
    let original = ok(writer, &["--project", id, "note", note]);
    let first = original["receipt"].as_str().unwrap();
    let independent = ok(
        writer,
        &["--project", id, "note", "An independent check passed."],
    );
    let scan = ok(reader, &["--project", id, "inbox", "--limit", "1"]);
    let before = ok(reader, &["--project", id, "view", "--limit", "1"]);
    rejected(
        reader,
        &[
            "--project",
            id,
            "inbox",
            "--cursor",
            before["next_cursor"].as_str().unwrap(),
        ],
        "expected an inbox cursor",
    );
    rejected(
        reader,
        &[
            "--project",
            id,
            "view",
            "--cursor",
            scan["next_cursor"].as_str().unwrap(),
        ],
        "expected a view cursor",
    );
    assert_eq!(before["through"], 2);
    assert_eq!(before["unlinked_pending"], 2);
    let challenge = ok(
        writer,
        &[
            "--project",
            id,
            "note",
            "Check before the first migration.",
            "--challenges",
            first,
        ],
    );

    // The cold invocation gets no record ID, hint or prior cursor.
    let now = ok(reader, &["--project", id]);
    assert_eq!(now["through"], 3);
    assert_eq!(now["unlinked_pending"], 1);
    assert_eq!(now["threads"][0]["original"], original);
    assert_eq!(now["threads"][0]["replies"], serde_json::json!([challenge]));
    assert_eq!(now["threads"][1]["original"], independent);
    assert_eq!(now["threads"][1]["replies"], serde_json::json!([]));
    let short = ok(reader, &["--project", id, "view", "--limit", "1"]);
    assert_eq!(short["threads"][0], now["threads"][0]);
    let old = ok(
        reader,
        &[
            "--project",
            id,
            "view",
            "--cursor",
            before["next_cursor"].as_str().unwrap(),
        ],
    );
    assert_eq!(old["threads"][0]["original"], original);
    assert_eq!(old["threads"][0]["replies"], serde_json::json!([]));
    assert_eq!(old["unlinked_pending"], 2);
    let old_inbox = ok(
        reader,
        &[
            "--project",
            id,
            "inbox",
            "--cursor",
            scan["next_cursor"].as_str().unwrap(),
        ],
    );
    assert_eq!(old_inbox["receipts"], serde_json::json!([independent]));
    assert_eq!(ok(reader, &["--project", id, "receipt", first]), original);
    assert_eq!(
        ok(
            writer,
            &[
                "--project",
                id,
                "note",
                note,
                "--request",
                original["request"].as_str().unwrap()
            ]
        ),
        original
    );
    let second = challenge["receipt"].as_str().unwrap();
    let correction = ok(
        writer,
        &[
            "--project",
            id,
            "note",
            "Only on the warm path.",
            "--corrects",
            second,
        ],
    );
    for focus in [first, second] {
        let thread = ok(reader, &["--project", id, "view", focus]);
        assert_eq!(
            thread["threads"][0]["replies"],
            serde_json::json!([challenge, correction])
        );
        assert!(thread["next_cursor"].is_null());
    }
    let other = ok(
        reader,
        &["project", "create", &format!("other-{}", Uuid::new_v4())],
    );
    let other_id = other["id"].as_str().unwrap();
    rejected(reader, &["--project", other_id, "view", first], "not found");
    rejected(
        reader,
        &[
            "--project",
            other_id,
            "view",
            "--cursor",
            short["next_cursor"].as_str().unwrap(),
        ],
        "different project",
    );
}

#[test]
fn local_handoff() {
    let dir = TempDir::new().unwrap();
    let home = dir.path().join("a home #1");
    rejected(&home, &["--project", "absent", "inbox"], "no local store");
    assert!(!home.exists());
    // SQLite can leave the file behind if first use is interrupted before commit.
    fs::create_dir(&home).unwrap();
    fs::File::create(home.join("simplex.sqlite")).unwrap();
    handoff(&home, &home);
    late_challenge(&home, &home);
    reviewed_history(&home, &home);
    portable_evidence(&home, &home);
    navigation::exercise(&home, &home);
    navigation::reports(&home, &home);
    context::exercise(&home, &home);
    ok(&home, &["migrate"]);
    rejected(&home, &["--project", "absent", "inbox"], "unknown project");
}

#[test]
fn concurrent_profile_edits_preserve_every_successful_update() {
    let dir = TempDir::new().unwrap();
    let home = dir.path();
    let url = "postgresql://user@example.org/db";
    ok(home, &["backend", "add", "lab", "--postgres", url]);
    let names: Vec<_> = (0..8).map(|i| format!("team-{i}")).collect();
    let start = std::sync::Barrier::new(names.len() + 1);
    std::thread::scope(|scope| {
        for name in &names {
            scope.spawn(|| {
                start.wait();
                ok(home, &["backend", "add", name, "--postgres", url]);
            });
        }
        start.wait();
        ok(home, &["backend", "default", "lab"]);
    });
    let config = ok(home, &["backend", "list"]);
    assert_eq!(config["default"], "lab");
    let profiles = config["postgres"].as_array().unwrap();
    assert!(profiles.contains(&serde_json::json!("lab")));
    for name in names {
        assert!(profiles.contains(&serde_json::json!(name)), "lost {name}");
    }
}

#[test]
fn profiles_are_explicit_and_offline_commands_ignore_them() {
    let dir = TempDir::new().unwrap();
    let home = dir.path();
    rejected(
        home,
        &[
            "backend",
            "add",
            "lab",
            "--postgres",
            "postgresql://user:secret@example.org/db",
        ],
        "without password",
    );
    assert!(!home.join("config.toml").exists());
    let added = ok(
        home,
        &[
            "backend",
            "add",
            "lab",
            "--postgres",
            "postgresql://user@example.org/db",
            "--password-env",
            "SIMPLEX_TEST_UNSET",
        ],
    );
    assert_eq!(added["default"], "local");
    ok(home, &["backend", "default", "lab"]);
    rejected(home, &["project", "create", "demo"], "SIMPLEX_TEST_UNSET");
    rejected(
        home,
        &["--unattended-keychain", "project", "create", "demo"],
        "requires a macOS Keychain profile",
    );
    rejected(
        home,
        &["--backend", "no-such", "project", "create", "demo"],
        "unknown backend",
    );
    assert!(!home.join("simplex.sqlite").exists());
    ok(home, &["--backend", "local", "project", "create", "demo"]);
    fs::write(home.join("config.toml"), "broken [").unwrap();
    rejected(home, &["project", "show", "demo"], "invalid Simplex");
    assert!(ok(home, &["version"])["build"].is_string());
    let guide = client(home).arg("skill").output().unwrap();
    assert!(guide.status.success());
    let guide = String::from_utf8(guide.stdout).unwrap();
    let full = include_str!("../SKILL.md");
    assert_eq!(guide, full.split_once("## Maintainer").unwrap().0);
    assert!(guide.contains("simplex note") && guide.contains("skill specialist"));
    for (role, instructions) in [
        ("specialist", include_str!("../SPECIALIST.md")),
        ("maintainer", full),
    ] {
        let output = client(home)
            .current_dir(home)
            .args(["skill", role])
            .output()
            .unwrap();
        assert!(output.status.success() && output.stderr.is_empty());
        assert_eq!(output.stdout, instructions.as_bytes());
    }
    assert_eq!(
        fs::read_to_string(home.join("config.toml")).unwrap(),
        "broken ["
    );
}

#[test]
#[ignore = "requires disposable TLS PostgreSQL; run python tests/postgres.py"]
fn postgres_handoff() {
    let url = env::var("SIMPLEX_TEST_PG_URL").unwrap();
    let ca = env::var("SIMPLEX_TEST_CA").unwrap();
    let a = TempDir::new().unwrap();
    let b = TempDir::new().unwrap();
    for (home, name) in [(a.path(), "first"), (b.path(), "second")] {
        ok(
            home,
            &["backend", "add", name, "--postgres", &url, "--ca-cert", &ca],
        );
        ok(home, &["backend", "default", name]);
    }
    let [first, second] = race([a.path(), b.path()], &["migrate"]);
    assert_eq!(first, second);
    ok(a.path(), &["migrate"]);
    let bad = TempDir::new().unwrap();
    ok(
        bad.path(),
        &["backend", "add", "untrusted", "--postgres", &url],
    );
    rejected(
        bad.path(),
        &["--backend", "untrusted", "project", "show", "demo"],
        "cannot connect",
    );
    handoff(a.path(), b.path());
    late_challenge(a.path(), b.path());
    reviewed_history(a.path(), b.path());
    portable_evidence(a.path(), b.path());
    navigation::exercise(a.path(), b.path());
    navigation::reports(a.path(), b.path());
    context::exercise(a.path(), b.path());
    assert!(!b.path().join("simplex.sqlite").exists());
}

fn portable_evidence(writer: &Path, reader: &Path) {
    let p = ok(
        writer,
        &["project", "create", &format!("evidence-{}", Uuid::new_v4())],
    );
    let id = p["id"].as_str().unwrap();
    let view = ok(reader, &["--project", id]);
    let original = TempDir::new().unwrap();
    let path = original.path().join("log");
    fs::write(&path, b"\x00\xff\r\n").unwrap();
    let key = Uuid::new_v4().to_string();
    let args = [
        "--project",
        id,
        "note",
        "Check the runner.",
        "--source",
        "logs/run",
        "--revision",
        "8",
        "--request",
        &key,
        "--retain",
        path.to_str().unwrap(),
    ];
    let saved = ok(writer, &args);
    assert_eq!(ok(writer, &args), saved);
    fs::write(&path, b"changed").unwrap();
    rejected(writer, &args, "request_conflict");
    original.close().unwrap();
    // A new process gets only the project, not the author's file or a receipt ID.
    let cold = ok(reader, &["--project", id]);
    let found = &cold["threads"][0]["original"];
    assert_eq!(*found, saved);
    let first = found["receipt"].as_str().unwrap();
    rejected(
        reader,
        &[
            "--project",
            id,
            "evidence",
            first,
            "--at",
            view["pin"].as_str().unwrap(),
        ],
        "not available at this pin",
    );
    let binary = ok(
        reader,
        &[
            "--project",
            id,
            "evidence",
            first,
            "--at",
            cold["pin"].as_str().unwrap(),
        ],
    );
    assert_eq!(binary["content"], "AP8NCg==");
    assert_eq!(binary["encoding"], "base64");
    assert_eq!(binary["bytes"], 4);
    assert_eq!(binary["source"], "logs/run");
    assert_eq!(binary["source_revision"], "8");
    assert_eq!(binary["evidence"]["retained"], true);
    assert_eq!(
        ok(reader, &["--project", id, "receipt", "--request", &key]),
        saved
    );

    let source = "original/runner.txt";
    let text = "two results\r\n";
    let hash = format!("{:x}", Sha256::digest(text.as_bytes()));
    let reference = ok(
        writer,
        &[
            "--project",
            id,
            "note",
            "Recheck the count.",
            "--source",
            source,
            "--revision",
            "build-9",
            "--sha256",
            &hash,
            "--corrects",
            first,
        ],
    );
    let second = reference["receipt"].as_str().unwrap();
    assert_eq!(reference["finding"]["evidence"]["retained"], false);
    rejected(
        reader,
        &["--project", id, "evidence", second],
        "evidence_unavailable",
    );
    let archive = TempDir::new().unwrap();
    let index = archive.path().join("index.json");
    let mapped = archive.path().join("moved.txt");
    let resolve = [
        "--project",
        id,
        "evidence",
        second,
        "--archive",
        index.to_str().unwrap(),
    ];
    fs::write(archive.path().join("runner.txt"), text).unwrap();
    fs::write(
        &index,
        r#"{"archive_paths":{"other/runner.txt":"runner.txt"}}"#,
    )
    .unwrap();
    rejected(reader, &resolve, "exact source not mapped");
    fs::write(
        &index,
        r#"{"archive_paths":{"original/runner.txt":"a","original/runner.txt":"runner.txt"}}"#,
    )
    .unwrap();
    rejected(reader, &resolve, "ambiguous source");
    fs::write(
        &index,
        r#"{"archive_paths":{"original/runner.txt":"../runner.txt"}}"#,
    )
    .unwrap();
    rejected(reader, &resolve, "relative path inside the archive");
    fs::write(
        &index,
        r#"{"archive_paths":{"original/runner.txt":"moved.txt"}}"#,
    )
    .unwrap();
    rejected(reader, &resolve, "evidence_unavailable");
    fs::write(&mapped, "two results\n").unwrap();
    rejected(reader, &resolve, "evidence_mismatch");
    fs::write(&mapped, text).unwrap();
    let resolved = ok(reader, &resolve);
    assert_eq!(resolved["content"], text);
    assert_eq!(resolved["source"], source);
    assert_eq!(resolved["evidence"]["sha256"], hash);
    assert_eq!(resolved["encoding"], "utf-8");
    assert_eq!(ok(reader, &["--project", id, "receipt", second]), reference);
    assert_eq!(
        ok(
            reader,
            &[
                "--project",
                id,
                "view",
                "--at",
                cold["pin"].as_str().unwrap()
            ]
        ),
        cold
    );
    let other = ok(
        reader,
        &[
            "project",
            "create",
            &format!("elsewhere-{}", Uuid::new_v4()),
        ],
    );
    rejected(
        reader,
        &[
            "--project",
            other["id"].as_str().unwrap(),
            "evidence",
            first,
        ],
        "not found",
    );
    rejected(
        writer,
        &[
            "--project",
            id,
            "note",
            "Bad pin",
            "--source",
            source,
            "--revision",
            "9",
            "--sha256",
            &hash,
            "--retain",
            index.to_str().unwrap(),
        ],
        "evidence_mismatch",
    );
    assert_eq!(ok(reader, &["--project", id])["through"], 2);
}

fn reviewed_history(writer: &Path, reader: &Path) {
    let p = ok(
        writer,
        &["project", "create", &format!("review-{}", Uuid::new_v4())],
    );
    let id = p["id"].as_str().unwrap();
    let view = |args: &[&str]| {
        result(
            client(reader)
                .args(["--project", id, "view"])
                .args(args)
                .output()
                .unwrap(),
        )
    };
    let first = ok(writer, &["--project", id, "note", "Three cases passed."]);
    let receipt = first["receipt"].as_str().unwrap();
    let initial = view(&[]);
    assert_eq!(initial["revision"], 0);
    assert!(first["finding"].get("basis").is_none());
    let dir = TempDir::new().unwrap();
    let file = dir.path().join("input.json");
    let path = file.to_str().unwrap();
    let mut change = serde_json::json!({
        "project":id,"base":0,
        "inputs":[{"receipt":receipt,"disposition":"incorporated","reason":"Matches log"}],
        "claim":{"id":"run","text":"Three checks completed.","scope":"build 8",
                 "alternatives":["The log may describe an earlier build."]},
        "evidence":[{"source":"log","revision":"8","passage":"three passed",
                     "sha256":"946a7822d230c33d0df9826fd63a538d321f267e70c271ba739e501920fa7e9c"}],
        "reason":"Checked the report","holds":"Results for this executable",
        "unknown":"Was the executable fresh?","next":"Rebuild to compare"
    });
    let preview = |input: &Value| {
        fs::write(&file, serde_json::to_vec(input).unwrap()).unwrap();
        ok(writer, &["--project", id, "preview", path])
    };
    let proposed = preview(&change);
    assert_eq!(proposed["inputs"], serde_json::json!([first]));
    let key = Uuid::new_v4().to_string();
    let publish = [
        "--project",
        id,
        "publish",
        path,
        "--digest",
        proposed["digest"].as_str().unwrap(),
        "--request",
        &key,
    ];
    let mut invalid = change.clone();
    invalid["evidence"] = serde_json::json!([]);
    fs::write(&file, serde_json::to_vec(&invalid).unwrap()).unwrap();
    rejected(writer, &publish, "retain at least");
    invalid = change.clone();
    invalid["evidence"][0]["passage"] = "different".into();
    fs::write(&file, serde_json::to_vec(&invalid).unwrap()).unwrap();
    rejected(writer, &publish, "evidence digest mismatch");
    invalid["evidence"] = change["evidence"].clone();
    invalid["claim"]["scope"] = "everything".into();
    fs::write(&file, serde_json::to_vec(&invalid).unwrap()).unwrap();
    rejected(writer, &publish, "review_changed");
    invalid["project"] = Uuid::new_v4().to_string().into();
    fs::write(&file, serde_json::to_vec(&invalid).unwrap()).unwrap();
    rejected(writer, &publish, "different project");
    assert_eq!(view(&[]), initial);
    assert_eq!(preview(&change), proposed);
    let unrelated = ok(reader, &["--project", id, "note", "Unrelated report"]);
    // The preview digest is unchanged. A full cutoff must still invalidate
    // approval, with no committed publication or consumed event number.
    assert_eq!(preview(&change), proposed);
    for pin in [
        initial["pin"].as_str().unwrap(),
        &format!("rev:{id}:0"),
        &format!("at:{id}:1:2"),
        &format!("at:{}:0:2", Uuid::new_v4()),
    ] {
        rejected(
            writer,
            &[&publish[..], &["--expect-pin", pin]].concat(),
            "stale_pin",
        );
    }
    assert_eq!(view(&[])["through"], 2);
    // Ordinary publishers can still proceed after the unrelated arrival.
    let [one, two] = race([writer, reader], &publish);
    assert_eq!(one, two);
    assert_eq!(one["revision"], 1);
    rejected(writer, &publish[..6], "stale_base");
    rejected(
        writer,
        &["--project", id, "note", "unrelated", "--request", &key],
        "request_conflict",
    );
    rejected(
        writer,
        &[
            "--project",
            id,
            "note",
            "bad basis",
            "--basis",
            &format!("at:{id}:0:3"),
        ],
        "invalid view pin",
    );
    let before = view(&[]);
    assert_eq!(before["through"], 3);
    assert_eq!(before["unlinked_pending"], 1);
    assert_eq!(before["claims"]["run"]["change"], change);
    assert_eq!(before["considered"][receipt]["disposition"], "incorporated");
    assert!(ok(reader, &["--project", id, "inbox", "--limit", "2"])["next_cursor"].is_null());
    let reviewed = view(&["--reviewed-only"]);
    let rev = reviewed["account"]["pin"].as_str().unwrap();
    let reply = ok(
        reader,
        &[
            "--project",
            id,
            "note",
            "The run was cached.",
            "--challenges",
            receipt,
            "--basis",
            initial["pin"].as_str().unwrap(),
        ],
    );
    assert_eq!(reply["received_under"], 1);
    assert_eq!(reply["finding"]["basis"], initial["pin"]);
    let cold = ok(reader, &["--project", id]);
    assert_eq!(
        cold["claims"]["run"]["challenges"],
        serde_json::json!([reply])
    );
    assert_eq!(cold["revision"], 1);
    assert_eq!(cold["unlinked_pending"], 1);
    assert_eq!(view(&["--at", before["pin"].as_str().unwrap()]), before);
    assert_eq!(view(&["--at", initial["pin"].as_str().unwrap()]), initial);
    assert!(
        reviewed["account"]["claims"]["run"]
            .get("challenges")
            .is_none()
    );
    assert_eq!(view(&["--reviewed-only"]), reviewed);
    assert_eq!(ok(writer, &["--project", id, "receipt", receipt]), first);
    assert_eq!(ok(writer, &publish), one);
    change["base"] = 1.into();
    assert_eq!(preview(&change)["challenges"], serde_json::json!([reply]));
    rejected(writer, &publish, "request_conflict");
    // Reviewing the reply alone must not sever the link to its parent.
    change["inputs"] = serde_json::json!([
        {"receipt":reply["receipt"],"disposition":"no_change","reason":"Cache not established"}
    ]);
    let second = preview(&change);
    assert_eq!(second["challenges"], serde_json::json!([]));
    let correction = ok(
        reader,
        &[
            "--project",
            id,
            "note",
            "Only two checks ran.",
            "--corrects",
            receipt,
        ],
    );
    rejected(
        writer,
        &[
            "--project",
            id,
            "publish",
            path,
            "--digest",
            second["digest"].as_str().unwrap(),
        ],
        "review_changed",
    );
    assert_eq!(
        ok(writer, &["--project", id, "history"])["revisions"],
        serde_json::json!([one])
    );
    change["claim"]["text"] = "Two checks completed.".into();
    change["inputs"] = serde_json::json!([
        {"receipt":reply["receipt"],"disposition":"no_change","reason":"Cache not established"},
        {"receipt":correction["receipt"],"disposition":"incorporated","reason":"Verified count"}
    ]);
    change["evidence"][0]["passage"] = "two passed; one skipped".into();
    change["evidence"][0]["sha256"] =
        "6a3740aaa0164fbfb07258f7fab7ea28595c889e3818bde3cf990fe8359eab23".into();
    let refreshed = preview(&change);
    let args = [
        "--project",
        id,
        "publish",
        path,
        "--digest",
        refreshed["digest"].as_str().unwrap(),
    ];
    let mut results = concurrent([writer, reader], &args);
    results.sort_by_key(|output| output.status.success());
    let [failed, accepted] = results;
    assert!(
        !failed.status.success() && String::from_utf8_lossy(&failed.stderr).contains("stale_base")
    );
    // Recover a committed publication without its stdout or a preselected key.
    let log = String::from_utf8(accepted.stderr).unwrap();
    let request = log.split("request=").nth(1).unwrap().trim();
    let recovered = ok(writer, &[&args[..], &["--request", request]].concat());
    assert_eq!(recovered["revision"], 2);
    fs::remove_file(&file).unwrap();
    let updated = view(&[]);
    assert_eq!(updated["revision"], 2);
    assert_eq!(updated["through"], 6);
    assert_eq!(updated["claims"]["run"]["change"], change);
    assert_eq!(updated["considered"][receipt]["revision"], 1);
    assert_eq!(
        updated["considered"][reply["receipt"].as_str().unwrap()]["disposition"],
        "no_change"
    );
    assert_eq!(view(&["--reviewed-only", "--at", rev]), reviewed);
    assert_eq!(
        ok(reader, &["--project", id, "history", "--at", rev])["revisions"],
        serde_json::json!([one])
    );
    assert_eq!(
        updated["claims"]["run"]["challenges"],
        serde_json::json!([])
    );
    assert_eq!(view(&["--at", cold["pin"].as_str().unwrap()]), cold);
    change["base"] = 2.into();
    change["claim"]["id"] = "other".into();
    change["inputs"] = serde_json::json!([{"receipt":unrelated["receipt"],"disposition":"no_change","reason":"Different executable"}]);
    let other = preview(&change);
    let later = ok(
        reader,
        &[
            "--project",
            id,
            "note",
            "The third case reran.",
            "--corrects",
            receipt,
        ],
    );
    ok(
        writer,
        &[
            "--project",
            id,
            "publish",
            path,
            "--digest",
            other["digest"].as_str().unwrap(),
        ],
    );
    let carried = view(&[]);
    assert_eq!(carried["unlinked_pending"], 0);
    assert_eq!(carried["claims"]["run"]["last_reviewed"], 2);
    assert_eq!(carried["claims"]["run"]["carried_forward"], true);
    assert_eq!(carried["claims"]["other"]["carried_forward"], false);
    assert_eq!(
        carried["claims"]["run"]["challenges"],
        serde_json::json!([later])
    );
    assert_eq!(
        carried["claims"]["other"]["challenges"],
        serde_json::json!([])
    );
    assert_eq!(view(&["--at", updated["pin"].as_str().unwrap()]), updated);
    assert_eq!(
        ok(
            reader,
            &[
                "--project",
                id,
                "receipt",
                unrelated["receipt"].as_str().unwrap()
            ]
        ),
        unrelated
    );

    // A whole disposition for another claim does not close run's challenge.
    change["base"] = 3.into();
    change["inputs"][0]["receipt"] = later["receipt"].clone();
    let approved = carried["pin"].as_str().unwrap();
    change["holds"] = format!("Results at {approved}").into();
    let disposition = preview(&change);
    let request = Uuid::new_v4().to_string();
    let command = [
        "--project",
        id,
        "publish",
        path,
        "--digest",
        disposition["digest"].as_str().unwrap(),
        "--request",
        &request,
    ];
    let approved_args = [&command[..], &["--expect-pin", approved]].concat();
    rejected(
        writer,
        &[&approved_args[..], &["--expect-reviewer", "wrong account"]].concat(),
        "reviewer_changed",
    );
    let account = ["--expect-reviewer", first["actor"].as_str().unwrap()];
    let guarded = [&approved_args[..], &account].concat();
    let published = ok(writer, &guarded);
    assert_eq!(published["change"], change);
    let open = ok(reader, &["--project", id, "reports", "--pending"]);
    assert_eq!(open["reports"].as_array().unwrap().len(), 1);
    let report = &open["reports"][0];
    assert_eq!(report["arrival"], later);
    assert_eq!(report["coverage"], "whole");
    assert_eq!(report["open_challenges"], serde_json::json!(["run"]));
    assert_eq!(report["evaluations"][0]["claim"], "other");
    assert_eq!(report["evaluations"][0]["disposition"], "no_change");
    assert_eq!(report["evaluations"][0]["reason"], "Different executable");
    assert_eq!(report["evaluations"][0]["revision"], 4);
    assert_eq!(
        view(&[])["claims"]["run"]["challenges"],
        serde_json::json!([later])
    );

    // Recovery checks the original cutoff, even after the head advanced.
    let next = ok(reader, &["--project", id, "note", "Later arrival"]);
    let head = view(&[]);
    assert_eq!(head["through"], next["event"]);
    assert_eq!(ok(writer, &guarded), published);
    let moved = ["--expect-pin", head["pin"].as_str().unwrap()];
    rejected(
        writer,
        &[&command[..], &account, &moved].concat(),
        "request_conflict",
    );
    assert_eq!(view(&[]), head);
}
